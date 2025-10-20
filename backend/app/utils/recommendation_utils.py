from datetime import datetime
from typing import List, Dict, Optional
import math
from app.models.preference import Preference
from app.models.restaurant import Restaurant

def calculate_time_factor(restaurant: Restaurant, current_time: datetime) -> float:
    """Calculate time-based score based on business hours and current time."""
    try:
        hours = restaurant.operating_hours.get(current_time.strftime("%A").lower(), {})
        if not hours:
            return 0.5  # Default score if no hours available
        
        current_hour = current_time.hour
        opening_hour = int(hours.get("open", "0").split(":")[0])
        closing_hour = int(hours.get("close", "24").split(":")[0])
        
        # Check if restaurant is open
        if opening_hour <= current_hour < closing_hour:
            # Higher score during peak hours (lunch: 11-14, dinner: 17-20)
            if (11 <= current_hour < 14) or (17 <= current_hour < 20):
                return 1.0
            return 0.8
        return 0.2
    except Exception:
        return 0.5

def calculate_price_match(restaurant: Restaurant, max_price: float = None) -> float:
    """Calculate price match score."""
    if not max_price or not restaurant.price:
        return 0.5
    
    if restaurant.price <= max_price:
        # Higher score for prices closer to max_price
        return 0.5 + 0.5 * (restaurant.price / max_price)
    return 0.2

def calculate_preference_match(restaurant: Restaurant, preferences: List[Preference]) -> float:
    """Calculate preference match score based on cuisine type and tags."""
    if not preferences:
        return 0.5
    
    max_score = 0
    for pref in preferences:
        score = 0
        # Check cuisine type match
        if pref.name.lower() in restaurant.cuisine_type.lower():
            score = pref.weight / 5.0
        
        # Check tags match
        if restaurant.tags:
            for tag in restaurant.tags:
                if pref.name.lower() in tag.lower():
                    score = max(score, pref.weight / 5.0)
        
        max_score = max(max_score, score)
    
    return max_score if max_score > 0 else 0.3

def calculate_distance_score(restaurant: Restaurant, user_lat: float, user_lon: float) -> float:
    """Calculate distance-based score using Haversine formula."""
    if not all([restaurant.latitude, restaurant.longitude, user_lat, user_lon]):
        return 0.5
    
    R = 6371  # Earth's radius in kilometers
    
    lat1, lon1 = math.radians(user_lat), math.radians(user_lon)
    lat2, lon2 = math.radians(restaurant.latitude), math.radians(restaurant.longitude)
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    distance = R * c
    
    # Convert distance to score (closer = higher score)
    # Max distance considered is 10km
    return max(0, 1 - (distance / 10))

def calculate_weather_factor(weather: str = None, temperature: float = None) -> float:
    """Calculate weather-based score."""
    if not weather and not temperature:
        return 0.5
    
    weather_score = 0.5
    temp_score = 0.5
    
    # Weather type scoring
    if weather:
        weather = weather.lower()
        if weather in ["sunny", "clear"]:
            weather_score = 1.0  # 晴天最适合外出就餐
        elif weather in ["rain", "snow", "storm"]:
            weather_score = 0.2  # 恶劣天气降低评分
        elif weather in ["cloudy", "partly cloudy"]:
            weather_score = 0.8  # 多云天气影响较小
    
    # Temperature scoring (optimal range: 18-25°C)
    if temperature is not None:
        if 18 <= temperature <= 25:
            temp_score = 1.0  # 最舒适的温度范围
        elif 10 <= temperature < 18 or 25 < temperature <= 30:
            temp_score = 0.7  # 可接受但不太舒适的温度
        else:
            temp_score = 0.3  # 极端温度
    
    return (weather_score * 0.6 + temp_score * 0.4)  # 天气类型权重更高

def calculate_group_size_score(restaurant: Restaurant, group_size: int = None) -> float:
    """Calculate group size compatibility score."""
    if not group_size or group_size <= 0:
        return 0.0
    
    if not restaurant.seating_capacity:
        return 0.5  # Default score if capacity unknown
    
    capacity = restaurant.seating_capacity
    
    # Define ideal range (20-80% of capacity)
    min_ideal = max(1, int(capacity * 0.2))
    max_ideal = int(capacity * 0.8)
    
    if min_ideal <= group_size <= max_ideal:
        return 1.0
    
    # Calculate score based on distance from ideal range
    if group_size < min_ideal:
        return 0.5 + 0.5 * (group_size / min_ideal)
    else:  # group_size > max_ideal
        return 0.5 * (capacity / group_size)

def calculate_recommendation_score(
    place: Dict,
    user_preferences: List[str],
    user_dislikes: List[str],
    location: Dict,
    weights: Dict = {
        "distance": 0.3,
        "rating": 0.3,
        "price": 0.2,
        "preferences": 0.2
    }
) -> float:
    """
    计算餐厅推荐分数
    :param place: 餐厅信息
    :param user_preferences: 用户偏好
    :param user_dislikes: 用户不喜欢的
    :param location: 用户位置
    :param weights: 各项权重
    :return: 推荐分数
    """
    # 如果餐厅在用户不喜欢的列表中，直接返回0分
    if any(dislike.lower() in place.get("tags", []) for dislike in user_dislikes):
        return 0.0
    
    # 计算距离分数（距离越近分数越高）
    distance = calculate_distance(
        lat1=location["latitude"],
        lng1=location["longitude"],
        lat2=place["location"]["lat"],
        lng2=place["location"]["lng"]
    )
    distance_score = 1.0 - min(distance / 5000, 1.0)  # 5公里内线性衰减
    
    # 计算评分分数
    rating = float(place.get("rating", 0))
    rating_score = rating / 5.0
    
    # 计算价格分数（价格越低分数越高）
    price = float(place.get("price", 0))
    price_score = 1.0 - min(price / 200, 1.0)  # 200元内线性衰减
    
    # 计算偏好匹配分数
    preferences_score = 0.0
    if user_preferences:
        matching_tags = sum(1 for tag in place.get("tags", []) if tag in user_preferences)
        preferences_score = matching_tags / len(user_preferences)
    
    # 计算总分
    total_score = (
        distance_score * weights["distance"] +
        rating_score * weights["rating"] +
        price_score * weights["price"] +
        preferences_score * weights["preferences"]
    )
    
    return total_score

def calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    计算两点之间的距离（米）
    :param lat1: 第一个点的纬度
    :param lng1: 第一个点的经度
    :param lat2: 第二个点的纬度
    :param lng2: 第二个点的经度
    :return: 距离（米）
    """
    # 将经纬度转换为弧度
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])
    
    # 使用Haversine公式计算距离
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # 地球半径（公里）
    
    return c * r * 1000  # 转换为米 