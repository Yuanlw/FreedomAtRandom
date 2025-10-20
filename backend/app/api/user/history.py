from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.models.user import User
from app.models.history import History
from app.schemas.user import HistoryResponse, HistoryDetailResponse
from app.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/user/history")

@router.get("/{history_id}", response_model=HistoryDetailResponse)
async def get_history_detail(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取历史记录详情"""
    history = db.query(History).filter(
        History.id == history_id,
        History.user_id == current_user.id
    ).first()
    
    if not history:
        raise HTTPException(status_code=404, detail="History not found")
    
    return HistoryDetailResponse(
        id=history.id,
        restaurant_name=history.restaurant.name if history.restaurant else "Unknown",
        restaurant_image=history.restaurant.image_url if history.restaurant else "",
        price=history.restaurant.price_range if history.restaurant else "",
        distance=0,  # 需要计算距离
        rating=history.restaurant.rating if history.restaurant else 0,
        tags=history.restaurant.tags if history.restaurant else [],
        decision_time=history.created_at,
        decision_type="individual",  # 需要从历史记录中获取
        score=0,  # 需要计算得分
        participants=[],  # 需要从历史记录中获取
        location={
            "latitude": history.restaurant.latitude if history.restaurant else 0,
            "longitude": history.restaurant.longitude if history.restaurant else 0
        },
        address=history.restaurant.address if history.restaurant else "",
        matched_preferences=[]
    )

@router.post("/clear")
async def clear_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """清除用户历史记录"""
    try:
        db.query(History).filter(History.user_id == current_user.id).delete()
        db.commit()
        return {"message": "历史记录已清除"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"清除历史记录失败: {str(e)}")

@router.get("/", response_model=List[HistoryResponse])
async def get_history_list(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户历史记录列表"""
    histories = db.query(History).filter(
        History.user_id == current_user.id
    ).order_by(History.created_at.desc()).all()
    
    return [
        HistoryResponse(
            id=history.id,
            restaurant_name=history.restaurant.name if history.restaurant else "Unknown",
            decision_time=history.created_at,
            decision_type="individual",  # 需要从历史记录中获取
            score=0  # 需要计算得分
        ) for history in histories
    ]