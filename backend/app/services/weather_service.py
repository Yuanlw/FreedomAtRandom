import httpx
from app.core.config import settings

async def get_weather_info(latitude: float, longitude: float) -> dict:
    """
    从天气 API 获取天气信息
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.WEATHER_API_URL}",
                params={
                    "lat": latitude,
                    "lon": longitude,
                    "key": settings.WEATHER_API_KEY,
                }
            )
            response.raise_for_status()
            data = response.json()
            
            # 处理响应数据，转换为我们需要的格式
            weather_info = {
                "temperature": data["temperature"],
                "weather_type": data["weather_type"],
                "humidity": data.get("humidity"),
                "wind_speed": data.get("wind_speed")
            }
            
            return weather_info
    except Exception as e:
        # 在实际应用中，应该记录错误日志
        raise Exception(f"获取天气信息失败: {str(e)}") 