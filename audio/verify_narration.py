#!/usr/bin/env python3
"""ASR round-trip check: transcribe every cached clip and score it against the script.

    OPENAI_API_KEY=... python3 audio/verify_narration.py [--workers 4]

Writes audio/cache/verify.json and prints the clips with the worst word error rate.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_narration import CACHE, SCRIPT, clip_key, parse_script  # noqa: E402

ONES = "zero one two three four five six seven eight nine".split()


def transcribe(path: Path) -> str:
    boundary = uuid.uuid4().hex
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper-1\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"response_format\"\r\n\r\ntext\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: audio/wav\r\n\r\n"
    ).encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/audio/transcriptions", data=body,
        headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
                 "Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read().decode()


def norm(text: str) -> list[str]:
    t = text.lower()
    t = re.sub(r"(\d)[,](\d)", r"\1\2", t)            # 62,899 -> 62899
    t = re.sub(r"[^a-z0-9. ]+", " ", t)
    t = re.sub(r"(?<=\d)\.(?=\d)", " point ", t)        # 0.8887 -> 0 point 8887
    t = re.sub(r"\.", " ", t)
    words: list[str] = []
    for w in t.split():
        if w.isdigit() and len(w) <= 4 and not (len(w) == 4 and w.startswith(("19", "20"))):
            words.extend(ONES[int(c)] for c in w)      # 8887 -> eight eight eight seven
        else:
            words.append(w)
    return words


def wer(ref: list[str], hyp: list[str]) -> float:
    if not ref:
        return 0.0
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    return 1 - matched / len(ref)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    segments = parse_script(SCRIPT)
    out = CACHE / "verify.json"
    done = json.loads(out.read_text()) if out.exists() else {}

    def one(i_seg):
        i, seg = i_seg
        key = clip_key(seg["text"])
        if key in done:
            return key, done[key]
        hyp = transcribe(CACHE / f"{key}.wav")
        rec = {"index": i, "wer": round(wer(norm(seg["text"]), norm(hyp)), 4),
               "text": seg["text"], "hyp": hyp.strip()}
        print(f"  [{i + 1}/{len(segments)}] WER {rec['wer']:.3f}", flush=True)
        return key, rec

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for key, rec in pool.map(one, enumerate(segments)):
            done[key] = rec
    out.write_text(json.dumps(done, indent=1))

    recs = sorted(done.values(), key=lambda r: -r["wer"])
    words = sum(len(r["text"].split()) for r in recs)
    mean = sum(r["wer"] * len(r["text"].split()) for r in recs) / words
    print(f"\nword-weighted mean WER {mean:.4f} over {len(recs)} clips")
    print("worst clips:")
    for r in recs[:8]:
        print(f"  #{r['index'] + 1} WER {r['wer']:.3f}: {r['text'][:70]!r}")
    print("DONE")


if __name__ == "__main__":
    main()
