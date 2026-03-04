from fastapi import APIRouter, UploadFile, File, HTTPException, Form, BackgroundTasks
import logging
from typing import Optional

from services.v2.bulk_upload_v2 import bulk_service

router = APIRouter(prefix="/api/v1", tags=["Bulk Processing Engine"])
logger = logging.getLogger(__name__)

@router.post("/bulk-analyze")
async def bulk_analyze_images(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    collection_name: Optional[str] = Form("default"),
    custom_features_input: Optional[str] = Form(None)
):
    """
    Accepts a .zip file, hands it to the background service worker, and returns instantly.
    """
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail = "Must upload a .zip file containing images.")
    
    try:
        # Reads the file into memory
        zip_bytes = await file.read()

        # parse custom features

        features_list = None
        if custom_features_input:
            features_list = [f.strip() for f in custom_features_input.split(',')]

        background_tasks.add_task(bulk_service.process_zip_background,zip_bytes,collection_name, features_list)

        # return instantly
        return {
            "status": "processing",
            "message": "Your folder has been successfully uploaded. Features are extracting in the background.",
            "filename": file.filename
        }
    except Exception as e:
        logger.error(f"Bulk API Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e)) 