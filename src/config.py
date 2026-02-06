import os
from dotenv import load_dotenv

load_dotenv()

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# Default to mock if no keys are found
if not GEMINI_API_KEY and not OPENAI_API_KEY:
    SCRIPT_PROVIDER = "mock"
else:
    SCRIPT_PROVIDER = os.getenv("SCRIPT_PROVIDER", "gemini")
