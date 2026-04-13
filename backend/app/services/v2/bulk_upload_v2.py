import zipfile
import io
import logging
import concurrent.futures
from PIL import Image
from typing import Optional, Tuple, Dict, Any

from services.v2.vission_services_groq import vission_service
from db.session import SessionLocal
from db import crud
from schemas.fashion_item import FashionItemCreate
from models.fashion_item import ProcessingJob

logger = logging.getLogger(__name__)

class BulkProcessingService:

    def _process_single_image(self, filename: str, image_bytes: bytes, custom_features: Optional[list]) -> Tuple[str, Dict[str, Any], Optional[str]]:
        """STATELESS WORKER: Executes PIL operations and Network I/O. Does not touch the DB."""
        try:
            image = Image.open(io.BytesIO(image_bytes))
            image.thumbnail((1024, 1024)) 
            result = vission_service.analyze_clothing(image_data=image, custom_features=custom_features)
            return filename, result, None
        except Exception as e:
            return filename, {}, str(e)

    def process_zip_background(self, zip_bytes: bytes, collection_name: str, custom_features_list: Optional[list], job_id: int):
        """Orchestrates the thread pool and updates progress in PostgreSQL."""
        db = SessionLocal()
        try:
            # 1. Mark Job as Processing
            db.query(ProcessingJob).filter(ProcessingJob.id == job_id).update({"status": "processing"})
            db.commit()

            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
                valid_files = [f for f in z.namelist() if not f.startswith("__MACOSX/") and not f.startswith(".") and f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
                logger.info(f"Starting processing for '{collection_name}' (Job ID: {job_id}): {len(valid_files)} files")

                with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                    future_to_file = {}
                    for filename in valid_files:
                        with z.open(filename) as img_file:
                            image_bytes = img_file.read()
                        
                        future = executor.submit(self._process_single_image, filename, image_bytes, custom_features_list)
                        future_to_file[future] = filename

                    # Process results as they complete
                    for future in concurrent.futures.as_completed(future_to_file):
                        filename, result, error = future.result()
                        
                        if error or result.get('is_clothing') is False:
                            db_item = FashionItemCreate(
                                filename=filename,
                                collection_name=collection_name,
                                is_clothing=False,
                                rejection_message=error or result.get('message'),
                                main_category=None,
                                features=None,
                                confidence_score=None
                            )
                        else:
                            db_item = FashionItemCreate(
                                filename=filename,
                                collection_name=collection_name,
                                is_clothing=True,
                                main_category=result.get('category'),
                                features=result.get("features"),
                                confidence_score=0.95
                            )

                        crud.create_fashion_item(db=db, item_in=db_item)
                        
                        # 2. Increment Progress in Database
                        db.query(ProcessingJob).filter(ProcessingJob.id == job_id).update(
                            {"processed_images": ProcessingJob.processed_images + 1}
                        )
                        db.commit()
            
            # 3. Mark Job as Completed
            db.query(ProcessingJob).filter(ProcessingJob.id == job_id).update({"status": "completed"})
            db.commit()
            logger.info(f"Bulk processing completed for '{collection_name}'")

        except Exception as e:
            logger.error(f"Background task Failed: {e}")
            db.query(ProcessingJob).filter(ProcessingJob.id == job_id).update({"status": "failed"})
            db.commit()
        finally:
            db.close()

bulk_service = BulkProcessingService()