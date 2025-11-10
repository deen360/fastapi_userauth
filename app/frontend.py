"""
Frontend module for the Simple Social application using Streamlit.
This module implements the user interface for the social media application,
including login, registration, media upload, and feed viewing functionality.
"""

import streamlit as st
import requests
import base64
import urllib.parse

# Configure the Streamlit page settings
st.set_page_config(page_title="Simple Social", layout="wide")

# Initialize session state variables to store user authentication data
if 'token' not in st.session_state:
    st.session_state.token = None  # Stores the JWT token after successful login
if 'user' not in st.session_state:
    st.session_state.user = None   # Stores user information after successful login


def get_headers():
    """Get authorization headers with token if available"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}  # Include token for authenticated requests
    return {}  # Return empty headers if not logged in


def login_page():
    """Display the login and registration page"""
    st.title("🚀 Welcome to Simple Social")

    # Input fields for email and password
    email = st.text_input("Email:")
    password = st.text_input("Password:", type="password")

    if email and password:
        col1, col2 = st.columns(2)

        with col1:
            # Login button - authenticates user and gets JWT token
            if st.button("Login", type="primary", use_container_width=True):
                # Login using FastAPI Users JWT endpoint
                login_data = {"username": email, "password": password}
                response = requests.post("http://localhost:8000/auth/jwt/login", data=login_data)

                if response.status_code == 200:
                    token_data = response.json()
                    st.session_state.token = token_data["access_token"]  # Store the received token

                    # Get user info to display in the sidebar
                    user_response = requests.get("http://localhost:8000/users/me", headers=get_headers())
                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()  # Store user information
                        st.rerun()  # Rerun the app to show the main interface
                    else:
                        st.error("Failed to get user info")
                else:
                    st.error("Invalid email or password!")
        
        with col2:
            # Sign up button - registers a new user account
            if st.button("Sign Up", type="secondary", use_container_width=True):
                # Register using FastAPI Users
                signup_data = {"email": email, "password": password}
                response = requests.post("http://localhost:8000/auth/register", json=signup_data)

                if response.status_code == 201:
                    st.success("Account created! Click Login now.")
                else:
                    error_detail = response.json().get("detail", "Registration failed")
                    st.error(f"Registration failed: {error_detail}")
    else:
        st.info("Enter your email and password above")


def upload_page():
    """Display the media upload page"""
    st.title("📸 Share Something")

    # File uploader allows users to select media files
    uploaded_file = st.file_uploader("Choose media", type=['png', 'jpg', 'jpeg', 'mp4', 'avi', 'mov', 'mkv', 'webm'])
    # Text area for adding a caption to the post
    caption = st.text_area("Caption:", placeholder="What's on your mind?")

    if uploaded_file and st.button("Share", type="primary"):
        with st.spinner("Uploading..."):
            # Prepare file and form data for the upload request
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            data = {"caption": caption}
            # Send the upload request to the backend API
            response = requests.post("http://localhost:8000/upload", files=files, data=data, headers=get_headers())

            if response.status_code == 200:
                st.success("Posted!")  # Success message
                st.rerun()  # Refresh the page
            else:
                st.error("Upload failed!")


def encode_text_for_overlay(text):
    """Encode text for ImageKit overlay - base64 then URL encode"""
    if not text:
        return ""
    # Base64 encode the text to handle special characters in ImageKit
    base64_text = base64.b64encode(text.encode('utf-8')).decode('utf-8')
    # URL encode the result to handle characters that might break URLs
    return urllib.parse.quote(base64_text)


def create_transformed_url(original_url, transformation_params, caption=None):
    """
    Create a transformed URL with ImageKit transformations and optional text overlay
    """
    if caption:
        # Encode the caption text for use as an overlay
        encoded_caption = encode_text_for_overlay(caption)
        # Add text overlay at bottom with semi-transparent background
        text_overlay = f"l-text,ie-{encoded_caption},ly-N20,lx-20,fs-100,co-white,bg-000000A0,l-end"
        transformation_params = text_overlay

    if not transformation_params:
        return original_url

    # Split the URL to reconstruct with transformations
    parts = original_url.split("/")

    imagekit_id = parts[3]        # Extract ImageKit ID
    file_path = "/".join(parts[4:])  # Extract file path
    base_url = "/".join(parts[:4])   # Extract base URL
    # Return the URL with transformation parameters applied
    return f"{base_url}/tr:{transformation_params}/{file_path}"


def feed_page():
    """Display the social media feed"""
    st.title("🏠 Feed")

    # Request the feed data from the backend API
    response = requests.get("http://localhost:8000/feed", headers=get_headers())
    if response.status_code == 200:
        posts = response.json()["posts"]  # Extract the posts from the response

        if not posts:
            st.info("No posts yet! Be the first to share something.")
            return

        # Display each post in the feed
        for post in posts:
            st.markdown("---")  # Separator between posts

            # Create columns for user info and delete button (if owner)
            col1, col2 = st.columns([4, 1])
            with col1:
                # Display user email and post date
                st.markdown(f"**{post['email']}** • {post['created_at'][:10]}")
            with col2:
                # Show delete button only if the current user is the post owner
                if post.get('is_owner', False):
                    if st.button("🗑️", key=f"delete_{post['id']}", help="Delete post"):
                        # Send delete request to the backend API
                        response = requests.delete(f"http://localhost:8000/posts/{post['id']}", headers=get_headers())
                        if response.status_code == 200:
                            st.success("Post deleted!")
                            st.rerun()  # Refresh the feed to remove the deleted post
                        else:
                            st.error("Failed to delete post!")

            # Display media content with optional caption
            caption = post.get('caption', '')
            if post['file_type'] == 'image':
                # For images: apply transformation with caption overlay
                uniform_url = create_transformed_url(post['url'], "", caption)
                st.image(uniform_url, width=300)
            else:
                # For videos: apply transformation and display caption separately
                # Specify only height to maintain aspect ratio + caption overlay
                uniform_video_url = create_transformed_url(post['url'], "w-400,h-200,cm-pad_resize,bg-blurred")
                st.video(uniform_video_url, width=300)
                st.caption(caption)

            st.markdown("")  # Space between posts
    else:
        st.error("Failed to load feed")


# Main application logic
# Check if user is logged in and display appropriate interface
if st.session_state.user is None:
    login_page()  # Show login page if not authenticated
else:
    # Sidebar with user info and navigation
    st.sidebar.title(f"👋 Hi {st.session_state.user['email']}!")  # Personalized greeting

    if st.sidebar.button("Logout"):
        # Clear session state and return to login page
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()  # Rerun the app to show the login page

    st.sidebar.markdown("---")
    # Navigation options: Feed or Upload
    page = st.sidebar.radio("Navigate:", ["🏠 Feed", "📸 Upload"])

    # Display the selected page
    if page == "🏠 Feed":
        feed_page()  # Show social media feed
    else:
        upload_page()  # Show upload interface