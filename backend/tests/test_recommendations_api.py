import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.restaurant import Restaurant
from app.models.user import User
from app.models.preference import Preference, Dislike
from datetime import datetime, time
import os

# 设置测试环境变量
os.environ["TESTING"] = "True"

client = TestClient(app)

@pytest.fixture
def test_user(db_session):
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def test_restaurant(db_session):
    restaurant = Restaurant(
        name="Test Restaurant",
        address="Test Address",
        latitude=39.9042,
        longitude=116.4074,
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
    db_session.commit()
    db_session.refresh(restaurant)
    return restaurant

@pytest.fixture
def test_preference(db_session, test_user):
    preference = Preference(
        user_id=test_user.id,
        cuisine_type="火锅",
        weight=1.0,
        enabled=True
    )
    db_session.add(preference)
    db_session.commit()
    db_session.refresh(preference)
    return preference

@pytest.fixture
def test_dislike(db_session, test_user):
    dislike = Dislike(
        user_id=test_user.id,
        cuisine_type="烧烤",
        enabled=True
    )
    db_session.add(dislike)
    db_session.commit()
    db_session.refresh(dislike)
    return dislike

def test_get_recommendations_success(client, test_user, test_restaurant, test_preference):
    response = client.post(
        f"/api/v1/recommendations/{test_user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": datetime.now().strftime("%H:%M")
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data[0]["name"] == test_restaurant.name

def test_get_recommendations_user_not_found(client):
    response = client.post(
        "/api/v1/recommendations/999",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": datetime.now().strftime("%H:%M")
        }
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_get_recommendations_with_dislikes(client, test_user, test_restaurant, test_dislike):
    response = client.post(
        f"/api/v1/recommendations/{test_user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": datetime.now().strftime("%H:%M")
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 0  # 因为测试餐厅被标记为不喜欢

def test_get_recommendations_with_weather(client, test_user, test_restaurant, test_preference):
    # 测试晴天
    response = client.post(
        f"/api/v1/recommendations/{test_user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": datetime.now().strftime("%H:%M")
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0

    # 测试雨天
    response = client.post(
        f"/api/v1/recommendations/{test_user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "雨",
            "temperature": 20,
            "group_size": 2,
            "time": datetime.now().strftime("%H:%M")
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0

def test_get_recommendations_with_time(client, test_user, test_restaurant, test_preference):
    # 测试营业时间
    response = client.post(
        f"/api/v1/recommendations/{test_user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "12:00"  # 中午
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0

    # 测试非营业时间
    response = client.post(
        f"/api/v1/recommendations/{test_user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "23:30"  # 深夜
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 0  # 因为餐厅已关门 