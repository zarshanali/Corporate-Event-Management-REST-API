# Import SQLAlchemy tools for asynchronous database operations.
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

# Import the application settings.
from app.config import settings


# Create the asynchronous PostgreSQL engine.
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)


# Create a session factory for database operations.
SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


# Base class for all database models.
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Dependency that provides a database session to API endpoints.
async def get_db():
    async with SessionLocal() as session:
        yield session


# Import models so SQLAlchemy registers all database tables.
from app import models


# Create all database tables if they do not already exist.
async def create_tables():

    async with engine.begin() as connection:

        await connection.run_sync(Base.metadata.create_all)