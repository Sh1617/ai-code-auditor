
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in backend/.env")


# Configure automatic HTTP retries
retry_options = types.HttpRetryOptions(
    attempts=3,
    initial_delay=1.0,
    max_delay=10.0,
    exp_base=2.0,
    jitter=1.0,
    http_status_codes=[429, 500, 502, 503, 504]
)

# Initialize Gemini client with retry configuration
client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        retry_options=retry_options
    )
)


def test_gemini_connection():
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Reply with exactly: Gemini connection successful."
    )

    return response.text
