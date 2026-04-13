from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import logging
from PIL import Image
import io
import csv
import zipfile
from typing import Optional

from services.v2.vission_services_groq import vission_service
from db.session import get_db
from db import crud
from schemas.fashion_item import FashionItemCreate, JobStatusResponse
from services.v2.bulk_upload_v2 import bulk_service 
from models.fashion_item import FashionItem, ProcessingJob 

router = APIRouter(prefix='/api/v1', tags=['Image Analyzer'])
logger = logging.getLogger(__name__)

@router.post("/bulk-analyze")
async def bulk_analyze_images(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    collection_name: str = Form(description="Compulsory field for bulk upload collection naming"), 
    custom_features_input: Optional[str] = Form(None),
    custom_features_file: UploadFile = File(None),
    db: Session = Depends(get_db) # NEW: DB Dependency needed to create the job
):
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Must upload a .zip file.")

    try:
        zip_bytes = await file.read()
        
        # 1. Count the files in the ZIP to know the total for the progress bar
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
            valid_files = [f for f in z.namelist() if not f.startswith("__MACOSX/") and not f.startswith(".") and f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
            total_images = len(valid_files)
            
        if total_images == 0:
            raise HTTPException(status_code=400, detail="No valid images found in the zip file.")

        # 2. Create the Job in the Database
        new_job = ProcessingJob(
            collection_name=collection_name,
            total_images=total_images,
            status="pending"
        )
        db.add(new_job)
        db.commit()
        db.refresh(new_job)

        # 3. Process Custom Features
        features_set = set()
        if custom_features_input:
            features_set.update([f.strip() for f in custom_features_input.split(',') if f.strip()])
            
        if custom_features_file:
            if not custom_features_file.filename.endswith('.txt'):
                raise HTTPException(status_code=400, detail="Custom features file must be a .txt file.")
            
            content = await custom_features_file.read()
            text_data = content.decode('utf-8')
            file_features = [f.strip() for f in text_data.replace('\n', ',').split(',') if f.strip()]
            features_set.update(file_features)

        features_list = list(features_set) if features_set else None

        # 4. Hand off to the Background Worker WITH the job_id
        background_tasks.add_task(
            bulk_service.process_zip_background, 
            zip_bytes, 
            collection_name, 
            features_list,
            new_job.id # Pass the ID here
        )

        return {
            "status": "processing",
            "job_id": new_job.id, # Send this ID back to the user
            "message": f"Bulk upload started for collection: {collection_name}. Tracking {total_images} files.",
            "features_tracked": features_list,
            "filename": file.filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# # --- PROGRESS MONITOR ENDPOINT ---
# @router.get("/bulk-analyze/status/{job_id}", response_model=JobStatusResponse)
# def get_bulk_status(job_id: int, db: Session = Depends(get_db)):
#     job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
#     if not job:
#         raise HTTPException(status_code=404, detail="Job not found")
    
#     percentage = (job.processed_images / job.total_images * 100) if job.total_images > 0 else 0
    
#     return {
#         "job_id": job.id,
#         "collection_name": job.collection_name,
#         "status": job.status,
#         "progress_percentage": round(percentage, 2),
#         "processed_count": job.processed_images,
#         "total_count": job.total_images
#     }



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

@router.get("/bulk-analyze/status/{job_id}")
def get_bulk_status(job_id: int, db: Session = Depends(get_db)):
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "collection": job.collection_name,
        "status": job.status,
        "progress": {
            "current": job.processed_images,
            "total": job.total_images,
            "percentage": round((job.processed_images / job.total_images * 100), 2) if job.total_images > 0 else 0
        }
    }
