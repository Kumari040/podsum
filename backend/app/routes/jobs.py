
from fastapi import APIRouter, HTTPException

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

    # Do not return the potentially large result here.
    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "stage": job["stage"],
        "label": job["label"],
        "stages": job["stages"],
        "method": job["method"],
        "error": job["error"]
    }
