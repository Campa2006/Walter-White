# ytranscribe

Transcribe a YouTube video from its link.

By default it fetches the video's existing captions (manual or
auto-generated) via `youtube-transcript-api` — fast, and needs no audio
download. If a video has no captions, it can fall back to downloading the
audio and transcribing it locally with Whisper.

## Install

```bash
pip install -r requirements.txt
```

To also enable the Whisper fallback (requires `ffmpeg` on your system):

```bash
pip install -r requirements-whisper.txt
```

## Usage

```bash
python -m ytranscribe.cli "https://www.youtube.com/watch?v=VIDEO_ID"
```

or, if installed with `pip install -e .`:

```bash
ytranscribe "https://youtu.be/VIDEO_ID"
```

### Options

- `-l, --lang en,es` — preferred language codes, in priority order (default: `en`)
- `-f, --format {txt,srt,json}` — output format (default: `txt`)
- `-o, --output FILE` — write to a file instead of stdout
- `--timestamps` — include `[mm:ss]` timestamps in `txt` output
- `--whisper` — skip YouTube captions and transcribe the audio locally
- `--whisper-model base` — Whisper model size (`tiny`, `base`, `small`, `medium`, `large-v3`, ...)

### Examples

```bash
# Plain text transcript
ytranscribe "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# SRT subtitles, prefer Spanish then English
ytranscribe "https://youtu.be/dQw4w9WgXcQ" -l es,en -f srt -o subs.srt

# Force local Whisper transcription
ytranscribe "https://youtu.be/dQw4w9WgXcQ" --whisper --whisper-model small
```

## How it works

1. Extracts the video ID from the URL (supports `youtube.com/watch`,
   `youtu.be`, `/shorts/`, `/embed/`, `/live/`).
2. Looks up available transcripts for the video and picks the best match for
   the requested language(s) — preferring manually-created captions, then
   auto-generated ones, then falling back to machine translation of any
   available transcript.
3. If no captions exist at all (or `--whisper` is passed), downloads the
   audio with `yt-dlp` and transcribes it with `faster-whisper`.
