from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import os

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="FreedomAtRandom API",
        description="Restaurant recommendation system API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # Add middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # 注册路由
    from app.api import recommendations, weather, location
    from app.api.v1 import decision_rooms
    from app.api.user import history, preference
    
    app.include_router(recommendations.router, prefix="/api", tags=["recommendations"])
    app.include_router(weather.router, prefix="/api", tags=["weather"])
    app.include_router(location.router, prefix="/api", tags=["location"])
    app.include_router(decision_rooms.router, prefix="/api/v1", tags=["decision_rooms"])
    app.include_router(history.router, prefix="/api", tags=["history"])
    app.include_router(preference.router, prefix="/api", tags=["preference"])
    
    return app

app = create_app()