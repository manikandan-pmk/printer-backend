import os
import asyncio
import numpy as np
import sounddevice as sd
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. SETUP CLIENT
load_dotenv()
# Removing the manual http_options allows the SDK to negotiate the best endpoint
client = genai.Client()

# --- AUDIO SETTINGS ---
RECORD_RATE = 16000  
PLAY_RATE = 24000    
CHANNELS = 1
CHUNK_SIZE = 512

mic_queue = asyncio.Queue()

def callback(indata, frames, time, status):
    if status:
        print(f"Error: {status}")
    loop.call_soon_threadsafe(mic_queue.put_nowait, indata.copy())

async def send_audio(session):
    print("🎙️ LIVE! You can start speaking now...")
    while True:
        data = await mic_queue.get()
        audio_i16 = (data * 32767).astype(np.int16).tobytes()
        await session.send_realtime_input(
            media=types.Blob(data=audio_i16, mime_type="audio/pcm;rate=16000")
        )

async def receive_audio(session):
    with sd.OutputStream(samplerate=PLAY_RATE, channels=CHANNELS, dtype='int16') as stream:
        async for response in session.receive():
            if response.server_content and response.server_content.model_turn:
                for part in response.server_content.model_turn.parts:
                    if part.inline_data:
                        audio_data = np.frombuffer(part.inline_data.data, dtype=np.int16)
                        stream.write(audio_data)

async def main():
    global loop
    loop = asyncio.get_running_loop()
    
    # 2. UPDATED CONFIG FOR POLICY COMPLIANCE
    config = {
        "response_modalities": ["AUDIO"],
        "speech_config": {
            "voice_config": {
                "prebuilt_voice_config": {"voice_name": "Puck"}
            }
        },"system_instruction": "Understand English but respond in Tamil."
    }

    print("Connecting to Gemini Live...")
    
    # 3. USE THE SPECIFIC NATIVE AUDIO MODEL NAME
    model_id = "gemini-2.5-flash-native-audio-preview-12-2025"
    
    async with client.aio.live.connect(model=model_id, config=config) as session:
        print("✅ Connected!")
        with sd.InputStream(samplerate=RECORD_RATE, channels=CHANNELS, callback=callback, blocksize=CHUNK_SIZE):
            await asyncio.gather(send_audio(session), receive_audio(session))

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Session ended.")