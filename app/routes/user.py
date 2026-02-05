"""User routes for story customization."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.core.exceptions import AppException, TemplateNotFoundException, ValidationException
from app.core.logging_config import get_logger
from app.models.schemas import ErrorResponse, StoryResponse
from app.services.image_service import (
    generate_character_image,
    generate_page_images,
    process_uploaded_photo,
)
from app.services.pdf_service import generate_story_pdf
from app.services.storage_service import get_storage
from app.services.story_service import customize_story_text

logger = get_logger(__name__)
router = APIRouter(tags=["User"])
settings = get_settings()


@router.post(
    "/customize-story",
    response_model=StoryResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        404: {"model": ErrorResponse, "description": "Template not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Customize a story for a specific child",
    description="Personalize an existing story template with a child's name and photo",
)
async def customize_story(
    template_id: str = Form(..., description="Story template ID"),
    child_name: str = Form(..., min_length=1, max_length=50, description="Child's name"),
    photo: UploadFile = File(..., description="Child photo for character generation"),
) -> StoryResponse:
    """Customize a story template for a specific child.
    
    This endpoint:
    1. Retrieves the selected story template
    2. Personalizes the text with the child's name
    3. Processes the child's photo
    4. Generates a custom character illustration
    5. Generates page illustrations
    6. Creates a personalized PDF storybook
    
    Args:
        template_id: ID of the story template to use
        child_name: Name of the child (used for personalization)
        photo: Child's photo (JPEG/PNG, max 10MB)
        
    Returns:
        Story response with template ID and PDF path
    """
    logger.info(f"Customizing story - template: {template_id}, child: {child_name}")
    
    try:
        # Validate child name
        child_name = child_name.strip()
        if not child_name:
            raise ValidationException("Child name cannot be empty")
        
        if not all(c.isalpha() or c in " -'" for c in child_name):
            raise ValidationException(
                "Child name contains invalid characters. Only letters, spaces, hyphens, and apostrophes allowed."
            )
        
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
        
        # Retrieve template
        storage = get_storage()
        template = storage.get_template(template_id)
        
        # Customize story text
        base_pages = [page.model_dump() for page in template.pages]
        customized_pages = await customize_story_text(base_pages, child_name)
        
        # Process photo
        processed_photo = await process_uploaded_photo(photo_bytes)
        
        # Generate images
        logger.info("Generating character and page images")
        character_image = await generate_character_image(processed_photo)
        page_images = await generate_page_images(customized_pages)
        
        # Generate personalized PDF
        pdf_path = generate_story_pdf(customized_pages, page_images, child_name)
        
        logger.info(f"Story customized successfully for {child_name}")
        
        return StoryResponse(
            template_id=template_id,
            pdf_url=pdf_path,
            status="success",
        )
        
    except TemplateNotFoundException as e:
        logger.warning(f"Template not found: {template_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": e.__class__.__name__,
                "message": e.message,
                "details": e.details,
            },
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
        logger.error(f"Unexpected error customizing story: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "InternalServerError",
                "message": "An unexpected error occurred",
                "details": {"error": str(e)},
            },
        )


@router.get(
    "/template/{template_id}",
    summary="Get template details",
    description="Retrieve details of a specific story template",
)
async def get_template_details(template_id: str):
    """Get details of a specific story template.
    
    Args:
        template_id: Template ID
        
    Returns:
        Template details
    """
    try:
        storage = get_storage()
        template = storage.get_template(template_id)
        
        return template.model_dump()
        
    except TemplateNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": e.__class__.__name__,
                "message": e.message,
                "details": e.details,
            },
        )
    except Exception as e:
        logger.error(f"Failed to retrieve template: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "InternalServerError",
                "message": "Failed to retrieve template",
            },
        )
