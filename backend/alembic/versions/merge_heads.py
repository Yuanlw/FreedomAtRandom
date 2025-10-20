"""merge heads

Revision ID: merge_heads
Revises: initial_migration, update_restaurant_model
Create Date: 2024-03-19 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'merge_heads'
down_revision = ('initial_migration', 'update_restaurant_model')
branch_labels = None
depends_on = None

def upgrade():
    pass

def downgrade():
    pass 