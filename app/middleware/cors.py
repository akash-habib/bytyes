"""CORS middleware configuration."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings


def setup_cors(app: FastAPI) -> None:
    """Configure CORS middleware.
    
    Args:
        app: FastAPI application instance
    """
    settings = get_settings()
    
    # Configure allowed origins based on environment
    if settings.app_env == "production":
        allowed_origins = [
            "https://yourdomain.com",
            "https://www.yourdomain.com",
        ]
    else:
        # Allow all origins in development
        allowed_origins = ["*"]
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time"],
    )
