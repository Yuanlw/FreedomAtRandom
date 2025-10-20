"""add user status fields

Revision ID: add_user_status_fields
Revises: add_user_location_fields
Create Date: 2024-12-20 18:20:44

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector

# revision identifiers, used by Alembic.
revision = 'add_user_status_fields'
down_revision = 'add_user_location_fields'
branch_labels = None
depends_on = None

def upgrade():
    # 获取数据库连接
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    existing_columns = [c['name'] for c in inspector.get_columns('users')]
    
    # 添加用户状态相关字段
    if 'is_active' not in existing_columns:
        op.add_column('users', sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'))
    if 'is_admin' not in existing_columns:
        op.add_column('users', sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='false'))

def downgrade():
    # 删除用户状态相关字段
    op.drop_column('users', 'is_admin')
    op.drop_column('users', 'is_active')
