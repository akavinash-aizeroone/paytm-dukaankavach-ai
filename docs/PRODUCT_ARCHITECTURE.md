# Paytm DukaanKavach — System Architecture (`v2.2.0`)

*This document holds the engineering details behind the product: modules, safety checks, local voice pipeline, and API endpoints.*

## 1. Request & Guardrail Flow

```mermaid
flowchart LR
    M["Merchant UI (Paytm for Business)"] -->|1. Consent + Photo + Note| API["FastAPI Server (app.py v2.2.0)"]
    API -->|2. HTTP 403 if Consent False| GATE["DPDP Consent Gate"]
    GATE -->|3. Strip Phone/Aadhaar/PAN/VPA| PII["PII Masking (mask_pii)"]
    PII -->|4. Prompt Guard + SHA-256 Replay| GUARD["engine_guards.py (Rule Layer)"]
    GUARD -->|5a. Clear Trigger / Suppress| T0["Deterministic Rules (<1ms, $0 LLM)"]
    GUARD -->|5b. Photo / Ambiguous Input Only| AI["Vision / Text AI (Read-Only)"]
    AI -->|6. Assets, Hazards, Follow-Up Q| CLAIM["claimability_engine.py"]
    CLAIM -->|7. Regulated Tariff + SHA-256 Hash| TARIFF["compute_regulated_quote + decision_hash"]
    TARIFF --> M
    M -->|8. Pre-Submit Check ($0)| PF["POST /api/claim-preflight"]
    PF -->|9. Evidence Bundle + Weather/Grid| TRIAGE["Claim Triage (₹25k Fast-Track Cap)"]
    M -->|10. Vernacular Audio| VOICE["local_voice.py (Kokoro-82M / Piper ONNX)"]
```

## 2. Module Map

| File | Responsibility |
| :--- | :--- |
| `app.py` (`v2.2.0`) | FastAPI server, 8 MB upload limit, DPDP `403` enforcement, sandbox policy store (`PIBPL-DK-*`), baseline photo hash vault, and duplicate-claim ledger. |
| `local_voice.py` | On-device neural TTS (~490 MB total, `<500 MB` RAM via `onnxruntime`): **Kokoro-82M v1.0 (`fp16` ONNX)** for English and Hindi (`af_heart`, `hf_alpha`); **Piper Indic medium ONNX** for Kannada, Tamil, Telugu, and Marathi. Auto-detects script, expands `₹` to native currency words, and caches at most 2 Piper models at once. |
| `download_local_models.py` | One-command downloader that fetches the Kokoro and Piper model pack into `models/tts/` (gitignored). |
| `claimability_engine.py` | Maps the 7 common claim-rejection causes (`R1`–`R7`), builds pre-loss readiness (baseline hash, Clause F `si_to_stock_ratio`, plain-language top-3 exclusions), and runs the no-LLM pre-submit claim check (`evaluate_claim_preflight`). |
| `engine_guards.py` | Rule-first moment routing (`route_moment_tier0` + 2-nudge/30d cap), English/Hinglish prompt-injection filter, `SHA-256` replay detection, `decision_hash` audit records, temporal context check, ₹25,000 instant-payout cap, follow-up question builder, counterfactual comparison, and 6-case safety eval suite. |
| `ai_engine.py` | PII masking, multi-provider JSON inference with automatic failover (**Mistral ↔ Google Gemini**, preferring `gemini-flash-lite-latest` for fast vernacular translation), deterministic IRDAI tariff math, and TTS routing (**Local Neural TTS → Gemini TTS → Mistral Voxtral TTS**). |
| `data/scenarios.py` | Three preset test shops (Bengaluru Kirana, Mysuru Pharmacy, Hubballi Electronics) and PIBPL insurer catalog. |
| `static/` | Split desktop demo UI: Paytm for Business mobile flow (left), Soundbox Play/Pause/Resume voice console, inspection details, and Case Study & Pilot view (right). |

## 3. API Endpoints
- `GET /api/health` — Server status, active AI key counts (no secret values), and local TTS model readiness.
- `GET /api/scenarios` — Preset merchant scenarios and regulatory metadata.
- `POST /api/moment-trigger` — Evaluates restock spikes and weather/grid alerts via rules first; calls AI only on mid-band ambiguous events.
- `POST /api/underwrite` — Enforces DPDP consent (`HTTP 403` when unchecked), masks PII, inspects the shop photo, checks Clause F underinsurance ratio, and returns a quote with baseline hash and top-3 exclusions.
- `POST /api/bind-policy` — Records a sandbox policy (`PIBPL-DK-*`) with an audit hash.
- `POST /api/claim-preflight` — No-LLM pre-submit check scoring photo completeness `0–100` with exact retake steps before sending to an insurer TPA.
- `POST /api/claim-assess` — Prompt-injection and duplicate-photo checks, damage & weather/grid corroboration, ₹25k fast-track cap, and audit hash.
- `GET /api/rejection-taxonomy` — Seven common SME claim-rejection causes and how the product prevents them.
- `GET /api/eval-redteam` — Runs the 6 deterministic safety tests (prompt injection, photo replay, payout cap, rule routing, DPDP block, pre-submit gate).
- `GET /api/counterfactual` — Compares the manual 40-field flow against the DukaanKavach flow.
- `POST /api/translate-soundbox` — Translates Soundbox scripts across `kn, hi, ta, te, mr, en` (Gemini first, Mistral fallback).
- `POST /api/soundbox-tts` — Returns playable audio (`audio/wav` or `audio/mpeg`) with `X-TTS-Provider`, `X-TTS-Model`, and `X-TTS-Language` headers. Prefers local Kokoro-82M / Piper ONNX; falls back to Gemini TTS → Mistral Voxtral TTS.
- `POST /api/transcribe` — Transcribes merchant vernacular voice notes (Gemini first, Mistral Voxtral fallback).

## 4. Environment & Reproducibility
- `repo/.env` (gitignored, mode `600`) holds optional `MISTRAL_API_KEY*` and `GEMINI_API_KEY` keys.
- `DUKAANKAVACH_TTS_PROVIDER=local` (default) or `cloud`.
- Automated verification: `.venv/bin/pytest -v` (**16/16 passing**).
