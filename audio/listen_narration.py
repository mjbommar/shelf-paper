#!/usr/bin/env python3
"""Have an audio-capable model listen to excerpts of the master and judge them.

Mirrors autosoundboard's annotate stage (Gemini with inline audio) but asks
about delivery rather than content: pace, naturalness, mispronunciations,
and anything that sounds like an artifact.

    GEMINI_API_KEY=... python3 audio/listen_narration.py [--model gemini-3.7-flash]
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = HERE / "shelf-paper.mp3"
EXCERPTS = [(0, 75), (31 * 60, 75), (58 * 60, 75)]  # (start s, length s)

PROMPT = (
    "You are reviewing an excerpt from an audio edition of a research paper, "
    "read by a synthetic narrator. Listen carefully and report, as JSON with "
    "keys words_per_minute_estimate, pace (too slow / slightly slow / good / "
    "too fast), naturalness (1-5), problems (list of strings: any mispronounced "
    "words, odd emphasis, audible glitches, clicks, abrupt cuts, unnatural "
    "pauses, or places where the reader seems to skip or repeat), and "
    "one_sentence_verdict. Be specific and quote what you heard."
)


def excerpt(start: int, length: int) -> bytes:
    return subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(length),
         "-i", str(MASTER), "-ac", "1", "-ar", "16000", "-f", "wav", "-"],
        capture_output=True, check=True,
    ).stdout


def ask(model: str, wav: bytes) -> str:
    payload = {
        "contents": [{"parts": [
            {"text": PROMPT},
            {"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(wav).decode()}},
        ]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(payload).encode(),
        headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"],
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        body = json.load(r)
    return body["candidates"][0]["content"]["parts"][0]["text"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini-3.7-flash")
    args = ap.parse_args()
    for start, length in EXCERPTS:
        print(f"\n== excerpt at {start // 60}:{start % 60:02d} ({length}s)")
        print(ask(args.model, excerpt(start, length)))


if __name__ == "__main__":
    main()
