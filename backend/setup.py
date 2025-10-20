from setuptools import setup, find_packages

setup(
    name="freedom_at_random",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "pydantic",
        "python-jose[cryptography]",
        "passlib[bcrypt]",
        "python-multipart",
        "requests",
        "pytest",
        "pytest-asyncio",
        "httpx",
        "alembic",
        "psycopg2-binary",
    ],
) 