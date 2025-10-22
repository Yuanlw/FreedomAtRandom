from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.restaurant import Restaurant
from app.database import get_db
from app.utils.recommendation_utils import (
    calculate_time_factor,
    calculate_price_match,
    calculate_preference_match,
    calculate_distance_score,
    calculate_weather_factor,
    calculate_group_size_score
)
from app.schemas.recommendation import RecommendationRequest, RecommendationResponse

router = APIRouter()

@router.post("/recommendations", response_model=List[RecommendationResponse])
async def get_recommendations(request: RecommendationRequest, db: Session = Depends(get_db)):
    """
    获取餐厅推荐列表
    """
    try:
        # 获取所有餐厅
        restaurants = await Restaurant.get_all(db)
        
        # 计算每个餐厅的推荐分数
        scored_restaurants = []
        for restaurant in restaurants:
            score = 0
            
            # 计算时间因素
            time_score = calculate_time_factor(restaurant.operating_hours)
            score += time_score * 0.2
            
            # 计算价格匹配度
            if request.budget:
                price_score = calculate_price_match(restaurant.price_range, request.budget)
                score += price_score * 0.15
            
            # 计算偏好匹配度
            if request.preferences:
                pref_score = calculate_preference_match(restaurant.cuisine_types, request.preferences)
                score += pref_score * 0.25
            
            # 计算距离分数
            if request.location:
                distance_score = calculate_distance_score(
                    request.location.latitude,
                    request.location.longitude,
                    restaurant.latitude,
                    restaurant.longitude
                )
                score += distance_score * 0.2
            
            # 计算天气因素
            if request.weather:
                weather_score = calculate_weather_factor(request.weather, restaurant.has_indoor_seating)
                score += weather_score * 0.1
            
            # 计算群体规模分数
            if request.group_size and restaurant.seating_capacity:
                group_score = calculate_group_size_score(request.group_size, restaurant.seating_capacity)
                score += group_score * 0.1
            
            scored_restaurants.append({
                "restaurant": restaurant,
                "score": score
            })
        
        # 按分数排序并返回前N个推荐
        sorted_restaurants = sorted(scored_restaurants, key=lambda x: x["score"], reverse=True)
        limit = request.limit or 5
        recommendations = [
            RecommendationResponse(
                restaurant=item["restaurant"],
                score=item["score"]
            )
            for item in sorted_restaurants[:limit]
        ]
        
        return recommendations
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 