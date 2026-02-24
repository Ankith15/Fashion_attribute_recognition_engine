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
        Step 1: Determine if the image contains any fashion items.
        Step 2: If fashion item exist, identify EVERY Distinct item (e.g., if a person is wearing a shirt, pants and shoes, extract both of them seperately).

        Return a raw JSON object with the EXACT structure:
        {
        "is_fashion_image": true,
        "rejection_reason": null,
        'detected_items":[
        {
        "item_name": "String (e.g., Shirt, Pants)",
        "attributes":{
        """
        if custom_features and len(custom_features)> 0:
            for feature in custom_features:
                prompt += f' "{feature}":"String",/n'
        else:
            prompt += """ "category": "String",
            "color":"String",
            "pattern": "String",
            "style": "String"

            """
        
        if product_category:
            prompt += f"\n Context: The client is specifically looking for items related to '{product_category}'."
        
        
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