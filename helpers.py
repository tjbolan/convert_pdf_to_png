#!/usr/bin/env python3
"""Pure functions for PDF to PNG conversion operations."""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def log_header() -> None:
    """Log application header."""
    logger.info("PDF to PNG Converter v1.0.0")
    logger.info("=" * 25)
    logger.info("Scanning for PDF files...")


def find_pdfs(base_path: Path) -> list[Path]:
    """Find all PDF files in the given directory and subdirectories.

    Args:
        base_path: Directory to search for PDFs

    Returns:
        List of Path objects for PDF files
    """
    return sorted(f for f in base_path.rglob("**/*") if f.is_file() and f.suffix.lower() == ".pdf")


def log_no_pdfs() -> None:
    """Log output when no PDFs are found."""
    logger.info("No PDF documents found in current directory or subdirectories.")
    logger.info("")
    logger.info("Place PDF files anywhere in the directory tree from which the program is run.")
    logger.info("The converter will create PNG folders next to each PDF.")


def get_output_folder_path(pdf_file: Path, output_prefix: str | None = None) -> Path:
    """Generate the output folder path for PNG files next to the PDF.

    Args:
        pdf_file: Path to the PDF file
        output_prefix: Optional prefix for output directory. If None, uses PDF filename

    Returns:
        Path to the output folder (in same directory as PDF)
    """
    if output_prefix:
        output_folder_name = f"{output_prefix}_png"
    else:
        # Use PDF filename without extension
        base_name = pdf_file.stem
        if base_name.lower().endswith("_pdf"):
            base_name = base_name[:-4]
        output_folder_name = f"{base_name}_png"

    output_folder = pdf_file.parent / output_folder_name
    output_folder.mkdir(parents=True, exist_ok=True)

    return output_folder


def progress_callback(current_page: int, total_pages: int) -> None:
    """Display progress for page conversion."""
    logger.info("    Converting page %d/%d", current_page, total_pages)


def generate_page_filename(base_name: str, page_num: int, total_page_digits: int) -> str:
    """Generate standardized filename for a page.

    Args:
        base_name: Base name for the document (without _pdf suffix)
        page_num: Page number (1-indexed)
        total_page_digits: Total count of digits in decimal for all pdf pages

    Returns:
        Formatted filename string
    """
    if total_page_digits < 2:
        total_page_digits = 2

    # Format example: 001_document_name_pg_001.png
    return f"{page_num:0{total_page_digits}d}_{base_name}_pg_{page_num:0{total_page_digits}d}.png"


def log_summary(processed: int, skipped: int, total_pages: int, elapsed_time: float) -> None:
    """Print conversion summary."""
    logger.info("")
    logger.info("Summary:")
    logger.info("-" * 8)
    logger.info("Successfully converted: %d PDFs (%d pages)", processed, total_pages)
    if skipped > 0:
        logger.info("Skipped: %d file(s)", skipped)
    logger.info("Time elapsed: %.1f seconds", elapsed_time)
