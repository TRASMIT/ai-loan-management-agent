from io import BytesIO
from pathlib import Path
import os
import shutil

import pymupdf
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


# Find Tesseract on the current operating system.
# TESSERACT_CMD can explicitly override the detected executable.
TESSERACT_CMD = (
    os.getenv("TESSERACT_CMD")
    or shutil.which("tesseract")
)

# Windows fallback for your existing local installation.
WINDOWS_TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if not TESSERACT_CMD and WINDOWS_TESSERACT_PATH.exists():
    TESSERACT_CMD = str(WINDOWS_TESSERACT_PATH)

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

def extract_text_from_image(image):
    processed_image = preprocessing_image(image)
    extracted_text = pytesseract.image_to_string(
        processed_image,
        lang="eng",
        config="--oem 3 --psm 6"
    )
    return extracted_text.strip()

def extract_text_from_scanned_page(page):
    pixmap = page.get_pixmap(dpi = 200)
    image_bytes = pixmap.tobytes("png")
    image = Image.open(BytesIO(image_bytes))
    return extract_text_from_image(image)

def process_pdf(file_path):
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")
    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")
    extracted_pages = []
    with pymupdf.open(file_path) as document:
        if document.page_count == 0:
            raise ValueError("The PDF contains no pages.")
        for page_number, page in enumerate(document):
            text = page.get_text("text").strip()

            extraction_method = "TEXT_EXTRACTION"

            if not text:
                text = extract_text_from_scanned_page(page)
                extraction_method = "OCR"
            extracted_pages.append({
                "page_number": page_number + 1,
                "text": text,
                "extraction_method": extraction_method,
                "text_found": bool(text)
            })
    full_text = "\n".join(
        page["text"] for page in extracted_pages
    )
    return{
        "file_name": file_path.name,
        "total_pages": len(extracted_pages),
        "extracted_text": full_text,
        "pages": extracted_pages
    }


def extract_text_from_scanned_pdf(file_path):
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")
    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")
    extracted_pages = []
    with pymupdf.open(file_path) as document:
        if document.page_count== 0:
            raise ValueError("The PDF contains no pages.")
        for page_number, page in enumerate(document):
            pixmap = page.get_pixmap(dpi=200)

            image_bytes = pixmap.tobytes("png")
            image = Image.open(BytesIO(image_bytes))

            text = extract_text_from_image(image)

            extracted_pages.append({
                "page_number": page_number + 1,
                "text": text
            })
    return{
        "file_name": file_path.name,
        "total_pages":len(extracted_pages),
        "extracted_text": "\n".join(
            page["text"] for page in extracted_pages
        ),
        "pages": extracted_pages
    }

def preprocessing_image(image):
    image = ImageOps.grayscale(image)
    image =image.resize(
        (image.width * 2, image.height * 2),
        Image.Resampling.LANCZOS        
    )

    image = ImageEnhance.Contrast(image).enhance(2.0)
    image = image.filter(ImageFilter.SHARPEN)
    image = image.point(
        lambda pixel: 255 if pixel > 160 else 0
    )
    return image

def extract_text_with_confidence(image):
    processed_image = preprocessing_image(image)

    data = pytesseract.image_to_data(
        processed_image,
        lang="eng",
        config="--oem 3 --psm 6",
        output_type=pytesseract.Output.DICT

    )

    words = []
    confidences = []

    for index, word, in enumerate(data["text"]):
        word = word.strip()
        if word:
            confidence = float(data["conf"][index])
            words.append(word)
            if confidence >= 0:
                confidences.append(confidence)
    extracted_text = " ".join(words)

    average_confidence = (
        sum(confidences) / len(confidences)
        if confidences else 0
   
   
    )

    return{
        "text": extracted_text,
        "average_confidence":round(average_confidence, 2)
    }