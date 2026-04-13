from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime

class FashionItemBase(BaseModel):
    """
    Shared attributes. used as a base for other schemas
    """
    # name of the file
    filename: str= Field(..., description="name of the uploaded image file")
    collection_name: str = Field("default",description="Partition data by client or project (e.g., 'nike_summer')")
    is_clothing : bool = Field(True, description="True if accepted, False if rejected (e.g., a car)")
    rejection_message: Optional[str] = Field(None, description="Reason for rejection if is_clothing is False")

    # High level DB indexing
    main_category: Optional[str] = Field(None, description="Top-level routing category", examples = ['Topwear', "Bottonwear"])
    confidence_score: Optional[float] = Field(None, description="Confidence score of AI", examples=[0.95])

    # all the features of the image
    features: Optional[Dict[str, Any]] = Field(None,description = "Dynamic JSON payload containing all 15+ AI-extracted attributes")
    

class FashionItemCreate(FashionItemBase):
    """
    Data required to CREATE an item in the database.
    This is what Service layer will pass to our Database layer.
    """
    # here everything are inheritted from the FashionItemBase. so no need to write anything


class FashionItemResponse(FashionItemBase):
    """
    Data returned to the FRONTEND.
    Notice it incluces the DB-generated fields like 'id' and 'upload_date'.
    """
    id: int
    created_at: datetime
    upload_date: datetime

    # This config tells Pydantic: "It is okay to read data directly from a SQLAlchemy model object"
    # It automatically translates the SQL row into a clean JSON response.
    model_config = ConfigDict(from_attributes=True)

class JobStatusResponse(BaseModel):
    job_id: int
    collection_name: str
    status: str
    progress_percentage: float
    processed_count: int
    total_count: int