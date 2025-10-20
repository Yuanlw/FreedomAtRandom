from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # API配置
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Freedom At Random API"
    PROJECT_DESCRIPTION: str = "Restaurant recommendation system API"
    VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://postgres:pg1234@localhost:5432/freedomatrandom"
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "localhost")
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "freedomatrandom_test")
    
    # CORS配置
    CORS_ORIGINS: List[str] = ["*"]
    
    # 腾讯地图配置
    TENCENT_MAP_KEY: str = os.getenv("TENCENT_MAP_KEY", "")
    
    # Redis配置
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    
    # 安全配置
    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 微信小程序配置
    WECHAT_APP_ID: str = os.getenv("WECHAT_APP_ID", "")
    WECHAT_APP_SECRET: str = os.getenv("WECHAT_APP_SECRET", "")
    
    # 高德地图API配置
    AMAP_API_KEY: str = os.getenv("AMAP_API_KEY", "")
    
    # API 配置
    WEATHER_API_URL: str = "https://api.weather.com"
    WEATHER_API_KEY: Optional[str] = None
    
    MAP_API_URL: str = "https://api.map.com"
    MAP_API_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

# 如果没有显式设置数据库URI，则构建它
if not settings.DATABASE_URL or settings.DATABASE_URL == "postgresql://localhost/freedom":
    settings.DATABASE_URL = (
        f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@{settings.POSTGRES_SERVER}/{settings.POSTGRES_DB}"
    )

settings = get_settings() 