"""Turn a downloaded WebVTT caption file into plain text (used only as a WER reference)."""
from __future__ import annotations

import html
import re
from pathlib import Path

_TAG = re.compile(r"<[^>]+>")
_SOUND_CUE = re.compile(r"\[[^\]]*\]|\([^)]*\)|[♪♫]")


def parse_vtt(text: str) -> str:
    lines_out: list[str] = []
    in_header_or_note = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            in_header_or_note = False
            continue
        if line.startswith(("WEBVTT", "NOTE", "STYLE", "REGION", "Kind:", "Language:")):
            in_header_or_note = True
            continue
        if in_header_or_note or "-->" in line or line.isdigit():
            continue
        line = html.unescape(_TAG.sub("", line))
        line = _SOUND_CUE.sub("", line).replace(">>", " ")
        line = re.sub(r"\s+", " ", line).strip()
        if line and (not lines_out or line != lines_out[-1]):   # rolling captions repeat lines
            lines_out.append(line)
    return " ".join(lines_out)


def vtt_file_to_text(path: str | Path) -> str:
    return parse_vtt(Path(path).read_text(encoding="utf-8", errors="replace"))
