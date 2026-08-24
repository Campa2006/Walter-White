"""Render a list of transcript segments as plain text, SRT, or JSON."""

import json
from typing import List

from .captions import Segment


def _timestamp(seconds: float) -> str:
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def to_text(segments: List[Segment], with_timestamps: bool = False) -> str:
    if not with_timestamps:
        return " ".join(s.text.strip() for s in segments if s.text.strip())

    lines = []
    for s in segments:
        if not s.text.strip():
            continue
        mins, secs = divmod(int(s.start), 60)
        lines.append(f"[{mins:02d}:{secs:02d}] {s.text.strip()}")
    return "\n".join(lines)


def to_srt(segments: List[Segment]) -> str:
    blocks = []
    for i, s in enumerate(segments, start=1):
        if not s.text.strip():
            continue
        start = _timestamp(s.start)
        end = _timestamp(s.start + s.duration)
        blocks.append(f"{i}\n{start} --> {end}\n{s.text.strip()}\n")
    return "\n".join(blocks)


def to_json(segments: List[Segment]) -> str:
    data = [{"text": s.text, "start": s.start, "duration": s.duration} for s in segments]
    return json.dumps(data, ensure_ascii=False, indent=2)


RENDERERS = {
    "txt": to_text,
    "srt": to_srt,
    "json": to_json,
}
