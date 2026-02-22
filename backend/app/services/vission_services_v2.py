import google.generativeai as genai
import json
from PIL import Image
from typing import Optional, List, Dict, Any
from core.config import get_settings
import logging


settings = get_settings()

class VisionService:
    def __init__(self):
        # Gemini Api key
        genai.configure(api_key = settings.GEMINI_API_KEY)
        self.model_name = self._find_working_model()
        print(f"Selected Model: {self.model_name}")

    def _find_working_model(self):
        try:
            available_models = []
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    available_models.append(m.name)

                priority_search = ['models/gemini-1.5-flash-001']

                for priority in priority_search:
                    if priority in available_models:
                        return priority.replace('models/','')
                    
                for model in available_models:
                    if 'flash' in model.lower():
                        return model.replace('models/','')
                return 'gemini-1.5-flash'
            
        except Exception as e:
            logging.warning(f"Could not list models (Error: {e}). Defaulting to fallback.")
            return 'gemini-1.5-flash'
        
    def analyze_clothing(
            self,
            image_data:Image.Image,
            product_category: Optional[str] = None,
            custom_features: Optional[List[str]] = None
    ) -> Dict[str,Any]:
        """
        B2B : Dynamically constructs the prompt based on Client requirement
        If no custom features are provided, it falls back to a standard B2C set"""

        prompt = """
        You are an Enterprise Fashion Attribute Recognition Engine.
        First, Evaluate if the primary subject of the image is clothing, apparel, footware.
        
        Rule 1:  If the image does not contain Fashion items (e.g., if it is car dog,landscape, document etc),
        you must abort extraction and return exactly this json object:
        {
        "is_fashion_item": False,
        "rejection_reason": "Image does not contain a recognizable fashion items."
        }
        Rule 2: if the image DOES contain fashion items, return a JSON object starting with:
        "is_fashion_item": True,
        followed by the extracted attributes
        """

        # Add  a Product Category. this is a contest if the client knowthe category for eg if it is pants or ..
        if product_category:
            prompt+= f"Context: The client has pre-identified this item as a '{product_category}'.\n"

        # Dynamically build the feature request list

        prompt += "Extract these specific attributes: \n"

        if custom_features and len(custom_features) >0:
            # B2B flow: this will be client provided specifi features they want
            for features in custom_features:
                prompt += f"-{features}\n"

        else:
            # This will be B2C default flow: Standard Features set
            prompt += """
            - category (e.g., Dress, Shirt)
            - color
            - pattern
            - material
            - style (e.g., casual, formal)
            - season (e.g., summer, winter)
            """

        try:
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                [prompt, image_data],
                generation_config = genai.GenerationConfig(
                    response_mime_type = "application/json",
                    temperature= 0.0
                )
            )
            result = json.loads(response.text)
            # Post-processing: to catch the rejection gracefully if it is not a fashion item
            if not result.get('is_fashion_item',True):
                logging.warning("Non-Fashion image detected and rejected by AI")
                # Return the error
                return {
                    'error': "INVALID_CONTENT",
                    'message': result.get('rejection_reason',"Not a fashion item.")
                }
            return result   
        except Exception as e:
            logging.error(f"GenAI Error: {e}")
            return {"error": "Failed to analyze image", "details": str(e)}