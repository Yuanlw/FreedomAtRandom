from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime

class DecisionRoomCreate(BaseModel):
    created_by: int
    location: Dict[str, float]  # {lat: float, lng: float}
    preferences: Optional[Dict] = {}

class DecisionRoomResponse(BaseModel):
    id: int
    room_code: str
    created_by: int
    created_at: datetime
    expires_at: datetime
    is_active: bool
    location: Dict[str, float]
    preferences: Optional[Dict] = None

class RoomParticipantCreate(BaseModel):
    room_id: int
    user_id: Optional[int] = None
    name: str

class RoomParticipantResponse(BaseModel):
    id: int
    room_id: int
    user_id: Optional[int]
    name: str
    joined_at: datetime
    is_creator: bool

class RoomVoteCreate(BaseModel):
    room_id: int
    participant_id: int
    restaurant_id: int
    vote_type: str  # 'like', 'dislike', 'skip'
    weight: Optional[float] = 1.0

class RoomVoteResponse(BaseModel):
    id: int
    room_id: int
    participant_id: int
    restaurant_id: int
    vote_type: str
    voted_at: datetime
    weight: float

class RoomRecommendationRequest(BaseModel):
    room_id: int
    limit: Optional[int] = 5

class RoomRecommendationResponse(BaseModel):
    restaurant_id: int
    restaurant_name: str
    votes: Dict[str, int]  # {like: count, dislike: count, skip: count}
    score: float

class JoinRoomRequest(BaseModel):
    room_code: str
    user_id: Optional[int] = None
    name: str