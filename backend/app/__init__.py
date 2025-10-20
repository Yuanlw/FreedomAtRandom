from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from app.core.config import settings
import os
from app.database import Base, engine, db

# 创建数据库表
Base.metadata.create_all(bind=engine)

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.PROJECT_DESCRIPTION,
        version=settings.VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # Add middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # 注册路由
    from app.api import recommendations, weather, location
    app.include_router(recommendations.router, prefix="/api", tags=["recommendations"])
    app.include_router(weather.router, prefix="/api", tags=["weather"])
    app.include_router(location.router, prefix="/api", tags=["location"])
    
    return app

# 设置环境变量
os.environ["DATABASE_URL"] = "postgresql://postgres:pg1234@localhost:5432/freedomatrandom_test"

app = create_app()

# 在应用创建后导入和注册路由
from app.api.v1 import users
app.include_router(users.router, prefix="/api/v1", tags=["users"])

# 导出数据库实例
from app.database import db 