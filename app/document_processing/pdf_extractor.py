import pymupdf
from pathlib import Path

def extract_text_from_pdf(file_path):
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF not found: {file_path}"
        )
    if file_path.suffix.lower() != ".pdf":
        raise ValueError(
            "Only PDF files are supported."
        )
    extracted_pages = []

    with pymupdf.open(file_path) as document:
        if document.page_count == 0:
            raise ValueError(
                "The PDF contains no pages"
            )

        for page_number, page in enumerate(document):
            page_text = page.get_text("text").strip()

            extracted_pages.append({
                "page_number": page_number+1,
                "text": page_text,
                "has_text": bool(page_text)
            })
    full_text = "\n".join(
        page["text"] for page in extracted_pages
    )
    return{
        "file_name": file_path.name,
        "total_pages": len(extracted_pages),
        "extracted_text": full_text,
        "pages": extracted_pages,
        "requires_ocr": not bool(full_text)
    }