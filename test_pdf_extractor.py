from app.document_processing.pdf_extractor import extract_text_from_pdf

pdf_path = "sample_salary_slip.pdf"
result = extract_text_from_pdf(pdf_path)

print("File:", result["file_name"])
print("Total pages:", result["total_pages"])
print("\nExtracted text:")
print(result["extracted_text"])

print("\nPage information:")

for page in result["pages"]:
    print(page["page_number"], "Has text:", page["has_text"])
print("\nRequires OCR:", result["requires_ocr"])
