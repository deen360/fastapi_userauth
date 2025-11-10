# Simple Social - A FastAPI Social Media Application

Simple Social is a modern social media application built with FastAPI, SQLAlchemy, and Streamlit. It allows users to register, upload photos and videos, create posts with captions, and view a social media feed.

## Features

- **User Authentication**: Complete user registration, login, password reset, and email verification
- **Media Upload**: Upload images and videos with captions
- **Social Feed**: View a chronological feed of posts from all users
- **Post Management**: Create, view, and delete your own posts
- **Secure Authentication**: JWT-based authentication system
- **Cloud Storage**: ImageKit.io for media file storage and transformation
- **Responsive UI**: Streamlit-based frontend interface

## Tech Stack

- **Backend**: FastAPI
- **Database**: SQLAlchemy with async support
- **Authentication**: FastAPI-Users
- **Frontend**: Streamlit
- **Media Storage**: ImageKit.io
- **Database**: SQLite (for development) / PostgreSQL (for production)

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- An ImageKit.io account for media storage

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd fast_tutorial
```

2. Install uv package manager:
```bash
pip install uv
```

3. Install project dependencies:
```bash
uv pip install -r requirements.txt
# Or if using Pipfile:
pip install pipenv
pipenv install
```

4. Set up environment variables by creating a `.env` file in the project root:
```bash
IMAGEKIT_PRIVATE_KEY=your_imagekit_private_key
IMAGEKIT_PUBLIC_KEY=your_imagekit_public_key
IMAGEKIT_URL=your_imagekit_url_endpoint
```

## Configuration

1. The application uses SQLite by default for development. To use PostgreSQL for production:
   - Uncomment the PostgreSQL DATABASE_URL in `app/db.py`
   - Update the connection string with your PostgreSQL credentials

2. For ImageKit configuration:
   - Sign up at [ImageKit.io](https://imagekit.io)
   - Get your private key, public key, and URL endpoint
   - Add them to your `.env` file

## Running the Application

### Backend (API Server)

1. Run the FastAPI server:
```bash
uvicorn app.app:app --reload
```
Or if using the main.py entry point:
```bash
python main.py
```

2. The API will be available at `http://localhost:8000`

3. API documentation will be available at `http://localhost:8000/docs`

### Frontend (Streamlit UI)

1. Run the Streamlit frontend:
```bash
streamlit run app/frontend.py
```

2. The UI will be available at `http://localhost:8000` (typically on a different port, check the terminal output)

## API Endpoints

### Authentication
- `POST /auth/jwt/login` - User login
- `POST /auth/register` - User registration
- `POST /auth/forgot-password` - Password reset request
- `POST /auth/verify` - Email verification

### User Management
- `GET /users/me` - Get current user info
- `PATCH /users/me` - Update current user info

### Posts
- `POST /upload` - Upload media with caption
- `GET /feed` - Get social media feed
- `DELETE /posts/{post_id}` - Delete a post

## Project Structure

```
fast_tutorial/
├── app/                    # Main application code
│   ├── app.py             # Main FastAPI application with endpoints
│   ├── db.py              # Database models and connections
│   ├── schemas.py         # Pydantic data schemas
│   ├── users.py           # User management and authentication
│   ├── frontend.py        # Streamlit frontend
│   ├── images.py          # ImageKit configuration
│   └── tutorial.py        # Tutorial API endpoints
├── main.py               # Application entry point
├── Pipfile               # Project dependencies (Pipenv)
├── pyproject.toml        # Project metadata and configuration
├── .env                  # Environment variables
├── .gitignore            # Git ignore configuration
└── README.md             # Project documentation
```

## Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
IMAGEKIT_PRIVATE_KEY=your_imagekit_private_key
IMAGEKIT_PUBLIC_KEY=your_imagekit_public_key
IMAGEKIT_URL=your_imagekit_url_endpoint
# DATABASE_URL=postgresql+asyncpg://user:password@localhost/dbname  # Uncomment for PostgreSQL
```

## Development

1. **Setting up for development**:
```bash
pip install pipenv
pipenv install --dev
pipenv shell
```

2. **Running tests** (if available):
```bash
pytest
```

3. **Formatting code**:
```bash
black .
```

4. **Checking code quality**:
```bash
flake8
```

## Deployment

For production deployment:

1. Switch from SQLite to PostgreSQL by updating the DATABASE_URL in `app/db.py`
2. Use a production ASGI server like uvicorn with gunicorn:
```bash
gunicorn app.app:app -w 4 -k uvicorn.workers.UvicornWorker
```
3. Set up proper environment variables on your hosting platform
4. Configure a reverse proxy (nginx) for serving static content and SSL termination

## Security Considerations

- JWT tokens expire after 1 hour
- Passwords are hashed using secure algorithms
- File uploads are validated for type and size
- SQL injection is prevented through SQLAlchemy ORM
- Always store sensitive keys in environment variables, never in code

## Troubleshooting

- If you encounter issues with database migrations, ensure you're using the correct database URL
- For ImageKit issues, verify your API keys and endpoint URL are correct
- If the frontend can't connect to the backend, ensure both are running on the expected ports

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- FastAPI for the excellent web framework
- FastAPI-Users for the authentication system
- Streamlit for the easy UI development
- ImageKit.io for the media management service