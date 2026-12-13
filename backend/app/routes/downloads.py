from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from podsum import config
from backend.app.services.job_service import get_job

import io
import zipfile

from fastapi.responses import StreamingResponse

router = APIRouter()

@router.get("/{job_id}/transcript")
def download_transcript(job_id: str):

    # 1. Check whether the job exists
    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # 2. Check whether processing is completed
    if job["status"] != "completed":
        raise HTTPException(
            status_code=409,
            detail="Transcript is not ready yet."
        )

    # 3. Locate the transcript JSON file
    run_dir = Path(config.DATA_DIR) / "runs" / "api" / job_id
    transcript_path = run_dir / "transcript.json"

    if not transcript_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Transcript file not found."
        )

    # 4. Send the file for download
    return FileResponse(
        path=transcript_path,
        filename="transcript.json",
        media_type="application/json"
    )

@router.get("/{job_id}/summary")
def download_summary(job_id: str):

    # 1. Check whether the job exists
    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # 2. Check whether processing is completed
    if job["status"] != "completed":
        raise HTTPException(
            status_code=409,
            detail="Summary is not ready yet."
        )

    # 3. Locate the summary file
    run_dir = Path(config.DATA_DIR) / "runs" / "api" / job_id

    methods = (
        ["semantic", "llm"]
        if job["method"] == "both"
        else [job["method"]]
    )

    summary_path = None

    for method in methods:
        candidate = run_dir / method / "summarized.json"

        if candidate.exists():
            summary_path = candidate
            break

    # 4. Check whether the file exists
    if summary_path is None:
        raise HTTPException(
            status_code=404,
            detail="Summary file not found."
        )

    # 5. Send the summary for download
    return FileResponse(
        path=summary_path,
        filename="summary.json",
        media_type="application/json"
    )

@router.get("/{job_id}/chapters")
def download_chapters(job_id: str):

    # 1. Check whether the job exists
    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # 2. Check whether processing is completed
    if job["status"] != "completed":
        raise HTTPException(
            status_code=409,
            detail="Chapters are not ready yet."
        )

    # 3. Locate the job's output folder
    run_dir = Path(config.DATA_DIR) / "runs" / "api" / job_id

    methods = (
        ["semantic", "llm"]
        if job["method"] == "both"
        else [job["method"]]
    )

    chapters_path = None

    for method in methods:
        candidate = run_dir / method / "youtube_chapters.txt"

        if candidate.exists():
            chapters_path = candidate
            break

    # 4. Check whether the file exists
    if chapters_path is None:
        raise HTTPException(
            status_code=404,
            detail="Chapter timestamps file not found."
        )

    # 5. Send the file for download
    return FileResponse(
        path=chapters_path,
        filename="chapters.txt",
        media_type="text/plain"
    )

@router.get("/{job_id}/report")
def download_report(job_id: str):

    # 1. Check whether the job exists
    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # 2. Check whether processing is completed
    if job["status"] != "completed":
        raise HTTPException(
            status_code=409,
            detail="Report is not ready yet."
        )

    # 3. Locate the job's output folder
    run_dir = Path(config.DATA_DIR) / "runs" / "api" / job_id

    methods = (
        ["semantic", "llm"]
        if job["method"] == "both"
        else [job["method"]]
    )

    report_path = None

    for method in methods:
        candidate = run_dir / method / "report.md"

        if candidate.exists():
            report_path = candidate
            break

    # 4. Check whether the report exists
    if report_path is None:
        raise HTTPException(
            status_code=404,
            detail="Report file not found."
        )

    # 5. Send the report for download
    return FileResponse(
        path=report_path,
        filename="summary_report.md",
        media_type="text/markdown"
    )


@router.get("/{job_id}/download")
def download_all_results(job_id: str):

    # 1. Check whether the job exists
    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # 2. Check whether processing is completed
    if job["status"] != "completed":
        raise HTTPException(
            status_code=409,
            detail="Results are not ready yet."
        )

    # 3. Locate the job's output folder
    run_dir = Path(config.DATA_DIR) / "runs" / "api" / job_id

    if not run_dir.exists():
        raise HTTPException(
            status_code=404,
            detail="Job output files not found."
        )

    # 4. Create an in-memory ZIP archive
    zip_buffer = io.BytesIO()
    files_added = 0

    with zipfile.ZipFile(
        zip_buffer,
        mode="w",
        compression=zipfile.ZIP_DEFLATED
    ) as archive:

        # General job files
        general_files = [
            "meta.json",
            "manifest.json",
            "transcript.json",
            "sentences.json"
        ]

        for filename in general_files:
            file_path = run_dir / filename

            if file_path.exists():
                archive.write(file_path, arcname=filename)
                files_added += 1

        # Method-specific outputs
        methods = (
            ["semantic", "llm"]
            if job["method"] == "both"
            else [job["method"]]
        )

        method_files = [
            "chapters.json",
            "summarized.json",
            "result.json",
            "youtube_chapters.txt",
            "report.md"
        ]

        for method in methods:
            method_dir = run_dir / method

            for filename in method_files:
                file_path = method_dir / filename

                if file_path.exists():
                    archive.write(
                        file_path,
                        arcname=f"{method}/{filename}"
                    )
                    files_added += 1

    if files_added == 0:
        raise HTTPException(
            status_code=404,
            detail="No downloadable result files found."
        )

    # 5. Prepare the ZIP for download
    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition":
                f'attachment; filename="podsum-{job_id}.zip"'
        }
    )
