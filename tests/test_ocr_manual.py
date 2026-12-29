from PIL import Image, ImageDraw, ImageFont
import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

image = Image.new("RGB", (1000,300), "white")
draw = ImageDraw.Draw(image)
draw.text(
    (50,80),
    "LOAN APPLICATION\nApplication: Rahul\nMonthly Income: 50000",
    fill="black"
)

extracted_text = pytesseract.image_to_string(
    image,
    lang="eng"
)

print("OCR RESULT:")
print(extracted_text)