import pytest
from app import create_app, db
from app.models.user import User
from app.models.history import History
from app.models.preference import Preference, Dislike
from datetime import datetime
from sqlalchemy.exc import IntegrityError

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:pg1234@localhost:5432/freedom_test'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

def test_user_creation(app):
    """测试用户创建"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.username == 'test_user'
        assert user.email == 'test@example.com'

def test_preference_creation(app):
    """测试偏好创建"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        pref = Preference(
            user_id=user.id,
            name='spicy food',
            weight=4,
            description='Love spicy food'
        )
        db.session.add(pref)
        db.session.commit()
        
        assert pref.id is not None
        assert pref.name == 'spicy food'
        assert pref.weight == 4

def test_dislike_creation(app):
    """测试不喜欢创建"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        dislike = Dislike(
            user_id=user.id,
            name='seafood',
            weight=5,
            description='Allergic to seafood'
        )
        db.session.add(dislike)
        db.session.commit()
        
        assert dislike.id is not None
        assert dislike.name == 'seafood'
        assert dislike.weight == 5

def test_history_creation(app):
    """测试历史记录创建"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        history = History(
            user_id=user.id,
            restaurant_name='Test Restaurant',
            decision_type='single',
            price=100,
            distance=1.5,
            rating=4.5,
            score=0.85
        )
        db.session.add(history)
        db.session.commit()
        
        assert history.id is not None
        assert history.restaurant_name == 'Test Restaurant'
        assert history.decision_type == 'single'

def test_history_preference_relationship(app):
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password',
            created_at=datetime.utcnow()
        )
        db.session.add(user)
        db.session.commit()
        
        preference = Preference(
            user_id=user.id,
            name='spicy',
            weight=5,
            enabled=True
        )
        db.session.add(preference)
        db.session.commit()
        
        history = History(
            user_id=user.id,
            restaurant_name='Test Restaurant',
            decision_time=datetime.utcnow(),
            decision_type='single'
        )
        db.session.add(history)
        db.session.commit()
        
        history.matched_preferences.append(preference)
        db.session.commit()
        
        assert len(history.matched_preferences) == 1
        assert history.matched_preferences[0].name == 'spicy'

def test_preference_update(app):
    """测试偏好更新"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        pref = Preference(
            user_id=user.id,
            name='spicy food',
            weight=3
        )
        db.session.add(pref)
        db.session.commit()
        
        # 更新偏好
        pref.weight = 4
        pref.description = 'Really love spicy food'
        pref.enabled = True
        db.session.commit()
        
        updated_pref = Preference.query.get(pref.id)
        assert updated_pref.weight == 4
        assert updated_pref.description == 'Really love spicy food'
        assert updated_pref.enabled

def test_dislike_update(app):
    """测试不喜欢更新"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        dislike = Dislike(
            user_id=user.id,
            name='seafood',
            weight=3
        )
        db.session.add(dislike)
        db.session.commit()
        
        # 更新不喜欢
        dislike.weight = 5
        dislike.description = 'Severe allergy to seafood'
        dislike.enabled = True
        db.session.commit()
        
        updated_dislike = Dislike.query.get(dislike.id)
        assert updated_dislike.weight == 5
        assert updated_dislike.description == 'Severe allergy to seafood'
        assert updated_dislike.enabled

def test_user_preferences_relationship(app):
    """测试用户和偏好的关系"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        pref1 = Preference(user_id=user.id, name='spicy', weight=4)
        pref2 = Preference(user_id=user.id, name='sour', weight=3)
        db.session.add_all([pref1, pref2])
        db.session.commit()
        
        assert len(user.preferences) == 2
        assert any(p.name == 'spicy' for p in user.preferences)
        assert any(p.name == 'sour' for p in user.preferences)

def test_user_dislikes_relationship(app):
    """测试用户和不喜欢的关系"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        dislike1 = Dislike(user_id=user.id, name='seafood', weight=5)
        dislike2 = Dislike(user_id=user.id, name='spicy', weight=4)
        db.session.add_all([dislike1, dislike2])
        db.session.commit()
        
        assert len(user.dislikes) == 2
        assert any(d.name == 'seafood' for d in user.dislikes)
        assert any(d.name == 'spicy' for d in user.dislikes)

