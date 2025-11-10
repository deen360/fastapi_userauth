"""
This module defines the database models and sets up the database connection.
It uses SQLAlchemy for ORM operations and FastAPI-Users integration for user management.
"""

from collections.abc import AsyncGenerator
import uuid

from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime
from fastapi_users.db import SQLAlchemyBaseUserTableUUID, SQLAlchemyUserDatabase
from fastapi import Depends

# Database URL configuration
# SQLite is used for testing purposes. Uncomment the PostgreSQL URL for production.
DATABASE_URL = "sqlite+aiosqlite:///./test.db"
# DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost/fastapi_db"

# Base class for our models to inherit from
# This is a declarative base that allows us to define table models using classes
class Base(DeclarativeBase):
    pass

# User model inheriting from SQLAlchemyBaseUserTableUUID and our Base class
# This creates a user table with all the necessary fields for authentication
class User(SQLAlchemyBaseUserTableUUID, Base):
    """
    Represents a user in the database.
    Inherits from SQLAlchemyBaseUserTableUUID which provides standard user fields
    like id, email, hashed_password, is_active, is_superuser, is_verified, etc.
    """
    # Define a relationship with the Post model (one user can have multiple posts)
    posts = relationship("Post", back_populates="user")  # Relationship with the Post model

# Post model inheriting from Base class
# This creates a posts table with fields for media content and metadata
class Post(Base):
    """
    Represents a post in the database.
    Contains fields for storing media content (images/videos) with metadata.
    """
    __tablename__ = "posts"  # Explicitly define the table name
    
    # Define columns for the posts table
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)  # Unique identifier for the post
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)  # Foreign key linking to the User model
    caption = Column(Text)  # Optional caption for the post
    url = Column(String, nullable=False)  # URL of the post media
    file_type = Column(String, nullable=False)  # Type of the file (image/video)
    file_name = Column(String, nullable=False)  # Name of the file
    created_at = Column(DateTime, default=datetime.utcnow)  # Timestamp of post creation
    
    # Define relationship with the User model (many posts can belong to one user)
    user = relationship("User", back_populates="posts")  # Relationship with the User model

# Create an asynchronous engine instance for the database
# This allows for async database operations which are required for FastAPI
engine = create_async_engine(DATABASE_URL)
# Create a sessionmaker that generates new async database sessions
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

# Function to create database tables based on the defined models
# This function creates all tables if they don't exist in the database
async def create_db_and_tables():
    """
    Creates the database tables based on the defined models.
    This function should be called on application startup to ensure all tables exist.
    """
    async with engine.begin() as conn:
        # Create all tables defined in the Base metadata
        await conn.run_sync(Base.metadata.create_all)

# Dependency function to get an async database session
# This function is used as a FastAPI dependency to inject database sessions into endpoints
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Provides an asynchronous database session.
    This function yields a database session that can be used to query the database.
    It's designed to be used as a FastAPI dependency in API endpoints.
    """
    async with async_session_maker() as session:
        # Yield the session to be used in the endpoint
        yield session

# Dependency function to get the user database for FastAPI-Users
# This provides the database interface needed for user management operations
async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    """
    Provides the user database for FastAPI Users.
    This function creates a SQLAlchemyUserDatabase instance with the given session
    and User model, which is required by FastAPI-Users for user management operations.
    """
    yield SQLAlchemyUserDatabase(session, User)
