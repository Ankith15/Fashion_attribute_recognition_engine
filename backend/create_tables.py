import asyncio
from app.db.session import engine
from app.db.base import Base
from app.models.fashion_item import FashionItem
import logging

logging.basicConfig(level = logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    logger.info("connecting to PostgreSQL to build tables...")
    try:
        # This writes the SQL to create tables
        Base.metadata.create_all(bind=engine)
        logger.info("Tables are created successfully")
        print("Tables created successfully!")
    except Exception as e:
        logger.error(f"Error creating tables: {e}")

if __name__ == "__main__":
    init_db()
        