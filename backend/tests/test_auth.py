import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.core.security import create_access_token, verify_password
from sqlalchemy.orm import Session
import time

client = TestClient(app)

@pytest.fixture
def test_user(db_session: Session):
    """创建测试用户"""
    user = User(
        username="test_auth_user",
        email="auth@example.com",
        hashed_password="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"  # "secret"
    )
    db_session.add(user)
    db_session.commit()
    return user

def test_user_registration():
    """测试用户注册"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "new_user",
            "email": "new@example.com",
            "password": "new_password"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "username" in data
    assert "email" in data
    assert "password" not in data

def test_user_login(test_user):
    """测试用户登录"""
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test_auth_user",
            "password": "secret"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"

def test_invalid_login():
    """测试无效登录"""
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "invalid_user",
            "password": "invalid_password"
        }
    )
    assert response.status_code == 401

def test_token_validation(test_user):
    """测试令牌验证"""
    # 创建有效令牌
    access_token = create_access_token({"sub": test_user.username})
    
    # 使用有效令牌访问受保护端点
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == test_user.username
    
    # 使用无效令牌
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401
    
    # 使用过期令牌
    expired_token = create_access_token(
        {"sub": test_user.username},
        expires_delta=-1  # 设置为过期
    )
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {expired_token}"}
    )
    assert response.status_code == 401

def test_password_change(test_user):
    """测试密码修改"""
    # 首先登录获取令牌
    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test_auth_user",
            "password": "secret"
        }
    )
    access_token = login_response.json()["access_token"]
    
    # 修改密码
    response = client.put(
        "/api/v1/users/me/password",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "current_password": "secret",
            "new_password": "new_secret"
        }
    )
    assert response.status_code == 200
    
    # 验证新密码
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test_auth_user",
            "password": "new_secret"
        }
    )
    assert response.status_code == 200

def test_user_profile_update(test_user):
    """测试用户资料更新"""
    # 登录获取令牌
    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test_auth_user",
            "password": "secret"
        }
    )
    access_token = login_response.json()["access_token"]
    
    # 更新用户资料
    response = client.put(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "username": "updated_username",
            "email": "updated@example.com"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "updated_username"
    assert data["email"] == "updated@example.com"

def test_rate_limiting():
    """测试速率限制"""
    # 连续发送多个登录请求
    for _ in range(6):  # 假设限制为每分钟5次
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": "test_user",
                "password": "wrong_password"
            }
        )
    
    # 第6次请求应该被限制
    assert response.status_code == 429 