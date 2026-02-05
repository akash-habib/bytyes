"""Custom exceptions for the application."""

from typing import Any, Optional


class AppException(Exception):
    """Base exception for application errors."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize application exception.
        
        Args:
            message: Error message
            status_code: HTTP status code
            details: Additional error details
        """
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationException(AppException):
    """Exception for validation errors."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message, status_code=422, details=details)


class GeminiAPIException(AppException):
    """Exception for Gemini API errors."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message, status_code=502, details=details)


class TemplateNotFoundException(AppException):
    """Exception when story template is not found."""

    def __init__(self, template_id: str) -> None:
        super().__init__(
            f"Template not found: {template_id}",
            status_code=404,
            details={"template_id": template_id},
        )


class FileProcessingException(AppException):
    """Exception for file processing errors."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message, status_code=500, details=details)


class StorageException(AppException):
    """Exception for storage-related errors."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message, status_code=500, details=details)
