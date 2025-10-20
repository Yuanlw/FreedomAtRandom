import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch
import httpx

client = TestClient(app)

class TestMapAPI:
    @patch('httpx.AsyncClient.get')
    async def test_reverse_geocoding(self, mock_get, db, test_user, test_token):
        """测试逆地理编码"""
        # 模拟API响应
        mock_get.return_value = httpx.Response(
            200,
            json={
                "status": "1",
                "regeocode": {
                    "formatted_address": "北京市朝阳区",
                    "addressComponent": {
                        "province": "北京市",
                        "city": "北京市",
                        "district": "朝阳区",
                        "township": "望京街道"
                    }
                }
            }
        )
        
        response = client.post(
            "/api/v1/map/reverse-geocoding",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["address"] == "北京市朝阳区"
        assert data["province"] == "北京市"
        assert data["city"] == "北京市"
        assert data["district"] == "朝阳区"

    @patch('httpx.AsyncClient.get')
    async def test_search_poi(self, mock_get, db, test_user, test_token):
        """测试搜索POI"""
        # 模拟API响应
        mock_get.return_value = httpx.Response(
            200,
            json={
                "status": "1",
                "pois": [{
                    "id": "123",
                    "name": "测试餐厅",
                    "address": "测试地址",
                    "location": "116.4074,39.9042",
                    "tel": "1234567890",
                    "type": "餐饮服务"
                }]
            }
        )
        
        response = client.post(
            "/api/v1/map/search-poi",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "keyword": "餐厅",
                "latitude": 39.9042,
                "longitude": 116.4074,
                "radius": 1000
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "pois" in data
        assert len(data["pois"]) > 0
        assert data["pois"][0]["name"] == "测试餐厅"
        assert data["pois"][0]["address"] == "测试地址"

    @patch('httpx.AsyncClient.get')
    async def test_calculate_distance(self, mock_get, db, test_user, test_token):
        """测试计算距离"""
        # 模拟API响应
        mock_get.return_value = httpx.Response(
            200,
            json={
                "status": "1",
                "result": {
                    "distance": 1000,
                    "duration": 300
                }
            }
        )
        
        response = client.post(
            "/api/v1/map/distance",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "from_latitude": 39.9042,
                "from_longitude": 116.4074,
                "to_latitude": 39.9142,
                "to_longitude": 116.4174
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["distance"] == 1000
        assert data["duration"] == 300

    @patch('httpx.AsyncClient.get')
    async def test_map_error_handling(self, mock_get, db, test_user, test_token):
        """测试地图API错误处理"""
        # 模拟API错误
        mock_get.return_value = httpx.Response(
            500,
            json={"status": "0", "info": "API错误"}
        )
        
        response = client.post(
            "/api/v1/map/reverse-geocoding",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        )
        
        assert response.status_code == 500
        assert "API错误" in response.json()["detail"]

    @patch('httpx.AsyncClient.get')
    async def test_map_with_invalid_coordinates(self, mock_get, db, test_user, test_token):
        """测试无效坐标的地图请求"""
        response = client.post(
            "/api/v1/map/reverse-geocoding",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 999,
                "longitude": 999
            }
        )
        
        assert response.status_code == 400
        assert "Invalid coordinates" in response.json()["detail"] 