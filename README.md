# FreedomAtRandom

A modern food recommendation app that helps users quickly decide where to eat, both individually and in groups.

## Features

- **Single User Decision Making**
  - Quick restaurant recommendations based on location
  - Personalized preferences and restrictions
  - Roulette wheel feature for random selection
  - History tracking of past decisions

- **Group Decision Making**
  - Create decision rooms for group voting
  - Real-time voting system
  - Consensus-based recommendations
  - Room expiration after 24 hours

- **Location Services**
  - Automatic location detection
  - Manual location selection
  - Distance-based filtering
  - Nearby restaurant search

## Tech Stack

- **Backend**
  - FastAPI
  - SQLAlchemy
  - PostgreSQL
  - Redis (for caching)
  - Google Maps API

- **Frontend**
  - React Native (for mobile apps)
  - React (for web version)
  - Redux for state management

## Setup

### Using Docker (Recommended)

1. Clone the repository
2. Run with Docker Compose:
   ```bash
   docker-compose up --build
   ```

### Manual Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Initialize the database:
   ```bash
   alembic upgrade head
   ```

6. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Development

- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Write docstrings for all public functions and classes
- Run tests before committing:
  ```bash
  pytest
  ```

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_file.py

# Run with coverage
pytest --cov=app
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License