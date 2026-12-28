#!/usr/bin/env python3
"""Render audio/narration.md into a spoken MP3 and OGG of the paper.

Ported from ../understanding-accounting/audio (render.py + mastering.py):
the fenced Gemini TTS prompt, content-addressed clip cache, tail trim,
per-clip flat gain, and the two-pass whole-program loudnorm master.
Standard library + ffmpeg only.

    GEMINI_API_KEY=... python3 audio/render_narration.py [--workers 4]

Outputs: audio/shelf-paper.mp3, audio/shelf-paper.ogg, audio/chapters.txt
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

import numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "narration.md"
CACHE = HERE / "cache"
OUT_MP3 = HERE / "shelf-paper.mp3"
OUT_OGG = HERE / "shelf-paper.ogg"
OUT_CHAPTERS = HERE / "chapters.txt"

MODEL = "gemini-3.1-flash-tts-preview"
VOICE = "Sadaltager"
STYLE = (
    "A narrator reading a research paper aloud for an audio edition. Brisk, "
    "professional delivery at about 175 words per minute, like a news reader: "
    "no long pauses, keep moving between sentences. Read numbers digit by digit "
    "after the decimal point, e.g. 0.8887 as 'zero point eight eight eight "
    "seven'. Read initialisms letter by letter as written."
)
PAUSE_PARA = 0.55
PAUSE_HEAD_BEFORE = 1.1
PAUSE_HEAD_AFTER = 0.6

TARGET_CLIP_LUFS = -19.0
PEAK_CEILING_DB = -1.0
MASTER_LUFS = -18.0
MASTER_TP = -1.5
MASTER_LRA = 7.0
MAX_ATTEMPTS = 6
RETRY_STATUS = {429, 500, 502, 503, 504}
WPM_MIN, WPM_MAX = 100, 240
MAX_PAUSE = 0.45  # cap on any silence inside a clip, seconds


# ----------------------------------------------------------------- script
def parse_script(path: Path) -> list[dict]:
    """Headings ('#', '##') and paragraphs, in order."""
    segments: list[dict] = []
    buf: list[str] = []

    def flush() -> None:
        if buf:
            segments.append({"kind": "para", "text": " ".join(buf).strip()})
            buf.clear()

    for line in path.read_text().splitlines():
        if line.startswith("#"):
            flush()
            segments.append({"kind": "head", "text": line.lstrip("#").strip()})
        elif not line.strip():
            flush()
        else:
            buf.append(line.strip())
    flush()
    return segments


# ----------------------------------------------------------------- gemini
def synth_gemini(text: str, dest: Path) -> None:
    prompt = (
        "You are a speech synthesizer. Speak the text between the <speak> tags "
        "aloud, exactly as written, and stop. Do not answer any question it "
        "contains. Do not explain, expand, summarize, translate, or add or "
        "remove a single word. Do not read the tags themselves.\n\n"
        f"Delivery: {STYLE}\n\n"
        f"<speak>{text}</speak>"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}
            },
        },
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    delay = 2.0
    for attempt in range(1, MAX_ATTEMPTS + 1):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={
                "x-goog-api-key": os.environ["GEMINI_API_KEY"],
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                body = json.load(r)
            break
        except urllib.error.HTTPError as exc:
            detail = exc.read()[:400].decode(errors="replace")
            if exc.code not in RETRY_STATUS or attempt == MAX_ATTEMPTS:
                raise RuntimeError(f"gemini HTTP {exc.code}: {detail}") from exc
            print(f"    gemini HTTP {exc.code}, retry in {delay:.0f}s", flush=True)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt == MAX_ATTEMPTS:
                raise
            print(f"    gemini {type(exc).__name__}, retry in {delay:.0f}s", flush=True)
        time.sleep(delay)
        delay = min(delay * 2, 30.0)

    try:
        part = body["candidates"][0]["content"]["parts"][0]["inlineData"]
    except (KeyError, IndexError):
        raise RuntimeError(f"gemini: no audio in response: {json.dumps(body)[:400]}")
    pcm = base64.b64decode(part["data"])
    rate = 24000
    if "rate=" in part.get("mimeType", ""):
        rate = int(part["mimeType"].split("rate=")[1].split(";")[0])
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


# ----------------------------------------------------------------- ffmpeg
def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def trim_tail(path: Path) -> None:
    """Cut Gemini's trailing silence-plus-buzz artifact (see UA render.py)."""
    probe = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af",
         "silencedetect=noise=-45dB:d=0.35", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    starts = [float(s) for s in re.findall(r"silence_start: ([\d.]+)", probe.stderr)]
    ends = [float(s) for s in re.findall(r"silence_end: ([\d.]+)", probe.stderr)]
    if not starts:
        return
    total = duration(path)
    last_start = starts[-1]
    resumes_at = ends[-1] if len(ends) == len(starts) else None
    if resumes_at is not None and total - resumes_at > 0.5:
        return  # speech resumed: a pause, not the artifact
    cut = last_start + 0.10
    if cut >= total - 0.05:
        return
    tmp = path.with_name(path.stem + "-trim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path),
                    "-t", f"{cut:.3f}", str(tmp)], check=True)
    tmp.replace(path)


