import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# 1. Calculate the path to the .env file explicitly
# Current file is in: backend/app/core/config.py
# We need to go up 3 levels to reach the root: backend/app/core/ -> ... -> ... -> root
env_path = Path(__file__).resolve().parent.parent.parent.parent / ".env"

# 2. Force load the .env file
load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    # It will now find this variable because we force-loaded it above
    GEMINI_API_KEY: str
    PROJECT_NAME: str = "Fashion Attribute Recognition Engine"
    APP_ENV: str = "dev"
    API_V1_STR: str = "/api/v1"
    GROQ_API_KEY:str
    
    DATABASE_URL: str 
    
    class Config:
        # We don't need env_file here anymore since we loaded it manually
        extra = "ignore" 
        case_sensitive = True

def get_settings():
    return Settings()