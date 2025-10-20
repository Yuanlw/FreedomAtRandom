from celery import Celery
from app.core.config import settings
from app.models.restaurant import Restaurant
from app.models.history import History
from app.models.user import User
from app import get_db
from datetime import datetime, timedelta
from sqlalchemy import func

# 创建Celery实例
celery = Celery(
    'freedom',
    broker=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}',
    backend=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}'
)

@celery.task
def update_restaurant_stats():
    """更新餐厅统计数据"""
    db = next(get_db())
    try:
        # 更新月访问量
        month_ago = datetime.utcnow() - timedelta(days=30)
        restaurants = db.query(Restaurant).all()
        
        for restaurant in restaurants:
            monthly_visits = db.query(History).filter(
                History.restaurant_id == restaurant.id,
                History.created_at >= month_ago
            ).count()
            
            restaurant.monthly_visits = monthly_visits
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

@celery.task
def update_popularity_scores():
    """更新餐厅流行度分数"""
    db = next(get_db())
    try:
        restaurants = db.query(Restaurant).all()
        
        for restaurant in restaurants:
            # 计算综合得分
            score = (
                restaurant.rating * 0.4 +  # 评分权重
                (restaurant.monthly_visits / 100) * 0.3 +  # 访问量权重
                (restaurant.favorite_count / 50) * 0.2 +  # 收藏数权重
                (restaurant.recommendation_count / 100) * 0.1  # 推荐次数权重
            )
            
            restaurant.popularity_score = min(score, 5.0)  # 限制最高分为5
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

@celery.task
def analyze_user_preferences(user_id: int):
    """分析用户偏好"""
    db = next(get_db())
    try:
        # 获取用户历史记录
        history = db.query(History).filter(
            History.user_id == user_id,
            History.created_at >= datetime.utcnow() - timedelta(days=90)  # 最近90天
        ).all()
        
        # 分析偏好
        cuisine_counts = {}
        price_ranges = []
        visit_times = []
        
        for record in history:
            # 统计菜系偏好
            if record.restaurant.cuisine_types:
                for cuisine in record.restaurant.cuisine_types:
                    cuisine_counts[cuisine] = cuisine_counts.get(cuisine, 0) + 1
            
            # 记录价格区间
            if record.restaurant.price_range:
                price_ranges.append(record.restaurant.price_range)
            
            # 记录访问时间
            if record.created_at:
                visit_times.append(record.created_at.hour)
        
        # 更新用户偏好
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            # 更新最常访问的菜系
            sorted_cuisines = sorted(
                cuisine_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )
            user.preferences['favorite_cuisines'] = [c[0] for c in sorted_cuisines[:5]]
            
            # 更新价格偏好
            if price_ranges:
                user.preferences['preferred_price_range'] = max(
                    set(price_ranges),
                    key=price_ranges.count
                )
            
            # 更新时间偏好
            if visit_times:
                user.preferences['preferred_hours'] = [
                    h for h in range(24)
                    if visit_times.count(h) > len(visit_times) * 0.1
                ]
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

@celery.task
def cleanup_old_history():
    """清理旧的历史记录"""
    db = next(get_db())
    try:
        # 删除180天前的历史记录
        cutoff_date = datetime.utcnow() - timedelta(days=180)
        db.query(History).filter(History.created_at < cutoff_date).delete()
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

# 设置定时任务
celery.conf.beat_schedule = {
    'update-restaurant-stats': {
        'task': 'app.core.tasks.update_restaurant_stats',
        'schedule': timedelta(hours=1),
    },
    'update-popularity-scores': {
        'task': 'app.core.tasks.update_popularity_scores',
        'schedule': timedelta(hours=6),
    },
    'cleanup-old-history': {
        'task': 'app.core.tasks.cleanup_old_history',
        'schedule': timedelta(days=1),
    },
} 