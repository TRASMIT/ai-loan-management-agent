import pytest
import pymupdf

from app.document_processing.pdf_extractor import(
    extract_text_from_pdf
)

def create_sample_pdf(path):
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text(
            (50,50),
            "Employee Name: Rahul Sharma"
        )
        page.insert_text(
            (50,80),
            "Monthly Salary: 50000"
        )
        document.save(path)

def test_pdf_text_extraction(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    create_sample_pdf(pdf_path)
    result = extract_text_from_pdf(pdf_path)
    assert result["total_pages"] == 1
    assert "Rahul Sharma" in result["extracted_text"]
    assert "50000" in result["extracted_text"]
    assert result["requires_ocr"] is False

def test_missing_pdf():
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf("missing.pdf")

def test_non_pdf_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello")
    with pytest.raises(ValueError):
        extract_text_from_pdf(file_path)

def test_empty_pdf(tmp_path):

    pdf_path = tmp_path / "empty.pdf"

    # Create a valid PDF with one blank page
    with pymupdf.open() as document:
        document.new_page()
        document.save(pdf_path)

    # The PDF has a page, but no extractable text
    result = extract_text_from_pdf(pdf_path)

    assert result["total_pages"] == 1
    assert result["extracted_text"] == ""
    assert result["requires_ocr"] is True