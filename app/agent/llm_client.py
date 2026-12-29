
import os
from dotenv import load_dotenv
from google import genai
import time
# Load environment variables from .env
load_dotenv()

# Read Gemini configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

# Check configuration
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

if not GEMINI_MODEL:
    raise ValueError("GEMINI_MODEL is missing from .env")

# Create Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def generate_llm_response(prompt: str) -> str:
    """
    Send a prompt to Gemini.
    Retry temporary failures up to three times.
    """

    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except Exception as error:
            error_message = str(error)

            temporary_error = any(
                code in error_message
                for code in ["503", "429", "500", "502"]
            )

            if not temporary_error:
                raise

            if attempt == max_attempts - 1:
                raise

            wait_time = 2 ** (attempt + 1)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    raise RuntimeError("Gemini request failed.")
