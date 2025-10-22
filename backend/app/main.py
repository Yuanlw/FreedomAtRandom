from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import recommendations, weather, location, auth
from app.api.v1 import decision_rooms
from app.api.user import history, preference
from app.core.config import settings

app = FastAPI(
    title="FreedomAtRandom API",
    description="Restaurant recommendation system API",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(recommendations.router, prefix="/api", tags=["recommendations"])
app.include_router(weather.router, prefix="/api", tags=["weather"])
app.include_router(location.router, prefix="/api", tags=["location"])
app.include_router(decision_rooms.router, prefix="/api/v1", tags=["decision_rooms"])
app.include_router(history.router, prefix="/api", tags=["history"])
app.include_router(preference.router, prefix="/api", tags=["preference"])
app.include_router(auth.router, prefix="/api", tags=["auth"])

@app.get("/")
async def root():
    return {"message": "Welcome to FreedomAtRandom API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)