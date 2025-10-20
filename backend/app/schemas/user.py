from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    dietary_restrictions: Optional[List[str]] = None

class User(UserBase):
    id: int
    is_active: bool
    dietary_restrictions: Optional[List[str]] = None
    
    class Config:
        orm_mode = True

class UserPreferenceUpdate(BaseModel):
    favorite_cuisines: Optional[List[str]] = None
    preferred_price_range: Optional[str] = None
    preferred_hours: Optional[List[int]] = None
    dietary_restrictions: Optional[List[str]] = None
    spicy_preference: Optional[str] = None
    atmosphere_preference: Optional[List[str]] = None
    distance_preference: Optional[int] = None

class HistoryResponse(BaseModel):
    id: int
    restaurant_name: str
    decision_time: datetime
    decision_type: str
    score: float

class HistoryDetailResponse(HistoryResponse):
    restaurant_image: str
    price: str
    distance: float
    rating: float
    tags: List[str]
    participants: List[str]
    location: dict
    address: str
    matched_preferences: List[dict]

class PreferenceBase(BaseModel):
    name: str
    weight: float = 1.0

class PreferenceCreate(PreferenceBase):
    pass

class PreferenceUpdate(PreferenceBase):
    pass

class Preference(PreferenceBase):
    id: int
    user_id: int
    
    class Config:
        orm_mode = True

class DislikeBase(BaseModel):
    name: str

class DislikeCreate(DislikeBase):
    pass

class Dislike(DislikeBase):
    id: int
    user_id: int
    
    class Config:
        orm_mode = True