def test_preference_validation(app):
    """测试偏好验证"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        # 测试有效权重
        pref = Preference(user_id=user.id, name='test', weight=3)
        db.session.add(pref)
        db.session.commit()
        assert pref.id is not None
        
        # 测试权重范围 - 太大
        with pytest.raises(ValueError, match="Weight must be between 1 and 5"):
            Preference(user_id=user.id, name='test', weight=6)
        
        # 测试权重范围 - 太小
        with pytest.raises(ValueError, match="Weight must be between 1 and 5"):
            Preference(user_id=user.id, name='test', weight=0)
        
        # 测试名称不能为空
        with pytest.raises(IntegrityError):
            pref = Preference(user_id=user.id, weight=3)
            db.session.add(pref)
            db.session.commit()

def test_dislike_validation(app):
    """测试不喜欢验证"""
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        # 测试有效权重
        dislike = Dislike(user_id=user.id, name='test', weight=3)
        db.session.add(dislike)
        db.session.commit()
        assert dislike.id is not None
        
        # 测试权重范围 - 太大
        with pytest.raises(ValueError, match="Weight must be between 1 and 5"):
            Dislike(user_id=user.id, name='test', weight=6)
        
        # 测试权重范围 - 太小
        with pytest.raises(ValueError, match="Weight must be between 1 and 5"):
            Dislike(user_id=user.id, name='test', weight=0)
        
        # 测试名称不能为空
        with pytest.raises(IntegrityError):
            dislike = Dislike(user_id=user.id, weight=3)
            db.session.add(dislike)
            db.session.commit()

def test_cascade_delete(app):
    """测试级联删除"""
    with app.app_context():
        # 创建用户
        user = User(
            username='test_user4',
            email='test4@example.com',
            password_hash='hashed_password'
        )
        db.session.add(user)
        db.session.commit()
        
        # 创建偏好和不喜欢
        pref = Preference(user_id=user.id, name='spicy', weight=3)
        dislike = Dislike(user_id=user.id, name='sweet', weight=4)
        db.session.add_all([pref, dislike])
        db.session.commit()
        
        # 创建历史记录
        history = History(
            user_id=user.id,
            restaurant_name='Test Restaurant',
            decision_type='single'
        )
        history.matched_preferences.append(pref)
        db.session.add(history)
        db.session.commit()
        
        # 删除用户
        db.session.delete(user)
        db.session.commit()
        
        # 验证关联记录是否被删除
        assert Preference.query.filter_by(user_id=user.id).count() == 0
        assert Dislike.query.filter_by(user_id=user.id).count() == 0
        assert History.query.filter_by(user_id=user.id).count() == 0

def test_preference_weight_validation(app):
    with app.app_context():
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashedpassword'
        )
        db.session.add(user)
        db.session.commit()

        # Test valid weight
        pref = Preference(user_id=user.id, name='TestPref', weight=3)
        db.session.add(pref)
        db.session.commit()
        assert pref.id is not None

        # Test invalid weights
        with pytest.raises(ValueError):
            Preference(user_id=user.id, name='InvalidPref', weight=0)
        
        with pytest.raises(ValueError):
            Preference(user_id=user.id, name='InvalidPref', weight=6)

def test_dislike_weight_validation(app):
    with app.app_context():
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashedpassword'
        )
        db.session.add(user)
        db.session.commit()

        # Test valid weight
        dislike = Dislike(user_id=user.id, name='TestDislike', weight=3)
        db.session.add(dislike)
        db.session.commit()
        assert dislike.id is not None

        # Test invalid weights
        with pytest.raises(ValueError):
            Dislike(user_id=user.id, name='InvalidDislike', weight=0)
        
        with pytest.raises(ValueError):
            Dislike(user_id=user.id, name='InvalidDislike', weight=6)

def test_preference_required_fields(app):
    with app.app_context():
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashedpassword'
        )
        db.session.add(user)
        db.session.commit()

        # Test missing name
        with pytest.raises(IntegrityError):
            pref = Preference(user_id=user.id, weight=3)
            db.session.add(pref)
            db.session.commit()
        db.session.rollback()

        # Test missing weight
        with pytest.raises(IntegrityError):
            pref = Preference(user_id=user.id, name='TestPref')
            db.session.add(pref)
            db.session.commit()
        db.session.rollback()

def test_dislike_required_fields(app):
    with app.app_context():
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashedpassword'
        )
        db.session.add(user)
        db.session.commit()

        # Test missing name
        with pytest.raises(IntegrityError):
            dislike = Dislike(user_id=user.id, weight=3)
            db.session.add(dislike)
            db.session.commit()
        db.session.rollback()

        # Test missing weight
        with pytest.raises(IntegrityError):
            dislike = Dislike(user_id=user.id, name='TestDislike')
            db.session.add(dislike)
            db.session.commit()
        db.session.rollback() 