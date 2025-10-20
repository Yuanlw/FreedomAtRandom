import pytest
from datetime import datetime
from app.models.restaurant import Restaurant
from app import db

@pytest.fixture
def sample_restaurant():
    """Create a sample restaurant for testing."""
    return Restaurant(
        name="Test Restaurant",
        cuisine_type="Chinese",
        price=50.0,
        latitude=40.7128,
        longitude=-74.0060,
        address="123 Test St",
        business_hours={
            "monday": {"open": "09:00", "close": "22:00"},
            "tuesday": {"open": "09:00", "close": "22:00"},
            "wednesday": {"open": "09:00", "close": "22:00"},
            "thursday": {"open": "09:00", "close": "22:00"},
            "friday": {"open": "09:00", "close": "23:00"},
            "saturday": {"open": "10:00", "close": "23:00"},
            "sunday": {"open": "10:00", "close": "22:00"}
        },
        image_url="http://example.com/image.jpg",
        rating=4.5,
        tags=["chinese", "asian", "dinner"],
        seating_capacity=100,
        romantic=True,
        family_friendly=True,
        formal=False,
        casual=True,
        lively=True,
        quiet=False,
        private=False,
        spacious=True,
        outdoor_seating=True,
        parking_available=True,
        wifi_available=True,
        has_large_tables=True,
        has_private_rooms=False,
        has_banquet_hall=False
    )

def test_restaurant_creation(sample_restaurant):
    """Test restaurant creation with all fields."""
    assert sample_restaurant.name == "Test Restaurant"
    assert sample_restaurant.cuisine_type == "Chinese"
    assert sample_restaurant.price == 50.0
    assert sample_restaurant.seating_capacity == 100
    assert sample_restaurant.romantic is True
    assert sample_restaurant.family_friendly is True
    assert sample_restaurant.outdoor_seating is True
    assert sample_restaurant.parking_available is True
    assert sample_restaurant.wifi_available is True
    assert isinstance(sample_restaurant.business_hours, dict)
    assert isinstance(sample_restaurant.tags, list)

def test_restaurant_default_values():
    """Test restaurant creation with default values."""
    restaurant = Restaurant(
        name="Default Restaurant",
        cuisine_type="Italian"
    )
    assert restaurant.seating_capacity == 50
    assert restaurant.romantic is False
    assert restaurant.family_friendly is False
    assert restaurant.outdoor_seating is False
    assert restaurant.parking_available is False
    assert restaurant.wifi_available is False

def test_restaurant_to_dict(sample_restaurant):
    """Test the to_dict method."""
    restaurant_dict = sample_restaurant.to_dict()
    assert restaurant_dict["name"] == "Test Restaurant"
    assert restaurant_dict["seating_capacity"] == 100
    assert "features" in restaurant_dict
    assert restaurant_dict["features"]["romantic"] is True
    assert restaurant_dict["features"]["family_friendly"] is True
    assert restaurant_dict["features"]["outdoor_seating"] is True
    assert isinstance(restaurant_dict["business_hours"], dict)
    assert isinstance(restaurant_dict["tags"], list)

def test_restaurant_business_hours_format(sample_restaurant):
    """Test business hours format."""
    hours = sample_restaurant.business_hours
    assert "monday" in hours
    assert "open" in hours["monday"]
    assert "close" in hours["monday"]
    assert hours["monday"]["open"] == "09:00"
    assert hours["monday"]["close"] == "22:00"

def test_restaurant_tags_format(sample_restaurant):
    """Test tags format."""
    tags = sample_restaurant.tags
    assert isinstance(tags, list)
    assert "chinese" in tags
    assert "asian" in tags
    assert "dinner" in tags

def test_restaurant_required_fields():
    """Test that required fields cannot be null."""
    with pytest.raises(Exception):
        Restaurant()  # Should fail without name and cuisine_type
    
    with pytest.raises(Exception):
        Restaurant(name="Test")  # Should fail without cuisine_type
    
    with pytest.raises(Exception):
        Restaurant(cuisine_type="Italian")  # Should fail without name

def test_restaurant_seating_capacity_constraints():
    """Test seating capacity constraints."""
    with pytest.raises(Exception):
        Restaurant(
            name="Test",
            cuisine_type="Italian",
            seating_capacity=-1  # Should fail with negative capacity
        )
    
    restaurant = Restaurant(
        name="Test",
        cuisine_type="Italian",
        seating_capacity=0  # Should fail with zero capacity
    )
    assert restaurant.seating_capacity == 50  # Should use default value 