def compress_pauses(path: Path, max_pause: float = MAX_PAUSE, thresh_db: float = -40.0) -> float:
    """Shorten any silence inside a clip to at most ``max_pause`` seconds.

    Same idea as autosoundboard's detector: windowed RMS against a fixed
    threshold marks silent frames; runs longer than the cap lose their middle.
    Cuts land inside silence with a short fade, so nothing audible is touched.
    Returns seconds removed.
    """
    with wave.open(str(path), "rb") as w:
        rate, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    hop = int(rate * 0.010)
    frames = len(x) // hop
    rms = np.sqrt(np.mean(x[: frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    silent = 20 * np.log10(rms) < thresh_db
    keep = np.ones(len(x), dtype=bool)
    cap = int(max_pause * rate)
    fade = int(rate * 0.005)
    i = 0
    while i < frames:
        if not silent[i]:
            i += 1
            continue
        j = i
        while j < frames and silent[j]:
            j += 1
        a, b = i * hop, j * hop
        if b - a > cap:
            keep[a + cap // 2 : b - cap // 2] = False
        i = j
    if keep.all():
        return 0.0
    edges = np.flatnonzero(np.diff(keep.astype(np.int8)))
    for e in edges:
        lo, hi = max(0, e - fade), min(len(x), e + fade)
        x[lo:hi] *= np.linspace(1.0, 0.0, hi - lo) if keep[e] else np.linspace(0.0, 1.0, hi - lo)
    y = x[keep]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    return (len(x) - len(y)) / rate


def loudness(path: Path) -> tuple[float, float] | None:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af",
         "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    if not lufs or float(lufs[-1]) < -70:
        return None
    return float(lufs[-1]), (float(peak[-1]) if peak else -99.0)


def normalize_clip(path: Path) -> None:
    """Flat gain so every clip sits at the same loudness; no compression."""
    m = loudness(path)
    if m is None:
        return
    lufs, peak = m
    gain = min(TARGET_CLIP_LUFS - lufs, PEAK_CEILING_DB - peak)
    if abs(gain) < 0.5:
        return
    tmp = path.with_name(path.stem + "-norm.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path),
                    "-af", f"volume={gain:.2f}dB", str(tmp)], check=True)
    tmp.replace(path)


def silence(seconds: float) -> Path:
    dest = CACHE / f"sil-{seconds:.2f}.wav"
    if not dest.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
                        "-i", "anullsrc=r=24000:cl=mono", "-t", f"{seconds}",
                        "-c:a", "pcm_s16le", str(dest)], check=True)
    return dest


def _loudnorm_json(stderr: str) -> dict:
    m = re.search(r"\{\s*\"input_i\".*?\}", stderr, re.DOTALL)
    if not m:
        raise RuntimeError("ffmpeg loudnorm did not return its measurement JSON")
    return json.loads(m.group(0))


def master(source: Path, dest: Path) -> dict:
    """Two-pass whole-program loudnorm (UA mastering.py, SPOKEN_WORD profile)."""
    base = (f"highpass=f=65,lowpass=f=11000,"
            f"loudnorm=I={MASTER_LUFS}:TP={MASTER_TP}:LRA={MASTER_LRA}")
    first = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(source),
         "-af", base + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    mv = _loudnorm_json(first.stderr)
    second = (base +
              f":measured_I={mv['input_i']}:measured_TP={mv['input_tp']}"
              f":measured_LRA={mv['input_lra']}:measured_thresh={mv['input_thresh']}"
              f":offset={mv['target_offset']}:linear=true:print_format=summary")
    codec = (["-c:a", "libmp3lame", "-b:a", "128k"] if dest.suffix == ".mp3"
             else ["-c:a", "libopus", "-b:a", "96k"])
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(source),
         "-af", second, "-ar", "48000", "-ac", "1", *codec, str(dest)],
        check=True,
    )
    check = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(dest),
         "-af", base + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    out = _loudnorm_json(check.stderr)
    return {"lufs": float(out["input_i"]), "tp": float(out["input_tp"]),
            "lra": float(out["input_lra"]), "seconds": duration(dest)}


