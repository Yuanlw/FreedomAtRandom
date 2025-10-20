from pydantic_settings import BaseSettings
from typing import List
import os

class TestSettings(BaseSettings):
    # API配置
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Freedom At Random Test"
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://postgres:pg1234@localhost:5432/freedomatrandom_test"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "pg1234"
    POSTGRES_DB: str = "freedomatrandom_test"
    
    # CORS配置
    CORS_ORIGINS: List[str] = ["*"]
    
    # 腾讯地图配置
    TENCENT_MAP_KEY: str = "test_key"
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # 安全配置
    SECRET_KEY: str = "test_secret_key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 微信小程序配置
    WECHAT_APP_ID: str = "test_app_id"
    WECHAT_APP_SECRET: str = "test_app_secret"
    
    # 高德地图API配置
    AMAP_API_KEY: str = "test_amap_key"
    
    # 天气API配置
    WEATHER_API_KEY: str = "test_weather_api_key"
    WEATHER_API_URL: str = "https://api.test.weather.com/v1"
    
    # 地图API配置
    MAP_API_KEY: str = "test_map_api_key"
    MAP_API_URL: str = "https://api.test.map.com/v1"

    class Config:
        env_file = ".env.test"
        case_sensitive = True

test_settings = TestSettings() 