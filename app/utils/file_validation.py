"""File validation utilities."""

from typing import Literal

from app.core.exceptions import ValidationException


ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/jpg", "image/png"]
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]


def validate_image_file(
    content_type: str,
    filename: str,
    file_size: int,
    max_size: int = 10 * 1024 * 1024,
) -> None:
    """Validate uploaded image file.
    
    Args:
        content_type: MIME type of the file
        filename: Name of the file
        file_size: Size in bytes
        max_size: Maximum allowed size in bytes
        
    Raises:
        ValidationException: If validation fails
    """
    # Check content type
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise ValidationException(
            f"Invalid file type. Allowed types: {', '.join(ALLOWED_IMAGE_TYPES)}",
            details={"content_type": content_type},
        )
    
    # Check extension
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    if f".{ext}" not in ALLOWED_EXTENSIONS:
        raise ValidationException(
            f"Invalid file extension. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
            details={"extension": ext},
        )
    
    # Check file size
    if file_size > max_size:
        raise ValidationException(
            f"File too large. Maximum size: {max_size / (1024*1024):.1f}MB",
            details={"size": file_size, "max_size": max_size},
        )


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = filename.split("/")[-1].split("\\")[-1]
    
    # Replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, "_")
    
    # Limit length
    if len(filename) > 255:
        ext = filename.split(".")[-1] if "." in filename else ""
        base = filename[: 255 - len(ext) - 1]
        filename = f"{base}.{ext}" if ext else base
    
    return filename
