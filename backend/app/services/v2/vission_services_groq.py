import os
import json
import logging
import base64
import google.generativeai as genai
from PIL import Image
from io import BytesIO
from typing import Dict, Any, Optional
from groq import Groq

from core.config import get_settings

settings= get_settings()
logger= logging.getLogger(__name__)

class GroqProvider:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = "meta-llama/llama-4-scout-17b-16e-instruct"

    def analyze(self, image_data:Image.Image, custom_features: Optional[list]=None) -> Dict[str, Any]:
        # Groq requires images as Base64 srings
        buffered = BytesIO()
        image_data.save(buffered, format = "JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        base64_url = f"data:image/jpeg;base64,{img_str}"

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
            completion = self.client.chat.completions.create(
                model = self.model,
                messages=[
                    {"role": "user",
                     "content":[
                         {"type": "text", "text": prompt},
                         {
                             "type": "image_url",
                             "image_url":{
                                 "url": base64_url
                             }
                         }
                     ]}
                ],
                temperature=0.1,
                max_tokens=1024,
                top_p=1,
                stream=False,
                response_format={"type": "json_object"}
            )

            result_content = completion.choices[0].message.content
            return json.loads(result_content)
        except Exception as e:
            logger.error(f"Groq Provider Error: {e}")

            return {"is_clothing": False, "category": "Unknown", "message": f"Groq Error: {str(e)}", "features": {}}

class VisionService:
    def __init__(self):
        self.provider_name = os.getenv("AI_PROVIDER","groq").lower()
        logger.info(f"Initializing Vision Service with Provider: {self.provider_name.upper()}")

        if self.provider_name == "groq":
            self.provider = GroqProvider()

        else: 
            pass
    
    def analyze_clothing(self, image_data: Image.Image, custom_features: Optional[list]=None):
        return self.provider.analyze(image_data=image_data, custom_features=custom_features)
    
vission_service = VisionService()