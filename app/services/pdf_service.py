"""PDF generation service."""

import uuid
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from app.core.config import get_settings
from app.core.exceptions import FileProcessingException
from app.core.logging_config import get_logger

logger = get_logger(__name__)


def generate_story_pdf(
    pages: list[dict[str, Any]],
    images: list[bytes],
    child_name: str | None = None,
) -> str:
    """Generate a PDF storybook from pages and images.
    
    Args:
        pages: List of story page dictionaries
        images: List of image bytes for each page
        child_name: Optional child name for PDF metadata
        
    Returns:
        Path to generated PDF file
        
    Raises:
        FileProcessingException: If PDF generation fails
    """
    settings = get_settings()
    
    try:
        logger.info(f"Generating PDF for {len(pages)} pages")
        
        # Create unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"story_{timestamp}_{uuid.uuid4().hex[:8]}.pdf"
        pdf_path = settings.pdf_output_dir / filename
        
        # Ensure output directory exists
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create PDF
        c = canvas.Canvas(str(pdf_path), pagesize=A4)
        width, height = A4
        
        # Set PDF metadata
        c.setTitle(f"AI Storybook{' for ' + child_name if child_name else ''}")
        c.setAuthor("AI Storybook Generator")
        c.setSubject("Children's Story")
        c.setCreator("AI Storybook AI Module")
        
        # Setup text styles
        styles = getSampleStyleSheet()
        story_style = ParagraphStyle(
            'StoryText',
            parent=styles['Normal'],
            fontSize=14,
            leading=20,
            spaceAfter=12,
            fontName='Helvetica',
        )
        
        # Process each page
        for idx, (page, img_bytes) in enumerate(zip(pages, images)):
            logger.debug(f"Adding page {idx + 1} to PDF")
            
            # Add page number
            page_num = page.get("page_number", idx + 1)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(width - 50, height - 30, f"Page {page_num}")
            
            # Add story text
            text = page.get("text", "")
            if text:
                # Create paragraph for better text wrapping
                p = Paragraph(text, story_style)
                
                # Calculate available width
                text_width = width - 2 * inch
                text_height = 1.5 * inch
                
                # Draw paragraph
                p.wrapOn(c, text_width, text_height)
                p.drawOn(c, inch, height - 1.5 * inch)
            
            # Add illustration
            try:
                img = Image.open(BytesIO(img_bytes))
                
                # Save temp image
                temp_img_path = settings.temp_dir / f"temp_{uuid.uuid4().hex}.png"
                img.save(temp_img_path, format="PNG")
                
                # Calculate image dimensions to fit nicely
                img_width = width - 2 * inch
                img_height = height - 4 * inch
                
                # Maintain aspect ratio
                aspect = img.width / img.height
                if img_width / aspect > img_height:
                    img_width = img_height * aspect
                else:
                    img_height = img_width / aspect
                
                # Center image
                x_pos = (width - img_width) / 2
                y_pos = inch
                
                c.drawImage(
                    str(temp_img_path),
                    x_pos,
                    y_pos,
                    width=img_width,
                    height=img_height,
                    preserveAspectRatio=True,
                )
                
                # Clean up temp file
                temp_img_path.unlink(missing_ok=True)
                
            except Exception as e:
                logger.warning(f"Failed to add image to page {page_num}: {e}")
                # Draw placeholder
                c.setStrokeColorRGB(0.8, 0.8, 0.8)
                c.setFillColorRGB(0.9, 0.9, 0.9)
                c.rect(inch, inch, width - 2 * inch, height - 4 * inch, fill=1)
                c.setFillColorRGB(0.5, 0.5, 0.5)
                c.setFont("Helvetica", 12)
                c.drawCentredString(width / 2, height / 2, "Image unavailable")
            
            # Add new page if not last
            if idx < len(pages) - 1:
                c.showPage()
        
        # Save PDF
        c.save()
        
        logger.info(f"PDF generated successfully: {pdf_path}")
        return str(pdf_path)
        
    except Exception as e:
        logger.error(f"PDF generation failed: {e}", exc_info=True)
        raise FileProcessingException(
            f"Failed to generate PDF: {str(e)}",
            details={"error": str(e)},
        )


def cleanup_old_pdfs(days: int = 7) -> int:
    """Clean up PDF files older than specified days.
    
    Args:
        days: Number of days to keep files
        
    Returns:
        Number of files deleted
    """
    settings = get_settings()
    
    try:
        logger.info(f"Cleaning up PDFs older than {days} days")
        
        deleted = 0
        cutoff = datetime.utcnow().timestamp() - (days * 24 * 3600)
        
        for pdf_file in settings.pdf_output_dir.glob("*.pdf"):
            if pdf_file.stat().st_mtime < cutoff:
                pdf_file.unlink()
                deleted += 1
        
        logger.info(f"Deleted {deleted} old PDF files")
        return deleted
        
    except Exception as e:
        logger.error(f"PDF cleanup failed: {e}", exc_info=True)
        return 0
