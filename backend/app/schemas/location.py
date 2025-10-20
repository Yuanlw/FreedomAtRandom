from pydantic import BaseModel, Field

class Location(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    address: str = ""

class LocationResponse(BaseModel):
    address: str
    city: str
    district: str
    formatted_address: str 