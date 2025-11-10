"""
This module initializes the ImageKit client for image and media file management.
ImageKit is a cloud-based service for image and video optimization, transformation, and delivery.
This module provides a configured client instance that can be imported and used throughout the application.
"""

from dotenv import load_dotenv
from imagekitio import ImageKit
import os

# Load environment variables from .env file
# This allows sensitive information like API keys to be stored securely outside the code
load_dotenv()

# Initialize the ImageKit client with the provided keys and endpoint
# This creates a global instance that can be imported and used in other modules
imagekit = ImageKit(
    private_key=os.getenv("IMAGEKIT_PRIVATE_KEY"),  # Private key for ImageKit - used for authentication when uploading files
    public_key=os.getenv("IMAGEKIT_PUBLIC_KEY"),    # Public key for ImageKit - used for client-side operations
    url_endpoint=os.getenv("IMAGEKIT_URL")          # URL endpoint for ImageKit - specifies the base URL for image delivery
)
# The imagekit instance is now ready to be used in other parts of the application
# for uploading, transforming, and serving images and videos
