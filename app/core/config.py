from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Fashion_Attribute_Recognition_System"
    GEMINI_API_KEY:str
    APP_ENV: str = "dev"

    class config:
        env_file= ".env"

settings = Settings()
