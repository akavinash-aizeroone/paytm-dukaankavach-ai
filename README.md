# Paytm KoshGuard — Simple, Claim-First Shop Insurance

**Team Curious Winds · Paytm Build for India AI Hackathon (Bengaluru) · Theme 4: Insurance, from afterthought to default**

> **Status:** Work in progress — after mentor guidance, I am pivoting and refining the next iteration.

Most small Indian shopkeepers avoid commercial insurance because of three practical fears: surprise claim rejections, long English forms, and large annual bills. **Paytm KoshGuard** embeds shop, stock, Soundbox/POS, and staff accident cover inside Paytm for Business at **₹9–₹29 per active UPI trading day**, distributed through **Paytm Insurance Broking Pvt. Ltd. (PIBPL, IRDAI Direct Broker, License No. 700)**.

## How the Product Works
- **One photo to quote:** Upload a shop photo instead of filling a 40-field SKU inventory sheet.
- **Plain-language exclusions before purchase:** Soundbox reads the top 3 exclusions aloud in Kannada, Hindi, Tamil, Telugu, Marathi, or English before the merchant confirms.
- **Peak-stock protection:** Flags unusually large supplier payouts (2.5x+) and suggests a short-term cover top-up to avoid underinsurance cuts.
- **Pre-submit claim check:** Reviews damage photo clarity, completeness, and duplicates *before* sending anything to the insurer, with exact retake steps when needed.
- **Multi-angle shop inspection (`v4.2.2`):** Upload 1–5 shop photos (or click **Inspect 4 Photos with Live AI** on the included Bengaluru kirana demo) to extract product groups, quantities, floor heights, safety checks, hazards, cover estimate, and active-day pricing automatically.
- **On-device Soundbox voice:** Uses lightweight open-weight speech models (**Kokoro-82M** for English/Hindi and **Piper ONNX** for Kannada, Tamil, Telugu, Marathi — ~490 MB total, no cloud voice bill) with Play / Pause / Resume controls.
- **Clear AI boundaries:** Simple business rules handle consent, pricing math, notification caps (max 2 nudges/30 days), fraud checks, and ₹25,000 instant-claim limits. AI is used only for messy photos, regional language, and natural speech.

## Repository Map

| Path | What It Contains |
| :--- | :--- |
| [`app.py`](app.py) | FastAPI server (`v4.2.2`), consent gate, multi-angle vision API, evals, and full lifecycle routes |
| [`orchestrator.py`](orchestrator.py) | Complete 6-step shop lifecycle runner with 7-day active-day ledger and written decision certificate |
| [`lifecycle_engine.py`](lifecycle_engine.py) | Multi-angle inventory aggregation, monitoring discounts, pre-loss alerts, and Shop Trust Score |
| [`graph_store.py`](graph_store.py) | Neo4j Bolt + SQLite property-graph store for shop history and 2-hop duplicate-photo fraud checks |
| [`evals/run_evals.py`](evals/run_evals.py) | 9-track live evaluation harness (`EV-DATA-01` through `EV-BRAND-01`) |
| [`simple-pack/`](simple-pack/) | Pitch deck PDF, one-page summary PDF, visual calculator, Q&A, and verified facts |
| [`static/assets/samples/demo_kirana/`](static/assets/samples/demo_kirana/) | 4-angle Bengaluru kirana shop photos for the live Vision AI demo |
| [`local_voice.py`](local_voice.py) | Local neural TTS (Kokoro-82M + Piper Indic ONNX) with script detection and ₹ normalization |
| [`download_local_models.py`](download_local_models.py) | Resumable downloader for the ~486 MB local voice pack into `models/tts/` |
| [`claimability_engine.py`](claimability_engine.py) | Seven common rejection causes, pre-loss readiness checks, and pre-submit claim review |
| [`engine_guards.py`](engine_guards.py) | Deterministic rule routing, prompt-injection & duplicate-photo checks, ₹25k cap, audit hashes, and 6-case safety eval |
| [`ai_engine.py`](ai_engine.py) | PII masking, Mistral ↔ Gemini failover, tariff math, translation, and TTS/STT routing |
| [`static/`](static/) | Interactive mobile flow, Soundbox Play/Pause console, inspection details, and Case Study tab |
| [`docs/`](docs/), [`submission/`](submission/) | Case study, system architecture, pitch deck, one-page pitch, and PDFs |
| [`docs/research/`](docs/research/) | Event notes, judging criteria, Q&A prep, and background research |
| [`tests/test_app.py`](tests/test_app.py) | 19 automated tests covering consent, PII masking, rules, safety guards, local TTS, and lifecycle APIs |
| [`CHANGELOG.md`](CHANGELOG.md) | Release notes from `v1.0.0` to `v4.2.2` |

## Prototype Scope vs. Production
- **Works live today:** Shop photo underwriting, pre-submit claim check, rule-first triggers, local 6-language Soundbox voice with Play/Pause/Resume, consent blocking, PII masking, duplicate-photo and prompt-injection guards, and 6-case safety eval.
- **Simulated for the hackathon:** Preset UPI settlement events, local weather/outage feeds, daily deduction ledger, and insurer bind APIs. Production connects live Paytm settlement rails and partner insurer APIs (e.g., Go Digit, ICICI Lombard, Bajaj Allianz) under PIBPL.

## Quick Start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python download_local_models.py   # optional ~486 MB local voice pack
cp .env.example .env                        # optional: add MISTRAL_API_KEY / GEMINI_API_KEY
.venv/bin/python app.py
```

Run tests:
```bash
.venv/bin/pytest -v   # 16 passed
```
