# Paytm DukaanKavach (v2.0.0) — Claim-First AI Merchant Insurance

**Paytm Build for India AI Hackathon (Bengaluru) · Theme 4: *Insurance: from afterthought to default***

Paytm DukaanKavach embeds shop, stock, Soundbox/POS, and staff personal accident protection inside Paytm for Business—**engineered backwards from claim approval** to target **99.9%+ valid-claim pass-through** (`<0.1%` preventable rejection, while strictly blocking fraud, replays, and excluded perils under IRDAI). Priced at **₹9–₹29/day on active UPI trading days only** via **PIBPL (IRDAI Direct Broker, License No. 700)**.

## Repository Contents

| Asset | Purpose | Location |
| :--- | :--- | :--- |
| **FastAPI Server (`v2.0.0`)** | DPDP `403` consent gate, baseline photo vault, replay ledger, REST API | [`app.py`](app.py) |
| **Claim-First Zero-Rejection Engine** | Eliminates 7 preventable rejection causes (`R1`–`R7`), Pre-Flight Gate (`$0` LLM), pre-loss readiness & top-3 exclusions | [`claimability_engine.py`](claimability_engine.py) |
| **Multi-Tier AI Engine Harness** | Tier-0 rules (`<1ms`, `$0` LLM), prompt-injection guard, `SHA-256` replay & `decision_hash`, ₹25k payout clamp, red-team `6/6` eval | [`engine_guards.py`](engine_guards.py) |
| **Multimodal AI Engine** | Vision underwriting, vernacular claim triage, Soundbox translation (`kn`, `hi`, `ta`, `te`, `mr`, `en`), optional STT/TTS | [`ai_engine.py`](ai_engine.py) |
| **Merchant & Judge Console UI** | Paytm for Business mobile flow + Soundbox playback + AI Engine & Audit Inspector + Case Study & Pilot tab | [`static/`](static/) |
| **Case Study, Architecture & Deck** | v2.0.0 synced docs + regenerated PDFs | [`docs/`](docs/), [`submission/`](submission/) |
| **Hackathon-Day Research & Playbook** | Live judging criteria, Claim-First 60s pitch script, Jury Q&A, Paytm AI-Engine Readiness Benchmark notes, 20-Expert Council Dossier | [`docs/research/`](docs/research/) |
| **Release Notes** | v1.0.0 → v2.0.0 changelog | [`CHANGELOG.md`](CHANGELOG.md) |
| **Automated Tests** | 13 passing tests covering DPDP, PII, Tier-0, anti-injection, replay, pre-flight, red-team `6/6` | [`tests/test_app.py`](tests/test_app.py) |

## Scope Note: Live Prototype vs. Production Integration
- **Runs live in this repo today:** Multi-tier routing (Tier-0 `<1ms` `$0` rules + Tier-2 Vision/LLM), DPDP `403` consent gate & PII masking, Claim-First Pre-Flight Gate (`POST /api/claim-preflight`), prompt-injection shield, `SHA-256` baseline/replay/decision hashes, deterministic IRDAI tariff sizing (`Bharat Sookshma Udyam` rules), 6-language Soundbox localization, and `6/6` red-team eval suite.
- **Simulated for hackathon sandbox:** Preset merchant UPI restock events, IMD weather/grid advisories, active-day settlement deduction ledger (`PIBPL-DK-*`), and carrier bind APIs (production connects live Paytm settlement rails + Go Digit / ICICI Lombard / Bajaj Allianz APIs via PIBPL).

## Quick Run & Tests

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # Optional: add MISTRAL_API_KEY for live Vision AI & TTS
.venv/bin/python app.py
```

Deterministic Tier-0 triggers, DPDP `403` gate, Pre-Flight Claimability Gate, Red-Team `6/6` eval, and Counterfactual proof all work live **even without an API key**.

```bash
.venv/bin/pytest -v   # 13 passed
```
