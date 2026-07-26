from dotenv import load_dotenv
load_dotenv()
import os
from groq import AsyncGroq

client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

async def transcribe_audio(file_path):
    with open(file_path, "rb") as f:
        resp = await client.audio.transcriptions.create(
            model="whisper-large-v3",
            file=f,
            response_format="text"
        )
    return resp