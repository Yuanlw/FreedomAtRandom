import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.restaurant import Restaurant
from app.models.user import User
from app.models.preference import Preference
from sqlalchemy.orm import Session
import json

client = TestClient(app)

@pytest.fixture
def test_data(db_session: Session):
    """创建测试数据"""
    # 创建测试用户
    user = User(
        username="integration_test_user",
        email="integration@example.com",
        hashed_password="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    
    # 创建测试餐厅
    restaurants = []
    for i in range(5):
        restaurant = Restaurant(
            name=f"Integration Test Restaurant {i}",
            address=f"Test Address {i}",
            latitude=39.9042 + i * 0.001,
            longitude=116.4074 + i * 0.001,
            cuisine_types=["中餐", "火锅"],
            price_range="$$",
            rating=4.5,
            operating_hours={
                "monday": {"open": "09:00", "close": "22:00"},
                "tuesday": {"open": "09:00", "close": "22:00"},
                "wednesday": {"open": "09:00", "close": "22:00"},
                "thursday": {"open": "09:00", "close": "22:00"},
                "friday": {"open": "09:00", "close": "22:00"},
                "saturday": {"open": "10:00", "close": "23:00"},
                "sunday": {"open": "10:00", "close": "23:00"}
            },
            tags=["火锅", "烧烤"]
        )
        db_session.add(restaurant)
        restaurants.append(restaurant)
    
    db_session.commit()
    return user, restaurants

def test_location_weather_integration(test_data):
    """测试位置和天气信息集成"""
    user, _ = test_data
    
    # 模拟前端位置请求
    location_response = client.post(
        "/api/v1/location",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert location_response.status_code == 200
    location_data = location_response.json()
    assert "address" in location_data
    
    # 模拟前端天气请求
    weather_response = client.post(
        "/api/v1/weather",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert weather_response.status_code == 200
    weather_data = weather_response.json()
    assert "temperature" in weather_data
    assert "weather" in weather_data

def test_recommendation_integration(test_data):
    """测试推荐系统集成"""
    user, _ = test_data
    
    # 模拟前端推荐请求
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert all("name" in restaurant for restaurant in data)
    assert all("address" in restaurant for restaurant in data)
    assert all("rating" in restaurant for restaurant in data)

def test_preference_integration(test_data):
    """测试用户偏好集成"""
    user, _ = test_data
    
    # 模拟前端偏好设置
    preference_response = client.post(
        f"/api/v1/users/{user.id}/preferences",
        json={
            "cuisine_type": "火锅",
            "weight": 1.0,
            "enabled": True
        }
    )
    assert preference_response.status_code == 200
    
    # 验证偏好是否影响推荐
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert any("火锅" in restaurant["cuisine_types"] for restaurant in data)

def test_error_handling_integration(test_data):
    """测试错误处理集成"""
    user, _ = test_data
    
    # 测试无效的用户ID
    response = client.post(
        "/api/v1/recommendations/999999",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 404
    
    # 测试无效的位置数据
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 999.0,  # 无效的纬度
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 400
    
    # 测试无效的时间格式
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "invalid_time"  # 无效的时间格式
        }
    )
    assert response.status_code == 400 