from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from app.db.base import Base

class FashionItem(Base):
    """
    Postgre SQL Table: fashion_items
    """

    __tablename__ = "fashion_items"
    id = Column(Integer,primary_key=True,index=True)

    filename = Column(String, nullable=False)
    upload_date = Column(DateTime(timezone=True),server_default=func.now())

    # Indexed Columns for Fast Search
    category = Column(String, index=True)
    color = Column(String, index=True)
    pattern = Column(String,index=True)
    sleave_length = Column(String)
    neck_line = Column(String)

    # Quality Metrics
    confidence_score = Column(Float)

    # Raw Data (Using JSONB for high performance)
    raw_response = Column(JSONB)

    def __repr__(self):
        return f"<FashionItem id={self.id} category='{self.category}'>"