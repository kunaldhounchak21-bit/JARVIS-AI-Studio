
import os
import sys
import cv2
import uuid
import time
import shutil
import threading
import subprocess
from pathlib import Path
from io import BytesIO

import numpy as np
import torch
import torchvision.transforms.functional as F

# BasicSR compatibility
sys.modules["torchvision.transforms.functional_tensor"] = F

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer
from gfpgan import GFPGANer


# ---------------- CONFIG ----------------

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(sys._MEIPASS)
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
    RESOURCE_DIR = BASE_DIR

MODEL_DIR = RESOURCE_DIR / "models"
WORK_DIR = BASE_DIR / "jobs"

REAL_MODEL = MODEL_DIR / "RealESRGAN_x4plus.pth"
FACE_MODEL = MODEL_DIR / "GFPGANv1.4.pth"

MAX_SECONDS = 30
TILE_SIZE = 128
VIDEO_CRF = "17"
VIDEO_PRESET = "medium"
AUDIO_BITRATE = "192k"
FACE_WEIGHT = 0.40

WORK_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="JARVIS AI Video Enhancer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

jobs = {}
jobs_lock = threading.Lock()
engine_lock = threading.Lock()
ai_engine = None


# ---------------- LOAD AI MODELS ----------------

def load_ai_engine():
    global ai_engine

    with engine_lock:
        if ai_engine is not None:
            return ai_engine

        if not torch.cuda.is_available():
            raise RuntimeError("NVIDIA CUDA GPU is unavailable.")

        if not REAL_MODEL.is_file():
            raise FileNotFoundError(f"Missing model: {REAL_MODEL}")

        if not FACE_MODEL.is_file():
            raise FileNotFoundError(f"Missing model: {FACE_MODEL}")

        device = torch.device("cuda")

        print("Loading RealESRGAN model...")

        model = RRDBNet(
            num_in_ch=3,
            num_out_ch=3,
            num_feat=64,
            num_block=23,
            num_grow_ch=32,
            scale=4
        )

        upsampler = RealESRGANer(
            scale=4,
            model_path=str(REAL_MODEL),
            model=model,
            tile=TILE_SIZE,
            tile_pad=10,
            pre_pad=0,
            half=True,
            device=device
        )

        print("Loading GFPGAN model...")

        ai_engine = GFPGANer(
            model_path=str(FACE_MODEL),
            upscale=2,
            arch="clean",
            channel_multiplier=2,
            bg_upsampler=upsampler,
            device=device
        )

        print("JARVIS AI engine loaded successfully.")

        return ai_engine


# ---------------- HEALTH CHECK ----------------

@app.get("/")
def home():
    return {
        "name": "JARVIS AI Video Enhancer",
        "status": "online",
        "gpu": torch.cuda.is_available()
    }


# ---------------- IMAGE ENHANCEMENT ----------------

@app.post("/enhance-image")
async def enhance_image(file: UploadFile = File(...)):

    allowed = (".jpg", ".jpeg", ".png", ".webp")

    if not file.filename.lower().endswith(allowed):
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format."
        )

    try:
        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Empty image file."
            )

        image_array = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="Could not read image."
            )

        engine = load_ai_engine()

        print("Enhancing image...")

        with torch.inference_mode():
            _, _, restored = engine.enhance(
                image,
                has_aligned=False,
                only_center_face=False,
                paste_back=True,
                weight=FACE_WEIGHT
            )

        if restored is None:
            raise RuntimeError("Image enhancement failed.")

        success, encoded = cv2.imencode(".png", restored)

        if not success:
            raise RuntimeError("Could not encode enhanced image.")

        return StreamingResponse(
            BytesIO(encoded.tobytes()),
            media_type="image/png",
            headers={
                "Content-Disposition":
                'attachment; filename="jarvis_enhanced.png"'
            }
        )

    except HTTPException:
        raise

    except Exception as error:
        print("IMAGE ERROR:", str(error))
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ---------------- VIDEO PROCESSING ----------------

