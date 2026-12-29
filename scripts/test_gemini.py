import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key = os.getenv("GEMINI_API_KEY")
)
response = client.models.generate_content(
    model=os.getenv("GEMINI_MODEL"),
    contents=(
        "Explain what a debt-to-income ratio of 37.25% "
        "means to a loan officer. Do not approve or reject "
        "the loan."
    )
)

print("\n=============== GEMINI RESPONSE ==============\n")
print(response.text)