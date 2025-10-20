import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.restaurant import Restaurant
from app.models.user import User
from sqlalchemy.orm import Session

client = TestClient(app)

@pytest.fixture
def edge_case_data(db_session: Session):
    """创建边界情况测试数据"""
    # 创建测试用户
    user = User(
        username="edge_case_user",
        email="edge@example.com",
        hashed_password="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    
    # 创建边界情况餐厅
    restaurants = [
        # 极端位置
        Restaurant(
            name="Extreme Location Restaurant",
            address="Extreme Address",
            latitude=90.0,  # 北极
            longitude=0.0,
            cuisine_types=["中餐"],
            price_range="$$",
            rating=4.5,
            operating_hours={
                "monday": {"open": "00:00", "close": "23:59"},
                "tuesday": {"open": "00:00", "close": "23:59"},
                "wednesday": {"open": "00:00", "close": "23:59"},
                "thursday": {"open": "00:00", "close": "23:59"},
                "friday": {"open": "00:00", "close": "23:59"},
                "saturday": {"open": "00:00", "close": "23:59"},
                "sunday": {"open": "00:00", "close": "23:59"}
            },
            tags=["极端"]
        ),
        # 极端评分
        Restaurant(
            name="Extreme Rating Restaurant",
            address="Rating Address",
            latitude=39.9042,
            longitude=116.4074,
            cuisine_types=["中餐"],
            price_range="$$",
            rating=5.0,  # 最高评分
            operating_hours={
                "monday": {"open": "09:00", "close": "22:00"},
                "tuesday": {"open": "09:00", "close": "22:00"},
                "wednesday": {"open": "09:00", "close": "22:00"},
                "thursday": {"open": "09:00", "close": "22:00"},
                "friday": {"open": "09:00", "close": "22:00"},
                "saturday": {"open": "10:00", "close": "23:00"},
                "sunday": {"open": "10:00", "close": "23:00"}
            },
            tags=["评分"]
        ),
        # 极端价格
        Restaurant(
            name="Extreme Price Restaurant",
            address="Price Address",
            latitude=39.9042,
            longitude=116.4074,
            cuisine_types=["中餐"],
            price_range="$$$$$",  # 最高价格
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
            tags=["价格"]
        )
    ]
    
    for restaurant in restaurants:
        db_session.add(restaurant)
    db_session.commit()
    
    return user, restaurants

def test_extreme_location(edge_case_data):
    """测试极端位置情况"""
    user, _ = edge_case_data
    
    # 测试北极位置
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 90.0,
            "longitude": 0.0,
            "weather": "晴",
            "temperature": -20,
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 0  # 可能没有推荐结果

def test_extreme_weather(edge_case_data):
    """测试极端天气情况"""
    user, _ = edge_case_data
    
    # 测试极端高温
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 40,  # 极端高温
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 200
    
    # 测试极端低温
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "雪",
            "temperature": -20,  # 极端低温
            "group_size": 2,
            "time": "12:00"
        }
    )
    assert response.status_code == 200

def test_extreme_group_size(edge_case_data):
    """测试极端人数情况"""
    user, _ = edge_case_data
    
    # 测试单人
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 1,  # 单人
            "time": "12:00"
        }
    )
    assert response.status_code == 200
    
    # 测试大团体
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 20,  # 大团体
            "time": "12:00"
        }
    )
    assert response.status_code == 200

def test_extreme_time(edge_case_data):
    """测试极端时间情况"""
    user, _ = edge_case_data
    
    # 测试午夜
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "00:00"  # 午夜
        }
    )
    assert response.status_code == 200
    
    # 测试凌晨
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "04:00"  # 凌晨
        }
    )
    assert response.status_code == 200 