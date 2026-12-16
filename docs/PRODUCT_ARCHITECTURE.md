# Paytm DukaanKavach — Technical & AI Architecture

## 1. End-to-End System Flow

```mermaid
flowchart LR
    M["Merchant (Paytm for Business + Soundbox)"] -->|1. Explicit DPDP Consent + Shop Photo + Voice| API["FastAPI Orchestrator (app.py)"]
    API -->|2. Scrub Phone/Aadhaar/PAN/VPA| PII["DPDP PII Scrubber (mask_pii)"]
    PII -->|3. Image + Masked Context| AI["Multimodal Vision AI (ministral-14b-latest)"]
    AI -->|4. Assets, Stock Band, Hazards, Risk Score| TARIFF["Deterministic IRDAI Tariff Engine"]
    TARIFF -->|5. PIBPL Quote + Daily Sachet| M
    API -->|6. Vernacular Script| SB["Soundbox TTS / Localization"]
    M -->|7. 1-Tap Settlement Bind| LEDGER["PIBPL Policy Ledger"]
    M -->|8. Damage Photo + Voice| CLAIM["AI Claim Triage + IMD Corroboration"]
```

## 2. Core Components

| Module | Responsibility |
| :--- | :--- |
| `app.py` | FastAPI HTTP service, DPDP `403` consent gate, multipart upload validation (8 MB cap), policy ledger, random free port binding (`pick_free_unstandard_port`). |
| `ai_engine.py` | PII masking (`mask_pii`), base64 multimodal image encoding, strict JSON inference with automatic model fallback, deterministic IRDAI product & tariff mapper (`compute_regulated_quote`), Soundbox translation (`translate_soundbox_text`), and Voxtral audio hooks. |
| `data/scenarios.py` | Merchant personas (Bengaluru Kirana, Mysuru Pharmacy, Hubballi Electronics), moment-of-need payment/weather events, and PIBPL partner catalog. |
| `static/` | Paytm-styled split UI: mobile merchant app frame + Soundbox simulator + live AI risk/compliance telemetry + embedded Case Study & Pilot view. |

## 3. API Endpoints

- `GET /api/health` — Runtime health and AI key readiness check.
- `GET /api/scenarios` — Merchant scenarios and IRDAI partner catalog.
- `POST /api/moment-trigger` — Evaluates supplier restock surge or IMD alert (`should_trigger`, urgency, sachet add-on, vernacular Soundbox script).
- `POST /api/underwrite` — Enforces `dpdp_consent=true`, scrubs PII, runs vision underwriting, and returns regulated quote + DPDP audit log.
- `POST /api/bind-policy` — Issues active `PIBPL-DK-*` policy record tied to daily settlement deduction.
- `POST /api/claim-assess` — Multimodal damage verification against active Sum Insured and IMD/grid alert corroboration.
- `POST /api/translate-soundbox` — Translates live Soundbox scripts across `kn`, `hi`, `ta`, `te`, `mr`, and `en`.
- `POST /api/transcribe` & `POST /api/soundbox-tts` — Audio transcription and speech synthesis endpoints.

## 4. Security & Privacy Controls
- **No Raw Credential Exposure:** API keys are read strictly server-side from environment variables and never returned to the browser.
- **Hard DPDP Gate:** Unchecked consent returns HTTP `403` before any image bytes or settlement bands touch the AI layer.
- **Path Traversal Guard:** `load_sample_image_bytes` resolves paths strictly inside the project root.
