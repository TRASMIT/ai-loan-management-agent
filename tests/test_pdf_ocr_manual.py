from pathlib import Path
import pymupdf
from app.document_processing.ocr import process_pdf

def create_scanned_pdf(file_path):
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (1200,400), "white")
    draw = ImageDraw.Draw(image)
    draw.text(
        (50,80),
        "LOAN APPLICATION\nApplicant: Rahul\nMonthly Income: 50000",
        fill="black"
    )
    image_path = file_path.parent / "loan_testing.png"
    image.save(image_path)

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_image(
            page.rect,
            filename=str(image_path)
        )
        document.save(file_path)
    image_path.unlink()

def test_scanned_pdf():
    pdf_path = Path("data/test_scanned_loan.pdf")
    pdf_path.parent.mkdir(exist_ok=True)
    create_scanned_pdf(pdf_path)
    result = process_pdf(pdf_path)
    print("\nEXTRACTED TEXT:")
    print(result["extracted_text"])

    print("\nEXTRACTION METHOD:")
    print(result["pages"][0]["extraction_method"])

    assert result["pages"][0]["extraction_method"].upper()
    assert "50000" in result["extracted_text"]

    pdf_path.unlink()

if __name__ == "__main__":
    test_scanned_pdf()