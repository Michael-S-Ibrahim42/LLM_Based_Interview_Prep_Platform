import os
import time
from google import genai

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_KEY:
    raise RuntimeError("GEMINI_API_KEY not set in environment")

client = genai.Client(api_key=GEMINI_KEY)

def generate_questions(prompt: str, model: str = "gemini-2.5-pro", retry: int = 2) -> str:
    """
    Returns the raw text from Gemini. The caller will parse/clean it.
    """
    for attempt in range(retry + 1):
        try:
            resp = client.models.generate_content(model=model, contents=prompt)
            return getattr(resp, "text", str(resp))
        except Exception:
            if attempt < retry:
                time.sleep(1 + attempt * 2)
                continue
            raise
