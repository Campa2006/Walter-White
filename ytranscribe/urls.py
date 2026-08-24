"""Extract a YouTube video ID from any of the common URL shapes."""

import re

_VIDEO_ID_RE = re.compile(r"^[0-9A-Za-z_-]{11}$")

_PATTERNS = [
    re.compile(r"(?:youtube\.com|youtube-nocookie\.com)/watch\?.*?\bv=([0-9A-Za-z_-]{11})"),
    re.compile(r"youtu\.be/([0-9A-Za-z_-]{11})"),
    re.compile(r"(?:youtube\.com|youtube-nocookie\.com)/(?:embed|shorts|live)/([0-9A-Za-z_-]{11})"),
]


def extract_video_id(url_or_id: str) -> str:
    """Return the 11-character YouTube video ID from a URL, or as-is if already an ID.

    Raises ValueError if no video ID can be found.
    """
    candidate = url_or_id.strip()

    if _VIDEO_ID_RE.match(candidate):
        return candidate

    for pattern in _PATTERNS:
        match = pattern.search(candidate)
        if match:
            return match.group(1)

    raise ValueError(f"Could not extract a YouTube video ID from: {url_or_id!r}")
