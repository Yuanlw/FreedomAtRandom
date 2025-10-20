import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.models import user, restaurant, preference
from fastapi.testclient import TestClient
from app.main import app
from test_config import test_settings
from app.models.restaurant import Restaurant
from app.models.user import User
from app.models.preference import Preference, Dislike

# 设置测试环境变量
os.environ["TESTING"] = "True"

# 创建测试数据库引擎
engine = create_engine(
    test_settings.DATABASE_URL,
    pool_pre_ping=True,  # 添加连接检查
    pool_size=5,  # 连接池大小
    max_overflow=10,  # 最大溢出连接数
    echo=test_settings.DEBUG  # 在调试模式下显示SQL语句
)

# 创建测试会话工厂
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def db():
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    yield
    # 删除所有表
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session(db):
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides = {}

@pytest.fixture
def test_user(db_session):
    """创建测试用户"""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def test_restaurant(db_session):
    """创建测试餐厅"""
    restaurant = Restaurant(
        name="测试餐厅",
        address="测试地址",
        latitude=39.9042,
        longitude=116.4074,
        cuisine_types=["中餐", "川菜"],
        price_range="中等",
        rating=4.5,
        operating_hours={
            "weekday": {
                "open": "09:00",
                "close": "22:00"
            },
            "weekend": {
                "open": "10:00",
                "close": "23:00"
            }
        },
        seating_capacity=50
    )
    db_session.add(restaurant)
    db_session.commit()
    return restaurant

@pytest.fixture
def test_preference(db_session, test_user):
    """创建测试偏好"""
    preference = Preference(
        user_id=test_user.id,
        cuisine_type="中餐",
        weight=1.0
    )
    db_session.add(preference)
    db_session.commit()
    return preference

@pytest.fixture
def test_dislike(db_session, test_user):
    """创建测试不喜欢项"""
    dislike = Dislike(
        user_id=test_user.id,
        cuisine_type="日料"
    )
    db_session.add(dislike)
    db_session.commit()
    return dislike 