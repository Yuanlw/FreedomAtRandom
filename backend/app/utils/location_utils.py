from math import radians, sin, cos, sqrt, atan2

class LocationUtils:
    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        使用 Haversine 公式计算两点之间的距离（单位：公里）
        """
        R = 6371  # 地球半径（公里）
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = R * c
        
        return distance
    
    @staticmethod
    def parse_address(address_str: str) -> dict:
        """
        解析地址字符串，提取城市、区域等信息
        """
        # 这里是一个简化的实现，实际应用中可能需要更复杂的解析逻辑
        parts = address_str.split(",")
        result = {
            "city": parts[0].strip() if len(parts) > 0 else "",
            "district": parts[1].strip() if len(parts) > 1 else "",
            "address": address_str
        }
        return result
    
    @staticmethod
    def format_coordinates(latitude: float, longitude: float) -> str:
        """
        格式化坐标为字符串
        """
        return f"{latitude:.6f},{longitude:.6f}" 