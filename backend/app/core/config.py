import os
from pathlib import Path
from dotenv import load_dotenv

# Explicitly load .env from the backend root directory
# This ensures it works regardless of where the process is started
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=False)

class Settings:
    # 1. Text Generation (LLM) Configuration
    LLM_API_KEY = os.getenv("LLM_API_KEY")
    LLM_BASE_URL = os.getenv("LLM_BASE_URL")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
    
    # 2. Image Generation Configuration
    IMAGE_API_KEY = os.getenv("IMAGE_API_KEY") or os.getenv("LLM_API_KEY")
    # Full URL for image generation (REQUIRED)
    IMAGE_API_URL = os.getenv("IMAGE_API_URL")
    IMAGE_MODEL_NAME = os.getenv("IMAGE_MODEL_NAME", "dall-e-3")

    # 3. Video Generation Configuration
    VIDEO_API_KEY = os.getenv("VIDEO_API_KEY") or os.getenv("LLM_API_KEY")
    # Full URL for video generation (REQUIRED if used)
    VIDEO_API_URL = os.getenv("VIDEO_API_URL")
    VIDEO_MODEL_NAME = os.getenv("VIDEO_MODEL_NAME", "luma-video")

    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL")
    
    # Security Configuration
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

settings = Settings()
