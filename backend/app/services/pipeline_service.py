
from pathlib import Path
from typing import Callable

from podsum import config
from podsum.pipeline import run


def process_source(
    source: str,
    output_dir: Path,
    method: str,
    on_progress: Callable[[int, str], None]
) -> dict:
    """
    Runs the existing Podcast Summarizer AI pipeline.
    """

    output_dir.mkdir(parents=True, exist_ok=True)

    result = run(
        source=source,
        out_dir=output_dir,
        method=method,
        cookies_file=config.COOKIES_FILE,
        on_progress=on_progress,
        evaluate=False
    )

    return result
