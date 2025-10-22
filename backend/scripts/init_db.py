#!/usr/bin/env python3
"""
数据库初始化脚本
用于创建表结构和填充示例数据
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.models import Base
from app.models.restaurant import Restaurant
from app.core.config import settings
from datetime import datetime

def init_database():
    """初始化数据库"""
    # 创建数据库引擎
    engine = create_engine(settings.DATABASE_URL)
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("数据库表结构创建完成")
    
    # 创建会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # 检查是否已有数据
    restaurant_count = db.query(Restaurant).count()
    if restaurant_count > 0:
        print(f"数据库中已有 {restaurant_count} 条餐厅数据，跳过示例数据填充")
        db.close()
        return
    
    # 创建示例餐厅数据
    sample_restaurants = [
        {
            "name": "四川饭店",
            "address": "北京市朝阳区某某街道1号",
            "latitude": 39.9042,
            "longitude": 116.4074,
            "cuisine_types": ["川菜", "中餐"],
            "price_range": "$$",
            "rating": 4.5,
            "review_count": 128,
            "image_url": "https://example.com/sichuan_restaurant.jpg",
            "phone": "010-12345678",
            "website": "https://sichuan.example.com",
            "operating_hours": {
                "monday": {"open": "11:00", "close": "22:00"},
                "tuesday": {"open": "11:00", "close": "22:00"},
                "wednesday": {"open": "11:00", "close": "22:00"},
                "thursday": {"open": "11:00", "close": "22:00"},
                "friday": {"open": "11:00", "close": "23:00"},
                "saturday": {"open": "10:00", "close": "23:00"},
                "sunday": {"open": "10:00", "close": "22:00"}
            },
            "seating_capacity": 100,
            "has_indoor_seating": True,
            "has_outdoor_seating": True,
            "popularity_score": 0.85,
            "tags": ["辣味", "家庭聚餐", "商务宴请"],
            "facilities": {
                "wifi": True,
                "parking": True,
                "private_rooms": True
            }
        },
        {
            "name": "意大利餐厅",
            "address": "北京市海淀区某某街道2号",
            "latitude": 39.9142,
            "longitude": 116.4174,
            "cuisine_types": ["意大利菜", "西餐"],
            "price_range": "$$$",
            "rating": 4.7,
            "review_count": 96,
            "image_url": "https://example.com/italian_restaurant.jpg",
            "phone": "010-87654321",
            "website": "https://italian.example.com",
            "operating_hours": {
                "monday": {"open": "11:30", "close": "22:30"},
                "tuesday": {"open": "11:30", "close": "22:30"},
                "wednesday": {"open": "11:30", "close": "22:30"},
                "thursday": {"open": "11:30", "close": "22:30"},
                "friday": {"open": "11:30", "close": "23:30"},
                "saturday": {"open": "17:00", "close": "23:30"},
                "sunday": {"open": "17:00", "close": "22:30"}
            },
            "seating_capacity": 80,
            "has_indoor_seating": True,
            "has_outdoor_seating": False,
            "popularity_score": 0.78,
            "tags": ["浪漫", "情侣约会", "高品质"],
            "facilities": {
                "wifi": True,
                "parking": False,
                "private_rooms": False
            }
        },
        {
            "name": "日式料理",
            "address": "北京市东城区某某街道3号",
            "latitude": 39.8942,
            "longitude": 116.3974,
            "cuisine_types": ["日本料理", "寿司"],
            "price_range": "$$$",
            "rating": 4.6,
            "review_count": 142,
            "image_url": "https://example.com/japanese_restaurant.jpg",
            "phone": "010-13579246",
            "website": "https://japanese.example.com",
            "operating_hours": {
                "monday": {"open": "11:00", "close": "21:00"},
                "tuesday": {"open": "11:00", "close": "21:00"},
                "wednesday": {"open": "11:00", "close": "21:00"},
                "thursday": {"open": "11:00", "close": "21:00"},
                "friday": {"open": "11:00", "close": "22:00"},
                "saturday": {"open": "11:00", "close": "22:00"},
                "sunday": {"open": "11:00", "close": "21:00"}
            },
            "seating_capacity": 60,
            "has_indoor_seating": True,
            "has_outdoor_seating": False,
            "popularity_score": 0.82,
            "tags": ["新鲜", "高端", "商务宴请"],
            "facilities": {
                "wifi": True,
                "parking": True,
                "private_rooms": True
            }
        }
    ]
    
    # 插入示例数据
    for restaurant_data in sample_restaurants:
        restaurant = Restaurant(**restaurant_data)
        db.add(restaurant)
    
    try:
        db.commit()
        print(f"成功插入 {len(sample_restaurants)} 条示例餐厅数据")
    except Exception as e:
        db.rollback()
        print(f"插入示例数据时出错: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_database()