from sys import path

from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY :str
    JWT_EXPIRE_HOURS:int
    JWT_ALGORITHM :str = "HS256"
    DEEPSEEK_API_KEY :str
    DEEPSEEK_MODEL :str
    DEEPSEEK_BASE_URL :str
    SILICONFLOW_API_KEY:str
    model_provider: str = "deepseek"
    ollama_api_key: str = "ollama"
    ollama_base_url: str = "http://127.0.0.1:11434/v1"
    ollama_model: str = "qwen2.5:7b"
    model_config= SettingsConfigDict(env_file=BASE_DIR/".env",env_file_encoding="utf-8")



settings=Settings()

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True,exist_ok=True)
MAX_FILE_SIZE =100 * 1024 *1024 #100m

ALLOWED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif",".webp",".pdf",".doc",".docx",".txt",".xls",".xlsx",".zip",
}
