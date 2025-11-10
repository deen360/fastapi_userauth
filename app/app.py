"""
Main application module that defines API routes and business logic.
This module sets up the FastAPI application, includes authentication routers,
and defines endpoints for file uploads, feeds, and post management.
"""

from fastapi import FastAPI, HTTPException, status, Path, File, UploadFile, Depends, Form
from app.schemas import PostCreate, PostResponse
from app.db import get_async_session, create_db_and_tables, Post, User
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from app.images import imagekit
from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions

import shutil
import os
import uuid
import tempfile
from app.users import current_active_user, auth_backend, fastapi_users
from app.schemas import UserRead, UserCreate, UserUpdate

# Define the FastAPI application with lifespan event to create database tables on startup
# The lifespan context manager handles startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code: create database tables when the application starts
    await create_db_and_tables()
    yield  # This is where the application runs
    # Shutdown code (if any) can go here when the application stops

# Create the FastAPI application instance with the lifespan event
app = FastAPI(lifespan=lifespan)

# Include authentication routers from FastAPI-Users
# These provide endpoints for login, registration, password reset, etc.
app.include_router(
    fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"])

# Router for user registration
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"])

# Router for password reset functionality
app.include_router(
    fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"])

# Router for email verification functionality
app.include_router(
    fastapi_users.get_verify_router(UserRead), prefix="/auth", tags=["auth"])   

# Router for user management (profile updates, etc.)
app.include_router(
    fastapi_users.get_users_router(UserRead, UserUpdate), prefix="/users", tags=["users"])


# Endpoint to upload a file with caption, storing it in the database
# Uses async session dependency injection and handles file uploads to ImageKit
@app.post("/upload")
async def create_upload_file(
    file: UploadFile = File(...),  # The file to be uploaded
    caption: str = Form(""),       # Optional caption for the post
    user: User = Depends(current_active_user),  # The currently authenticated user
    session: AsyncSession = Depends(get_async_session),  # Database session dependency
):  
    tempfile_path = None  # Path to temporary file storage
    
    try:
        # Create a temporary file to store the uploaded file before processing
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            tempfile_path = temp_file.name  # Store the path for later cleanup
            shutil.copyfileobj(file.file, temp_file)  # Copy uploaded file to temporary location
        
        # Upload the file to ImageKit storage service
        upload_result = imagekit.upload_file(
        file=open(tempfile_path, "rb"),  # Open the temporary file in read-binary mode
        file_name=file.filename,        # Use the original filename
        options=UploadFileRequestOptions(
        use_unique_file_name=True,      # Generate a unique name to avoid conflicts
        tags=["backend-upload"]         # Add tags for organization
        )
        )
        
        # Check if the upload was successful
        if upload_result.response_metadata.http_status_code == 200:
            # Create a new Post record in the database with the upload information
            post = Post(
                user_id=user.id,          # Associate the post with the authenticated user
                caption=caption,          # Use the provided caption
                url=upload_result.url,    # Store the URL from ImageKit
                file_type="video/mp4" if file.content_type.startswith("video/") else "image",  # Determine file type
                file_name=upload_result.name  # Store the filename from ImageKit
            )
            session.add(post)      # Add the post to the session
            await session.commit() # Commit the transaction to save to database
            await session.refresh(post)  # Refresh to get the saved post with updated fields
            return post  # Return the created post
            
    except Exception as e:
        # If an error occurs during upload, catch and log it
        # In a real application, you'd want to handle this more robustly
        pass
        
    finally:
        # Clean up: delete the temporary file if it exists
        if tempfile_path and os.path.exists(tempfile_path):
            os.unlink(tempfile_path)  # Delete the temporary file
        file.file.close()  # Close the uploaded file handle
    
    
# Endpoint to get a feed of posts ordered by creation date in descending order
# Uses async session dependency injection to fetch posts from the database
@app.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session),  # Database session dependency
    user: User = Depends(current_active_user)            # Currently authenticated user
):
    # Query the database for all posts, ordered by creation date (newest first)
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.all()]  # Extract post objects from the result
    
    # Query the database for all users to create a lookup dictionary
    result = await session.execute(select(User))
    users =  [row[0] for row in result.all()]  # Extract user objects from the result
    user_dict = {u.id: u.email for u in users}  # Create a mapping of user ID to email
    
    # Format the posts data for the response, adding user information
    posts_data = []
    for post in posts:
        posts_data.append(
            {
                "id": str(post.id),                    # Convert UUID to string
                "user_id": str(post.user_id),          # Convert user ID to string
                "caption": post.caption,               # Post caption
                "url": post.url,                       # URL of the stored media
                "file_type": post.file_type,           # Type of file (image/video)
                "file_name": post.file_name,           # Name of the stored file
                "created_at": post.created_at.isoformat(),  # Format timestamp as ISO string
                "is_owner": post.user_id == user.id,   # Boolean indicating if current user is the owner
                "email": user_dict.get(post.user_id, "Unknown")  # Email of the post owner
            }
        )
    
    # Return the formatted posts data
    return {"posts": posts_data}


# Endpoint to delete a specific post by ID
# Only the owner of the post can delete it
@app.delete("/posts/{post_id}")
async def delete_post(
    post_id: str,                                    # The ID of the post to delete
    session: AsyncSession = Depends(get_async_session),  # Database session dependency
    user: User = Depends(current_active_user)            # Currently authenticated user
):
    try:
        # Convert the string ID to UUID for database querying
        post_uuid = uuid.UUID(post_id)
        
        # Find the post in the database by its UUID
        result = await session.execute(select(Post).where(Post.id == post_uuid))
        post = result.scalars().first()
        
        # Check if the post exists
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        # Check if the current user is the owner of the post
        if post.user_id != user.id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this post")
        
        # Delete the post from the database and commit
        await session.delete(post)
        await session.commit()
        
        # Return success message
        return {"success": True, "message": "Post deleted successfully"}
    
    except Exception as e:
        # If an error occurs, return a 500 error with the exception message
        raise HTTPException(status_code=500, detail=str(e))