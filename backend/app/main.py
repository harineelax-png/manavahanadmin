from fastapi import FastAPI

app = FastAPI(
    title="My Application API",
    description="Backend API built using FastAPI",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "success": True,
        "message": "Welcome to My Application API"
    }

@app.get("/health")
def health_check():
    return {
        "success": True,
        "status": "healthy"
    }