# Changelog — Paytm KoshGuard

## v4.1.0 — 2026-12-20
- **End-to-End Atomic Lifecycle Engine (`orchestrator.py`):**
  - Connects multi-angle inventory, 2025 Open-Meteo ERA5 rainfall logs, 85% underinsurance floor check, active-day daily auto-deduction ledger (`₹0` on slow/closed days), monitoring discounts, Neo4j/SQLite history, 2-hop fraud-ring checks, and plain-English written decision certificates.
  - Added `POST /api/lifecycle/run` and `GET /api/lifecycle/certificate/{merchant_id}` (rejects live camera without face blur with `HTTP 400`).
  - Added 1-click **Run Full Shop Journey** button inside the UI displaying all 6 plain-English steps, sample 7-day auto-deduct ledger, claim math, and written certificate.
  - Added `test_atomic_lifecycle_and_certificate_endpoints` (19/19 offline tests passing, 9/9 evals passing).
- **Dedicated Zero-Jargon Plain-English Pack (`simple-pack/` & `../koshguard-simple-pack/`):**
  - Self-contained Paytm-branded bundle with **0 banned jargon terms** verified by automated scan: visual hub (`index.html`), exact 1-page A4 summary PDF, exact 7-slide deck PDF, interactive visual guide with live 85% Rule Calculator (`03_HOW_IT_WORKS_VISUAL.html`), 10-question cheat sheet, and clearly labeled facts/estimates table.

## v4.0.0 — 2026-12-20
- **Self-Explaining Platform & Live 9/9 Eval Scoreboard:**
  - Added `GET /api/evals` (live structured execution of all 9 eval tracks with plain-English explanations) and `GET /api/data-sources` (ERA5 2025 monsoon data, IRDAI *Bharat Sookshma* rules, NPCI UPI FY26, One97 Q4 FY26 `1.51 Cr` devices).
  - Upgraded UI to 3 tabs: **Live Prototype**, **Evals & Safety (9/9)** (visual green scoreboard + authoritative data tiles), and **How It Works & Q&A** (layman SVG diagrams + 8-term Glossary + 6 short judge Q&A answers).
  - Added 1-click **Start Guided Demo** narrator bar walking step-by-step through the full product story automatically.
  - Mirrored 9/9 eval scoreboard, 8-term glossary, and 6-question cheat sheet into `submission-pack.html`.
  - Saved Phase 2 final product plan in `docs/scaffolding/05_V4_FINAL_PRODUCT_PLAN.md`.

## v3.1.0 — 2026-12-20
- **Continuous Underwriting & Full Shop History Graph (`lifecycle_engine.py`, `graph_store.py`):**
  - Added multi-angle shop photo inventory aggregation (`POST /api/multi-angle-assess`) capturing product lots, shelf elevation, photo angles, and peril risk inside Neo4j/SQLite graph (`KG_PhotoAngle`, `KG_ProductItem`, `KG_Hazard`).
  - Added regular check-in photos, opt-in live camera feeds with mandatory DPDP customer face blurring (`HTTP 400` if disabled), verified hazard mitigation tracking, proactive pre-loss alerts, and illustrative monitoring discounts up to `-15%` (`POST /api/monitoring-checkin`).
  - Added longitudinal **Shop Trust Score (0–100)** (`GET /api/merchant-history/{merchant_id}`) combining Paytm UPI active-day consistency, multi-angle coverage, ongoing monitoring, resolved hazards, and clean claim history.
  - Added a simplified **6-step visual end-to-end flowchart** in both the live UI (`Case Study & Pilot`) and `submission-pack.html`, plus interactive **Multi-Angle Inventory**, **Log Check-In (-6%)**, **Opt-In Camera (-12%)**, and **Shop History** controls.
  - Expanded eval harness to **9 tracks** (`EV-GRAPH-02`).

## v3.0.0 — 2026-12-20
- **Project Rename → Paytm KoshGuard:** Renamed across UI, API, PDFs, `submission-pack.html`, code, and docs (`PIBPL-KG-*` policy IDs).
- **Authoritative Real-World Datasets (`data/authoritative/`):**
  - Open-Meteo ERA5 2025 monsoon rainfall archive for Bellandur, Mysuru, and Hubballi (`weather_monsoon_2025_karnataka.json`).
  - IRDAI *Bharat Sookshma Udyam Suraksha* Clause F & Ombudsman rules (`irdai_bharat_sookshma_rules.json`).
  - NPCI UPI FY26/2026 P2M stats & Paytm FY26 `1.51 Cr` active devices (`npci_upi_and_paytm_benchmarks.json`).
  - Synthetic golden eval cases (`golden_eval_cases.json`).
