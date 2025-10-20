from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.models.restaurant import Restaurant
from app.models.user import User
from app.models.history import History
from app.models.preference import Preference, Dislike
from app.database import get_db
from app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from app.utils.recommendation_utils import (
    calculate_time_factor,
    calculate_price_match,
    calculate_preference_match,
    calculate_distance_score,
    calculate_weather_factor,
    calculate_recommendation_score
)

router = APIRouter()

def save_recommendation_history(db: Session, user_id: int, restaurant_id: int, cuisine_type: str):
    """保存推荐历史记录"""
    try:
        history = History(
            user_id=user_id,
            restaurant_id=restaurant_id,
            cuisine_type=cuisine_type,
            created_at=datetime.now()
        )
        db.add(history)
        db.commit()
    except Exception as e:
        db.rollback()
        # 记录错误但不影响推荐结果
        print(f"Failed to save history: {str(e)}")

def is_restaurant_open(restaurant: Restaurant, current_time: datetime) -> bool:
    """检查餐厅是否营业"""
    try:
        hours = restaurant.operating_hours.get(current_time.strftime("%A").lower(), {})
        if not hours:
            return True  # 如果没有营业时间信息，默认营业
        
        current_hour = current_time.hour
        opening_hour = int(hours.get("open", "0").split(":")[0])
        closing_hour = int(hours.get("close", "24").split(":")[0])
        
        return opening_hour <= current_hour < closing_hour
    except Exception:
        return True  # 如果解析出错，默认营业

@router.post("/recommendations", response_model=List[RecommendationResponse])
async def get_recommendations(
    request: RecommendationRequest,
    db: Session = Depends(get_db)
):
    """
    Get restaurant recommendations based on user preferences and current context.
    """
    try:
        # 验证用户
        user = db.query(User).filter(User.id == request.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # 获取基础餐厅查询
        restaurants = db.query(Restaurant)

        # 应用基本过滤
        if request.max_price:
            restaurants = restaurants.filter(Restaurant.price_range <= request.max_price)
        
        # 获取用户偏好和禁忌
        preferences = db.query(Preference).filter(
            Preference.user_id == request.user_id,
            Preference.enabled == True
        ).all()
        
        dislikes = db.query(Dislike).filter(
            Dislike.user_id == request.user_id,
            Dislike.enabled == True
        ).all()

        # 为每个餐厅计算得分
        scored_restaurants = []
        current_time = datetime.now()
        
        for restaurant in restaurants.all():
            # 跳过禁忌餐厅
            if any(d.name.lower() in restaurant.cuisine_types for d in dislikes):
                continue
                
            # 检查餐厅是否营业
            if not is_restaurant_open(restaurant, current_time):
                continue

            # 计算各个维度的得分
            time_score = calculate_time_factor(restaurant, current_time)
            price_score = calculate_price_match(restaurant, request.max_price)
            preference_score = calculate_preference_match(restaurant, preferences)
            distance_score = calculate_distance_score(
                restaurant,
                request.latitude,
                request.longitude
            )
            weather_score = calculate_weather_factor(
                request.weather,
                request.temperature
            )

            # 组合得分（权重可根据实际情况调整）
            final_score = (
                time_score * 0.2 +          # 时间因素
                price_score * 0.2 +         # 价格匹配度
                preference_score * 0.3 +    # 偏好匹配度
                distance_score * 0.2 +      # 距离因素
                weather_score * 0.1         # 天气因素
            )

            scored_restaurants.append((restaurant, final_score))

        # 按得分排序并返回推荐
        scored_restaurants.sort(key=lambda x: x[1], reverse=True)
        top_restaurants = scored_restaurants[:request.limit] if request.limit else scored_restaurants[:10]

        # 异步保存推荐历史
        for restaurant, score in top_restaurants:
            save_recommendation_history(
                db,
                request.user_id,
                restaurant.id,
                restaurant.cuisine_types[0] if restaurant.cuisine_types else "unknown"
            )

        return [
            RecommendationResponse(
                restaurant=restaurant,
                score=score
            ) for restaurant, score in top_restaurants
        ]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/recommendations/")
def get_recommendations(
    user_id: int,
    db: Session = Depends(get_db),
    limit: int = 3
):
    try:
        # 获取用户
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
            
        # 获取所有餐厅
        restaurants = db.query(Restaurant).all()
        if not restaurants:
            raise HTTPException(status_code=404, detail="No restaurants found")
            
        # 计算每个餐厅的推荐分数
        scored_restaurants = []
        for restaurant in restaurants:
            score = calculate_recommendation_score(restaurant, user)
            scored_restaurants.append((restaurant, score))
            
        # 按分数排序并返回前limit个
        scored_restaurants.sort(key=lambda x: x[1], reverse=True)
        top_restaurants = [r[0] for r in scored_restaurants[:limit]]
        
        return top_restaurants
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}") 