# Paytm DukaanKavach — AI Moment-of-Need Merchant Insurance

**Paytm Build for India AI Hackathon (Bengaluru) · Theme 4: *Insurance: from afterthought to default***

Paytm DukaanKavach turns commercial protection for Indian kiranas, pharmacies, and micro-retailers from a 40-field English afterthought into a **30-second multimodal AI experience** embedded inside **Paytm for Business** and **Paytm Soundbox**—priced as a consent-backed **₹9–₹29/day deduction on active UPI trading days only**.

---

## Core Assets in This Repository

| Asset | Purpose | Location |
| :--- | :--- | :--- |
| **Working AI Prototype** | FastAPI + Multimodal Vision Underwriting + Soundbox Voice + Instant Claim Triage | [`app.py`](app.py), [`ai_engine.py`](ai_engine.py), [`static/`](static/) |
| **Detailed Case Study & Pilot Plan** | Customer evidence, TAM/capture model, IRDAI/DPDP architecture, unit economics, 45-day Bengaluru pilot | [`docs/CASE_STUDY.md`](docs/CASE_STUDY.md) |
| **Technical & AI Architecture** | System diagram, API contracts, DPDP PII scrubbing & deterministic tariff bounds | [`docs/PRODUCT_ARCHITECTURE.md`](docs/PRODUCT_ARCHITECTURE.md) |
| **Pitch Deck (9 Slides)** | Executive slide deck PDF + Markdown outline for the Bengaluru Pitch Round | [`docs/Paytm_DukaanKavach_Pitch_Deck.pdf`](docs/Paytm_DukaanKavach_Pitch_Deck.pdf) |
| **One-Page Submission PDF** | Complete 8-section Stage-1 proposal (`30 KB`) | [`submission/Paytm_DukaanKavach_OnePage_Pitch.pdf`](submission/Paytm_DukaanKavach_OnePage_Pitch.pdf) |
| **Live Demo Walkthrough Video** | Recorded end-to-end walkthrough of the running application | [`submission/demo_walkthrough.mp4`](submission/demo_walkthrough.mp4) |

---

## Why AI Is Structurally Essential ("Remove AI" Test)
- **Zero-Form Shop Underwriting:** Merchant snaps shop photos + speaks a vernacular note; Vision AI detects shop category, visible stock band, and physical hazards (floor-level perishable goods, exposed wiring), replacing a 40-field valuation form.
- **Moment-of-Need Trigger Engine:** Evaluates supplier restock payouts (e.g., 3.2x wholesale spike) and hyperlocal IMD rain/grid alerts to fire 2-tap nudges only when risk spikes.
- **Vernacular Claims Copilot & Soundbox Localization:** Cross-checks damage photos and local-language claims against IMD/grid advisories to produce an insurer TPA-ready fast-track assessment and Soundbox audio confirmation in 6 Indian languages (`kn`, `hi`, `ta`, `te`, `mr`, `en`).

## Regulatory & Privacy Guardrails
- **Distribution:** Routed exclusively via **Paytm Insurance Broking Pvt. Ltd. (PIBPL)** with risk underwritten by IRDAI-licensed GI carriers (Go Digit, ICICI Lombard, Bajaj Allianz).
- **DPDP Act 2023:** Hard explicit opt-in consent gate (`HTTP 403` when unchecked) and pre-inference PII masking (phone numbers, Aadhaar, PAN, UPI VPAs).

---

## Run Locally

```bash
pip install -r requirements.txt
cp .env.example .env   # Add MISTRAL_API_KEY
export $(grep -v '^#' .env | xargs)
python3 app.py
```

`app.py` automatically picks a free high non-standard TCP port (e.g. `http://127.0.0.1:47291`) and prints the exact URL so there are zero port conflicts. You can override with `PORT=<port> python3 app.py`.

## Automated Verification

```bash
python3 -m pytest -v
```
