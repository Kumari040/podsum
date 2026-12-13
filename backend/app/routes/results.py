import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from podsum import config
from backend.app.services.job_service import get_job

router = APIRouter()


def read_json_file(path: Path):
    if not path.exists():
        return None

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


@router.get("/{job_id}/result")
def get_job_result(job_id: str):

    # 1. Check whether the job exists
    job = get_job(job_id)

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")

    # 2. Results are available only after processing finishes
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

    # 4. Load video metadata, transcript and sentences
    meta = read_json_file(run_dir / "meta.json") or {}
    transcript = read_json_file(run_dir / "transcript.json") or {}
    sentences = read_json_file(run_dir / "sentences.json") or []

    # 5. Load final results for the selected method
    methods = (
        ["semantic", "llm"]
        if job["method"] == "both"
        else [job["method"]]
    )

    method_results = {}

    for method in methods:
        result_path = run_dir / method / "result.json"
        result = read_json_file(result_path)

        if result is not None:
            method_results[method] = result

    if not method_results:
        raise HTTPException(
            status_code=404,
            detail="Processed result files not found."
        )

    # 6. Select the primary result
    primary_method = (
        "semantic" if "semantic" in method_results
        else next(iter(method_results))
    )

    primary_result = method_results[primary_method]
    # 7. Prepare the response in the format expected by the frontend

    video_url = meta.get("source") or primary_result.get("url", "")

    # Identify whether the source was a YouTube video or an uploaded file.
    source_type = "youtube" if meta.get("video_id") else "upload"

    # Convert the pipeline transcript into the frontend's expected format.
    transcript_segments = [
        {
            "start": segment.get("start", 0),
            "end": segment.get("end", 0),
            "text": segment.get("text", "")
        }
        for segment in transcript.get("segments", [])
    ]

    tldr = primary_result.get("tldr", "")

    response = {
        "job_id": job_id,
        "title": meta.get("title") or primary_result.get("source", "Untitled"),
        "source": source_type,
        "duration": meta.get("duration", primary_result.get("duration")),
        "method": job["method"],
        "tldr": tldr,
        "overview": tldr,
        "transcript": transcript_segments,
        "chapters": primary_result.get("chapters", []),
        "warnings": primary_result.get("warnings", [])
    }

    return response