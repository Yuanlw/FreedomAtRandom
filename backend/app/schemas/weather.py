from pydantic import BaseModel, Field
from typing import Optional

class Weather(BaseModel):
    temperature: float = Field(description="温度（摄氏度）")
    weather_type: str = Field(description="天气类型，如：晴、多云、小雨等")
    humidity: Optional[float] = Field(None, description="湿度（百分比）")
    wind_speed: Optional[float] = Field(None, description="风速（米/秒）")

class WeatherResponse(Weather):
    pass 