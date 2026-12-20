# Paytm DukaanKavach (v2.0.0) — Technical Architecture

## 1. Request, Guardrail & Inference Flow

```mermaid
flowchart LR
    M["Merchant UI (Paytm for Business)"] -->|1. Consent + Photo + Note| API["FastAPI Server (app.py v2.0.0)"]
    API -->|2. HTTP 403 if Consent False| GATE["DPDP Consent Gate"]
    GATE -->|3. Strip Phone/Aadhaar/PAN/VPA| PII["PII Scrubber (mask_pii)"]
    PII -->|4. Injection + SHA-256 Replay| GUARD["engine_guards.py (Tier 0)"]
    GUARD -->|5a. Clear Trigger / Suppress ($0)| T0["Tier-0 Policy Rules (<1ms)"]
    GUARD -->|5b. Photo / Ambiguous Only| AI["Tier-2 Multimodal Vision AI (Read-Only)"]
    AI -->|6. Assets, Hazards, Clarifying Q| CLAIMABILITY["claimability_engine.py (R1–R7)"]
    CLAIMABILITY -->|7. Deterministic IRDAI Tariff + SHA-256| TARIFF["compute_regulated_quote + decision_hash"]
    TARIFF --> M
    M -->|8. Pre-Flight Before TPA ($0)| PF["POST /api/claim-preflight"]
    PF -->|9. Airtight Evidence Bundle| CLAIM["Claim Triage + Weather/Grid + ₹25k Cap"]
```

## 2. Module Responsibilities

| File | Scope |
| :--- | :--- |
| `app.py` (`v2.0.0`) | FastAPI endpoints, 8 MB upload cap, DPDP `403` enforcement, sandbox `ACTIVE_POLICIES`, `BASELINE_PHOTO_HASHES` & `SEEN_CLAIM_IMAGE_HASHES` ledgers. |
| `engine_guards.py` | Multi-tier routing (`route_moment_tier0`), English+Hinglish prompt-injection guard (`scan_prompt_injection`), `SHA-256` replay check (`check_claim_replay`), tamper-evident `build_decision_hash`, temporal context, ₹25k payout clamp (`compute_corroboration_and_triage`), clarifying question (`build_clarifying_question`), counterfactual & `6/6` red-team suite. |
| `claimability_engine.py` | `REJECTION_TAXONOMY` (`R1`–`R7`), `build_preloss_contract_readiness` (baseline vault, Clause F `si_to_stock_ratio`, plain-language top-3 exclusions), and `evaluate_claim_preflight` (Zero-LLM Pre-Flight Claimability Gate). |
| `ai_engine.py` | PII masking (`mask_pii`), base64 image encoding, strict JSON inference with model fallback, deterministic tariff math (`compute_regulated_quote`), Soundbox translation (`kn, hi, ta, te, mr, en`). |
| `data/scenarios.py` | Three merchant test presets (Bengaluru Kirana, Mysuru Pharmacy, Hubballi Electronics) and PIBPL partner catalog. |
| `static/` | Split desktop UI: mobile Paytm for Business workflow on left; Soundbox playback, AI Engine & Audit Inspector (with live Red-Team `6/6`, 7 Rejection Killers, Counterfactual buttons), and upgraded Case Study & Pilot view on right. |

## 3. API Surface
- `GET /api/health` — Server status, API key readiness & PIBPL broker entity.
- `GET /api/scenarios` — Merchant scenarios and regulatory metadata.
- `POST /api/moment-trigger` — Tier-0 deterministic (`<1ms`, `$0` LLM + 2-nudge/30d cap) → Tier-2 LLM on ambiguous mid-band events.
- `POST /api/underwrite` — DPDP `403` gate, PII mask, Vision AI inspection, `claim_first_readiness` (`SHA-256` baseline, Clause F ratio, top-3 exclusions), clarifying question & `decision_hash`.
- `POST /api/bind-policy` — Records sandbox policy `PIBPL-DK-*` with canonical `SHA-256` `decision_hash`.
- `POST /api/claim-preflight` — Zero-LLM (`$0`) Pre-Flight Claimability Gate (`0–100` score + exact fix steps + bundle hash) run *before* insurer TPA submission.
- `POST /api/claim-assess` — Anti-injection short-circuit, replay `SHA-256` check, multimodal damage & weather/grid corroboration, ₹25k payout clamp & `decision_hash`.
- `GET /api/rejection-taxonomy` — 7 preventable SME claim-rejection causes & eliminators.
- `GET /api/eval-redteam` — Live `6/6` deterministic anti-injection, replay, payout-clamp, Tier-0, DPDP & pre-flight eval suite.
- `GET /api/counterfactual` — *Without AI (40 fields)* vs *Multi-Tier AI Engine (0 fields)* comparison.
- `POST /api/translate-soundbox`, `POST /api/transcribe`, `POST /api/soundbox-tts` — Vernacular Soundbox localization & optional STT/TTS.
