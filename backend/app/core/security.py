from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.models.user import User
from app.database import get_db

# 创建一个简单的安全依赖，用于演示
def get_current_user(
    db: Session = Depends(get_db)
):
    # 在实际应用中，这里应该验证JWT令牌并返回当前用户
    # 现在我们返回一个模拟用户
    return User(
        id=1,
        username="testuser",
        email="test@example.com"
    )
