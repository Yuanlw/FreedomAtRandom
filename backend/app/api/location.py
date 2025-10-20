from fastapi import APIRouter, HTTPException
from app.schemas.location import LocationResponse
from app.services.location_service import get_location_info
from app.core.config import settings

router = APIRouter()

@router.get("/location", response_model=LocationResponse)
async def get_location(latitude: float, longitude: float):
    """
    获取指定坐标的位置信息
    """
    try:
        location_info = await get_location_info(latitude, longitude)
        return LocationResponse(**location_info)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 