from sqlalchemy import Column, Integer, ForeignKey, Table
from app.database import Base

# 历史记录和偏好的关联表
history_preferences = Table(
    'history_preferences',
    Base.metadata,
    Column('history_id', Integer, ForeignKey('histories.id', ondelete='CASCADE')),
    Column('preference_id', Integer, ForeignKey('preferences.id', ondelete='CASCADE')),
    extend_existing=True
) 