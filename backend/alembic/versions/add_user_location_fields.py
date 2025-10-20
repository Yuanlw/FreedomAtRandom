"""add user location fields

Revision ID: add_user_location_fields
Revises: 8720e62d1367
Create Date: 2024-12-20 18:19:44

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector

# revision identifiers, used by Alembic.
revision = 'add_user_location_fields'
down_revision = '8720e62d1367'
branch_labels = None
depends_on = None

def upgrade():
    # 获取数据库连接
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    existing_columns = [c['name'] for c in inspector.get_columns('users')]
    
    # 添加位置相关字段（如果不存在）
    if 'latitude' not in existing_columns:
        op.add_column('users', sa.Column('latitude', sa.Float(), nullable=True))
    if 'longitude' not in existing_columns:
        op.add_column('users', sa.Column('longitude', sa.Float(), nullable=True))
    if 'location_updated_at' not in existing_columns:
        op.add_column('users', sa.Column('location_updated_at', sa.DateTime(), nullable=True))

def downgrade():
    # 删除位置相关字段
    op.drop_column('users', 'location_updated_at')
    op.drop_column('users', 'longitude')
    op.drop_column('users', 'latitude')