- **Dual-Mode Neo4j Knowledge & Fraud-Ring Graph (`graph_store.py`):**
  - Tracks `Merchant → Device / Pincode ← WeatherEvent`, `BaselinePhoto`, `Alert`, `Policy → Exclusion`, and `Claim → PhotoHash`.
  - Connects live to Neo4j Bolt when `NEO4J_URI` is reachable (`:KG_*` labels) and falls back cleanly to a persistent SQLite property graph (`data/koshguard_graph.db`) with 2-hop cross-merchant duplicate-photo fraud-ring detection and Cypher export.
  - Added `GET /api/graph-summary`, `GET /api/graph-fraud-check/{photo_sha256}`, `GET /api/graph-cypher`, and UI **Knowledge Graph** audit button.
- **Lenskart-Style Eval & Guiding Scaffold (`docs/scaffolding/` + `evals/run_evals.py`):**
  - Added Data Requirements, Phase 1 Evals & Guiding Scaffold, Phase 2 On-Track Verification Matrix, and Paytm Brand Kit Guide.
  - Added automated 8-track eval harness (`EV-DATA-01` through `EV-BRAND-01`).

## v2.2.0 — 2026-12-20
- **Local On-Device Neural TTS (`local_voice.py`, `download_local_models.py`):**
  - Added Apple-Silicon-friendly local TTS (~486 MB total, <500 MB RAM via `onnxruntime`, zero PyTorch bloat) covering all 6 languages:
    - **English (`en`) & Hindi (`hi`):** **Kokoro-82M v1.0 (`fp16` ONNX)** (`af_heart` / `hf_alpha`) for natural human-like prosody.
    - **Kannada (`kn`), Tamil (`ta`), Telugu (`te`), Marathi (`mr`):** **Piper Indic medium ONNX** (`kn_IN-google-medium`, `ta_IN-google-medium`, `te_IN-padmavathi-medium`, `mr_IN-google-medium`).
  - Automatic script detection and native currency word normalization (`₹` → `rupees` / `रुपये` / `ರೂಪಾಯಿ` / `ரூபாய்` / `రూపాయలు`).
  - `/api/soundbox-tts` now routes **Local Neural TTS → Gemini TTS → Mistral Voxtral TTS** and returns `X-TTS-Provider`, `X-TTS-Model`, `X-TTS-Language` headers.
  - Updated `static/app.js` Soundbox player to prefer local neural TTS over browser `speechSynthesis`, showing the active local voice model on-screen.
  - Added `models/` to `.gitignore` so downloaded ONNX weights stay local.

## v2.1.2 — 2026-12-20
- **Live 2026 Gemini Model IDs & Mistral TTS Decoding (`ai_engine.py`):**
  - Updated Gemini chain to live active models, preferring fastest (`gemini-flash-lite-latest → gemini-flash-latest → gemini-3.8-flash → gemini-3.5-flash`) and TTS chain (`gemini-3.8-flash-tts → gemini-3.1-flash-tts-preview → gemini-2.5-flash-preview-tts`).
  - Filtered out Gemini `thought` parts when parsing JSON/transcript text responses.
  - Added JSON `audio_data` base64 decoding for Mistral Voxtral TTS fallback so audio always returns real playable `audio/wav` or `audio/mpeg`.
  - Isolated `test_multi_provider_status_gemini_payload_and_failover` from `.env` prefixed API keys so pytest passes cleanly regardless of local `.env`.

## v2.1.1 — 2026-12-20
- **Gemini-First Vernacular Voice Localization (`ai_engine.py`):**
  - `translate_soundbox_text()` now routes directly to **Google Gemini first** (across `kn, hi, ta, te, mr, en`) with automatic Mistral fallback.
  - `transcribe_voice_note()` now prefers **Google Gemini** for Indian multilingual shop audio (fallback: Mistral Voxtral Transcribe).
  - `synthesize_soundbox_audio()` now prefers **Google Gemini TTS** (`gemini-2.5-flash-preview-tts`, voice `Kore`, wrapping raw PCM16 into browser-playable `audio/wav` via Python `wave`) with automatic fallback to Mistral Voxtral TTS.

## v2.1.0 — 2026-12-20
- **Multi-Provider AI Key Rotation & Failover (`ai_engine.py`, `app.py`, `.env.example`):**
  - Added **Google Gemini** REST support (`GEMINI_API_KEY`, `GEMINI_API_KEY_*`, `GOOGLE_API_KEY`, `DUKAANKAVACH_GEMINI_MODEL`) alongside **Mistral AI** (`MISTRAL_API_KEY`, `MISTRAL_API_KEY_*`).
  - Automatic cross-provider failover (`DUKAANKAVACH_AI_PROVIDER=auto|mistral|gemini`), OpenAI→Gemini multimodal vision & strict JSON conversion, and Gemini audio transcription fallback.
  - Auto-loads `repo/.env` on startup without overwriting existing OS env vars; `/api/health` exposes safe `provider_status` counts only (zero secret values).
  - Phone UI status pill now displays `2 AI Live`, `Gemini Live`, `Mistral Live`, or `Key Missing`.

