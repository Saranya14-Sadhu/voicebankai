import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env file
load_dotenv()

# Check both GOOGLE_API_KEY and GEMINI_API_KEY
API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("API Key not found. Please set GOOGLE_API_KEY or GEMINI_API_KEY in your .env file.")

# Configure Gemini
genai.configure(api_key=API_KEY)

# Use gemini-2.0-flash as originally configured
model = genai.GenerativeModel("gemini-2.0-flash")

def ask_gemini(prompt: str) -> str:
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API call failed: {e}")
        return "Error calling Gemini model. Please check API credentials."