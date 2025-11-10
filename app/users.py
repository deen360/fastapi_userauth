"""
This module handles user management and authentication for the application.
It uses the FastAPI-Users library to provide standard user functionality like
registration, login, password reset, and email verification.
"""

import uuid
from fastapi import Depends, Request
from typing import Optional
from fastapi_users import BaseUserManager, UUIDIDMixin, FastAPIUsers, models
from fastapi_users.authentication import (
    AuthenticationBackend, 
    BearerTransport, 
    JWTStrategy )
from fastapi_users.db import SQLAlchemyUserDatabase
from app.db import User, get_user_db
import os

# Secret key for encoding JWT tokens
# In production, this should be stored securely in environment variables

SECRET = os.getenv("SECRET")

class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    """
    Custom user manager class that inherits from BaseUserManager and UUIDIDMixin.
    Handles user-related operations and provides callback functions for various events.
    """
    reset_password_token_secret = SECRET  # Secret for creating/validating reset password tokens
    verification_token_secret = SECRET    # Secret for creating/validating email verification tokens

    async def on_after_register(self, user: User, request: Optional[Request] = None):
        """
        Callback function that is called after a user successfully registers.
        This is where you might send a welcome email or perform other post-registration tasks.
        """
        print(f"User {user.id} has registered.")

    async def on_after_forgot_password(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        """
        Callback function that is called after a user requests a password reset.
        This is where you would typically send an email with the reset token.
        """
        print(f"User {user.id} has forgot their password. Reset token: {token}")

    async def on_after_request_verify(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        """
        Callback function that is called after a user requests email verification.
        This is where you would typically send a verification email with the token.
        """
        print(f"Verification requested for user {user.id}. Verification token: {token}")


async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    """
    Dependency function that provides the user manager instance.
    This function is used as a FastAPI dependency to inject the UserManager into routes.
    """
    yield UserManager(user_db)


# Configure the bearer transport for JWT authentication
# This defines how the JWT token will be sent to the client (in authorization header)
bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")

def get_jwt_strategy() -> JWTStrategy:
    """
    Function that returns the JWT strategy for authentication.
    This defines how JWT tokens will be created and validated.
    The tokens will expire after 3600 seconds (1 hour).
    """
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)


# Configure the authentication backend with JWT strategy
# This combines the transport method and authentication strategy
auth_backend = AuthenticationBackend(
    name="jwt",                    # Name of the authentication backend
    transport=bearer_transport,    # How tokens are transported
    get_strategy=get_jwt_strategy, # Function to get the authentication strategy
)


# Initialize FastAPI-Users with the user manager and authentication backend
# This creates all the necessary routes and functionality for user management
fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,  # Function to get the user manager
    [auth_backend]     # List of authentication backends
)


# Create a dependency for getting the current active user
# This dependency can be used in route handlers to get the authenticated user
# The 'active=True' parameter ensures only active (not deactivated) users are allowed
current_active_user = fastapi_users.current_user(active=True)
