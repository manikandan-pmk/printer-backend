import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

# Explicitly pull the key from your .env file
# Ensure your .env file has: GEMINI_API_KEY=your_key_here
api_key = os.getenv("GEMINI_API_KEY") 
print(api_key)

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# Pass the api_key to the Client
client = genai.Client(api_key=api_key)

def generate_response(prompt: str):
    # Note: Ensure "gemini-3-flash-preview" is the correct model name for your tier
    response = client.models.generate_content(
        model="gemini-3-flash-preview", # Recommended stable version unless testing preview
        contents=prompt
    )
    return response