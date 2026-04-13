from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from core.config import get_settings
from db.session import engine
from db.base import Base

# CRITICAL: You must import your models here so SQLAlchemy knows they exist 
# before calling Base.metadata.create_all()
from models import fashion_item 

from api.routes.v1.endpoints import router as file_router
from api.routes.v1.bulk import router as folder_router

# Set up basic logging at the very top so it catches everything
logging.basicConfig(level=logging.INFO)

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logging.info("Checking database schema...")
        # This will now successfully create the 'processing_jobs' table
        Base.metadata.create_all(bind=engine)
        logging.info("Database schema is healthy and ready.")
    except Exception as e:
        logging.error(f"Database connection failed: {e}")
    yield

# FIX: Changed 'titles' to 'title'
app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan
)

# ENTERPRISE REQUIREMENT: Enable CORS so your frontend can poll the progress bar
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, change "*" to your actual frontend URL (e.g., "http://localhost:3000")
    allow_credentials=True,
    allow_methods=["*"], # Allows GET, POST, PATCH, etc.
    allow_headers=["*"],
)

# Health check route 
@app.get("/")
def health_check():
    return {"status": "active", "env": settings.APP_ENV}

app.include_router(file_router)
app.include_router(folder_router)