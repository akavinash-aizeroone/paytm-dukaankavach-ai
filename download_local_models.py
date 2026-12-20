"""Download lightweight, natural-sounding local TTS models for Paytm DukaanKavach.

Total footprint (~486 MB), optimized for Apple Silicon laptops (8 GB RAM friendly):
- Kokoro-82M v1.0 (fp16 ONNX, 163.5 MB + voices 28.2 MB): natural human prosody for en & hi
- Piper Indic medium ONNX (~294 MB total): native offline voices for kn, ta, te, mr

Usage:
    .venv/bin/python download_local_models.py
"""

from __future__ import annotations

import pathlib
import sys
import urllib.request

MODELS_DIR = pathlib.Path(__file__).resolve().parent / "models" / "tts"

KOKORO_RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1"
PIPER_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main"

ASSETS: list[tuple[str, str]] = [
    # Kokoro-82M v1.0 (English + Hindi: hf_alpha, hf_beta, hm_omega, hm_psi, af_heart, am_michael)
    ("kokoro-v1.0.fp16.onnx", f"{KOKORO_RELEASE}/kokoro-v1.0.fp16.onnx"),
    ("voices-v1.0.bin", f"{KOKORO_RELEASE}/voices-v1.0.bin"),
    # Piper Indic medium voices (Kannada, Tamil, Telugu, Marathi)
    ("piper/kn_IN-google-medium.onnx", f"{PIPER_BASE}/kn/kn_IN/google/medium/kn_IN-google-medium.onnx"),
    ("piper/kn_IN-google-medium.onnx.json", f"{PIPER_BASE}/kn/kn_IN/google/medium/kn_IN-google-medium.onnx.json"),
    ("piper/ta_IN-google-medium.onnx", f"{PIPER_BASE}/ta/ta_IN/google/medium/ta_IN-google-medium.onnx"),
    ("piper/ta_IN-google-medium.onnx.json", f"{PIPER_BASE}/ta/ta_IN/google/medium/ta_IN-google-medium.onnx.json"),
    ("piper/te_IN-padmavathi-medium.onnx", f"{PIPER_BASE}/te/te_IN/padmavathi/medium/te_IN-padmavathi-medium.onnx"),
    ("piper/te_IN-padmavathi-medium.onnx.json", f"{PIPER_BASE}/te/te_IN/padmavathi/medium/te_IN-padmavathi-medium.onnx.json"),
    ("piper/mr_IN-google-medium.onnx", f"{PIPER_BASE}/mr/mr_IN/google/medium/mr_IN-google-medium.onnx"),
    ("piper/mr_IN-google-medium.onnx.json", f"{PIPER_BASE}/mr/mr_IN/google/medium/mr_IN-google-medium.onnx.json"),
]


def download_file(rel_path: str, url: str) -> None:
    dest = MODELS_DIR / rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        print(f"SKIP (exists): {rel_path} ({dest.stat().st_size / 1e6:.1f} MB)")
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"GET: {rel_path} ...", flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "PaytmDukaanKavach/2.2"})
    with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
        total = 0
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            out.write(chunk)
            total += len(chunk)
    tmp.replace(dest)
    print(f"OK:  {rel_path} ({total / 1e6:.1f} MB)", flush=True)


def main() -> int:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    for rel_path, url in ASSETS:
        try:
            download_file(rel_path, url)
        except Exception as exc:
            print(f"ERR: {rel_path} -> {exc}", file=sys.stderr)
            return 1
    total_mb = sum(p.stat().st_size for p in MODELS_DIR.rglob("*") if p.is_file()) / 1e6
    print(f"\nDONE: Local TTS pack ready at {MODELS_DIR} ({total_mb:.1f} MB total)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
