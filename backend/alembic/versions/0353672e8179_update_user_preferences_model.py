"""Update user preferences model

Revision ID: 0353672e8179
Revises: add_user_auth_fields
Create Date: 2024-01-21 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy.engine.reflection import Inspector

# revision identifiers, used by Alembic.
revision = '0353672e8179'
down_revision = 'add_user_auth_fields'
branch_labels = None
depends_on = None


def upgrade():
    # Get database connection
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    
    # Drop tables if they exist
    tables_to_drop = [
        'crawler_logs', 'raw_data', 'user_locations', 'user_favorites',
        'user_reviews', 'data_update_records', 'restaurant_tag_mappings',
        'user_history', 'restaurant_tags'
    ]
    for table in tables_to_drop:
        if table in inspector.get_table_names():
            if table == 'user_locations':
                op.drop_index('ix_user_locations_session_id', table_name='user_locations')
            op.drop_table(table)
    
    # Add new columns to dishes if table exists
    if 'dishes' in inspector.get_table_names():
        existing_columns = [c['name'] for c in inspector.get_columns('dishes')]
        new_columns = {
            'spicy_level': sa.Column('spicy_level', sa.Integer(), nullable=True),
            'calories': sa.Column('calories', sa.Float(), nullable=True),
            'ingredients': sa.Column('ingredients', sa.JSON(), nullable=True),
            'cuisine_type': sa.Column('cuisine_type', sa.String(length=50), nullable=True)
        }
        for col_name, col in new_columns.items():
            if col_name not in existing_columns:
                op.add_column('dishes', col)
        
        # Create indexes
        op.create_index('idx_price', 'dishes', ['price'], unique=False)
        op.create_index('idx_restaurant', 'dishes', ['restaurant_id'], unique=False)
        op.create_index('idx_tags', 'dishes', ['tags'], unique=False)
        
        # Drop columns if they exist
        columns_to_drop = ['category', 'rating', 'is_featured', 'is_spicy']
        for col in columns_to_drop:
            if col in existing_columns:
                op.drop_column('dishes', col)
    
    # Add new columns to meal_records if table exists
    if 'meal_records' in inspector.get_table_names():
        existing_columns = [c['name'] for c in inspector.get_columns('meal_records')]
        new_columns = {
            'review': sa.Column('review', sa.Text(), nullable=True),
            'dining_time': sa.Column('dining_time', sa.DateTime(), nullable=True)
        }
        for col_name, col in new_columns.items():
            if col_name not in existing_columns:
                op.add_column('meal_records', col)
        
        # Drop columns if they exist
        columns_to_drop = ['price', 'comment']
        for col in columns_to_drop:
            if col in existing_columns:
                op.drop_column('meal_records', col)
    
    # Update restaurants table if it exists
    if 'restaurants' in inspector.get_table_names():
        op.alter_column('restaurants', 'latitude',
                   existing_type=sa.FLOAT(),
                   nullable=True)
        op.alter_column('restaurants', 'longitude',
                   existing_type=sa.FLOAT(),
                   nullable=True)
        op.alter_column('restaurants', 'price_range',
                   existing_type=sa.VARCHAR(length=50),
                   type_=sa.String(length=20),
                   existing_nullable=True)
    
    # Update user_preferences table if it exists
    if 'user_preferences' in inspector.get_table_names():
        existing_columns = [c['name'] for c in inspector.get_columns('user_preferences')]
        new_columns = {
            'favorite_ingredients': sa.Column('favorite_ingredients', sa.JSON(), nullable=True),
            'excluded_ingredients': sa.Column('excluded_ingredients', sa.JSON(), nullable=True),
            'max_calories': sa.Column('max_calories', sa.Float(), nullable=True),
            'min_rating': sa.Column('min_rating', sa.Float(), nullable=True),
            'created_at': sa.Column('created_at', sa.DateTime(), nullable=True),
            'updated_at': sa.Column('updated_at', sa.DateTime(), nullable=True)
        }
        for col_name, col in new_columns.items():
            if col_name not in existing_columns:
                op.add_column('user_preferences', col)
        
        # Drop and recreate price_range with new type if it exists
        if 'price_range' in existing_columns:
            op.drop_column('user_preferences', 'price_range')
        op.add_column('user_preferences', sa.Column('price_range', sa.Float(), nullable=True))
        
        # Convert spicy_preference to integer if it exists
        if 'spicy_preference' in existing_columns:
            op.execute('ALTER TABLE user_preferences ALTER COLUMN spicy_preference TYPE integer USING CASE WHEN spicy_preference = \'low\' THEN 1 WHEN spicy_preference = \'medium\' THEN 2 WHEN spicy_preference = \'high\' THEN 3 ELSE 2 END')
        
        # Drop and recreate indexes
        op.drop_index('ix_user_preferences_user_id', table_name='user_preferences')
        op.create_index('idx_cuisine_preferences', 'user_preferences', ['cuisine_preferences'], unique=False)
        op.create_index('idx_user_preferences_user', 'user_preferences', ['user_id'], unique=False)
        op.create_unique_constraint(None, 'user_preferences', ['user_id'])
        
        # Drop allergies column if it exists
        if 'allergies' in existing_columns:
            op.drop_column('user_preferences', 'allergies')
    
    # Update users table if it exists
    if 'users' in inspector.get_table_names():
        existing_columns = [c['name'] for c in inspector.get_columns('users')]
        columns_to_drop = ['email_verified', 'last_login_attempt', 'location_updated_at', 'is_admin']
        for col in columns_to_drop:
            if col in existing_columns:
                op.drop_column('users', col)

def downgrade():
    # Get database connection
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    
    # Update users table if it exists
    if 'users' in inspector.get_table_names():
        op.add_column('users', sa.Column('is_admin', sa.BOOLEAN(), autoincrement=False, nullable=True))
        op.add_column('users', sa.Column('location_updated_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True))
        op.add_column('users', sa.Column('last_login_attempt', postgresql.TIMESTAMP(), autoincrement=False, nullable=True))
        op.add_column('users', sa.Column('email_verified', sa.BOOLEAN(), autoincrement=False, nullable=True))
    
    # Update user_preferences table if it exists
    if 'user_preferences' in inspector.get_table_names():
        op.add_column('user_preferences', sa.Column('allergies', postgresql.ARRAY(sa.VARCHAR()), autoincrement=False, nullable=True))
        op.drop_constraint(None, 'user_preferences', type_='unique')
        op.drop_index('idx_user_preferences_user', table_name='user_preferences')
        op.drop_index('idx_cuisine_preferences', table_name='user_preferences')
        op.create_index('ix_user_preferences_user_id', 'user_preferences', ['user_id'], unique=False)
        
        # Convert spicy_preference back to varchar if it exists
        if 'spicy_preference' in [c['name'] for c in inspector.get_columns('user_preferences')]:
            op.execute('ALTER TABLE user_preferences ALTER COLUMN spicy_preference TYPE varchar USING CASE WHEN spicy_preference = 1 THEN \'low\' WHEN spicy_preference = 2 THEN \'medium\' WHEN spicy_preference = 3 THEN \'high\' ELSE \'medium\' END')
        
        # Drop and recreate price_range with old type
        if 'price_range' in [c['name'] for c in inspector.get_columns('user_preferences')]:
            op.drop_column('user_preferences', 'price_range')
        op.add_column('user_preferences', sa.Column('price_range', postgresql.ARRAY(sa.VARCHAR()), nullable=True))
        
        # Drop new columns
        columns_to_drop = ['updated_at', 'created_at', 'min_rating', 'max_calories', 'excluded_ingredients', 'favorite_ingredients']
        for col in columns_to_drop:
            if col in [c['name'] for c in inspector.get_columns('user_preferences')]:
                op.drop_column('user_preferences', col)
    
    # Update restaurants table if it exists
    if 'restaurants' in inspector.get_table_names():
        op.alter_column('restaurants', 'price_range',
                   existing_type=sa.String(length=20),
                   type_=sa.VARCHAR(length=50),
                   existing_nullable=True)
        op.alter_column('restaurants', 'longitude',
                   existing_type=sa.FLOAT(),
                   nullable=False)
        op.alter_column('restaurants', 'latitude',
                   existing_type=sa.FLOAT(),
                   nullable=False)
    
    # Update meal_records table if it exists
    if 'meal_records' in inspector.get_table_names():
        op.add_column('meal_records', sa.Column('comment', sa.TEXT(), autoincrement=False, nullable=True))
        op.add_column('meal_records', sa.Column('price', sa.FLOAT(), autoincrement=False, nullable=True))
        op.drop_column('meal_records', 'dining_time')
        op.drop_column('meal_records', 'review')
    
    # Update dishes table if it exists
    if 'dishes' in inspector.get_table_names():
        op.add_column('dishes', sa.Column('is_spicy', sa.BOOLEAN(), autoincrement=False, nullable=True))
        op.add_column('dishes', sa.Column('is_featured', sa.BOOLEAN(), autoincrement=False, nullable=True))
        op.add_column('dishes', sa.Column('rating', sa.FLOAT(), autoincrement=False, nullable=True))
        op.add_column('dishes', sa.Column('category', sa.VARCHAR(length=50), autoincrement=False, nullable=True))
        op.drop_index('idx_tags', table_name='dishes')
        op.drop_index('idx_restaurant', table_name='dishes')
        op.drop_index('idx_price', table_name='dishes')
        op.drop_column('dishes', 'cuisine_type')
        op.drop_column('dishes', 'ingredients')
        op.drop_column('dishes', 'calories')
        op.drop_column('dishes', 'spicy_level')
    
    # Recreate tables in reverse order
    op.create_table('crawler_logs',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('crawler_name', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('status', sa.VARCHAR(length=20), autoincrement=False, nullable=False),
    sa.Column('message', sa.TEXT(), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.PrimaryKeyConstraint('id', name='crawler_logs_pkey')
    )
    
    op.create_table('raw_data',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('source', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('data', postgresql.JSON(astext_type=sa.Text()), autoincrement=False, nullable=False),
    sa.Column('processed', sa.BOOLEAN(), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.Column('updated_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.PrimaryKeyConstraint('id', name='raw_data_pkey')
    )
    
    op.create_table('user_locations',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('user_id', sa.INTEGER(), autoincrement=False, nullable=True),
    sa.Column('session_id', sa.VARCHAR(length=100), autoincrement=False, nullable=True),
    sa.Column('latitude', sa.FLOAT(), autoincrement=False, nullable=False),
    sa.Column('longitude', sa.FLOAT(), autoincrement=False, nullable=False),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.Column('updated_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='user_locations_user_id_fkey'),
    sa.PrimaryKeyConstraint('id', name='user_locations_pkey')
    )
    op.create_index('ix_user_locations_session_id', 'user_locations', ['session_id'], unique=False)
    
    op.create_table('user_favorites',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('user_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('restaurant_id', sa.INTEGER(), autoincrement=False, nullable=True),
    sa.Column('dish_id', sa.INTEGER(), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['dish_id'], ['dishes.id'], name='user_favorites_dish_id_fkey'),
    sa.ForeignKeyConstraint(['restaurant_id'], ['restaurants.id'], name='user_favorites_restaurant_id_fkey'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='user_favorites_user_id_fkey'),
    sa.PrimaryKeyConstraint('id', name='user_favorites_pkey')
    )
    
    op.create_table('user_reviews',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('user_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('restaurant_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('dish_id', sa.INTEGER(), autoincrement=False, nullable=True),
    sa.Column('rating', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('review_text', sa.TEXT(), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.Column('updated_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['dish_id'], ['dishes.id'], name='user_reviews_dish_id_fkey'),
    sa.ForeignKeyConstraint(['restaurant_id'], ['restaurants.id'], name='user_reviews_restaurant_id_fkey'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='user_reviews_user_id_fkey'),
    sa.PrimaryKeyConstraint('id', name='user_reviews_pkey')
    )
    
    op.create_table('data_update_records',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('table_name', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('record_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('update_type', sa.VARCHAR(length=10), autoincrement=False, nullable=False),
    sa.Column('old_data', postgresql.JSON(astext_type=sa.Text()), autoincrement=False, nullable=True),
    sa.Column('new_data', postgresql.JSON(astext_type=sa.Text()), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.Column('updated_by', sa.INTEGER(), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['updated_by'], ['users.id'], name='data_update_records_updated_by_fkey'),
    sa.PrimaryKeyConstraint('id', name='data_update_records_pkey')
    )
    
    op.create_table('restaurant_tags',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('name', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('category', sa.VARCHAR(length=50), autoincrement=False, nullable=True),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.Column('updated_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.PrimaryKeyConstraint('id', name='restaurant_tags_pkey'),
    sa.UniqueConstraint('name', name='restaurant_tags_name_key')
    )
    
    op.create_table('restaurant_tag_mappings',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('restaurant_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('tag_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['restaurant_id'], ['restaurants.id'], name='restaurant_tag_mappings_restaurant_id_fkey'),
    sa.ForeignKeyConstraint(['tag_id'], ['restaurant_tags.id'], name='restaurant_tag_mappings_tag_id_fkey'),
    sa.PrimaryKeyConstraint('id', name='restaurant_tag_mappings_pkey')
    )
    
    op.create_table('user_history',
    sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False),
    sa.Column('user_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('action_type', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('target_type', sa.VARCHAR(length=50), autoincrement=False, nullable=False),
    sa.Column('target_id', sa.INTEGER(), autoincrement=False, nullable=False),
    sa.Column('created_at', postgresql.TIMESTAMP(), autoincrement=False, nullable=True),
    sa.Column('details', postgresql.JSON(astext_type=sa.Text()), autoincrement=False, nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='user_history_user_id_fkey'),
    sa.PrimaryKeyConstraint('id', name='user_history_pkey')
    )
