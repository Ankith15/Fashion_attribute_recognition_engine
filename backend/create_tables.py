import asyncio
from app.db.session import engine
from app.db.base import Base
from app.models.fashion_item import FashionItem

def init_db():
    print("Creating tables in PostgreSQL.....")

    try:
        # This writes the SQL to create tables
        Base.metadata.create_all(bind=engine)
        print("Table created successfully")
    except Exception as e:
        print(f"Error creating tables: {e}")

    if __name__ == "__main__":
        init_db()
        