from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.models.restaurant import Restaurant
from app.core.config import settings
from app.core.database import Base

def seed_restaurants():
    # 创建数据库引擎
    engine = create_engine(settings.DATABASE_URL)
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    # 创建会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # 清除现有数据
    db.query(Restaurant).delete()
    
    # 测试数据
    restaurants = [
        {
            'name': '海底捞火锅',
            'cuisine_types': ['火锅'],
            'price_range': '$$',
            'latitude': 31.2304,
            'longitude': 121.4737,
            'address': '上海市浦东新区陆家嘴环路168号',
            'image_url': 'https://example.com/haidilao.jpg',
            'rating': 4.8
        },
        {
            'name': '必胜客',
            'cuisine_types': ['西餐'],
            'price_range': '$$',
            'latitude': 31.2305,
            'longitude': 121.4738,
            'address': '上海市浦东新区陆家嘴环路169号',
            'image_url': 'https://example.com/pizzahut.jpg',
            'rating': 4.5
        },
        {
            'name': '小杨生煎',
            'cuisine_types': ['小吃'],
            'price_range': '$',
            'latitude': 31.2306,
            'longitude': 121.4739,
            'address': '上海市浦东新区陆家嘴环路170号',
            'image_url': 'https://example.com/xiaoyang.jpg',
            'rating': 4.6
        },
        {
            'name': '鼎泰丰',
            'cuisine_types': ['小吃'],
            'price_range': '$$$',
            'latitude': 31.2307,
            'longitude': 121.4740,
            'address': '上海市浦东新区陆家嘴环路171号',
            'image_url': 'https://example.com/dintaifung.jpg',
            'rating': 4.7
        },
        {
            'name': '外婆家',
            'cuisine_types': ['川菜'],
            'price_range': '$$',
            'latitude': 31.2308,
            'longitude': 121.4741,
            'address': '上海市浦东新区陆家嘴环路172号',
            'image_url': 'https://example.com/waipojia.jpg',
            'rating': 4.4
        },
        {
            'name': '大董烤鸭',
            'cuisine_types': ['粤菜'],
            'price_range': '$$$',
            'latitude': 31.2309,
            'longitude': 121.4742,
            'address': '上海市浦东新区陆家嘴环路173号',
            'image_url': 'https://example.com/dadong.jpg',
            'rating': 4.9
        },
        {
            'name': '味千拉面',
            'cuisine_types': ['日料'],
            'price_range': '$',
            'latitude': 31.2310,
            'longitude': 121.4743,
            'address': '上海市浦东新区陆家嘴环路174号',
            'image_url': 'https://example.com/ajisen.jpg',
            'rating': 4.3
        },
        {
            'name': '肯德基',
            'cuisine_types': ['快餐'],
            'price_range': '$',
            'latitude': 31.2311,
            'longitude': 121.4744,
            'address': '上海市浦东新区陆家嘴环路175号',
            'image_url': 'https://example.com/kfc.jpg',
            'rating': 4.2
        },
        {
            'name': '麦当劳',
            'cuisine_types': ['快餐'],
            'price_range': '$',
            'latitude': 31.2312,
            'longitude': 121.4745,
            'address': '上海市浦东新区陆家嘴环路176号',
            'image_url': 'https://example.com/mcdonalds.jpg',
            'rating': 4.1
        },
        {
            'name': '星巴克',
            'cuisine_types': ['咖啡'],
            'price_range': '$',
            'latitude': 31.2313,
            'longitude': 121.4746,
            'address': '上海市浦东新区陆家嘴环路177号',
            'image_url': 'https://example.com/starbucks.jpg',
            'rating': 4.5
        }
    ]
    
    # 添加数据
    added_count = 0
    for restaurant_data in restaurants:
        restaurant = Restaurant(**restaurant_data)
        db.add(restaurant)
        added_count += 1
    
    # 提交事务
    try:
        db.commit()
        print(f'成功添加 {added_count} 条测试数据！')
    except Exception as e:
        db.rollback()
        print(f'添加测试数据时出错: {e}')
    finally:
        db.close()

if __name__ == '__main__':
    seed_restaurants()