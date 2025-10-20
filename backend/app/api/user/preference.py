from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.models.user import User, Preference, Dislike
from app.schemas.user import PreferenceCreate, PreferenceUpdate, DislikeCreate
from app.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/user")

@router.get("/preferences")
async def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户偏好设置"""
    preferences = db.query(Preference).filter(
        Preference.user_id == current_user.id
    ).all()
    
    dislikes = db.query(Dislike).filter(
        Dislike.user_id == current_user.id
    ).all()
    
    return {
        "preferences": preferences,
        "dislikes": dislikes
    }

@router.post("/preferences")
async def create_preference(
    preference: PreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建用户偏好"""
    db_preference = Preference(
        name=preference.name,
        weight=preference.weight,
        user_id=current_user.id
    )
    
    db.add(db_preference)
    db.commit()
    db.refresh(db_preference)
    
    return db_preference

@router.put("/preferences/{preference_id}")
async def update_preference(
    preference_id: int,
    preference: PreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户偏好"""
    db_preference = db.query(Preference).filter(
        Preference.id == preference_id,
        Preference.user_id == current_user.id
    ).first()
    
    if not db_preference:
        raise HTTPException(status_code=404, detail="Preference not found")
    
    if preference.name is not None:
        db_preference.name = preference.name
    if preference.weight is not None:
        db_preference.weight = preference.weight
    
    db.commit()
    db.refresh(db_preference)
    
    return db_preference

@router.delete("/preferences/{preference_id}")
async def delete_preference(
    preference_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除用户偏好"""
    db_preference = db.query(Preference).filter(
        Preference.id == preference_id,
        Preference.user_id == current_user.id
    ).first()
    
    if not db_preference:
        raise HTTPException(status_code=404, detail="Preference not found")
    
    db.delete(db_preference)
    db.commit()
    
    return {"message": "Preference deleted successfully"}

@router.post("/dislikes")
async def create_dislike(
    dislike: DislikeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建用户不喜欢的项目"""
    db_dislike = Dislike(
        name=dislike.name,
        user_id=current_user.id
    )
    
    db.add(db_dislike)
    db.commit()
    db.refresh(db_dislike)
    
    return db_dislike

@router.delete("/dislikes/{dislike_id}")
async def delete_dislike(
    dislike_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除用户不喜欢的项目"""
    db_dislike = db.query(Dislike).filter(
        Dislike.id == dislike_id,
        Dislike.user_id == current_user.id
    ).first()
    
    if not db_dislike:
        raise HTTPException(status_code=404, detail="Dislike not found")
    
    db.delete(db_dislike)
    db.commit()
    
    return {"message": "Dislike deleted successfully"} 