from sqlalchemy import Column, Integer, String, Float, DateTime,Boolean
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from db.base import Base

class FashionItem(Base):
    """
    Postgre SQL Table: fashion_items
    """

    __tablename__ = "fashion_items"
    id = Column(Integer,primary_key=True,index=True)

    filename = Column(String,index=True, nullable=False)
    collection_name = Column(String, index=True, default="default")
    #gatekeeper status
    is_clothing= Column(Boolean, default=True)
    rejection_message= Column(String, nullable=True)


    # High level indexing
    # we are storing this outside the JSONB so it makes filtering easy
    main_category = Column(String,index=True, nullable=True)

    features = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True),server_default=func.now())

    # Quality Metrics
    confidence_score = Column(Float,nullable=True)

    def __repr__(self):
        return f"<FashionItem id={self.id} category='{self.collection_name}'>"