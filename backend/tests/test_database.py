import pytest
from sqlalchemy import text
from app.database import engine, Base, init_db
from app.models import user, restaurant, preference

def test_database_connection():
    """测试数据库连接"""
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        assert result.scalar() == 1

def test_database_tables():
    """测试数据库表创建"""
    init_db()
    with engine.connect() as connection:
        # 检查用户表
        result = connection.execute(text("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'users')"))
        assert result.scalar() is True
        
        # 检查餐厅表
        result = connection.execute(text("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'restaurants')"))
        assert result.scalar() is True
        
        # 检查偏好表
        result = connection.execute(text("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'preferences')"))
        assert result.scalar() is True

def test_database_constraints():
    """测试数据库约束"""
    with engine.connect() as connection:
        # 测试用户表唯一约束
        connection.execute(text("""
            INSERT INTO users (username, email, hashed_password) 
            VALUES ('test_user', 'test@example.com', 'hashed_password')
        """))
        
        # 尝试插入重复用户名
        with pytest.raises(Exception):
            connection.execute(text("""
                INSERT INTO users (username, email, hashed_password) 
                VALUES ('test_user', 'test2@example.com', 'hashed_password')
            """))
        
        # 回滚测试数据
        connection.execute(text("DELETE FROM users WHERE username = 'test_user'"))

def test_database_indexes():
    """测试数据库索引"""
    with engine.connect() as connection:
        # 检查用户表索引
        result = connection.execute(text("""
            SELECT indexname 
            FROM pg_indexes 
            WHERE tablename = 'users' 
            AND indexname LIKE '%username%'
        """))
        assert result.scalar() is not None
        
        # 检查餐厅表索引
        result = connection.execute(text("""
            SELECT indexname 
            FROM pg_indexes 
            WHERE tablename = 'restaurants' 
            AND indexname LIKE '%location%'
        """))
        assert result.scalar() is not None

def test_database_performance():
    """测试数据库性能"""
    with engine.connect() as connection:
        # 测试查询性能
        import time
        start_time = time.time()
        
        # 执行复杂查询
        connection.execute(text("""
            SELECT r.*, u.username 
            FROM restaurants r 
            JOIN users u ON r.owner_id = u.id 
            WHERE r.rating > 4.0 
            LIMIT 100
        """))
        
        end_time = time.time()
        assert end_time - start_time < 1.0  # 查询应该在1秒内完成 