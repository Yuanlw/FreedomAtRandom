import os
from typing import Optional

class Settings:
    # 数据库配置
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/freedomatrandom")
    
    # 天气 API 配置
    WEATHER_API_URL: str = os.getenv("WEATHER_API_URL", "https://api.weather.com/v1/current.json")
    WEATHER_API_KEY: Optional[str] = os.getenv("WEATHER_API_KEY")
    
    # Google Maps API 配置
    GOOGLE_MAPS_API_KEY: Optional[str] = os.getenv("GOOGLE_MAPS_API_KEY")
    MAP_API_URL: str = os.getenv("MAP_API_URL", "https://maps.googleapis.com/maps/api/geocode/json")
    
    # Redis 配置
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # JWT 配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 应用配置
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    PROJECT_NAME: str = "FreedomAtRandom"

settings = Settings()