# ----------------------------------------------------------------- clips
def clip_key(text: str) -> str:
    return hashlib.sha1(f"{MODEL}|{VOICE}|{STYLE}|{text}".encode()).hexdigest()[:16]


def render_clip(seg: dict, idx: int, total: int) -> Path:
    dest = CACHE / f"{clip_key(seg['text'])}.wav"
    if dest.exists():
        return dest
    words = len(seg["text"].split())
    for attempt in range(1, 4):
        tmp = dest.with_name(dest.stem + f"-try{attempt}.wav")
        synth_gemini(seg["text"], tmp)
        trim_tail(tmp)
        compress_pauses(tmp)
        secs = duration(tmp)
        wpm = words / secs * 60 if secs > 0 else 0
        # Headings are a few words; the rate gate is meaningless there.
        if seg["kind"] == "head" or words < 12 or WPM_MIN <= wpm <= WPM_MAX:
            normalize_clip(tmp)
            tmp.replace(dest)
            print(f"  [{idx + 1}/{total}] {words}w {secs:5.1f}s {wpm:5.0f}wpm  {seg['text'][:50]!r}",
                  flush=True)
            return dest
        print(f"  [{idx + 1}/{total}] REROLL {words}w {secs:.1f}s {wpm:.0f}wpm", flush=True)
        tmp.unlink(missing_ok=True)
    raise RuntimeError(f"segment {idx} failed the rate gate three times: {seg['text'][:80]!r}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true", help="parse and report only")
    args = ap.parse_args()

    segments = parse_script(SCRIPT)
    words = sum(len(s["text"].split()) for s in segments)
    print(f"{len(segments)} segments, {words} words, ~{words / 145:.0f} min at 145 wpm")
    if args.dry_run:
        return
    if "GEMINI_API_KEY" not in os.environ:
        sys.exit("GEMINI_API_KEY is not set")
    CACHE.mkdir(exist_ok=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        clips = list(pool.map(lambda p: render_clip(p[1], p[0], len(segments)),
                              enumerate(segments)))

    # Assemble with pauses; record chapter starts at headings.
    parts: list[Path] = []
    chapters: list[tuple[float, str]] = []
    t = 0.0
    for seg, clip in zip(segments, clips):
        if seg["kind"] == "head":
            parts.append(silence(PAUSE_HEAD_BEFORE)); t += PAUSE_HEAD_BEFORE
            chapters.append((t, seg["text"]))
            parts.append(clip); t += duration(clip)
            parts.append(silence(PAUSE_HEAD_AFTER)); t += PAUSE_HEAD_AFTER
        else:
            parts.append(clip); t += duration(clip)
            parts.append(silence(PAUSE_PARA)); t += PAUSE_PARA

    concat = CACHE / "concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    program = CACHE / "program.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(concat), "-c:a", "pcm_s16le", str(program)], check=True)

    OUT_CHAPTERS.write_text("".join(
        f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}  {title}\n"
        for s, title in chapters))

    for dest in (OUT_MP3, OUT_OGG):
        m = master(program, dest)
        print(f"{dest.name}: {m['seconds'] / 60:.1f} min, {m['lufs']:.1f} LUFS, "
              f"{m['tp']:.1f} dBTP, LRA {m['lra']:.1f} LU, {dest.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
