from fastapi import FastAPI, HTTPException, status, Path

from app.schemas import PostCreate, PostResponse
from app.db import get_async_session, create_db_and_tables, Post
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager



# Define the FastAPI application with lifespan event to create database tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code: create database tables
    await create_db_and_tables()
    yield
    # Shutdown code (if any) can go here

app = FastAPI(lifespan=lifespan)


text_posts = {
    1: {"title": "New Post", "content": "Cool test post"},
    2: {"title": "Python Tip", "content": "Use list comprehensions for cleaner loops."},
    3: {"title": "Daily Motivation", "content": "Consistency beats intensity every time."},
    4: {"title": "Fun Fact", "content": "The first computer bug was an actual moth found in a Harvard Mark II."},
    5: {"title": "Update", "content": "Just launched my new project! Excited to share more soon."},
    6: {"title": "Tech Insight", "content": "Async IO in Python can massively speed up I/O-bound tasks."},
    """
Tutorial module demonstrating basic FastAPI concepts and API endpoints.
This module implements a simple blog-like API with endpoints for creating,
retrieving, and managing posts. It uses an in-memory dictionary for storage
to demonstrate API patterns without requiring a full database setup.
"""

from fastapi import FastAPI, HTTPException, status, Path

from app.schemas import PostCreate, PostResponse
from app.db import get_async_session, create_db_and_tables, Post
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager


# Define the FastAPI application with lifespan event to create database tables on startup
# The lifespan context manager handles startup and shutdown events for the application
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code: create database tables when the application starts
    # Note: This creates tables for the Post model even though this tutorial doesn't use it
    await create_db_and_tables()
    yield  # This is where the application runs
    # Shutdown code (if any) can go here when the application stops

# Create the FastAPI application instance with the lifespan event
app = FastAPI(lifespan=lifespan)


# Sample data storage using an in-memory dictionary
# This represents posts data in a simple key-value format for demonstration purposes
text_posts = {
    1: {"title": "New Post", "content": "Cool test post"},
    2: {"title": "Python Tip", "content": "Use list comprehensions for cleaner loops."},
    3: {"title": "Daily Motivation", "content": "Consistency beats intensity every time."},
    4: {"title": "Fun Fact", "content": "The first computer bug was an actual moth found in a Harvard Mark II."},
    5: {"title": "Update", "content": "Just launched my new project! Excited to share more soon."},
    6: {"title": "Tech Insight", "content": "Async IO in Python can massively speed up I/O-bound tasks."},
    7: {"title": "Quote", "content": "\"Programs must be written for people to read, and only incidentally for machines to execute.\""},
    8: {"title": "Weekend Plans", "content": "Might finally clean up my GitHub repos... or just play some Minecraft."},
    9: {"title": "Question", "content": "What's the most underrated Python library you've ever used?"},
    10: {"title": "Mini Announcement", "content": "New video drops tomorrow—covering the weirdest Python features!"},
}


# Endpoint to get all posts with optional limit query parameter
# Allows clients to request a specific number of posts instead of the entire collection
@app.get("/posts")
def get_all_posts(limit: int = None):
    """
    Retrieve all posts with optional limit on number of returned posts.
    If limit is provided, returns only the first 'limit' posts.
    """
    if limit:
        # Limit the number of posts returned based on the query parameter
        return {key: text_posts[key] for key in list(text_posts)[:limit]}
        
    # Return all posts if no limit is specified
    return text_posts

# Endpoint to get a specific post by ID using path parameter
# Uses POST method incorrectly - should be GET method for retrieving resources
@app.post("/posts/{id}")
def get_post(id: int) -> PostResponse:
    """
    Retrieve a specific post by its ID.
    Returns a 404 error if the post doesn't exist.
    Note: This should be a GET method, not POST, but kept as is for tutorial purposes.
    """
    if id not in text_posts:
        # Raise HTTP 404 error if the requested post ID doesn't exist
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Return the requested post
    return text_posts.get(id)


# Endpoint to create a new post
# The arrow syntax "-> PostResponse" indicates the expected response model
@app.post("/posts")
def create_post(post: PostCreate) -> PostResponse:
    """
    Create a new post with the provided title and content.
    The new post is added to the in-memory storage with the next available ID.
    """
    # Create a new post dictionary from the input data
    new_post = {"title": post.title, "content": post.content}
    # Add the new post to the in-memory storage with the next available key
    text_posts[max(text_posts.keys()) + 1] = new_post
    # Return the created post
    return new_post  
    8: {"title": "Weekend Plans", "content": "Might finally clean up my GitHub repos... or just play some Minecraft."},
    9: {"title": "Question", "content": "What’s the most underrated Python library you’ve ever used?"},
    10: {"title": "Mini Announcement", "content": "New video drops tomorrow—covering the weirdest Python features!"},
}


#endpoint to get all posts with optional limit query parameter
@app.get("/posts")
def get_all_posts(limit: int = None):
    if limit:
        return {key: text_posts[key] for key in list(text_posts)[:limit]}
        
    return text_posts

#using path parameter to get specific post by id
@app.post("/posts/{id}")
def get_post(id: int) -> PostResponse:
    if id not in text_posts:
        raise HTTPException(status_code=404, detail="Post not found")
    
    
    return text_posts.get(id)


#endpoint to create a new post the arrow syntax "-> PostResponse" indicates the expected response model
@app.post("/posts")
def create_post(post: PostCreate) -> PostResponse:
    new_post = {"title": post.title, "content": post.content}
    text_posts[max(text_posts.keys()) + 1] = new_post
    return new_post  
