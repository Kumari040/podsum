"""
Data collection for the *evaluation* set (separate from ingesting a single
episode for the live pipeline — see podsum/data/ingest.py).

To score chapter-boundary accuracy (Evaluation Strategy #1) you need
ground truth. Manually annotating chapters doesn't scale, so — following
the same idea as the YTSeg benchmark (Retkowski & Waibel, 2024,
"From Text Segmentation to Smart Chaptering") — this script collects
YouTube videos that already have creator-provided chapters and closed
captions, and uses those chapters as ground truth. yt-dlp exposes both
without downloading media: `chapters` and `automatic_captions` /
`subtitles` in the extracted info dict.

This only pulls metadata (fast, no video/audio download) for a list of
video URLs you supply — e.g. from a small hand-picked list of podcast
episodes, or a channel/playlist URL. For a larger benchmark, curate seed
URLs the way YTSeg describes: search by topic keywords, restrict to
channels that reliably add chapters, sample across genres.

Usage:
    python -m podsum.data.collect_dataset urls.txt data/eval/
"""
from __future__ import annotations

import argparse
from pathlib import Path

from podsum.schema import Chapter, save_json


def fetch_chapters(url: str) -> dict:
    """Metadata-only fetch: no video/audio bytes are downloaded."""
    import yt_dlp

    ydl_opts = {"skip_download": True, "quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    raw_chapters = info.get("chapters") or []
    has_captions = bool(info.get("subtitles") or info.get("automatic_captions"))

    chapters = [
        Chapter(start=float(c["start_time"]), end=float(c.get("end_time", c["start_time"])), title=c.get("title", ""))
        for c in raw_chapters
    ]
    return {
        "video_id": info.get("id"),
        "title": info.get("title"),
        "url": url,
        "duration": info.get("duration"),
        "has_manual_chapters": len(chapters) > 0,
        "has_captions": has_captions,
        "chapters": chapters,
    }


def collect(urls: list[str], out_dir: str | Path) -> list[dict]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for url in urls:
        try:
            entry = fetch_chapters(url)
        except Exception as e:
            print(f"skip {url}: {e}")
            continue
        if not entry["has_manual_chapters"] or not entry["has_captions"]:
            print(f"skip {url}: no chapters+captions (chapters={entry['has_manual_chapters']}, "
                  f"captions={entry['has_captions']}) — not usable as ground truth")
            continue
        save_json(entry["chapters"], out_dir / f"{entry['video_id']}_chapters.json")
        results.append(entry)
        print(f"kept {entry['title']!r}  ({len(entry['chapters'])} chapters)")

    save_json(results, out_dir / "index.json")
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description="Collect ground-truth chapters from YouTube videos for evaluation.")
    ap.add_argument("urls_file", help="text file, one video URL per line")
    ap.add_argument("out_dir")
    args = ap.parse_args()

    urls = [line.strip() for line in Path(args.urls_file).read_text().splitlines() if line.strip()]
    results = collect(urls, args.out_dir)
    print(f"\nOK  {len(results)}/{len(urls)} videos usable as ground truth -> {args.out_dir}")


if __name__ == "__main__":
    main()
