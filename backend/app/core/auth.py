"""
JWT认证实现
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User
from app.database import get_db
from app.core.config import settings

# JWT令牌的过期时间（分钟）
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    """验证令牌"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            return None
        return user_id
    except JWTError:
        return None

async def get_current_user(
    token: str,
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # 从令牌中提取用户ID
    user_id = verify_token(token)
    if user_id is None:
        raise credentials_exception
    
    # 从数据库获取用户
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    return user

# 创建一个简单的安全依赖，用于演示
async def get_current_user_demo(
    db: Session = Depends(get_db)
):
    """
    获取当前用户（演示用）
    在实际应用中，这里应该验证JWT令牌并返回当前用户
    现在我们返回一个模拟用户
    """
    # 检查是否已创建测试用户
    user = db.query(User).filter(User.id == 1).first()
    if not user:
        # 创建测试用户
        user = User(
            id=1,
            username="testuser",
            email="test@example.com"
        )
        db.add(user)
        db.commit()
    
    return user