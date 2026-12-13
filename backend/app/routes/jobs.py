
from fastapi import APIRouter, HTTPException

from pathlib import Path
from uuid import uuid4
from typing import Literal

from fastapi import File, Form, UploadFile
from podsum import config

from podsum.data.ingest import extract_youtube_id

from backend.app.schemas.job import JobCreateRequest
from backend.app.services.job_service import create_job, get_job


router = APIRouter()


@router.post("")
def submit_job(request: JobCreateRequest):

    # Validate that the URL is a supported YouTube URL.
    video_id = extract_youtube_id(request.url.strip())

    if not video_id:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid YouTube URL."
        )

    job = create_job(
        source=request.url.strip(),
        method=request.method
    )

    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "message": "Your video has been submitted for processing."
    }



@router.get("/{job_id}")
def job_status(job_id: str):

    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # Convert the pipeline's stage number into frontend progress.
    stage = job["stage"]
    total_stages = len(job["stages"])

    progress = round((stage / total_stages) * 100)

    if job["status"] == "completed":
        current_stage = "completed"
        progress = 100

    elif job["status"] == "failed":
        current_stage = "queued"

    elif job["status"] == "queued":
        current_stage = "queued"

    else:
        stage_mapping = {
            0: "audio_extraction",
            1: "audio_extraction",
            2: "transcription",
            3: "transcription",
            4: "chapter_generation",
            5: "summarization",
            6: "completed"
        }

        current_stage = stage_mapping.get(stage, "queued")

    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "current_stage": current_stage,
        "progress": progress,
        "message": job["label"],
        "error": job["error"]
    }



@router.post("/upload")
async def submit_upload_job(
    file: UploadFile = File(...),
    chapter_method: Literal["semantic", "llm", "both"] = Form("both")
):
    # Supported media formats
    allowed_extensions = {
        ".mp3", ".wav", ".m4a", ".aac",
        ".ogg", ".flac", ".mp4", ".mov",
        ".webm", ".mkv"
    }

    extension = Path(file.filename or "").suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format."
        )

    # Create a unique folder for this uploaded file
    upload_id = uuid4().hex
    upload_dir = Path(config.DATA_DIR) / "uploads" / upload_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    saved_path = upload_dir / f"uploaded_media{extension}"

    # Maximum upload size: 500 MB
    max_size = 500 * 1024 * 1024
    total_size = 0

    try:
        with saved_path.open("wb") as destination:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds the 500 MB limit."
                    )

                destination.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

    except Exception:
        saved_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()

    # Send the saved local file path to the existing pipeline
    job = create_job(
        source=str(saved_path.resolve()),
        method=chapter_method
    )

    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "message": "Your file has been submitted for processing."
    }