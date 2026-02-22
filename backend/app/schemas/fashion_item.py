from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime

class FashionItemBase(BaseModel):
    """
    Shared attributes. used as a base for other schemas
    """
    category: Optional[str] = Field(None, description = "Generic category e.g., Dress, Shirt", examples = ['Dress'])
    color: Optional[str] = Field(None, description= "Dominant color", examples=["Red"])
    pattern: Optional[str] = Field(None, description= "Visual pattern e.g., Solid, Floral", examples=["Solid"])
    sleave_length: Optional[str] = Field(None, description= "Sleave length e.g., Short, Long", examples=['Sleaveless'])
    neck_line: Optional[str] = Field(None,description= "Neckline style e.g., V-neck", examples = ["V-neck"])
    confidence_score: Optional[float] =  Field(None, description= "Confidence score of AI",examples = [0.95])

class FashionItemCreate(FashionItemBase):
    """
    Data required to CREATE an item in the database.
    This is what Service layer will pass to our Database layer.
    """
    filename: str
    raw_response: Dict[str, Any] = Field(..., description = "The exact raw JSON returned by Gemini")

class FashionItemResponse(FashionItemBase):
    """
    Data returned to the FRONTEND.
    Notice it incluces the DB-generated fields like 'id' and 'upload_date'.
    """
    id: int
    filename: str
    upload_date: datetime

    # This config tells Pydantic: "It is okay to read data directly from a SQLAlchemy model object"
    # It automatically translates the SQL row into a clean JSON response.
    model_config = ConfigDict(from_attributes=True)
    