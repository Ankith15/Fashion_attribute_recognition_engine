from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends, BackgroundTasks, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import logging
from PIL import Image
import io
import csv
from typing import Optional

from services.v2.vission_services_groq import vission_service
from db.session import get_db
from db import crud
from schemas.fashion_item import FashionItemCreate
from services.v2.bulk_upload_v2 import bulk_service 
from models.fashion_item import FashionItem # Needed for the query

router = APIRouter(prefix='/api/v1', tags=['Image Analyzer'])
logger = logging.getLogger(__name__)

# ... (Keep your existing /Analyze endpoint exactly as it is) ...

@router.post("/bulk-analyze")
async def bulk_analyze_images(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    collection_name: str = Form(description="This field is compulsary if you are making a bulk upload of the files and it should be unique"), 
    custom_features_input: Optional[str] = Form(None),
    custom_features_file: UploadFile = File(None) # NEW: Accept a .txt file
):
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Must upload a .zip file.")

    try:
        zip_bytes = await file.read()
        
        # ENTERPRISE FEATURE MERGING: Combine text input and file input seamlessly
        features_set = set()
        
        # 1. Grab manual inputs
        if custom_features_input:
            features_set.update([f.strip() for f in custom_features_input.split(',') if f.strip()])
            
        # 2. Grab file inputs (if they uploaded a .txt file)
        if custom_features_file:
            if not custom_features_file.filename.endswith('.txt'):
                raise HTTPException(status_code=400, detail="Custom features file must be a .txt file.")
            
            content = await custom_features_file.read()
            text_data = content.decode('utf-8')
            # Split by commas or newlines and clean up
            file_features = [f.strip() for f in text_data.replace('\n', ',').split(',') if f.strip()]
            features_set.update(file_features)

        # Convert back to list for the AI
        features_list = list(features_set) if features_set else None

        # Hand off to the new Multithreaded Background Worker
        background_tasks.add_task(
            bulk_service.process_zip_background, 
            zip_bytes, 
            collection_name, 
            features_list
        )

        return {
            "status": "processing",
            "message": f"Bulk upload started for collection: {collection_name}",
            "features_tracked": features_list,
            "filename": file.filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# NEW ENTERPRISE FEATURE: Dynamic CSV Export
@router.get("/collection/{collection_name}/download")
def download_collection_csv(collection_name: str, db: Session = Depends(get_db)):
    """
    Downloads all processed images for a specific B2B client as a CSV file.
    Uses a generator to stream data, preventing server memory crashes on massive catalogs.
    """
    items = db.query(FashionItem).filter(FashionItem.collection_name == collection_name).all()
    
    if not items:
        raise HTTPException(status_code=404, detail="No data found for this collection.")

    def iter_csv():
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Step 1: Dynamically determine all possible headers from the JSON features
        # Because every clothing type might have different features, we collect all unique keys.
        feature_keys = set()
        for item in items:
            if item.features:
                feature_keys.update(item.features.keys())
        
        feature_columns = sorted(list(feature_keys))
        
        # Write the Header Row
        headers = ["ID", "Filename", "Is_Clothing", "Category", "Confidence_Score"] + feature_columns
        writer.writerow(headers)
        yield output.getvalue()
        output.seek(0)
        output.truncate(0)

        # Step 2: Stream the data rows
        for item in items:
            row = [
                item.id,
                item.filename,
                item.is_clothing,
                item.main_category,
                item.confidence_score
            ]
            
            # Unpack the JSON features into the correct columns
            features = item.features or {}
            for col in feature_columns:
                row.append(features.get(col, "N/A"))
                
            writer.writerow(row)
            yield output.getvalue()
            output.seek(0)
            output.truncate(0)

    # Return as a downloadable file
    response = StreamingResponse(iter_csv(), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename={collection_name}_export.csv"
    return response