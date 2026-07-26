from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import uuid, os
from dotenv import load_dotenv
from backend.speech_to_text import transcribe_audio
from .summary import summarize_text
from backend.quiz_generator import generate_quiz

load_dotenv()
app = FastAPI(title="AI Lecture Companion")

app.add_middleware(CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

task_store = {}

@app.post("/api/upload")
async def upload_lecture(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    if not file.filename.endswith(('.mp3', '.wav', '.ogg')):
        raise HTTPException(415, "Chi chap nhan .mp3 / .wav / .ogg")

    task_id = str(uuid.uuid4())
    file_path = "uploads/" + task_id + "_" + file.filename
    with open(file_path, "wb") as f:
        f.write(await file.read())

    task_store[task_id] = {"status": "PROCESSING", "progress": 0}
    background_tasks.add_task(run_pipeline, task_id, file_path)
    return {"task_id": task_id, "status": "PROCESSING"}

async def run_pipeline(task_id, file_path):
    try:
        task_store[task_id]["progress"] = 20
        transcript = await transcribe_audio(file_path)
        task_store[task_id]["progress"] = 60
        summary = await summarize_text(transcript)
        task_store[task_id]["progress"] = 90
        quiz = await generate_quiz(summary)
        task_store[task_id].update({
            "status": "COMPLETED", "progress": 100,
            "transcript": transcript, "summary": summary, "quiz": quiz
        })
    except Exception as e:
        task_store[task_id] = {"status": "FAILED", "error": str(e)}

@app.get("/api/status/{task_id}")
def get_status(task_id):
    if task_id not in task_store:
        raise HTTPException(404, "Task khong ton tai")
    return task_store[task_id]