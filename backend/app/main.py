from fastapi import FastAPI
import logging
from core.config import get_settings
from contextlib import asynccontextmanager

from core.config import get_settings
from db.session import engine
from db.base import Base
from api.routes.v1.endpoints import router as file_router
from api.routes.v1.bulk import router as folder_router


settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logging.info(" Checking database schema")
        Base.metadata.create_all(bind=engine)
        logging.info("Database schema is healthy and ready")

    except Exception as e:
        logging.error(f"Database connection failed: {e}")
    yield

app = FastAPI(
    titles=settings.PROJECT_NAME,
    lifespan=lifespan)

# setting up basic logging
logging.basicConfig(level=logging.INFO)

# Health check route 
@app.get("/")
def health_check():
    return {"status": "active", "env": settings.APP_ENV}


app.include_router(file_router)
app.include_router(folder_router)