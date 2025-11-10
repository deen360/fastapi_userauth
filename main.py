import uvicorn


if __name__ == "__main__":
    # Run the application with hot-reloading app;app:app means the app function inside app.py file in app folder
    uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reload=True)