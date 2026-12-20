"""Local on-device neural TTS engine for Paytm DukaanKavach (Apple Silicon / 8 GB RAM friendly).

Routing:
- English (`en`) & Hindi (`hi`)  -> Kokoro-82M v1.0 (fp16 ONNX, natural StyleTTS2 prosody)
- Kannada (`kn`), Tamil (`ta`), Telugu (`te`), Marathi (`mr`) -> Piper Indic medium ONNX

Run `.venv/bin/python download_local_models.py` once to fetch ~486 MB of model weights into `models/tts/`.
"""

from __future__ import annotations

import io
import os
import re
import threading
import wave
from collections import OrderedDict
from pathlib import Path
from typing import Any

MODELS_DIR = Path(__file__).resolve().parent / "models" / "tts"
KOKORO_MODEL_PATH = MODELS_DIR / "kokoro-v1.0.fp16.onnx"
KOKORO_VOICES_PATH = MODELS_DIR / "voices-v1.0.bin"

PIPER_VOICES: dict[str, str] = {
    "kn": "piper/kn_IN-google-medium.onnx",
    "ta": "piper/ta_IN-google-medium.onnx",
    "te": "piper/te_IN-padmavathi-medium.onnx",
    "mr": "piper/mr_IN-google-medium.onnx",
}

KOKORO_VOICE_MAP: dict[str, tuple[str, str]] = {
    "en": (os.environ.get("DUKAANKAVACH_KOKORO_EN_VOICE", "af_heart"), "en-us"),
    "hi": (os.environ.get("DUKAANKAVACH_KOKORO_HI_VOICE", "hf_alpha"), "hi"),
}

RUPEE_WORDS: dict[str, str] = {
    "en": "rupees ",
    "hi": "रुपये ",
    "mr": "रुपये ",
    "kn": "ರೂಪಾಯಿ ",
    "ta": "ரூபாய் ",
    "te": "రూపాయలు ",
}

_lock = threading.Lock()
_kokoro_instance: Any = None
_piper_cache: OrderedDict[str, Any] = OrderedDict()
_MAX_PIPER_CACHED = 2


def detect_script_language(text: str, hint: str | None = None) -> str:
    """Detect Indic language from Unicode script block, using hint to disambiguate Devanagari."""
    clean_hint = (hint or "").strip().lower()[:2]
    if re.search(r"[\u0C80-\u0CFF]", text):
        return "kn"
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "ta"
    if re.search(r"[\u0C00-\u0C7F]", text):
        return "te"
    if re.search(r"[\u0900-\u097F]", text):
        return "mr" if clean_hint == "mr" else "hi"
    if clean_hint in ("en", "hi", "kn", "ta", "te", "mr"):
        return clean_hint
    return "en"


def get_local_tts_status() -> dict[str, Any]:
    """Return readiness metadata for installed local TTS models (safe for /api/health)."""
    kokoro_ready = KOKORO_MODEL_PATH.exists() and KOKORO_VOICES_PATH.exists()
    piper_langs = [lang for lang, rel in PIPER_VOICES.items() if (MODELS_DIR / rel).exists()]
    available_langs = sorted(set((["en", "hi"] if kokoro_ready else []) + piper_langs))
    return {
        "local_tts_ready": bool(available_langs),
        "kokoro_ready": kokoro_ready,
        "piper_languages": piper_langs,
        "local_languages": available_langs,
        "preferred_tts": os.environ.get("DUKAANKAVACH_TTS_PROVIDER", "local").strip().lower() or "local",
    }


def _pcm_float_to_wav(samples: Any, sample_rate: int) -> bytes:
    import numpy as np

    arr = np.asarray(samples, dtype=np.float32)
    arr = np.clip(arr, -1.0, 1.0)
    pcm16 = (arr * 32767.0).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(pcm16.tobytes())
    return buf.getvalue()


def _normalize_text_for_tts(text: str, lang: str = "en") -> str:
    """Make INR amounts and Paytm abbreviations easier for local neural TTS to speak naturally."""
    cleaned = text.replace("**", "").replace("*", "").strip()
    rupee_word = RUPEE_WORDS.get(lang, "rupees ")
    cleaned = re.sub(r"₹\s*", rupee_word, cleaned)
    return cleaned[:600]


def _get_kokoro() -> Any:
    global _kokoro_instance
    if _kokoro_instance is None:
        import onnxruntime as ort
        from kokoro_onnx import Kokoro

        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        session = ort.InferenceSession(str(KOKORO_MODEL_PATH), sess_options=opts, providers=["CPUExecutionProvider"])
        _kokoro_instance = Kokoro.from_session(session, str(KOKORO_VOICES_PATH))
    return _kokoro_instance


def _get_piper(lang: str) -> Any:
    if lang in _piper_cache:
        _piper_cache.move_to_end(lang)
        return _piper_cache[lang]
    from piper import PiperVoice

    rel = PIPER_VOICES[lang]
    onnx_path = MODELS_DIR / rel
    cfg_path = MODELS_DIR / f"{rel}.json"
    voice = PiperVoice.load(str(onnx_path), config_path=str(cfg_path))
    _piper_cache[lang] = voice
    while len(_piper_cache) > _MAX_PIPER_CACHED:
        _piper_cache.popitem(last=False)
    return voice


def synthesize_local_tts(text: str, language: str | None = None) -> tuple[bytes, str, dict[str, str]]:
    """Synthesize natural speech locally using Kokoro-82M (en/hi) or Piper ONNX (kn/ta/te/mr).

    Returns (wav_bytes, "audio/wav", meta_headers).
    """
    lang = detect_script_language(text, hint=language)
    speak_text = _normalize_text_for_tts(text, lang=lang)

    with _lock:
        # 1. Kokoro-82M for English and Hindi (most natural local prosody)
        if lang in KOKORO_VOICE_MAP and KOKORO_MODEL_PATH.exists() and KOKORO_VOICES_PATH.exists():
            voice_name, kokoro_lang = KOKORO_VOICE_MAP[lang]
            env_key = "DUKAANKAVACH_KOKORO_EN_VOICE" if lang == "en" else "DUKAANKAVACH_KOKORO_HI_VOICE"
            voice_name = os.environ.get(env_key, voice_name)
            kokoro = _get_kokoro()
            samples, sample_rate = kokoro.create(speak_text, voice=voice_name, speed=0.98, lang=kokoro_lang)
            wav_bytes = _pcm_float_to_wav(samples, sample_rate)
            return (
                wav_bytes,
                "audio/wav",
                {
                    "X-TTS-Provider": "Local Kokoro-82M",
                    "X-TTS-Model": f"kokoro-v1.0-fp16 ({voice_name})",
                    "X-TTS-Language": lang,
                },
            )

        # 2. Piper ONNX for Kannada, Tamil, Telugu, Marathi
        if lang in PIPER_VOICES and (MODELS_DIR / PIPER_VOICES[lang]).exists():
            voice = _get_piper(lang)
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                voice.synthesize_wav(speak_text, wf)
            model_name = Path(PIPER_VOICES[lang]).stem
            return (
                buf.getvalue(),
                "audio/wav",
                {
                    "X-TTS-Provider": "Local Piper ONNX",
                    "X-TTS-Model": model_name,
                    "X-TTS-Language": lang,
                },
            )

    raise RuntimeError(f"Local TTS model not available for language '{lang}'. Run download_local_models.py.")
