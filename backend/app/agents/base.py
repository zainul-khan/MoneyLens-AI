from google import genai
from app.config import settings

class BaseAgent:
    def __init__(self):
        # google-genai client initialization
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model_name = "gemini-2.5-flash"

