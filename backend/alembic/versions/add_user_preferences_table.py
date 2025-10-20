"""add user preferences table

Revision ID: add_user_preferences_table
Revises: add_user_status_fields
Create Date: 2024-12-20 18:53:21

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_user_preferences_table'
down_revision = 'add_user_status_fields'
branch_labels = None
depends_on = None

def upgrade():
    # 创建用户偏好表
    op.create_table('user_preferences',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('cuisine_preferences', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('price_range', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('spicy_preference', sa.String(), nullable=True),
        sa.Column('dietary_restrictions', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('allergies', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('preferred_meal_times', postgresql.ARRAY(sa.String()), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_preferences_user_id'), 'user_preferences', ['user_id'], unique=True)

def downgrade():
    op.drop_index(op.f('ix_user_preferences_user_id'), table_name='user_preferences')
    op.drop_table('user_preferences')
