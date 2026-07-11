import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

# Retrieve API Key from either environment variable name
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API Key not found. Please set GOOGLE_API_KEY or GEMINI_API_KEY in your .env file.")

# Using gemini/gemini-2.5-flash as originally configured
llm = LLM(
    model="gemini/gemini-2.5-flash",
    api_key=api_key
)