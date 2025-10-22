"""
认证API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from app.database import get_db
from app.models.user import User
from app.core.auth import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/token")
async def login_for_access_token(
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    """
    登录并获取访问令牌
    注意：这是一个简化的实现，实际应用中应该有密码验证
    """
    # 在实际应用中，这里应该验证用户名和密码
    # 简化起见，我们假设用户总是存在的
    
    # 查找用户
    user = db.query(User).filter(User.username == username).first()
    if not user:
        # 如果用户不存在，创建一个测试用户
        user = User(username=username, email=f"{username}@example.com")
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}