import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("❌ Gemini API key not found! Did you set it in .env?")
else:
    print("✅ Gemini API key loaded")
