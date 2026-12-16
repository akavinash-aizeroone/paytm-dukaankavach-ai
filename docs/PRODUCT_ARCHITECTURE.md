# Paytm DukaanKavach — Technical Architecture

## 1. Request & Inference Flow

```mermaid
flowchart LR
    M["Merchant UI (Paytm for Business)"] -->|1. Consent + Shop Photo + Note| API["FastAPI Server (app.py)"]
    API -->|2. HTTP 403 if Consent False| GATE["DPDP Consent Gate"]
    GATE -->|3. Strip Phone/Aadhaar/PAN/VPA| PII["PII Scrubber (mask_pii)"]
    PII -->|4. Image + Masked Context| AI["Multimodal Vision AI"]
    AI -->|5. Assets, Hazards, Risk Score| TARIFF["Deterministic Tariff Engine"]
    TARIFF -->|6. Regulated Quote + Daily Deduction| M
    API -->|7. Translated Script| SB["Soundbox Localization"]
    M -->|8. 1-Tap Bind| LEDGER["Sandbox Policy Ledger"]
    M -->|9. Damage Photo + Description| CLAIM["Claim Triage + Weather Check"]
```

## 2. Module Responsibilities

| File | Scope |
| :--- | :--- |
| `app.py` | FastAPI endpoints, 8 MB upload cap, DPDP `403` enforcement, sandbox `ACTIVE_POLICIES` ledger, free high-port binding (`pick_free_unstandard_port`). |
| `ai_engine.py` | PII masking (`mask_pii`), base64 image encoding, strict JSON inference with model fallback, deterministic tariff math (`compute_regulated_quote`), Soundbox translation (`translate_soundbox_text`). |
| `data/scenarios.py` | Three merchant test presets (Bengaluru Kirana, Mysuru Pharmacy, Hubballi Electronics) and PIBPL partner catalog. |
| `static/` | Split desktop UI: mobile merchant workflow on the left; Soundbox playback, AI hazard breakdown, DPDP audit log, and Case Study view on the right. |

## 3. API Surface
- `GET /api/health` — Server status and API key readiness.
- `GET /api/scenarios` — Merchant scenarios and regulatory metadata.
- `POST /api/moment-trigger` — Evaluates supplier restock surge or IMD alert (`should_trigger`, urgency, daily add-on, Soundbox script).
- `POST /api/underwrite` — Requires `dpdp_consent=true`, masks PII, runs vision inspection, returns regulated quote and `dpdp_audit`.
- `POST /api/bind-policy` — Records sandbox policy `PIBPL-DK-*`.
- `POST /api/claim-assess` — Visual damage verification and weather/grid corroboration against active Sum Insured.
- `POST /api/translate-soundbox` — Translates live Soundbox scripts across `kn`, `hi`, `ta`, `te`, `mr`, and `en`.
- `POST /api/transcribe` & `POST /api/soundbox-tts` — Optional audio transcription and speech synthesis endpoints.
