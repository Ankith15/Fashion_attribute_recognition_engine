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
            custom_features: list[str] = None
    ):
        """
        Analyzes clothing with a strict gatekeeper and dynamic feature extraction
        """
        prompt = """
        You are an enterprice AI Fashion Attribute Recognition engine
        Your Task is to Get the features of the input images. So Our main focus is on Cloths ok it may be Men, Women, Kids or anythings. but if we get images other than cloths Like caps, shoes, bucket, gedgets or motor vehicles etc, then we are just going to return like this is not a valid cloth image.

        
        Step 1: Check if the main object in the image is a CORE article of clothing(e.g. shirts, pants,dress, jacket,sweater).
        STRICT RULE1: Acccessories (Like caps, hats, shoes, bags,glasses, watches) and Non fashion items (cars, animals, people without focus on cloths) are not allowed
        STRICT RULE2: You MUST return exactly ONE JSON object. DO NOT return an array or list. If there are multiple clothing items, extract features for the most DOMINANT one only.

        Step 2: Return a raw JSON object based on the rules below 
        If the item is NOT a core article of clothing, you MUST abort and return exactly:
        {
            "is_clothing": False,
            "message": "Here we only work with clothes."
            "features": {}
        }
        If the item IS a core article of clothing, return:
        {
            "is_clothing": True,
            "message": "Success",
            "features": {
            """
        
        # Step 3: Inject dynamic features OR default features
        if custom_features and len(custom_features)> 0:
            for features in custom_features:
                prompt += f' "{features}": "String",\n'
        else:
            prompt += """
                "category": "String (Must be exactly one of: Topwear, Bottomwear, Outerwear, Dress)",
                
                "INSTRUCTIONS": "Based on the 'category' chosen above, populate the 'features' object with ONLY the exact matching fields from the lists below. Do not mix and match categories.",

                "IF_TOPWEAR": {
                    "target_gender": "String (e.g., Men, Women, Unisex, Boys, Girls)",
                    "age_group": "String (e.g., Adult, Teen, Kids, Toddler/Baby)",
                    "occasion": "String (e.g., Casual, Formal, Party, Activewear, Ethnic)",
                    "seasonality": "String (e.g., Summer, Winter, Spring, All-Season)",
                    "sub_category": "String (e.g., T-Shirt, Button-down, Polo, Blouse, Kurta)",
                    "primary_color": "String",
                    "pattern": "String (e.g., Solid, Plaid, Striped, Floral, Graphic Print)",
                    "fabric_material": "String (e.g., Cotton, Silk, Flannel, Linen, Polyester)",
                    "fit_type": "String (e.g., Slim, Regular, Oversized, Relaxed)",
                    "sleeve_length": "String (e.g., Short, Long, Sleeveless, 3/4 Length)",
                    "neck_line": "String (e.g., Crew, V-Neck, Scoop, Turtleneck, Collar)",
                    "closure_type": "String (e.g., Buttons, Zipper, Pullover, None)",
                    "transparency": "String (e.g., Opaque, Semi-sheer, Sheer)",
                    "visible_logo_or_text": "String (e.g., Yes - [Describe text/logo], No)",
                    "style_vibe": "String (e.g., Minimalist, Streetwear, Vintage, Preppy)"
                },

                "IF_BOTTOMWEAR": {
                    "target_gender": "String (e.g., Men, Women, Unisex, Boys, Girls)",
                    "age_group": "String (e.g., Adult, Teen, Kids, Toddler/Baby)",
                    "occasion": "String (e.g., Casual, Formal, Party, Activewear, Ethnic)",
                    "seasonality": "String (e.g., Summer, Winter, Spring, All-Season)",
                    "sub_category": "String (e.g., Jeans, Chinos, Joggers, Skirt, Shorts, Leggings)",
                    "primary_color": "String",
                    "pattern": "String (e.g., Solid, Pinstripe, Camo, Checkered)",
                    "fabric_material": "String (e.g., Denim, Cotton Twill, Corduroy, Linen, Blend)",
                    "fit_type": "String (e.g., Skinny, Slim, Straight, Wide-leg, Bootcut)",
                    "waist_rise": "String (e.g., High-rise, Mid-rise, Low-rise)",
                    "length_style": "String (e.g., Full-length, Ankle, Cropped, Mini, Maxi)",
                    "closure_type": "String (e.g., Zipper Fly, Button Fly, Drawstring, Elastic)",
                    "fade_or_wash": "String (For denim: Raw, Light Wash, Dark Wash, Acid Wash, None)",
                    "distressing": "String (e.g., Ripped knees, Frayed edges, Clean/None)",
                    "stretch_factor": "String (e.g., Rigid/No Stretch, Low Stretch, High Stretch)"
                },

                "IF_OUTERWEAR": {
                    "target_gender": "String (e.g., Men, Women, Unisex, Boys, Girls)",
                    "age_group": "String (e.g., Adult, Teen, Kids, Toddler/Baby)",
                    "occasion": "String (e.g., Casual, Formal, Outdoor/Active, Party)",
                    "seasonality": "String (e.g., Winter, Monsoon, Fall, All-Season)",
                    "sub_category": "String (e.g., Jacket, Sweater, Hoodie, Blazer, Coat, Cardigan)",
                    "primary_color": "String",
                    "pattern": "String (e.g., Solid, Cable Knit, Colorblock, Houndstooth)",
                    "fabric_material": "String (e.g., Wool, Fleece, Leather, Nylon, Denim, Blend)",
                    "insulation_level": "String (e.g., Light, Medium, Heavy, None)",
                    "fit_type": "String (e.g., Tailored, Regular, Oversized, Boxy)",
                    "length_style": "String (e.g., Cropped, Waist-length, Knee-length)",
                    "closure_type": "String (e.g., Zipper, Buttons, Open Front, Belted)",
                    "hood_style": "String (e.g., Hooded, Detachable Hood, No Hood)",
                    "weather_resistance": "String (e.g., Water-resistant, Windproof, None)",
                    "style_vibe": "String (e.g., Technical/Outdoor, Moto, Formal Layer, Cozy)"
                },

                "IF_DRESS": {
                    "target_gender": "String (Typically Women, Girls, Baby Girl)",
                    "age_group": "String (e.g., Adult, Teen, Kids, Toddler/Baby)",
                    "occasion": "String (e.g., Casual, Cocktail, Wedding/Bridal, Work, Party)",
                    "seasonality": "String (e.g., Summer, Winter, Spring, All-Season)",
                    "sub_category": "String (e.g., A-Line, Bodycon, Wrap, Shift, Slip, Gown)",
                    "primary_color": "String",
                    "pattern": "String (e.g., Floral, Solid, Polka Dot, Animal Print)",
                    "fabric_material": "String (e.g., Chiffon, Satin, Cotton, Velvet, Silk)",
                    "fit_type": "String (e.g., Form-fitting, Flowy, Structured)",
                    "length_style": "String (e.g., Mini, Midi, Maxi, Floor-length)",
                    "neck_line": "String (e.g., Halter, Off-shoulder, Sweetheart, V-Neck)",
                    "sleeve_length": "String (e.g., Sleeveless, Spaghetti Strap, Short, Long)",
                    "waist_style": "String (e.g., Empire, Drop Waist, Cinched, Natural)",
                    "embellishments": "String (e.g., Sequins, Lace, Beading, Bows, None)",
                    "style_vibe": "String (e.g., Elegant, Boho, Minimalist, Glamorous)"
                }
            """ 
            
        prompt +="""
            }
        }
        Strictly output JSON only.
        """

        try:
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                [prompt,image_data],
                generation_config = genai.GenerationConfig(
                    response_mime_type= 'application/json',
                    temperature= 0.0
                )
            )
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            parsed_json = json.loads(text)
            if isinstance(parsed_json,list):
                logging.warning("AI returned a list instead of dict. Grabbing the first item.")
                if len(parsed_json>0):
                    parsed_json = parsed_json[0]
                else:
                    return {"error": "Failed to extract features","details": "AI returned empty list"}
            return parsed_json
        except Exception as e:
            logging.warning(f"GenAI Error: {e}")
            return {"error": "Failed to analyze image", "details":str(e)}