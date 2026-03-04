import zipfile
import io
import logging
from PIL import Image
from typing import Optional

from services.v2.vission_services_groq import vission_service
from db.session import SessionLocal
from db import crud
from schemas.fashion_item import FashionItemCreate

# vission_service = VisionService()
logger = logging.getLogger(__name__)

class BulkProcessingService:
    def process_zip_background(self,zip_bytes:bytes,collection_name:str, custom_features_list: Optional[list]=None):
         """
         Enterprise Business Logic: unzips the file, processes images via AI, and saves to DB.
         Runs entirely independent of the HTTP request lifestyle.
         """

         db = SessionLocal()

         try:
              with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
                   file_names = z.namelist()
                   logger.info(f"Background task started: Found{len(file_names)} files in zip")

                   for filename in file_names:
                        if filename.startswith("__MACOSX/") or filename.startswith("."):
                             continue
                        if not filename.lower().endswith(('.png', ".jpg", ".jpeg", ".webp")):
                             continue
                        logger.info(f"Processing: {filename}")

                        with z.open(filename) as img_file:
                            
                            image_data = img_file.read()
                            image = Image.open(io.BytesIO(image_data))
                            image.thumbnail((1024,1024))

                            result = vission_service.analyze_clothing(image,custom_features=custom_features_list)
                            print("the result is",result.get('features', {}).get('category'))
                         #    print(result)
                         #    print(type(result.get("features")))

                            # Package the Pydantic data

                            if result.get('is_clothing') is False:
                                  db_item = FashionItemCreate(
                                       filename = filename,
                                       collection_name=collection_name,
                                       is_clothing = False,
                                       rejection_message= result.get('message'),
                                       main_category=None,
                                       features=None,
                                       confidence_score=None
                                  )

                            else:
                                  db_item = FashionItemCreate(
                                       filename= filename,
                                       collection_name=collection_name,
                                       is_clothing=True,
                                       main_category= result.get('features', {}).get('category'),
                                       features= result.get("features"),
                                       confidence_score=0.95
                                  )

                            crud.create_fashion_item(db=db, item_in=db_item)
              logger.info(f"Background bulk processing completed for {collection_name}")
         except Exception as e:
              logger.error(f" Background task Failed {e}")
         finally:
              db.close()


bulk_service = BulkProcessingService()


