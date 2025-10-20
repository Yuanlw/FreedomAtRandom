import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.utils.weather_utils import WeatherUtils
from app.utils.location_utils import LocationUtils
import json

client = TestClient(app)

def test_weather_utils():
    """测试天气工具类"""
    # 测试天气权重计算
    assert WeatherUtils.get_weather_weight("晴") == 1.0
    assert WeatherUtils.get_weather_weight("小雨") == 0.8
    assert WeatherUtils.get_weather_weight("大雨") == 0.5
    assert WeatherUtils.get_weather_weight("未知天气") == 0.7  # 默认权重
    
    # 测试温度权重计算
    assert WeatherUtils.calculate_temperature_weight(20) == 1.0  # 理想温度
    assert WeatherUtils.calculate_temperature_weight(30) == 0.8  # 较热
    assert WeatherUtils.calculate_temperature_weight(10) == 0.8  # 较冷
    assert WeatherUtils.calculate_temperature_weight(35) == 0.5  # 很热
    assert WeatherUtils.calculate_temperature_weight(5) == 0.5  # 很冷
    
    # 测试推荐权重计算
    weights = WeatherUtils.calculate_recommendation_weights("晴", 25)
    assert weights["indoor"] == 0.8
    assert weights["outdoor"] == 1.0
    assert weights["delivery"] == 0.7
    assert weights["hot_food"] == 0.7
    assert weights["cold_food"] == 1.0
    assert weights["soup"] == 0.5

def test_location_utils():
    """测试位置工具类"""
    # 测试距离计算
    beijing = (39.9042, 116.4074)
    shanghai = (31.2304, 121.4737)
    distance = LocationUtils.calculate_distance(beijing[0], beijing[1], shanghai[0], shanghai[1])
    assert abs(distance - 1067) < 10  # 允许10公里误差
    
    # 测试地址解析
    address = LocationUtils.get_address_from_coordinates(39.9042, 116.4074)
    assert "北京" in address
    
    # 测试坐标解析
    coordinates = LocationUtils.get_coordinates_from_address("北京市")
    assert abs(coordinates[0] - 39.9042) < 0.1
    assert abs(coordinates[1] - 116.4074) < 0.1

def test_weather_api():
    """测试天气API"""
    # 测试获取天气信息
    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "temperature" in data
    assert "weather" in data
    assert "humidity" in data
    
    # 测试无效坐标
    response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 999,
            "longitude": 999
        }
    )
    assert response.status_code == 400

def test_location_api():
    """测试位置API"""
    # 测试获取位置信息
    response = client.get(
        "/api/v1/location",
        params={
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "address" in data
    assert "city" in data
    assert "district" in data
    
    # 测试无效坐标
    response = client.get(
        "/api/v1/location",
        params={
            "latitude": 999,
            "longitude": 999
        }
    )
    assert response.status_code == 400

def test_weather_location_integration():
    """测试天气和位置功能的集成"""
    # 获取位置信息
    location_response = client.get(
        "/api/v1/location",
        params={
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert location_response.status_code == 200
    location_data = location_response.json()
    
    # 获取天气信息
    weather_response = client.get(
        "/api/v1/weather",
        params={
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert weather_response.status_code == 200
    weather_data = weather_response.json()
    
    # 验证数据完整性
    assert all(key in location_data for key in ["address", "city", "district"])
    assert all(key in weather_data for key in ["temperature", "weather", "humidity"])
    
    # 验证数据格式
    assert isinstance(location_data["address"], str)
    assert isinstance(weather_data["temperature"], (int, float))
    assert isinstance(weather_data["humidity"], (int, float)) 