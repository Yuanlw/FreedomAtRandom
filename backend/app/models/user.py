from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey, Float, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

# 用户偏好关联表
user_preferences = Table(
    'user_preferences',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('preference_id', Integer, ForeignKey('preferences.id'), primary_key=True),
    extend_existing=True
)

# 用户不喜欢关联表
user_dislikes = Table(
    'user_dislikes',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('dislike_id', Integer, ForeignKey('dislikes.id'), primary_key=True),
    extend_existing=True
)

class User(Base):
    __tablename__ = 'users'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    dietary_restrictions = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # User preferences and restrictions
    preferences = relationship("Preference", secondary=user_preferences, back_populates="users")
    dislikes = relationship("Dislike", secondary=user_dislikes, back_populates="user")
    
    # Location preferences
    preferred_locations = Column(JSON, default=list)
    current_location = Column(JSON, nullable=True)  # {lat: float, lng: float}
    
    # History tracking
    decision_history = relationship("DecisionHistory", back_populates="user")
    
    def __repr__(self):
        return f"<User {self.email}>"

class DecisionHistory(Base):
    __tablename__ = "decision_history"
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    location = Column(JSON)  # {lat: float, lng: float}
    recommendations = Column(JSON)  # List of recommended restaurants
    selected_restaurant = Column(JSON, nullable=True)  # The chosen restaurant
    
    user = relationship("User", back_populates="decision_history")
    
    def __repr__(self):
        return f"<DecisionHistory {self.id} for User {self.user_id}>"

class Preference(Base):
    __tablename__ = 'preferences'
    
    id = Column(Integer, primary_key=True, index=True)
    cuisine_type = Column(String, unique=True)
    weight = Column(Float, default=1.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    users = relationship("User", secondary=user_preferences, back_populates="preferences")

class Dislike(Base):
    __tablename__ = 'dislikes'
    
    id = Column(Integer, primary_key=True, index=True)
    cuisine_type = Column(String, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    users = relationship("User", secondary=user_dislikes, back_populates="dislikes") 