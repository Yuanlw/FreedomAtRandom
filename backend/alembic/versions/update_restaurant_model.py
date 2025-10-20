"""update restaurant model

Revision ID: update_restaurant_model
Revises: initial_migration
Create Date: 2024-03-19 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'update_restaurant_model'
down_revision = 'initial_migration'
branch_labels = None
depends_on = None

def add_column_if_not_exists(table_name, column):
    try:
        op.add_column(table_name, column)
    except Exception as e:
        print(f"Error adding column {column.name}: {e}")

def drop_column_if_exists(table_name, column_name):
    try:
        op.drop_column(table_name, column_name)
    except Exception as e:
        print(f"Error dropping column {column_name}: {e}")

def upgrade():
    # Create restaurant table
    op.create_table(
        'restaurant',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('address', sa.String(), nullable=False),
        sa.Column('cuisine_types', postgresql.JSONB(), nullable=False),
        sa.Column('price_range', sa.Integer(), nullable=False),
        sa.Column('rating', sa.Float(), nullable=False),
        sa.Column('operating_hours', postgresql.JSONB(), nullable=False),
        sa.Column('peak_hours', postgresql.JSONB(), nullable=False),
        sa.Column('seating_capacity', sa.Integer(), nullable=False),
        sa.Column('seasonal_score', postgresql.JSONB(), nullable=False),
        sa.Column('weather_preference', postgresql.JSONB(), nullable=False),
        sa.Column('facilities', postgresql.JSONB(), nullable=False),
        sa.Column('special_offers', postgresql.JSONB(), nullable=False),
        sa.Column('tags', postgresql.JSONB(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes
    op.create_index(op.f('ix_restaurant_latitude'), 'restaurant', ['latitude'], unique=False)
    op.create_index(op.f('ix_restaurant_longitude'), 'restaurant', ['longitude'], unique=False)
    op.create_index(op.f('ix_restaurant_price_range'), 'restaurant', ['price_range'], unique=False)
    op.create_index(op.f('ix_restaurant_rating'), 'restaurant', ['rating'], unique=False)
    op.create_index(op.f('ix_restaurant_seating_capacity'), 'restaurant', ['seating_capacity'], unique=False)
    op.create_index('ix_restaurant_cuisine_types', 'restaurant', ['cuisine_types'], unique=False, postgresql_using='gin')
    op.create_index('ix_restaurant_tags', 'restaurant', ['tags'], unique=False, postgresql_using='gin')

def downgrade():
    # Drop indexes
    op.drop_index('ix_restaurant_tags', table_name='restaurant')
    op.drop_index('ix_restaurant_cuisine_types', table_name='restaurant')
    op.drop_index(op.f('ix_restaurant_seating_capacity'), table_name='restaurant')
    op.drop_index(op.f('ix_restaurant_rating'), table_name='restaurant')
    op.drop_index(op.f('ix_restaurant_price_range'), table_name='restaurant')
    op.drop_index(op.f('ix_restaurant_longitude'), table_name='restaurant')
    op.drop_index(op.f('ix_restaurant_latitude'), table_name='restaurant')

    # Drop table
    op.drop_table('restaurant') 