import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
from uuid import uuid4

from podsum import config
from podsum.pipeline import STAGES

from backend.app.services.pipeline_service import process_source


# Store jobs temporarily in memory.
JOBS: dict[str, dict] = {}

# Prevent simultaneous modifications to job records.
JOB_LOCK = Lock()

# One worker initially: Whisper can consume significant memory.
EXECUTOR = ThreadPoolExecutor(max_workers=1)


def update_job(job_id: str, **updates) -> None:
    with JOB_LOCK:
        if job_id in JOBS:
            JOBS[job_id].update(updates)


def _process_job(job_id: str, source: str, method: str) -> None:
    output_dir = Path(config.DATA_DIR) / "runs" / "api" / job_id

    update_job(
        job_id,
        status="processing",
        stage=0,
        label="Starting"
    )

    def on_progress(stage_number: int, label: str) -> None:
        update_job(
            job_id,
            stage=stage_number,
            label=label
        )

    try:
        result = process_source(
            source=source,
            output_dir=output_dir,
            method=method,
            on_progress=on_progress
        )

        update_job(
            job_id,
            status="completed",
            stage=len(STAGES),
            label="Completed",
            result=result
        )

    except Exception as error:
        full_error = traceback.format_exc()
        print(full_error)

        update_job(
            job_id,
            status="failed",
            label="Processing failed",
            error=full_error
        )


def create_job(source: str, method: str) -> dict:
    job_id = uuid4().hex[:12]

    job = {
        "job_id": job_id,
        "status": "queued",
        "stage": 0,
        "label": "Queued",
        "stages": STAGES,
        "method": method,
        "source": source,
        "error": None,
        "result": None
    }

    with JOB_LOCK:
        JOBS[job_id] = job

    EXECUTOR.submit(
        _process_job,
        job_id,
        source,
        method
    )

    return get_job(job_id)


def get_job(job_id: str) -> dict | None:
    with JOB_LOCK:
        job = JOBS.get(job_id)

        if job is None:
            return None

        # Return a copy, not the original dictionary.
        return job.copy()
