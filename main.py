#!/usr/bin/env python3
"""PDF to PNG Converter - Batch convert PDF documents to PNG images."""

import argparse
import logging
import time
from collections.abc import Callable
from pathlib import Path

import pymupdf

from helpers import (
    find_pdfs,
    generate_page_filename,
    get_output_folder_path,
    log_header,
    log_no_pdfs,
    log_summary,
    progress_callback,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    def positive_float(value: str) -> float:
        try:
            fval = float(value)
        except ValueError as e:
            raise argparse.ArgumentTypeError(f"{value!r} is not a valid float") from e
        if fval <= 0:
            raise argparse.ArgumentTypeError("Resolution must be a positive number greater than 0")
        return fval

    parser = argparse.ArgumentParser(
        description="PDF to PNG Converter - Batch convert PDF documents to PNG images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Convert all PDFs in current directory and nested directories
  %(prog)s --resolution 2.0   # High-resolution conversion
  %(prog)s -r 0.5             # Low-resolution for thumbnails
  %(prog)s -o output          # Output prefix for folder 'output_png'
        """,
    )

    parser.add_argument(
        "-r",
        "--resolution",
        type=positive_float,
        default=1.0,
        help="Resolution factor (default: 1.0, which is 72 DPI). "
        "Use 2.0 for double resolution (144 DPI), 0.5 for half (36 DPI)",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Output directory prefix in form <output>_png "
        "(default: <pdf_name>_png - strips _pdf suffix if present in pdf_name)",
    )

    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose output with detailed progress"
    )

    return parser.parse_args(argv)


def process_pdf_files(
    pdf_files: list[Path], resolution: float, output_prefix: str | None, verbose: bool
) -> tuple[int, int, int]:
    """Process all PDFs and convert to PNG.

    Args:
        pdf_files: List of PDF file paths
        resolution: Resolution factor for conversion
        output_prefix: Optional prefix for output directories
        verbose: Enable verbose output

    Returns:
        Tuple of (processed_count, skipped_count, total_pages)
    """
    processed = 0
    skipped = 0
    total_pages = 0

    for idx, file in enumerate(pdf_files, 1):
        logger.info("")
        logger.info("[%d/%d] Processing: %s", idx, len(pdf_files), file.name)

        output_folder = get_output_folder_path(file, output_prefix)

        callback = progress_callback if verbose else None
        success, pages, error = convert_pdf_to_pngs(file, output_folder, resolution, callback)

        if success:
            logger.info("  ✓ Created: %s/", output_folder.name)
            logger.info("  ✓ Converted %d pages", pages)
            processed += 1
            total_pages += pages
        else:
            logger.error("  Error for %s: %s", file, error)
            skipped += 1

    return processed, skipped, total_pages


def convert_pdf_to_pngs(
    pdf_path: Path,
    output_folder: Path,
    resolution: float = 1.0,
    progress_callback: Callable[[int, int], None] | None = None,
) -> tuple[bool, int, str | None]:
    """Convert all pages of a PDF to PNG images.

    Args:
        pdf_path: Path to the PDF file
        output_folder: Directory where PNG files should be saved
        resolution: Resolution factor for conversion
        progress_callback: Optional function to call with progress updates

    Returns:
        Tuple of (success, pages_converted, error_message)
    """
    try:
        with pymupdf.open(str(pdf_path)) as doc:
            total_pages = len(doc)

            total_page_digits = len(str(total_pages))

            base_name = pdf_path.stem
            if base_name.lower().endswith("_pdf"):
                base_name = base_name[:-4]

            for page_num in range(total_pages):
                page = doc.load_page(page_num)  # type: ignore[attr-defined]  # PyMuPDF stubs miss this attribute

                filename = generate_page_filename(base_name, page_num + 1, total_page_digits)
                output_path = output_folder / filename

                convert_pdf_page_to_png(page, output_path, resolution)

                if progress_callback:
                    progress_callback(page_num + 1, total_pages)

            return True, total_pages, None

    except Exception as e:
        return False, 0, str(e)


def convert_pdf_page_to_png(page: pymupdf.Page, output_path: Path, resolution: float = 1.0) -> None:
    """Convert a single PDF page to PNG image.

    Args:
        page: PyMuPDF page object
        output_path: Path where the PNG should be saved
        resolution: Resolution factor (1.0 = 72 DPI, 2.0 = 144 DPI, etc.)
    """
    if resolution == 1.0:
        pixmap = page.get_pixmap()
    else:
        matrix = pymupdf.Matrix(resolution, resolution)
        pixmap = page.get_pixmap(matrix=matrix)

    pixmap.save(str(output_path))  # type: ignore[attr-defined]  # Present at runtime; missing in stubs


def main(argv: list[str] | None = None) -> int:
    """Main script entry point."""
    args = parse_arguments(argv)

    try:
        log_header()

        pdf_files = find_pdfs(Path.cwd())

        if not pdf_files:
            log_no_pdfs()
            return 0

        logger.info("Found %d PDF file(s) to process", len(pdf_files))

        if args.verbose:
            dpi = int(72 * args.resolution)
            logger.info("Resolution: %.1fx (approximately %d DPI)", args.resolution, dpi)

        start_time = time.time()
        processed, skipped, total_pages = process_pdf_files(
            pdf_files, args.resolution, args.output, args.verbose
        )
        elapsed_time = time.time() - start_time

        log_summary(processed, skipped, total_pages, elapsed_time)

        # Return non-zero exit code if any failures
        return 1 if skipped > 0 else 0

    except KeyboardInterrupt:
        logger.info("")
        logger.info("Operation cancelled by user.")
        return 130
    except Exception as e:
        if args.verbose:
            logger.exception("Unexpected error")
        else:
            logger.error("Unexpected error: %s (use --verbose for stack trace)", e)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