## v2.0.2 — 2026-12-20
- **Official Paytm Brand Kit & Assets:** Added local offline official SVG logos (`paytm_logo_official.svg`, `paytm_standalone.svg`, `paytm_header_alt.svg` from `pwebassets.paytm.com`), updated brand tokens (`#002970`, `#00BAF2`), Soundbox standalone logo pill, browser favicon, and inline SVG tab icons.
- **KavachCam Phase-2/3 Roadmap Research:** Added `docs/research/01_KAVACHCAM_LIVE_VISION_AND_INCENTIVES_RESEARCH.md` covering verified India CCTV/cloud pricing, IRDAI PAYD/PHYD telematics discount precedent, 4-pool Paytm incentive stacking, and DPDP Act 2023 non-biometric edge-blurring guardrails.

## v2.0.1 — 2026-12-20
- Rebranded reference engineering notes as **Paytm AI-Engine Readiness Benchmark** with zero external company/team/person references.

## v2.0.0 — 2026-12-20 (Hackathon Day Shortlisting Release)
Upgrades the submitted Theme 4 product with a **Claim-First Zero-Rejection Moat**, **Multi-Tier AI Engine Harness**, and **verified Paytm / IRDAI / DPDP research**.

### Added
- **`claimability_engine.py`** — Eliminates the 7 preventable SME claim-rejection causes (`R1`–`R7`) by design:
  - Pre-loss contract readiness (`claim_readiness_score_0_to_100`, `SHA-256` baseline shop-photo vault, `si_to_stock_ratio` Clause F average-clause protection, top-3 plain-language exclusions disclosed *before* bind).
  - `POST /api/claim-preflight` — Zero-LLM (`$0.00`) Pre-Flight Claimability Gate run before TPA submission returning exact fix steps & `tpa_ready_evidence_bundle_hash`.
  - `GET /api/rejection-taxonomy` — Exposes all 7 preventable rejection killers & architectural eliminators.
- **`engine_guards.py`** — Multi-tier inference & adversarial safety harness:
  - Tier-0 deterministic moment routing (`<1ms`, `$0.00` LLM cost) + 2-nudge/30-day alert-fatigue cap.
  - English + Hinglish prompt-injection & forced-payout shield (`BLOCKED_POLICY_GUARD`).
  - `SHA-256` duplicate/replay claim-photo detector (`DUPLICATE_IMAGE_REPLAY`).
  - Canonical `SHA-256` tamper-evident `decision_hash` across underwrite, bind, pre-flight, and claim triage.
  - Read-only AI payout guard (`₹25,000` instant micro-claim cap; above-cap → `SURVEYOR_VIDEO_VERIFY`), temporal risk window, and 1 surgical clarifying question for hidden photo variables.
  - `GET /api/eval-redteam` (`6/6` deterministic self-tests) & `GET /api/counterfactual` (`40 fields` vs `0 fields`).
- **Live UI upgrades (`static/index.html`, `static/app.js`, `static/styles.css`):**
  - Pre-Flight Claimability Check button, Claim-First readiness / Top-3 Exclusions / Clarifying Question display, Tier-0 routing badge, Corroboration & SHA-256 hash display, live `6/6` Red-Team / `7 Rejection Killers` / `Without AI vs Engine` buttons, and WCAG AA contrast & `12px` hint fixes.
- **Research & Playbook (`docs/research/`):** Live judging criteria, Paytm AI-Engine Readiness Benchmark notes, Claim-First 60s pitch script, Jury Q&A playbook, and 20-Expert Cross-Domain Council Dossier.

### Verified & Updated Facts
- Paytm active devices: **~1.64 Cr (16.4M)** → 250k policies = **~1.5%** penetration.
- PIBPL credentials: **IRDAI Direct Insurance Broker (Life & General), License No. 700**.
- Base wording: *Bharat Sookshma Udyam Suraksha* (`₹5,000` compulsory excess, Clause F `15%` underinsurance waiver, Clause D `7-day` theft rule) + **IRDAI Regulatory Sandbox 2025** + **DPDP Act 2023** (`₹250 Cr` penalty regime) + **GRO → Bima Bharosa → Ombudsman (`₹50L`)**.
- Automated tests: `pytest -v` expanded from 7 → **13 passing tests (`0.24s`)**.

## v1.0.0 — 2026-12-16
- Initial Stage-1 submission release (`211adac`) and slop cleanup (`461f39d`): FastAPI prototype, multimodal vision underwriting, DPDP `403` consent gate + PII masking, deterministic tariff mapper, 6-language Soundbox localization, case study, and pitch PDFs.
