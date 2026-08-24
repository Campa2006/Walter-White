"""Fallback transcription path: download audio with yt-dlp, transcribe with faster-whisper.

Only used when the video has no usable YouTube captions, or when the caller
explicitly asks for it. Both `yt-dlp` and `faster-whisper` are optional
dependencies (see requirements-whisper.txt) and are imported lazily so the
caption-only path keeps working without them installed.
"""

import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List

from .captions import Segment


@dataclass
class WhisperResult:
    segments: List[Segment]
    language_code: str


def _download_audio(video_id: str, dest_dir: Path) -> Path:
    try:
        import yt_dlp
    except ImportError as exc:
        raise RuntimeError(
            "yt-dlp is required for audio transcription. Install it with: "
            "pip install -r requirements-whisper.txt"
        ) from exc

    output_template = str(dest_dir / "%(id)s.%(ext)s")
    options = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([f"https://www.youtube.com/watch?v={video_id}"])

    audio_file = dest_dir / f"{video_id}.mp3"
    if not audio_file.exists():
        raise RuntimeError(f"Expected downloaded audio at {audio_file}, but it was not found")
    return audio_file


def transcribe_with_whisper(
    video_id: str,
    model_size: str = "base",
    language: str = None,
) -> WhisperResult:
    """Download the video's audio and transcribe it locally with faster-whisper."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "faster-whisper is required for audio transcription. Install it with: "
            "pip install -r requirements-whisper.txt"
        ) from exc

    with tempfile.TemporaryDirectory() as tmp:
        audio_path = _download_audio(video_id, Path(tmp))

        model = WhisperModel(model_size, compute_type="int8")
        segments_iter, info = model.transcribe(str(audio_path), language=language)

        segments = [
            Segment(text=s.text.strip(), start=s.start, duration=s.end - s.start)
            for s in segments_iter
        ]

    return WhisperResult(segments=segments, language_code=info.language)
