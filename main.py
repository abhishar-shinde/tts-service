from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
from enum import Enum

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from tts_engine import QwenTTSWrapper

# Configure logging early so child workers inherit settings
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

# ==========================================
# LOAD MODEL ONCE AT STARTUP
# ==========================================
print("Loading Qwen TTS Model into memory. Please wait...")
# Load the model when the app starts
tts_engine = QwenTTSWrapper()
print("Model loaded successfully!")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Simple request logging middleware to ensure requests are logged
@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(
        f"Completed request: {request.method} {request.url.path} -> {response.status_code}"
    )
    return response


class ScriptScene(BaseModel):
    visual_prompt: str
    narration: str


class AvailableSpeakers(str, Enum):
    RYAN = "Ryan"
    AIDEN = "Aiden"
    VIVIAN = "Vivian"
    SERENA = "Serena"
    UNCLE_FU = "Uncle_Fu"
    DYLAN = "Dylan"
    ERIC = "Eric"
    ONO_ANNA = "Ono_Anna"
    SOHEE = "Sohee"


class ScriptAudioRequest(BaseModel):
    script: List[ScriptScene]  # Accepts your JSON array
    speaker: str = "Ryan"  # Adjust based on your Qwen setup
    instruction: str = "Speak naturally and clearly."


@app.post("/generate-audio")
async def generate_audio_endpoint(request: ScriptAudioRequest):
    try:
        # 1. Extract and combine all the narration text
        # We add a small space between sections so the AI takes a natural breath
        full_narration = " ".join([scene.narration.strip() for scene in request.script])

        # 2. Pass the combined script to the model wrapper
        speaker = request.speaker or "Ryan"
        instruction = request.instruction
        output_file_path = tts_engine.generate_audio(
            full_narration, speaker, instruction
        )

        # 3. Validation
        if not os.path.exists(output_file_path):
            raise HTTPException(status_code=500, detail="Audio file not created.")

        # 4. Return the actual audio file
        return FileResponse(
            output_file_path, media_type="audio/wav", filename="final_voiceover.wav"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS Engine Error: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
