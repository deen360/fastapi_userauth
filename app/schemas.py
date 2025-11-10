"""
This module defines the Pydantic models for the application's data schemas.
Pydantic models are used for data validation, serialization, and documentation in FastAPI.
These schemas define the structure of data that flows in and out of API endpoints.
"""

from pydantic import BaseModel
from fastapi_users import schemas
import uuid


class PostCreate(BaseModel):
    """
    Pydantic model for creating a post.
    This schema defines the required fields when creating a new post via the API.
    It's used to validate the incoming request body for post creation.
    """
    title: str  # Title of the post - required string field
    content: str  # Content of the post - required string field


class PostResponse(BaseModel):
    """
    Pydantic model for the response of a post.
    This schema defines the structure of data returned by post-related API endpoints.
    It's used to serialize the post data when sending responses to clients.
    """
    title: str  # Title of the post - will be included in API responses
    content: str  # Content of the post - will be included in API responses


class UserRead(schemas.BaseUser[uuid.UUID]):
    """
    Pydantic model for reading a user.
    Inherits from fastapi_users.schemas.BaseUser with UUID as the ID type.
    This schema defines the fields that are returned when retrieving user information.
    Contains standard user fields like id, email, is_active, etc. from the base schema.
    """
    pass


class UserCreate(schemas.BaseUserCreate):
    """
    Pydantic model for creating a user.
    Inherits from fastapi_users.schemas.BaseUserCreate.
    This schema defines the fields required when creating a new user account.
    Includes fields like email, password, is_active, is_superuser, is_verified, etc.
    """
    pass


class UserUpdate(schemas.BaseUserUpdate):
    """
    Pydantic model for updating a user.
    Inherits from fastapi_users.schemas.BaseUserUpdate.
    This schema defines which fields can be updated on an existing user account.
    Allows partial updates of user information while maintaining data validation.
    """
    pass
