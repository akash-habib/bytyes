"""Admin routes for story template management."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.exceptions import AppException, FileProcessingException, ValidationException
from app.core.logging_config import get_logger
from app.models.schemas import ErrorResponse, StoryResponse
from app.services.image_service import (
    generate_character_image,
    generate_page_images,
    process_uploaded_photo,
)
from app.services.pdf_service import generate_story_pdf
from app.services.storage_service import get_storage
from app.services.story_service import generate_story_template

logger = get_logger(__name__)
router = APIRouter(tags=["Admin"])
settings = get_settings()


@router.post(
    "/create-story-template",
    response_model=StoryResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
        502: {"model": ErrorResponse, "description": "External API error"},
    },
    summary="Create a new story template",
    description="Generate a new story template with AI-generated content and illustrations",
)
async def create_story_template(
    age: int = Form(..., ge=2, le=12, description="Target age for the story"),
    direction: str = Form(..., min_length=5, max_length=200, description="Story theme or direction"),
    photo: UploadFile = File(..., description="Child photo for character generation"),
) -> StoryResponse:
    """Create a new story template.
    
    This endpoint:
    1. Validates input parameters
    2. Processes the uploaded photo
    3. Generates story content using AI
    4. Generates character and page illustrations
    5. Creates a PDF storybook
    6. Stores the template for reuse
    
    Args:
        age: Target age (2-12 years)
        direction: Story theme/direction
        photo: Child photo (JPEG/PNG, max 10MB)
        
    Returns:
        Story response with template ID and PDF path
    """
    logger.info(f"Creating story template - age: {age}, theme: {direction}")
    
    try:
        # Validate file type
        if photo.content_type not in ["image/jpeg", "image/jpg", "image/png"]:
            raise ValidationException(
                "Invalid file type. Only JPEG and PNG images are allowed.",
                details={"content_type": photo.content_type},
            )
        
        # Read and validate file size
        photo_bytes = await photo.read()
        if len(photo_bytes) > settings.max_upload_size:
            raise ValidationException(
                f"File too large. Maximum size is {settings.max_upload_size / (1024*1024):.1f}MB",
                details={"size": len(photo_bytes), "max_size": settings.max_upload_size},
            )
        
        # Process photo
        processed_photo = await process_uploaded_photo(photo_bytes)
        
        # Generate story template
        pages = await generate_story_template(age, direction)
        
        # Generate images
        logger.info("Generating character and page images")
        character_image = await generate_character_image(processed_photo)
        page_images = await generate_page_images(pages)
        
        # Generate PDF
        pdf_path = generate_story_pdf(pages, page_images)
        
        # Save template
        storage = get_storage()
        template_id = storage.save_template(pages, age, direction)
        
        logger.info(f"Story template created successfully: {template_id}")
        
        return StoryResponse(
            template_id=template_id,
            pdf_url=pdf_path,
            status="success",
        )
        
    except AppException as e:
        logger.error(f"Application error: {e.message}", exc_info=True)
        raise HTTPException(
            status_code=e.status_code,
            detail={
                "error": e.__class__.__name__,
                "message": e.message,
                "details": e.details,
            },
        )
    except Exception as e:
        logger.error(f"Unexpected error creating story template: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "details": {"error": str(e)},
            },
        )


@router.get(
    "/templates",
    summary="List all story templates",
    description="Retrieve a list of all available story templates",
)
async def list_templates(limit: int = 50):
    """List all story templates.
    
    Args:
        limit: Maximum number of templates to return (default: 50)
        
    Returns:
        List of story templates
    """
    try:
        storage = get_storage()
        templates = storage.list_templates(limit=limit)
        
        return {
            "templates": [t.model_dump() for t in templates],
            "count": len(templates),
        }
        
    except Exception as e:
        logger.error(f"Failed to list templates: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "InternalServerError",
                "message": "Failed to retrieve templates",
            },
        )


@router.delete(
    "/templates/{template_id}",
    summary="Delete a story template",
    description="Delete a specific story template by ID",
)
async def delete_template(template_id: str):
    """Delete a story template.
    
    Args:
        template_id: Template ID to delete
        
    Returns:
        Success message
    """
    try:
        storage = get_storage()
        deleted = storage.delete_template(template_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "NotFound",
                    "message": f"Template not found: {template_id}",
                },
            )
        
        return {"message": "Template deleted successfully", "template_id": template_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete template: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "InternalServerError",
                "message": "Failed to delete template",
            },
        )
