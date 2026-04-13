from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from sqlalchemy.orm import Session
import logging
from PIL import Image
import io
from typing import Optional

# Using absolute imports relative to the 'app' directory

from services.v2.vission_services_groq import vission_service
from db.session import get_db
from db import crud
from schemas.fashion_item import FashionItemCreate
from services.v1.bulk_file_uploader import bulk_service

# vission_service = VisionService()

router = APIRouter(prefix='/api/v1', tags=['Image Analyzer'])
logger = logging.getLogger(__name__)

@router.post("/Analyze")
async def analyze_image(
    file:UploadFile = File(...),
    custom_features_input: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    if file.content_type not in ['image/jpeg',"image/png",'image/webp']:
        raise HTTPException(status_code=400,detail = 'Invalid file type.')
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        image.thumbnail((1024,1024))

        features_list = None
        if custom_features_input:
            features_list = [f.strip() for f in custom_features_input.split(',')]
            
        print(features_list)
        logger.info(f"Analyzing image: {file.filename}")
        result = vission_service.analyze_clothing(image_data = image, custom_features = features_list)

        if result.get('is_clothing') is False:
            logger.warning(f"Image rejected: {result.get('message')}")
            rejected_item = FashionItemCreate(
                filename = file.filename,
                is_clothing = False,
                rejection_message=result.get('message'),
                main_category = None,
                features=None,
                confidence_score=None
            )
            crud.create_fashion_item(db=db,item_in=rejected_item)
            return {"status": "rejected", "message":result.get('message')}
        
        logger.info(f"Image accepted. Extracted category: {result.get('category')}")
        
        success_item = FashionItemCreate(
            filename= file.filename,
            is_clothing=True,
            main_category = result.get("category"),
            features=result.get('features'),
            confidence_score= 0.95
        )

        saved_db_item = crud.create_fashion_item(db=db,item_in=success_item)

        return {
            "status": "success",
            "db_id": saved_db_item.id,
            "filename" : saved_db_item.filename,
            "features": saved_db_item.features
        }
    except Exception as e:
        logger.error(f"API Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    

