# File: backend/app/main.py

from fastapi import FastAPI, UploadFile, File, HTTPException
from PIL import Image
import io
from core.config import get_settings

# CORRECTED IMPORT: Matches your file name 'vision_services.py'
from services.vision_services import vision_service

settings = get_settings()

app = FastAPI(title=settings.PROJECT_NAME)

@app.get("/")
def health_check():
    return {"status": "active", "env": settings.APP_ENV}

@app.post("/api/v1/analyze")
async def analyze_image(file: UploadFile = File(...)):
    # 1. Validate File Type
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload JPEG or PNG.")

    try:
        # 2. Read and Preprocess Image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Resize to max 1024x1024 to save bandwidth
        image.thumbnail((1024, 1024))

        # 3. Send to Gemini
        features = vision_service.analyze_clothing(image)
        
        return {
            "filename": file.filename,
            "features": features
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))