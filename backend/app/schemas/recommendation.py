from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from app.schemas.location import Location
from app.schemas.weather import Weather

class RecommendationRequest(BaseModel):
    location: Optional[Location] = None
    weather: Optional[Weather] = None
    preferences: Optional[List[str]] = None
    budget: Optional[float] = None
    group_size: Optional[int] = None
    limit: Optional[int] = Field(default=5, ge=1, le=20)

class RestaurantFeatures(BaseModel):
    romantic: bool = False
    family_friendly: bool = False
    formal: bool = False
    casual: bool = False
    lively: bool = False
    quiet: bool = False
    private: bool = False
    spacious: bool = False
    outdoor_seating: bool = False
    parking_available: bool = False
    wifi_available: bool = False
    has_large_tables: bool = False
    has_private_rooms: bool = False
    has_banquet_hall: bool = False

    class Config:
        from_attributes = True

class RestaurantResponse(BaseModel):
    id: int
    name: str
    cuisine_type: str
    price: float
    latitude: float
    longitude: float
    address: str
    business_hours: Dict[str, Dict[str, str]]
    image_url: Optional[str]
    rating: Optional[float]
    tags: List[str]
    seating_capacity: int
    features: RestaurantFeatures

    class Config:
        from_attributes = True

class RecommendationResponse(BaseModel):
    restaurant: dict  # 简化版本，实际应该使用 Restaurant schema
    score: float = Field(ge=0, le=1)
    
    class Config:
        from_attributes = True 