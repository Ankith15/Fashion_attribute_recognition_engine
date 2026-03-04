import google.generativeai as genai
import json
from PIL import Image
from core.config import get_settings

settings = get_settings()

class VisionService:
    def __init__(self):
        # 1. Configure the API Key
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # 2. DYNAMIC MODEL FINDER (The Fix)
        # Instead of hardcoding a name that might 404, we find what you actually have access to.
        self.model_name = self._find_working_model()
        print(f"✅ Selected Model: {self.model_name}")

    def _find_working_model(self):
        """
        Queries the API to find a valid 'Flash' model available to this specific API Key.
        Fallback to 'gemini-1.5-flash-latest' if listing fails.
        """
        try:
            available_models = []
            # List all models that support generating content
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    available_models.append(m.name)
            
            # Priority list: Look for these specific versions in order
            priority_search = [
                # 'models/gemini-1.5-flash',
                'models/gemini-1.5-flash-001'
                
            ]
            
            # 1. Check if any priority model is in the available list
            for priority in priority_search:
                if priority in available_models:
                    # The API expects the name without 'models/' prefix for the GenerativeModel class
                    return priority.replace('models/', '')

            # 2. If no exact match, grab the first one with "flash" in the name
            for model in available_models:
                if 'flash' in model.lower():
                    return model.replace('models/', '')

            # 3. Absolute Fallback
            return 'gemini-1.5-flash'
            
        except Exception as e:
            print(f"⚠️ Could not list models (Error: {e}). Defaulting to fallback.")
            return 'gemini-1.5-flash'

    def analyze_clothing(self, image_data: Image.Image):
        prompt = """
        Analyze this fashion image.
        Extract these attributes into a raw JSON object:
        - category (e.g., Dress, Shirt)
        - color
        - pattern
        - sleeve_length
        - neck_line
        """

        try:
            # Initialize model with the dynamically found name
            model = genai.GenerativeModel(self.model_name)

            response = model.generate_content(
                [prompt, image_data],
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )
            
            return json.loads(response.text)

        except Exception as e:
            print(f"GenAI Error: {e}")
            return {"error": "Failed to analyze image", "details": str(e)}

# Create the singleton instance
vision_service = VisionService()