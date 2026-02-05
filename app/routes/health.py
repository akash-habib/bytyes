"""Health check routes."""

from fastapi import APIRouter, status

from app import __version__
from app.core.config import get_settings
from app.core.logging_config import get_logger
from app.models.schemas import HealthCheckResponse

logger = get_logger(__name__)
router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check endpoint",
    description="Check if the service is running and healthy",
)
async def health_check() -> HealthCheckResponse:
    """Perform health check.
    
    Returns:
        Health status of the service
    """
    settings = get_settings()
    
    checks = {
        "api": True,  # If we reach here, API is working
        "storage": _check_storage(),
        "gemini_config": _check_gemini_config(),
    }
    
    # Overall status
    all_healthy = all(checks.values())
    
    return HealthCheckResponse(
        status="healthy" if all_healthy else "unhealthy",
        version=__version__,
        checks=checks,
    )


@router.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness check endpoint",
    description="Check if the service is ready to accept requests",
)
async def readiness_check():
    """Check if service is ready.
    
    Returns:
        Readiness status
    """
    settings = get_settings()
    
    # Check critical dependencies
    if not settings.groq_api_key:
        return {"ready": False, "reason": "Missing API key"}
    
    if not settings.storage_dir.exists():
        return {"ready": False, "reason": "Storage not configured"}
    
    return {"ready": True}


def _check_storage() -> bool:
    """Check if storage is accessible."""
    try:
        settings = get_settings()
        return (
            settings.storage_dir.exists()
            and settings.pdf_output_dir.exists()
            and settings.temp_dir.exists()
        )
    except Exception as e:
        logger.error(f"Storage check failed: {e}")
        return False


def _check_gemini_config() -> bool:
    """Check if Groq API is configured."""
    try:
        settings = get_settings()
        return bool(settings.groq_api_key and settings.groq_api_key.strip())
    except Exception as e:
        logger.error(f"Groq config check failed: {e}")
        return False
