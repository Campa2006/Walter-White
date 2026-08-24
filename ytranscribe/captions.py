"""Fetch existing YouTube captions (manual or auto-generated) for a video."""

from dataclasses import dataclass
from typing import List, Sequence

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled


@dataclass
class Segment:
    text: str
    start: float
    duration: float


@dataclass
class CaptionResult:
    segments: List[Segment]
    language_code: str
    is_generated: bool
    was_translated: bool


class NoCaptionsAvailable(Exception):
    """Raised when a video has no usable captions (disabled, or none found)."""


def fetch_captions(video_id: str, languages: Sequence[str]) -> CaptionResult:
    """Fetch the best-matching transcript for `video_id`.

    Preference order:
    1. A manually created or auto-generated transcript already in one of `languages`.
    2. Any translatable transcript, machine-translated into `languages[0]`.
    3. Whatever transcript is available, in its original language.
    """
    api = YouTubeTranscriptApi()

    try:
        transcript_list = api.list(video_id)
    except TranscriptsDisabled as exc:
        raise NoCaptionsAvailable(f"Captions are disabled for video {video_id}") from exc

    was_translated = False
    try:
        transcript = transcript_list.find_transcript(languages)
    except NoTranscriptFound:
        transcript = None
        for candidate in transcript_list:
            if candidate.is_translatable and languages:
                try:
                    transcript = candidate.translate(languages[0])
                    was_translated = True
                    break
                except Exception:
                    continue
        if transcript is None:
            try:
                transcript = next(iter(transcript_list))
            except StopIteration as exc:
                raise NoCaptionsAvailable(
                    f"No transcripts of any kind are available for video {video_id}"
                ) from exc

    fetched = transcript.fetch()
    segments = [Segment(s.text, s.start, s.duration) for s in fetched]

    return CaptionResult(
        segments=segments,
        language_code=transcript.language_code,
        is_generated=transcript.is_generated,
        was_translated=was_translated,
    )
