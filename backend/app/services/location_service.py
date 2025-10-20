import httpx
from app.core.config import settings

async def get_location_info(latitude: float, longitude: float) -> dict:
    """
    从地图 API 获取位置信息
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.MAP_API_URL}",
                params={
                    "lat": latitude,
                    "lng": longitude,
                    "key": settings.MAP_API_KEY,
                }
            )
            response.raise_for_status()
            data = response.json()
            
            # 处理响应数据，转换为我们需要的格式
            location_info = {
                "address": data["address"],
                "city": data["city"],
                "district": data["district"],
                "formatted_address": data["formatted_address"]
            }
            
            return location_info
    except Exception as e:
        # 在实际应用中，应该记录错误日志
        raise Exception(f"获取位置信息失败: {str(e)}") 