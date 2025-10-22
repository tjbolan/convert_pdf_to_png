"""Tests for the helpers module."""

import logging

from helpers import (
    find_pdfs,
    generate_page_filename,
    get_output_folder_path,
    log_header,
    log_no_pdfs,
    log_summary,
    progress_callback,
)


class TestLoggingFunctions:
    """Test logging functionality."""

    def test_log_header(self, caplog):
        """Test header logging."""
        caplog.set_level(logging.INFO)
        log_header()
        assert "PDF to PNG Converter v1.0.0" in caplog.messages
        assert "Scanning for PDF files..." in caplog.messages

    def test_log_no_pdfs(self, caplog):
        """Test no PDFs found logging."""
        caplog.set_level(logging.INFO)
        log_no_pdfs()
        assert "No PDF documents found in current directory or subdirectories." in caplog.messages
        assert "" in caplog.messages  # Empty line
        assert (
            "Place PDF files anywhere in the directory tree from which the program is run."
            in caplog.messages
        )
        assert "The converter will create PNG folders next to each PDF." in caplog.messages

    def test_log_summary(self, caplog):
        """Test summary logging."""
        caplog.set_level(logging.INFO)
        log_summary(processed=3, skipped=1, total_pages=25, elapsed_time=15.5)
        assert "" in caplog.messages  # Empty line
        assert "Summary:" in caplog.messages
        assert "-" * 8 in caplog.messages  # Separator line
        assert "Successfully converted: 3 PDFs (25 pages)" in caplog.messages
        assert "Skipped: 1 file(s)" in caplog.messages
        assert "Time elapsed: 15.5 seconds" in caplog.messages

    def test_log_summary_no_skipped(self, caplog):
        """Test summary logging without skipped files."""
        caplog.set_level(logging.INFO)
        log_summary(processed=2, skipped=0, total_pages=10, elapsed_time=5.0)
        assert "" in caplog.messages  # Empty line
        assert "Summary:" in caplog.messages
        assert "-" * 8 in caplog.messages  # Separator line
        assert "Successfully converted: 2 PDFs (10 pages)" in caplog.messages
        # Check that "Skipped" message is not in any of the messages
        assert not any("Skipped" in msg for msg in caplog.messages)
        assert "Time elapsed: 5.0 seconds" in caplog.messages

    def test_progress_callback(self, caplog):
        """Test progress callback logging."""
        caplog.set_level(logging.INFO)
        progress_callback(5, 10)
        assert "    Converting page 5/10" in caplog.messages


class TestFindPdfs:
    """Test PDF file discovery functionality."""

    def test_find_single_pdf(self, tmp_path):
        """Test finding a single PDF file."""
        pdf_file = tmp_path / "document.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")

        pdfs = find_pdfs(tmp_path)
        assert len(pdfs) == 1
        assert pdfs[0] == pdf_file

    def test_find_multiple_pdfs(self, tmp_path):
        """Test finding multiple PDF files."""
        pdf1 = tmp_path / "doc1.pdf"
        pdf2 = tmp_path / "doc2.pdf"
        txt_file = tmp_path / "regular.txt"

        pdf1.write_bytes(b"%PDF-1.4\n")
        pdf2.write_bytes(b"%PDF-1.4\n")
        txt_file.write_text("text content")

        pdfs = find_pdfs(tmp_path)
        assert len(pdfs) == 2
        assert pdf1 in pdfs
        assert pdf2 in pdfs
        assert txt_file not in pdfs

    def test_find_pdfs_recursive(self, tmp_path):
        """Test finding PDFs recursively in subdirectories."""
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        pdf1 = tmp_path / "doc1.pdf"
        pdf2 = subdir / "doc2.pdf"

        pdf1.write_bytes(b"%PDF-1.4\n")
        pdf2.write_bytes(b"%PDF-1.4\n")

        pdfs = find_pdfs(tmp_path)
        assert len(pdfs) == 2
        assert pdf1 in pdfs
        assert pdf2 in pdfs

    def test_find_pdfs_sorted(self, tmp_path):
        """Test that PDFs are returned sorted."""
        pdf_c = tmp_path / "c_document.pdf"
        pdf_a = tmp_path / "a_document.pdf"
        pdf_b = tmp_path / "b_document.pdf"

        pdf_c.write_bytes(b"%PDF-1.4\n")
        pdf_a.write_bytes(b"%PDF-1.4\n")
        pdf_b.write_bytes(b"%PDF-1.4\n")

        pdfs = find_pdfs(tmp_path)
        assert len(pdfs) == 3
        assert pdfs[0] == pdf_a
        assert pdfs[1] == pdf_b
        assert pdfs[2] == pdf_c

    def test_no_pdfs_found(self, tmp_path):
        """Test when no PDF files exist."""
        pdfs = find_pdfs(tmp_path)
        assert len(pdfs) == 0


class TestGetOutputFolderPath:
    """Test output folder path generation."""

    def test_output_folder_name(self, tmp_path):
        """Test that output folder name is generated correctly."""
        pdf_file = tmp_path / "document.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")
        output_folder = get_output_folder_path(pdf_file)
        assert output_folder.name == "document_png"
        assert output_folder.parent == pdf_file.parent

    def test_output_folder_with_complex_name(self, tmp_path):
        """Test output folder generation with complex names."""
        pdf_file = tmp_path / "my_complex_document_v2.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")
        output_folder = get_output_folder_path(pdf_file)
        assert output_folder.name == "my_complex_document_v2_png"

    def test_output_folder_strips_pdf_suffix(self, tmp_path):
        """Test that _pdf suffix is stripped from folder name."""
        pdf_file = tmp_path / "document_pdf.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")
        output_folder = get_output_folder_path(pdf_file)
        assert output_folder.name == "document_png"

    def test_output_folder_with_custom_prefix(self, tmp_path):
        """Test output folder generation with custom prefix."""
        pdf_file = tmp_path / "document.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")
        output_folder = get_output_folder_path(pdf_file, "output")
        assert output_folder.name == "output_png"
        assert output_folder.parent == pdf_file.parent

    def test_output_folder_creation(self, tmp_path):
        """Test that output folder is actually created."""
        pdf_file = tmp_path / "document.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")
        output_folder = get_output_folder_path(pdf_file)
        assert output_folder.exists()
        assert output_folder.is_dir()


class TestGeneratePageFilename:
    """Test page filename generation."""

    def test_single_digit_pages(self):
        """Test filename generation for PDFs with < 10 pages."""
        filename = generate_page_filename("document", 1, 1)
        assert filename == "01_document_pg_01.png"

        filename = generate_page_filename("document", 9, 1)
        assert filename == "09_document_pg_09.png"

    def test_double_digit_pages(self):
        """Test filename generation for PDFs with 10-99 pages."""
        filename = generate_page_filename("document", 10, 2)
        assert filename == "10_document_pg_10.png"

        filename = generate_page_filename("document", 99, 2)
        assert filename == "99_document_pg_99.png"

    def test_triple_digit_pages(self):
        """Test filename generation for PDFs with 100+ pages."""
        filename = generate_page_filename("document", 1, 3)
        assert filename == "001_document_pg_001.png"

        filename = generate_page_filename("document", 150, 3)
        assert filename == "150_document_pg_150.png"

    def test_with_complex_base_name(self):
        """Test filename generation with complex base names."""
        filename = generate_page_filename("my_complex_document_v2", 1, 2)
        assert filename == "01_my_complex_document_v2_pg_01.png"
