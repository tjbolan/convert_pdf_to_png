"""Tests for the main module."""

import logging

import pytest

from main import main, parse_arguments


class TestParseArguments:
    """Test argument parsing functionality."""

    def test_default_arguments(self):
        """Test default argument values."""
        args = parse_arguments([])
        assert args.resolution == 1.0
        assert args.output is None
        assert args.verbose is False

    def test_resolution_argument(self):
        """Test resolution argument parsing."""
        args = parse_arguments(["-r", "2.0"])
        assert args.resolution == 2.0

        args = parse_arguments(["--resolution", "0.5"])
        assert args.resolution == 0.5

    def test_verbose_argument(self):
        """Test verbose flag parsing."""
        args = parse_arguments(["-v"])
        assert args.verbose is True

        args = parse_arguments(["--verbose"])
        assert args.verbose is True

    def test_output_argument(self):
        """Test output prefix argument parsing."""
        args = parse_arguments(["-o", "output"])
        assert args.output == "output"

        args = parse_arguments(["--output", "custom"])
        assert args.output == "custom"

    def test_combined_arguments(self):
        """Test combining multiple arguments."""
        args = parse_arguments(["-r", "1.5", "-v", "-o", "test"])
        assert args.resolution == 1.5
        assert args.verbose is True
        assert args.output == "test"


class TestMainFunction:
    """Test the main function."""

    def test_main_with_pdfs_success(self, tmp_path, monkeypatch, mocker, caplog):
        """Test successful PDF processing with logging."""
        caplog.set_level(logging.INFO)

        pdf1 = tmp_path / "doc1.pdf"
        pdf2 = tmp_path / "doc2.pdf"
        pdf1.write_bytes(b"%PDF-1.4\n")
        pdf2.write_bytes(b"%PDF-1.4\n")

        mock_doc = mocker.MagicMock()
        mock_doc.__len__.return_value = 5
        mock_doc.__enter__ = mocker.MagicMock(return_value=mock_doc)

        mock_page = mocker.MagicMock()
        mock_pixmap = mocker.MagicMock()
        mock_pixmap.save = mocker.MagicMock()
        mock_page.get_pixmap.return_value = mock_pixmap
        mock_doc.load_page.return_value = mock_page

        mock_open = mocker.patch("pymupdf.open", return_value=mock_doc)
        mocker.patch("pymupdf.Matrix")

        monkeypatch.chdir(tmp_path)
        result = main([])

        assert result == 0
        # Check for exact messages in caplog.messages
        assert "Found 2 PDF file(s) to process" in caplog.messages
        # The summary message should be present
        assert any("Successfully converted: 2 PDFs (10 pages)" in msg for msg in caplog.messages)
        assert mock_open.call_count == 2
        assert mock_pixmap.save.call_count == 10

    def test_main_no_pdfs(self, tmp_path, monkeypatch, caplog):
        """Test main function when no PDFs are found."""
        caplog.set_level(logging.INFO)
        monkeypatch.chdir(tmp_path)
        result = main([])
        assert result == 0
        assert "No PDF documents found in current directory or subdirectories." in caplog.messages

    def test_main_with_failed_conversion(self, tmp_path, monkeypatch, mocker, caplog):
        """Test main function with failed PDF conversion."""
        caplog.set_level(logging.INFO)

        pdf_file = tmp_path / "doc.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")

        _mock_convert = mocker.patch(
            "main.convert_pdf_to_pngs", return_value=(False, 0, "Error message")
        )

        monkeypatch.chdir(tmp_path)
        result = main([])

        assert result == 1
        # Check for the error message format
        expected_error = f"  Error for {pdf_file}: Error message"
        assert expected_error in caplog.messages

    def test_main_with_invalid_arguments(self):
        """Test main function with invalid arguments."""
        with pytest.raises(SystemExit):
            parse_arguments(["-r", "invalid"])

    def test_keyboard_interrupt_handling(self, monkeypatch, caplog):
        """Test that KeyboardInterrupt is handled gracefully."""
        caplog.set_level(logging.INFO)

        def mock_log_header(*_args, **_kwargs):
            raise KeyboardInterrupt()

        monkeypatch.setattr("main.log_header", mock_log_header)
        result = main([])
        assert result == 130  # Standard exit code for interrupted process
        assert "Operation cancelled by user." in caplog.messages

    def test_unexpected_error_handling(self, monkeypatch, caplog):
        """Test handling of unexpected errors."""

        caplog.set_level(logging.INFO)

        def mock_log_header(*_args, **_kwargs):
            raise RuntimeError("Unexpected error")

        monkeypatch.setattr("main.log_header", mock_log_header)
        result = main([])
        assert result == 1
        assert (
            "Unexpected error: Unexpected error (use --verbose for stack trace)" in caplog.messages
        )