def process_video(job_id, input_path, output_path):

    silent_path = output_path.parent / f"{job_id}_silent.mp4"

    try:
        with jobs_lock:
            jobs[job_id]["status"] = "processing"
            jobs[job_id]["progress"] = 0
            jobs[job_id]["message"] = "Loading AI models..."

        engine = load_ai_engine()

        cap = cv2.VideoCapture(str(input_path))

        if not cap.isOpened():
            raise RuntimeError("Could not open uploaded video.")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        if fps <= 0 or total_frames <= 0:
            cap.release()
            raise RuntimeError("Invalid video information.")

        duration = total_frames / fps

        if duration > MAX_SECONDS:
            cap.release()
            raise RuntimeError(
                f"Video exceeds the {MAX_SECONDS}-second limit."
            )

        ret, first_frame = cap.read()

        if not ret:
            cap.release()
            raise RuntimeError("Could not read video frames.")

        with torch.inference_mode():
            _, _, first_restored = engine.enhance(
                first_frame,
                has_aligned=False,
                only_center_face=False,
                paste_back=True,
                weight=FACE_WEIGHT
            )

        if first_restored is None:
            cap.release()
            raise RuntimeError("Could not enhance first frame.")

        height, width = first_restored.shape[:2]

        writer = cv2.VideoWriter(
            str(silent_path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (width, height)
        )

        if not writer.isOpened():
            cap.release()
            raise RuntimeError("Could not create output video.")

        writer.write(first_restored)

        processed = 1

        with jobs_lock:
            jobs[job_id]["progress"] = int(
                processed / total_frames * 90
            )
            jobs[job_id]["message"] = "Enhancing video frames..."

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            with torch.inference_mode():
                _, _, restored = engine.enhance(
                    frame,
                    has_aligned=False,
                    only_center_face=False,
                    paste_back=True,
                    weight=FACE_WEIGHT
                )

            if restored is None:
                restored = frame

            # Keep all frames at the same output resolution.
            if restored.shape[1] != width or restored.shape[0] != height:
                restored = cv2.resize(
                    restored,
                    (width, height),
                    interpolation=cv2.INTER_LANCZOS4
                )

            writer.write(restored)
            processed += 1

            progress = min(
                90,
                int(processed / total_frames * 90)
            )

            with jobs_lock:
                jobs[job_id]["progress"] = progress
                jobs[job_id]["message"] = (
                    f"Enhancing frames: {processed}/{total_frames}"
                )

        cap.release()
        writer.release()

        # Restore original audio.
        with jobs_lock:
            jobs[job_id]["progress"] = 93
            jobs[job_id]["message"] = "Restoring original audio..."

        ffmpeg_command = [
            "ffmpeg",
            "-y",
            "-i", str(silent_path),
            "-i", str(input_path),
            "-map", "0:v:0",
            "-map", "1:a?",
            "-c:v", "libx264",
            "-preset", VIDEO_PRESET,
            "-crf", VIDEO_CRF,
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", AUDIO_BITRATE,
            "-shortest",
            "-movflags", "+faststart",
            str(output_path)
        ]

        result = subprocess.run(
            ffmpeg_command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                "FFmpeg error: " + result.stderr[-1500:]
            )

        if not output_path.exists():
            raise RuntimeError("Enhanced video was not created.")

        with jobs_lock:
            jobs[job_id]["status"] = "completed"
            jobs[job_id]["progress"] = 100
            jobs[job_id]["message"] = "Enhancement completed."
            jobs[job_id]["output"] = str(output_path)

        print(f"Video job {job_id} completed.")

    except Exception as error:

        print("VIDEO ERROR:", str(error))

        with jobs_lock:
            jobs[job_id]["status"] = "failed"
            jobs[job_id]["message"] = str(error)
            jobs[job_id]["progress"] = 0

    finally:

        if silent_path.exists():
            silent_path.unlink(missing_ok=True)


# ---------------- VIDEO UPLOAD ----------------

@app.post("/enhance")
async def enhance_video(file: UploadFile = File(...)):

    allowed = (".mp4", ".mov", ".avi", ".mkv", ".webm")

    if not file.filename.lower().endswith(allowed):
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format."
        )

    job_id = str(uuid.uuid4())

    job_dir = WORK_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(file.filename).suffix.lower()

    input_path = job_dir / f"input{extension}"
    output_path = job_dir / "enhanced_video.mp4"

    try:
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Check video duration before starting the background job.
        cap = cv2.VideoCapture(str(input_path))

        if not cap.isOpened():
            raise HTTPException(
                status_code=400,
                detail="Could not read uploaded video."
            )

        fps = cap.get(cv2.CAP_PROP_FPS)
        frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        cap.release()

        if fps <= 0 or frames <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid video."
            )

        duration = frames / fps

        if duration > MAX_SECONDS:
            raise HTTPException(
                status_code=400,
                detail=f"Maximum video length is {MAX_SECONDS} seconds."
            )

        with jobs_lock:
            jobs[job_id] = {
                "status": "queued",
                "progress": 0,
                "message": "Video uploaded. Waiting to process.",
                "output": None
            }

        thread = threading.Thread(
            target=process_video,
            args=(job_id, input_path, output_path),
            daemon=True
        )

        thread.start()

        return {
            "job_id": job_id,
            "status": "queued",
            "message": "Video enhancement started."
        }

    except HTTPException:
        raise

    except Exception as error:
        print("UPLOAD ERROR:", str(error))
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ---------------- PROGRESS ----------------

@app.get("/progress/{job_id}")
def get_progress(job_id: str):

    with jobs_lock:
        job = jobs.get(job_id)

        if job is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found."
            )

        return {
            "job_id": job_id,
            "status": job["status"],
            "progress": job["progress"],
            "message": job["message"]
        }


# ---------------- DOWNLOAD ----------------

@app.get("/download/{job_id}")
def download_video(job_id: str):

    with jobs_lock:
        job = jobs.get(job_id)

        if job is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found."
            )

        if job["status"] != "completed":
            raise HTTPException(
                status_code=400,
                detail="Video is not ready yet."
            )

        output_path = job["output"]

    if not output_path or not Path(output_path).is_file():
        raise HTTPException(
            status_code=404,
            detail="Enhanced video file not found."
        )

    return FileResponse(
        path=output_path,
        media_type="video/mp4",
        filename="JARVIS_Enhanced_Video.mp4"
    )
