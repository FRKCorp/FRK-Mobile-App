from pathlib import Path
from pydantic import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./main.db"
    BASE_URL: str = "http://localhost:8000"
    UPLOAD_DIR: Path = Path("uploads")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
