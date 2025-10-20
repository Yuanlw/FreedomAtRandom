from fastapi import APIRouter, HTTPException
from app.schemas.weather import WeatherResponse
from app.services.weather_service import get_weather_info
from app.core.config import settings

router = APIRouter()

@router.get("/weather", response_model=WeatherResponse)
async def get_weather(latitude: float, longitude: float):
    """
    获取指定位置的天气信息
    """
    try:
        weather_info = await get_weather_info(latitude, longitude)
        return WeatherResponse(**weather_info)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 