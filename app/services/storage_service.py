"""Storage service for templates and files."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.core.exceptions import StorageException, TemplateNotFoundException
from app.core.logging_config import get_logger
from app.models.schemas import StoryTemplate

logger = get_logger(__name__)


class TemplateStorage:
    """Storage manager for story templates."""

    def __init__(self) -> None:
        """Initialize template storage."""
        self.settings = get_settings()
        self.storage_file = self.settings.storage_dir / "templates.json"
        self._ensure_storage()

    def _ensure_storage(self) -> None:
        """Ensure storage file exists."""
        if not self.storage_file.exists():
            self.storage_file.parent.mkdir(parents=True, exist_ok=True)
            self.storage_file.write_text("{}")

    def _load_templates(self) -> dict[str, Any]:
        """Load templates from storage file."""
        try:
            content = self.storage_file.read_text()
            return json.loads(content)
        except Exception as e:
            logger.error(f"Failed to load templates: {e}", exc_info=True)
            return {}

    def _save_templates(self, templates: dict[str, Any]) -> None:
        """Save templates to storage file."""
        try:
            self.storage_file.write_text(json.dumps(templates, indent=2, default=str))
        except Exception as e:
            logger.error(f"Failed to save templates: {e}", exc_info=True)
            raise StorageException(f"Failed to save templates: {str(e)}")

    def save_template(
        self,
        pages: list[dict[str, Any]],
        age: int,
        direction: str,
    ) -> str:
        """Save a story template.
        
        Args:
            pages: Story pages
            age: Target age
            direction: Story theme
            
        Returns:
            Template ID
            
        Raises:
            StorageException: If save fails
        """
        try:
            template_id = str(uuid.uuid4())
            
            template_data = {
                "id": template_id,
                "age": age,
                "direction": direction,
                "pages": pages,
                "created_at": datetime.utcnow().isoformat(),
            }
            
            templates = self._load_templates()
            templates[template_id] = template_data
            self._save_templates(templates)
            
            logger.info(f"Template saved: {template_id}")
            return template_id
            
        except Exception as e:
            logger.error(f"Failed to save template: {e}", exc_info=True)
            raise StorageException(f"Failed to save template: {str(e)}")

    def get_template(self, template_id: str) -> StoryTemplate:
        """Retrieve a story template.
        
        Args:
            template_id: Template ID
            
        Returns:
            Story template
            
        Raises:
            TemplateNotFoundException: If template not found
        """
        try:
            templates = self._load_templates()
            
            if template_id not in templates:
                logger.warning(f"Template not found: {template_id}")
                raise TemplateNotFoundException(template_id)
            
            template_data = templates[template_id]
            logger.info(f"Template retrieved: {template_id}")
            
            return StoryTemplate(**template_data)
            
        except TemplateNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to retrieve template: {e}", exc_info=True)
            raise StorageException(f"Failed to retrieve template: {str(e)}")

    def list_templates(self, limit: int = 50) -> list[StoryTemplate]:
        """List all templates.
        
        Args:
            limit: Maximum number of templates to return
            
        Returns:
            List of story templates
        """
        try:
            templates = self._load_templates()
            
            # Sort by created_at descending
            sorted_templates = sorted(
                templates.values(),
                key=lambda x: x.get("created_at", ""),
                reverse=True,
            )
            
            return [
                StoryTemplate(**t)
                for t in sorted_templates[:limit]
            ]
            
        except Exception as e:
            logger.error(f"Failed to list templates: {e}", exc_info=True)
            return []

    def delete_template(self, template_id: str) -> bool:
        """Delete a template.
        
        Args:
            template_id: Template ID
            
        Returns:
            True if deleted, False if not found
        """
        try:
            templates = self._load_templates()
            
            if template_id in templates:
                del templates[template_id]
                self._save_templates(templates)
                logger.info(f"Template deleted: {template_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to delete template: {e}", exc_info=True)
            raise StorageException(f"Failed to delete template: {str(e)}")


# Global storage instance
_storage: TemplateStorage | None = None


def get_storage() -> TemplateStorage:
    """Get the global storage instance."""
    global _storage
    if _storage is None:
        _storage = TemplateStorage()
    return _storage
