from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.user import User
from app.models.preference import Preference
from app.schemas.user import UserPreferenceUpdate
from app.database import get_db
from app.core.security import get_current_user

router = APIRouter()

@router.get("/preferences")
async def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户偏好设置"""
    preferences = db.query(Preference).filter(
        Preference.user_id == current_user.id,
        Preference.enabled == True
    ).all()
    
    return {
        'preferences': [pref.to_dict() for pref in preferences],
        'settings': current_user.preferences
    }

@router.post("/preferences/initialize")
async def initialize_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """初始化用户偏好设置"""
    # 检查是否已初始化
    if current_user.preferences and len(current_user.preferences) > 0:
        raise HTTPException(status_code=400, detail="Preferences already initialized")
    
    # 设置默认偏好
    current_user.preferences = {
        'favorite_cuisines': [],
        'preferred_price_range': '$$',
        'preferred_hours': list(range(11, 14)) + list(range(17, 21)),  # 默认午餐和晚餐时间
        'dietary_restrictions': [],
        'spicy_preference': 'medium',
        'atmosphere_preference': ['casual'],
        'distance_preference': 3000  # 默认3公里
    }
    
    try:
        db.commit()
        return {"message": "Preferences initialized successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/preferences")
async def update_user_preferences(
    preferences: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户偏好设置"""
    # 验证并更新偏好
    try:
        current_user.preferences.update(preferences.dict(exclude_unset=True))
        db.commit()
        return {"message": "Preferences updated successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/preferences/feedback")
async def record_preference_feedback(
    restaurant_id: int,
    feedback_type: str,  # 'like', 'dislike', 'neutral'
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """记录用户对推荐结果的反馈"""
    from app.models.restaurant import Restaurant
    from app.models.history import History
    from datetime import datetime
    
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # 记录反馈
    history = History(
        user_id=current_user.id,
        restaurant_id=restaurant_id,
        feedback_type=feedback_type,
        created_at=datetime.utcnow()
    )
    
    # 更新餐厅统计
    if feedback_type == 'like':
        restaurant.favorite_count += 1
    
    try:
        db.add(history)
        db.commit()
        
        # 异步更新用户偏好
        from app.core.tasks import analyze_user_preferences
        analyze_user_preferences.delay(current_user.id)
        
        return {"message": "Feedback recorded successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e)) 