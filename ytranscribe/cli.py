"""Command-line entry point: ytranscribe <youtube-url> [options]."""

import argparse
import sys

from .captions import NoCaptionsAvailable, fetch_captions
from .formats import to_json, to_srt, to_text
from .urls import extract_video_id


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ytranscribe",
        description="Transcribe a YouTube video from its URL.",
    )
    parser.add_argument("url", help="YouTube video URL (or bare video ID)")
    parser.add_argument(
        "-l",
        "--lang",
        default="en",
        help="Comma-separated preferred language codes, in priority order (default: en)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["txt", "srt", "json"],
        default="txt",
        help="Output format (default: txt)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write output to this file instead of stdout",
    )
    parser.add_argument(
        "--timestamps",
        action="store_true",
        help="Include [mm:ss] timestamps in txt output",
    )
    parser.add_argument(
        "--whisper",
        action="store_true",
        help="Skip YouTube captions and transcribe the audio locally with Whisper",
    )
    parser.add_argument(
        "--whisper-model",
        default="base",
        help="faster-whisper model size to use with --whisper (default: base)",
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    languages = [code.strip() for code in args.lang.split(",") if code.strip()]

    try:
        video_id = extract_video_id(args.url)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    used_whisper = args.whisper
    segments = None
    language_code = None

    if not used_whisper:
        try:
            result = fetch_captions(video_id, languages)
            segments = result.segments
            language_code = result.language_code
            note = " (auto-generated)" if result.is_generated else ""
            note += " (machine-translated)" if result.was_translated else ""
            print(f"Using YouTube captions [{language_code}]{note}", file=sys.stderr)
        except NoCaptionsAvailable as exc:
            print(f"No captions available ({exc}); falling back to Whisper", file=sys.stderr)
            used_whisper = True

    if used_whisper:
        from .whisper_fallback import transcribe_with_whisper

        try:
            whisper_lang = languages[0] if languages else None
            result = transcribe_with_whisper(
                video_id, model_size=args.whisper_model, language=whisper_lang
            )
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        segments = result.segments
        language_code = result.language_code
        print(f"Transcribed with Whisper [{language_code}]", file=sys.stderr)

    if args.format == "txt":
        output = to_text(segments, with_timestamps=args.timestamps)
    elif args.format == "srt":
        output = to_srt(segments)
    else:
        output = to_json(segments)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output + "\n")
        print(f"Wrote transcript to {args.output}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
