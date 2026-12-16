# Paytm DukaanKavach — Merchant Business & Moment-of-Need Insurance

**Paytm Build for India AI Hackathon (Bengaluru) · Theme 4: *Insurance: from afterthought to default***

Paytm DukaanKavach is a working prototype showing how small Indian merchants (kiranas, pharmacies, electronics shops) can underwrite shop, stock, Soundbox/POS, and staff personal accident protection from shop photos and vernacular voice—priced as a daily micro-deduction (`₹9–₹29` on active UPI trading days).

## Repository Contents

| Asset | Purpose | Location |
| :--- | :--- | :--- |
| **Prototype Backend & AI Engine** | FastAPI server, multimodal vision underwriting, DPDP consent gate + PII masking, tariff mapper | [`app.py`](app.py), [`ai_engine.py`](ai_engine.py), [`data/scenarios.py`](data/scenarios.py) |
| **Merchant & Soundbox UI** | Split console: Paytm for Business flow + Soundbox voice output + AI risk & DPDP audit view | [`static/index.html`](static/index.html), [`static/styles.css`](static/styles.css), [`static/app.js`](static/app.js) |
| **Case Study & Pilot Blueprint** | Segment evidence, illustrative TAM/capture math, prototype vs. production boundaries, 45-day pilot | [`docs/CASE_STUDY.md`](docs/CASE_STUDY.md) |
| **Technical Architecture** | System flow diagram, API surface, security & privacy controls | [`docs/PRODUCT_ARCHITECTURE.md`](docs/PRODUCT_ARCHITECTURE.md) |
| **Pitch Deck (7 Slides)** | Landscape presentation PDF + outline for the Pitch Round | [`docs/Paytm_DukaanKavach_Pitch_Deck.pdf`](docs/Paytm_DukaanKavach_Pitch_Deck.pdf) |
| **One-Page Submission PDF** | Complete 8-section Stage-1 proposal (`30 KB`) | [`submission/Paytm_DukaanKavach_OnePage_Pitch.pdf`](submission/Paytm_DukaanKavach_OnePage_Pitch.pdf) |
| **Demo Walkthrough Video** | Recorded browser walkthrough of the working application | [`submission/demo_walkthrough.mp4`](submission/demo_walkthrough.mp4) |

## Scope Note: Live Prototype vs. Production Integration
- **Runs live in this repo:** Multimodal vision stock/hazard estimation, moment-of-need trigger filtering, DPDP `403` consent enforcement, regex PII scrubbing, deterministic IRDAI tariff sizing, Soundbox translation (`kn`, `hi`, `ta`, `te`, `mr`, `en`), and claim damage/weather corroboration.
- **Simulated for hackathon sandbox:** Merchant UPI restock events, IMD weather alerts, active-day settlement deduction ledger (`PIBPL-DK-*`), and carrier policy binding (production launch requires live PIBPL + GI partner quote/bind APIs and Paytm settlement integration).

## Run Locally

```bash
pip install -r requirements.txt
cp .env.example .env   # Add MISTRAL_API_KEY
export $(grep -v '^#' .env | xargs)
python3 app.py
```

`app.py` selects a free high non-standard TCP port automatically and prints the URL (overridable via `PORT=<port> python3 app.py`).

## Automated Tests

```bash
python3 -m pytest -v
```
