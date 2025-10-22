"""End-to-end integration tests for PDF to PNG converter."""

import logging

import pymupdf

from main import main


class TestEndToEnd:
    """End-to-end integration tests."""

    def test_full_conversion_flow(self, tmp_path, monkeypatch):
        """Test complete conversion flow from PDF folder to PNG output."""
        pdf_folder = tmp_path / "test_document_pdf"
        pdf_folder.mkdir()

        pdf_file = pdf_folder / "document.pdf"
        doc = pymupdf.open()
        doc.new_page(width=612, height=792)
        doc.save(pdf_file)
        doc.close()

        monkeypatch.chdir(tmp_path)
        result = main([])

        assert result == 0
        assert (pdf_folder / "document_png").exists() == True
        assert (pdf_folder / "document_png" / "01_document_pg_01.png").exists() == True

    def test_conversion_with_resolution_and_verbose_argument(self, tmp_path, monkeypatch, caplog):
        """Test conversion with custom resolution and verbose mode."""
        caplog.set_level(logging.INFO)

        pdf_folder = tmp_path / "high_res_pdf"
        pdf_folder.mkdir()
        pdf_file = pdf_folder / "doc.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\n")

        monkeypatch.chdir(tmp_path)
        _result = main(["-r", "2.0", "-v"])

        assert "Resolution: 2.0x (approximately 144 DPI)" in caplog.messages
