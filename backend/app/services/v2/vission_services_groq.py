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
            You are an enterprise AI Fashion Attribute Recognition engine.
            
            Step 1: Check if the main object in the image is a CORE article of clothing.
            STRICT RULE: Accessories (caps, shoes, bags) and Non-fashion items are NOT allowed.

            Step 2: Return a raw JSON object.
            INSTRUCTION: DO NOT leave any string empty. If a feature is not visible, use "Unknown" or "Not Visible".
            
            If the item is NOT a core article of clothing, return:
            {
                "is_clothing": false,
                "message": "Reason...",
                "category": null,
                "features": {}
            }
            
            If the item IS a core article of clothing, return:
            {
                "is_clothing": true,
                "message": "Success",
                "category": "String (Must be exactly one of: Topwear, Bottomwear, Outerwear, Dress, Ethnicwear, Activewear)", 
                "features": {
            """

        if custom_features and len(custom_features) > 0:
            prompt += ' "analysis_note": "A 1-sentence visual description to ground your reasoning.",\n'
            for feature in custom_features:
                prompt += f' "{feature}": "String (Do not leave empty. Use Unknown if not visible)",\n'
        else:
            prompt += """
                "analysis_note": "A 1-sentence visual description of the garment to ground your reasoning before extracting features.",
                "category": "String (Must be exactly one of: Topwear, Bottomwear, Outerwear, Dress, Ethnicwear, Activewear, Coords_and_Sets, Innerwear_and_Sleepwear)",
                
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
                },

                "IF_ETHNICWEAR": {
                        "target_gender": "String (e.g., Men, Women, Unisex, Boys, Girls)",
                        "age_group": "String (e.g., Adult, Kids, Toddler)",
                        "sub_category": "String (e.g., Kurta, Kurti, Sherwani, Nehru Jacket, Saree, Lehenga, Anarkali, Pathani Suit, Dhoti-Kurta)",
                        "primary_color": "String",
                        "secondary_color": "String (e.g., Gold, Silver, Contrast color, None)",
                        "pattern": "String (e.g., Solid, Bandhani, Ajrakh, Ikat, Floral Print, Butta)",
                        "work_type": "String (e.g., Chikankari, Zardosi, Gota Patti, Mirror Work, Phulkari, Thread Work, None)",
                        "fabric_material": "String (e.g., Silk, Cotton, Georgette, Velvet, Banarasi, Chanderi)",
                        "fit_type": "String (e.g., Regular, Slim, A-Line, Flared, Straight)",
                        "neck_line_or_collar": "String (e.g., Mandarin Collar, Round, V-Neck, Boat Neck, Sweetheart, Bandhgala)",
                        "sleeve_length": "String (e.g., Sleeveless, Half, 3/4 Length, Full)",
                        "length_style": "String (e.g., Short/Waist, Knee-Length, Long/Calf-Length, Floor-Length)",
                        "bottom_type_included": "String (e.g., Churidar, Salwar, Dhoti, Pajama, Palazzo, None)",
                        "dupatta_or_stole": "String (e.g., Included, Not Included, Attached)",
                        "occasion": "String (e.g., Festive, Wedding/Bridal, Groomswear, Casual Ethnic, Workwear)"
                    },

                    "IF_ACTIVEWEAR": {
                        "target_gender": "String",
                        "age_group": "String (e.g., Adult, Teen, Kids)",
                        "sub_category": "String (e.g., Sports Bra, Leggings, Track Pants, Athletic Shorts, Gym T-Shirt, Jacket)",
                        "activity_type": "String (e.g., Yoga/Studio, Running, Training, General Active)",
                        "primary_color": "String",
                        "pattern": "String (e.g., Solid, Colorblock, Camo, Heathered)",
                        "fabric_material": "String (e.g., Spandex Blend, Polyester, Nylon Mesh, Cotton Blend)",
                        "fit_type": "String (e.g., Compression, Fitted, Relaxed)",
                        "stretch_factor": "String (e.g., High Stretch, Medium Stretch, Rigid)",
                        "functional_features": "String (e.g., Moisture-wicking, Breathable Mesh, Quick Dry, None)",
                        "neck_line": "String (For tops: Crew, V-Neck, Scoop, Zip-up)",
                        "sleeve_or_strap": "String (For tops: Racerback, Sleeveless, Short Sleeve, Long Sleeve)",
                        "length_style": "String (For bottoms: Full-length, 7/8 Length, Capri, Biker Short)",
                        "pocket_styling": "String (e.g., Hidden Zip, Side Drop-in, None)"
                    },

                    "IF_COORDS_AND_SETS": {
                        "target_gender": "String",
                        "age_group": "String",
                        "sub_category": "String (e.g., Tracksuit, Tailored Suit, Kurta Set, Pajama Set, Co-ord Skirt Set)",
                        "primary_color": "String",
                        "pattern": "String (e.g., Solid, Floral, Striped, Plaid, Monogram)",
                        "fabric_material": "String",
                        "number_of_pieces": "String (e.g., 2-Piece, 3-Piece)",
                        "top_silhouette": "String (e.g., Crop Top, Blazer, Hoodie, Tunic/Kurta)",
                        "bottom_silhouette": "String (e.g., Wide-Leg Pants, Joggers, Pencil Skirt, Shorts)",
                        "top_sleeve_length": "String",
                        "top_neck_line": "String",
                        "occasion": "String (e.g., Loungewear, Formal/Office, Festive, Vacation/Resort)",
                        "style_vibe": "String (e.g., Matching Monotone, Contrast Set, Printed Coord)"
                    },

                    "IF_INNERWEAR_AND_SLEEPWEAR": {
                        "target_gender": "String",
                        "sub_category": "String (e.g., Bra, Panties, Briefs, Boxers, Nightgown, Pajama Set, Robe, Slip)",
                        "primary_color": "String",
                        "pattern": "String",
                        "fabric_material": "String (e.g., Cotton, Silk, Lace, Modal, Satin, Mesh)",
                        "transparency": "String (e.g., Opaque, Sheer, Semi-Sheer)",
                        "support_type": "String (For bras: Underwire, Wire-free, Balconette, Plunge, None)",
                        "padding_level": "String (For bras: Push-up, Lightly Lined, Unlined, Removable Pads)",
                        "strap_styling": "String (For bras/tops: Adjustable, Halter, Strapless, Racerback)",
                        "bottom_coverage": "String (For bottoms: Full Brief, Bikini, Thong, Boyshort, N/A)",
                        "trims_and_details": "String (e.g., Lace Trim, Satin Bow, Ruffles, Seamless Edges, None)"
                    },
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