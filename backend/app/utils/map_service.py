import requests
from typing import List, Dict, Optional
from app.core.config import settings

class TencentMapService:
    def __init__(self):
        self.api_key = settings.TENCENT_MAP_KEY
        self.base_url = "https://apis.map.qq.com/ws"
    
    def search_places(
        self,
        keyword: str,
        latitude: float,
        longitude: float,
        radius: int = 2000,
        page_size: int = 20,
        page_index: int = 1
    ) -> List[Dict]:
        """
        搜索地点
        :param keyword: 搜索关键词
        :param latitude: 纬度
        :param longitude: 经度
        :param radius: 搜索半径，单位米
        :param page_size: 每页数量
        :param page_index: 页码
        :return: 地点列表
        """
        url = f"{self.base_url}/place/v1/search"
        params = {
            "keyword": keyword,
            "boundary": f"nearby({latitude},{longitude},{radius})",
            "page_size": page_size,
            "page_index": page_index,
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            if data["status"] == 0:
                return data["data"]
            else:
                raise Exception(f"Tencent Map API error: {data['message']}")
        except Exception as e:
            raise Exception(f"Failed to search places: {str(e)}")
    
    def get_place_detail(self, place_id: str) -> Optional[Dict]:
        """
        获取地点详情
        :param place_id: 地点ID
        :return: 地点详情
        """
        url = f"{self.base_url}/place/v1/detail"
        params = {
            "place_id": place_id,
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            if data["status"] == 0:
                return data["result"]
            else:
                raise Exception(f"Tencent Map API error: {data['message']}")
        except Exception as e:
            raise Exception(f"Failed to get place detail: {str(e)}")
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[Dict]:
        """
        逆地址解析
        :param latitude: 纬度
        :param longitude: 经度
        :return: 地址信息
        """
        url = f"{self.base_url}/geocoder/v1"
        params = {
            "location": f"{latitude},{longitude}",
            "key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            if data["status"] == 0:
                return data["result"]
            else:
                raise Exception(f"Tencent Map API error: {data['message']}")
        except Exception as e:
            raise Exception(f"Failed to reverse geocode: {str(e)}")

# 创建地图服务实例
map_service = TencentMapService() 