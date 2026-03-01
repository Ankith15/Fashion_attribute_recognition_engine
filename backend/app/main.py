from fastapi import FastAPI, UploadFile, File, HTTPException,Form
from PIL import Image
import io
from core.config import get_settings
from typing import Optional
# CORRECTED IMPORT: Matches your file name 'vision_services.py'
from services.vission_services_v2 import VisionService
settings = get_settings()

app = FastAPI(title=settings.PROJECT_NAME)

@app.get("/")
def health_check():
    return {"status": "active", "env": settings.APP_ENV}

@app.post("/api/v1/analyze")
async def analyze_image(file: UploadFile = File(...),
                        # add a new optional parameter that accepts a comma-seperated line of features
                        custom_features_input: Optional[str] = Form(None)
                        ):
    # 1. Validate File Type
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload JPEG or PNG.")

    try:
        # 2. Read and Preprocess Image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Resize to max 1024x1024 to save bandwidth
        image.thumbnail((1024, 1024))

        # 2. Process the custom features
        features_list = None
        if custom_features_input:
            # Convert "fabric, fit, brand" into ['fabric', "fit", "brand"]
            features_list = [f.strip() for f in custom_features_input.split(',')]
        vision_service = VisionService()
        # call the service layer
        result = vision_service.analyze_clothing(image_data=image,custom_features= features_list)

        # 4. Handle the Gatekeeper Response Properly
        if result.get('is_clothing') is False:
            # we return the Bad Request if they upload a cap or a car
            return {
                "status": "rejected",
                "message": result.get('message')
            }
        return {
            "status": "success",
            "filename": file.filename,
            "features": result.get("features")
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))