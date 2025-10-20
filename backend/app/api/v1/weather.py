from fastapi import APIRouter, HTTPException
from typing import Optional
import httpx
from app.core.config import settings

router = APIRouter()

async def fetch_weather_data(latitude: float, longitude: float) -> dict:
    """从高德地图API获取天气数据"""
    try:
        url = f"https://restapi.amap.com/v3/weather/weatherInfo"
        params = {
            "key": settings.AMAP_API_KEY,
            "city": await get_city_code(latitude, longitude),
            "extensions": "base",
            "output": "JSON"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()
            
            if data.get("status") == "1":
                weather = data["lives"][0]
                return {
                    "temperature": weather["temperature"],
                    "weather": weather["weather"],
                    "humidity": weather["humidity"],
                    "wind_direction": weather["winddirection"],
                    "wind_power": weather["windpower"],
                    "report_time": weather["reporttime"]
                }
            else:
                raise HTTPException(status_code=500, detail="Weather API error")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def get_city_code(latitude: float, longitude: float) -> str:
    """根据经纬度获取城市编码"""
    try:
        url = "https://restapi.amap.com/v3/geocode/regeo"
        params = {
            "key": settings.AMAP_API_KEY,
            "location": f"{longitude},{latitude}",
            "output": "JSON"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()
            
            if data.get("status") == "1":
                return data["regeocode"]["addressComponent"]["adcode"]
            else:
                raise HTTPException(status_code=500, detail="Geocoding API error")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current")
async def get_current_weather(latitude: float, longitude: float):
    """获取当前位置的天气信息"""
    try:
        weather_data = await fetch_weather_data(latitude, longitude)
        return weather_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendation-weight")
async def get_weather_recommendation_weight(latitude: float, longitude: float):
    """获取天气对推荐的权重影响"""
    weather_data = await fetch_weather_data(latitude, longitude)
    
    # 根据天气情况计算权重
    weather_weights = {
        # 晴天偏好户外就餐
        "晴": {"indoor": 0.8, "outdoor": 1.2},
        # 雨天偏好室内就餐
        "雨": {"indoor": 1.2, "outdoor": 0.5},
        # 阴天略微偏好室内
        "阴": {"indoor": 1.1, "outdoor": 0.9},
        # 其他天气情况保持中性
        "default": {"indoor": 1.0, "outdoor": 1.0}
    }
    
    weather = weather_data["weather"]
    weight = weather_weights.get(weather, weather_weights["default"])
    
    # 根据温度调整权重
    temperature = float(weather_data["temperature"])
    if temperature < 10:  # 寒冷天气偏好室内
        weight["indoor"] *= 1.2
        weight["outdoor"] *= 0.7
    elif temperature > 30:  # 炎热天气偏好室内
        weight["indoor"] *= 1.2
        weight["outdoor"] *= 0.8
    
    return {
        "weather": weather,
        "temperature": temperature,
        "weights": weight
    } 