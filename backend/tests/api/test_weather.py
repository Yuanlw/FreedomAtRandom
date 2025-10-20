import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch
import httpx

client = TestClient(app)

class TestWeatherAPI:
    @patch('httpx.AsyncClient.get')
    async def test_get_current_weather(self, mock_get, db, test_user, test_token):
        """测试获取当前天气"""
        # 模拟API响应
        mock_get.return_value = httpx.Response(
            200,
            json={
                "status": "1",
                "lives": [{
                    "temperature": "20",
                    "weather": "晴",
                    "humidity": "60",
                    "wind_direction": "东风",
                    "wind_power": "3级",
                    "report_time": "2024-01-01 12:00:00"
                }]
            }
        )
        
        response = client.get(
            "/api/v1/weather/current",
            headers={"Authorization": f"Bearer {test_token}"},
            params={
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["temperature"] == "20"
        assert data["weather"] == "晴"
        assert data["humidity"] == "60"

    @patch('httpx.AsyncClient.get')
    async def test_get_weather_recommendation_weight(self, mock_get, db, test_user, test_token):
        """测试获取天气推荐权重"""
        # 模拟API响应
        mock_get.return_value = httpx.Response(
            200,
            json={
                "status": "1",
                "lives": [{
                    "temperature": "15",
                    "weather": "雨",
                    "humidity": "80",
                    "wind_direction": "东风",
                    "wind_power": "3级",
                    "report_time": "2024-01-01 12:00:00"
                }]
            }
        )
        
        response = client.get(
            "/api/v1/weather/recommendation-weight",
            headers={"Authorization": f"Bearer {test_token}"},
            params={
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "weather" in data
        assert "temperature" in data
        assert "weights" in data
        assert "indoor" in data["weights"]
        assert "outdoor" in data["weights"]
        
        # 验证雨天权重
        assert data["weights"]["indoor"] > data["weights"]["outdoor"]

    @patch('httpx.AsyncClient.get')
    async def test_get_weather_error_handling(self, mock_get, db, test_user, test_token):
        """测试天气API错误处理"""
        # 模拟API错误
        mock_get.return_value = httpx.Response(
            500,
            json={"status": "0", "info": "API错误"}
        )
        
        response = client.get(
            "/api/v1/weather/current",
            headers={"Authorization": f"Bearer {test_token}"},
            params={
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        )
        
        assert response.status_code == 500
        assert "API错误" in response.json()["detail"]

    @patch('httpx.AsyncClient.get')
    async def test_get_weather_with_invalid_coordinates(self, mock_get, db, test_user, test_token):
        """测试无效坐标的天气请求"""
        response = client.get(
            "/api/v1/weather/current",
            headers={"Authorization": f"Bearer {test_token}"},
            params={
                "latitude": 999,
                "longitude": 999
            }
        )
        
        assert response.status_code == 400
        assert "Invalid coordinates" in response.json()["detail"] 