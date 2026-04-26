import os
from google import genai
from google.genai import types

class GeminiSTT:
    def __init__(self):
        self.client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

    async def transcribe(self, audio_data: bytes, mime_type: str):
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",  # <-- Changed this line
            contents=[
                "Transcribe this audio.",
                types.Part.from_bytes(data=audio_data, mime_type=mime_type),
            ],
        )
        return {"text": response.text}

stt_service = GeminiSTT()