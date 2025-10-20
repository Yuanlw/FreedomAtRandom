"""add user auth fields

Revision ID: add_user_auth_fields
Revises: merge_heads
Create Date: 2024-03-19 12:01:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector

# revision identifiers, used by Alembic.
revision = 'add_user_auth_fields'
down_revision = 'merge_heads'
branch_labels = None
depends_on = None

def upgrade():
    # Get database connection
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    existing_columns = [c['name'] for c in inspector.get_columns('users')]
    
    # Add authentication fields to users table
    if 'hashed_password' not in existing_columns:
        op.add_column('users', sa.Column('hashed_password', sa.String(), nullable=True))
    if 'is_superuser' not in existing_columns:
        op.add_column('users', sa.Column('is_superuser', sa.Boolean(), nullable=True, server_default='false'))
    if 'last_login' not in existing_columns:
        op.add_column('users', sa.Column('last_login', sa.DateTime(), nullable=True))

def downgrade():
    # Drop authentication fields from users table
    op.drop_column('users', 'last_login')
    op.drop_column('users', 'is_superuser')
    op.drop_column('users', 'hashed_password')
