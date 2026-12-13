"""
Stage 1 - Ingest.

Accepts a YouTube/other URL (via yt-dlp) or a local audio/video file and produces:
    source.wav      16 kHz mono PCM16, the canonical input for Whisper
    meta.json       title, duration, source, uploader, language, and - for YouTube - the
                    creator's own chapters and manual captions (EVALUATION ONLY: they are
                    never used to generate chapters or summaries)
    captions.txt    manual English captions as plain text, if the video has any

Usage:
    python -m podsum.data.ingest "https://youtu.be/XXXXXXXXXXX" data/runs/ep1 [--cookies cookies.txt]
    python -m podsum.data.ingest /path/to/talk.mp4 data/runs/ep1
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import wave
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from podsum import config
from podsum.data.captions import vtt_file_to_text

META_SCHEMA = 2


class IngestError(RuntimeError):
    """A problem the user can act on (bad link, bot check, missing ffmpeg...)."""


@dataclass
class IngestResult:
    audio_path: str
    title: str
    duration: float
    source: str
    video_id: str | None = None
    uploader: str = ""
    language: str | None = None
    creator_chapters: list = field(default_factory=list)   # [{"start","end","title"}]; evaluation only
    captions_path: str | None = None                       # evaluation only
    schema: int = META_SCHEMA


# ------------------------------------------------------------------ source detection
def looks_like_url(s: str) -> bool:
    return urlparse(s).scheme in ("http", "https")


_YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def extract_youtube_id(url: str) -> str | None:
    """11-char video ID from watch?v= / youtu.be/ / shorts / embed / live URLs by plain
    string parsing (no network). None for anything else."""
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if "youtu.be" in host:
        candidate = parsed.path.strip("/").split("/")[0]
    elif "youtube.com" in host:
        if parsed.path == "/watch":
            candidate = parse_qs(parsed.query).get("v", [""])[0]
        elif parsed.path.startswith(("/shorts/", "/embed/", "/live/")):
            parts = parsed.path.split("/")
            candidate = parts[2] if len(parts) > 2 else ""
        else:
            return None
    else:
        return None
    return candidate if _YOUTUBE_ID_RE.match(candidate) else None


def _slug(text: str, limit: int = 40) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "-", text).strip("-")[:limit] or "media"


def clean_source(source: str) -> str:
    return source.strip().strip("\"'")


def run_dir_for(source: str, data_dir: str | None = None) -> Path:
    """Stable per-input folder: re-running the same link or file reuses the same folder
    (and therefore its cached audio and transcript)."""
    base = Path(data_dir or config.DATA_DIR) / "runs"
    source = clean_source(source)
    if looks_like_url(source):
        yid = extract_youtube_id(source)
        return base / (yid or "url-" + hashlib.sha1(source.encode()).hexdigest()[:10])
    p = Path(source)
    st = p.stat() if p.exists() else None
    key = f"{p.resolve()}|{st.st_size if st else 0}|{int(st.st_mtime) if st else 0}"
    return base / f"{_slug(p.stem)}-{hashlib.sha1(key.encode()).hexdigest()[:6]}"


# ------------------------------------------------------------------ ffmpeg
def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:                                   # pip package that ships a static ffmpeg binary
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise IngestError("ffmpeg not found. Install it (Windows: winget install Gyan.FFmpeg, then reopen the "
                          "terminal) or run: python -m pip install imageio-ffmpeg") from None


def to_wav(src: Path, dst: Path) -> None:
    """Decode any audio/video container to 16 kHz mono PCM16 WAV (atomic write)."""
    tmp = dst.with_name(dst.stem + ".tmp.wav")
    cmd = [find_ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-vn",
           "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(tmp)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        tail = (proc.stderr or "").strip().splitlines()[-3:]
        raise IngestError(f"could not decode audio from {src.name}: {' | '.join(tail) or 'unknown ffmpeg error'}")
    os.replace(tmp, dst)


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


# ------------------------------------------------------------------ yt-dlp
def friendly_ytdlp_error(msg: str) -> str:
    m = msg.lower()
    if "sign in to confirm" in m or "not a bot" in m:
        return ("YouTube blocked the download with its bot check. Export fresh cookies for youtube.com "
                "(logged-in browser) and pass --cookies youtube_cookies.txt. See README > Cookies.")
    if "private video" in m or "members-only" in m or "members only" in m:
        return "This video is private or members-only."
    if "video unavailable" in m or "has been removed" in m or "not available" in m and "format" not in m:
        return "This video is unavailable (removed, region-locked, or the link is wrong)."
    if "429" in m or "too many requests" in m:
        return "YouTube is rate-limiting this connection (HTTP 429). Wait a few minutes or pass cookies."
    if "javascript" in m or "js runtime" in m or "challenge" in m or "requested format is not available" in m:
        return ("yt-dlp could not solve YouTube's challenge. Update it (python -m pip install -U \"yt-dlp[default]\") "
                "and install Deno (winget install DenoLand.Deno), then reopen the terminal.")
    return msg.strip().splitlines()[-1][:400]


def _ytdlp_run(url: str, out_dir: Path, cookies_file: str | None, cookies_from_browser: str | None,
               download_audio: bool) -> dict:
    """One yt-dlp call: audio (optional) + metadata + manual English captions. Files land in out_dir."""
    try:
        import yt_dlp
        from yt_dlp.utils import DownloadError, match_filter_func
    except ImportError:
        raise IngestError("yt-dlp is not installed. Run: python -m pip install -r requirements.txt") from None

    last = [-20]

    def hook(d):
        if d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                pct = int(100 * d.get("downloaded_bytes", 0) / total)
                if pct >= last[0] + 20:
                    last[0] = pct
                    print(f"      downloading audio: {pct}%")

    opts = {
        "format": "bestaudio/best",
        "js_runtimes": {
            "deno": {}
        },
        "outtmpl": str(out_dir / "download.%(ext)s"),
        "noplaylist": True,                       # a &list= in the link must not download a whole playlist
        "quiet": True, "no_warnings": True, "noprogress": True,
        "retries": 5, "fragment_retries": 5, "socket_timeout": 30,
        "writesubtitles": True,                   # manual captions only (never auto-generated), for WER
        "subtitleslangs": ["en.*"], "subtitlesformat": "vtt/best",
        "skip_download": not download_audio,
        "match_filter": match_filter_func(f"!is_live & duration<=?{int(config.MAX_DURATION_S)}"),
        "progress_hooks": [hook],
    }
    try:
        opts["ffmpeg_location"] = find_ffmpeg()
    except IngestError:
        pass                                      # only needed later, by to_wav, which reports it properly
    cookies_file = cookies_file or config.COOKIES_FILE
    if cookies_file:
        if not Path(cookies_file).is_file():
            raise IngestError(f"cookies file not found: {cookies_file}")
        opts["cookiefile"] = cookies_file
    elif cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser,)

    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except DownloadError as e:
        raise IngestError(friendly_ytdlp_error(str(e))) from e
    if not info:
        raise IngestError(f"yt-dlp returned nothing for this link: it is a live stream, longer than "
                          f"{config.MAX_DURATION_S / 3600:.0f} h (PODSUM_MAX_MINUTES), or unavailable.")
    if "entries" in info:
        entries = [e for e in info["entries"] if e]
        if not entries:
            raise IngestError("the link resolved to an empty playlist")
        info = entries[0]
    return info


def _collect_captions(out_dir: Path) -> str | None:
    vtts = sorted(out_dir.glob("download.*.vtt"), key=lambda p: (p.name.split(".")[-2] != "en", p.name))
    text = vtt_file_to_text(vtts[0]) if vtts else ""
    for p in vtts:
        p.unlink(missing_ok=True)
    if len(text.split()) < 50:
        return None
    (out_dir / "captions.txt").write_text(text, encoding="utf-8")
    return str(out_dir / "captions.txt")


def _meta_from_info(info: dict, url: str, out_dir: Path, captions: str | None) -> IngestResult:
    chapters = [{"start": float(c.get("start_time") or 0.0), "end": float(c.get("end_time") or 0.0),
                 "title": (c.get("title") or "").strip()} for c in (info.get("chapters") or [])]
    return IngestResult(
        audio_path=str(out_dir / "source.wav"), title=info.get("title") or "untitled",
        duration=float(info.get("duration") or 0.0), source=url, video_id=info.get("id"),
        uploader=info.get("uploader") or info.get("channel") or "", language=info.get("language"),
        creator_chapters=chapters, captions_path=captions)


def _download_youtube(url: str, out_dir: Path, cookies_file, cookies_from_browser) -> IngestResult:
    info = _ytdlp_run(url, out_dir, cookies_file, cookies_from_browser, download_audio=True)
    raw = None
    for rd in info.get("requested_downloads") or []:
        fp = rd.get("filepath") or rd.get("_filename")
        if fp and Path(fp).exists():
            raw = Path(fp)
            break
    if raw is None:
        cands = [p for p in out_dir.glob("download.*") if p.suffix.lower() not in (".vtt", ".json", ".part", ".ytdl")]
        raw = cands[0] if cands else None
    if raw is None:
        raise IngestError("yt-dlp finished but produced no audio file")
    to_wav(raw, out_dir / "source.wav")
    raw.unlink(missing_ok=True)
    result = _meta_from_info(info, url, out_dir, _collect_captions(out_dir))
    result.duration = wav_duration(out_dir / "source.wav")     # authoritative: many non-YouTube sites report no duration
    return result


def _refresh_metadata(url: str, out_dir: Path, cookies_file, cookies_from_browser) -> IngestResult:
    """Audio is already on disk (older run or legacy cache) but chapter/caption metadata is missing:
    fetch just the metadata, no media."""
    info = _ytdlp_run(url, out_dir, cookies_file, cookies_from_browser, download_audio=False)
    return _meta_from_info(info, url, out_dir, _collect_captions(out_dir))


def _ingest_local(path: str, out_dir: Path) -> IngestResult:
    src = Path(path)
    if not src.is_file():
        raise IngestError(f"file not found: {src}")
    out_dir.mkdir(parents=True, exist_ok=True)
    to_wav(src, out_dir / "source.wav")
    return IngestResult(audio_path=str(out_dir / "source.wav"), title=src.stem,
                        duration=wav_duration(out_dir / "source.wav"), source=str(src))


# ------------------------------------------------------------------ public entry point
def _load_meta(out_dir: Path) -> IngestResult | None:
    try:
        d = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
        known = {k: v for k, v in d.items() if k in IngestResult.__dataclass_fields__}
        known["audio_path"] = str(out_dir / "source.wav")
        return IngestResult(**known)
    except Exception:
        return None


def ingest(source: str, out_dir: str | Path, cookies_file: str | None = None,
           cookies_from_browser: str | None = None, force: bool = False) -> IngestResult:
    """Idempotent: if out_dir already holds source.wav + current-schema meta.json, nothing is downloaded."""
    source = clean_source(source)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / "source.wav"
    is_url = looks_like_url(source)

    if not force and wav.exists():
        meta = _load_meta(out_dir)
        if meta and meta.schema >= META_SCHEMA:
            print(f"      reusing audio in {out_dir}")
            return meta
        if is_url:                                # audio present, metadata predates chapter/caption support
            print("      audio cached; refreshing chapter/caption metadata")
            try:
                result = _refresh_metadata(source, out_dir, cookies_file, cookies_from_browser)
            except IngestError as e:
                print(f"      warning: metadata refresh failed ({e}); continuing without ground-truth chapters")
                result = meta or IngestResult(str(wav), "untitled", wav_duration(wav), source,
                                              video_id=extract_youtube_id(source))
                result.schema = META_SCHEMA
            (out_dir / "meta.json").write_text(json.dumps(asdict(result), indent=2), encoding="utf-8")
            return result

    if is_url:
        yid = extract_youtube_id(source)
        legacy = Path(config.DATA_DIR) / "cache" / (yid or "_") / "source.wav"   # earlier versions cached here
        if not force and yid and legacy.exists() and not wav.exists():
            shutil.copy(legacy, wav)
            print(f"      migrated cached audio from {legacy}")
            return ingest(source, out_dir, cookies_file, cookies_from_browser, force=False)
        result = _download_youtube(source, out_dir, cookies_file, cookies_from_browser)
    else:
        result = _ingest_local(source, out_dir)

    if result.duration <= 1.0:
        raise IngestError("the audio is empty or shorter than one second")
    if result.duration > config.MAX_DURATION_S:
        raise IngestError(f"media is {result.duration / 60:.0f} min; the limit is {config.MAX_DURATION_S / 60:.0f} min "
                          f"(raise it with PODSUM_MAX_MINUTES)")
    (out_dir / "meta.json").write_text(json.dumps(asdict(result), indent=2), encoding="utf-8")
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="Ingest a URL or local file into a canonical 16 kHz mono WAV.")
    ap.add_argument("source", help="YouTube/other URL, or path to a local audio/video file")
    ap.add_argument("out_dir")
    ap.add_argument("--cookies", dest="cookies_file", default=None, help="Netscape cookies.txt for youtube.com")
    ap.add_argument("--cookies-from-browser", default=None, help="chrome | edge | firefox ...")
    ap.add_argument("--force", action="store_true", help="re-download even if audio already exists")
    args = ap.parse_args()
    try:
        r = ingest(args.source, args.out_dir, args.cookies_file, args.cookies_from_browser, args.force)
    except IngestError as e:
        raise SystemExit(f"error: {e}")
    print(f"OK  {r.title!r}  ({r.duration:.1f}s, {len(r.creator_chapters)} creator chapters)  -> {r.audio_path}")


if __name__ == "__main__":
    main()
