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

    # 7. Prepare the response
    response = {
        "job_id": job_id,
        "status": job["status"],
        "method": job["method"],

        "video": {
            "title": meta.get("title", primary_result.get("source")),
            "url": meta.get("source", primary_result.get("url")),
            "video_id": meta.get("video_id", primary_result.get("video_id")),
            "duration": meta.get("duration", primary_result.get("duration")),
            "uploader": meta.get("uploader"),
            "language": transcript.get("language")
        },

        "summary": {
            "tldr": primary_result.get("tldr", "")
        },

        "chapters": primary_result.get("chapters", []),

        "transcript": transcript,

        "sentences": sentences,

        "warnings": primary_result.get("warnings", []),

        "method_results": method_results
    }

    return response