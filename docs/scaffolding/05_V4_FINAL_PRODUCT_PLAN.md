# Paytm KoshGuard v4.0.0 — Final Product & Eval-Driven Build Plan

*Phase 2 ("Lenskart Prompt 2"): Turning the 9-track guiding eval scaffold into a self-explaining, interactive platform where every decision, safety rule, data source, and business term explains itself visually.*

## 1. Core Goal
A judge, recruiter, or first-time presenter with **zero insurance or AI background** must be able to open Paytm KoshGuard and understand the **entire product end-to-end in under 3 minutes** without asking a single clarifying question.

## 2. Atomic Architecture of `v4.0.0`
1. **Live Eval Engine (`evals/run_evals.py` → `GET /api/evals`):** Returns structured results for all 9 tracks (`EV-DATA-01`, `EV-MATH-01`, `EV-GUARD-01`, `EV-SYNC-01`, `EV-PRIV-01`, `EV-TTS-01`, `EV-GRAPH-01`, `EV-GRAPH-02`, `EV-BRAND-01`) with plain-English **what it checks**, **why it matters**, **live evidence**, and **latency**.
2. **Authoritative Data Viewer (`GET /api/data-sources`):** Surfaces live Open-Meteo ERA5 2025 monsoon rainfall, IRDAI *Bharat Sookshma* Clause F rules, NPCI UPI FY26 P2M stats, and One97 FY26 `1.51 Cr` device counts directly inside the app.
3. **3-Tab Self-Explaining Platform (`static/index.html` + `app.js`):**
   - **Live Prototype:** Interactive Paytm for Business merchant flow + Soundbox local neural voice (6 languages, Play/Pause/Resume) + Multi-Angle Inventory, Check-In, Opt-In Camera, Shop History, Knowledge Graph, and Safety Checks.
   - **Evals & Safety (9/9):** Visual green/red scoreboard with 1-click **"Re-run All 9 Evals Live"**, authoritative data cards, and dual-mode Neo4j graph summary.
   - **How It Works & Pilot:** 6-step layman flowchart, 5-box AI/Rules/Graph/Voice diagram, **8-Term Plain-English Glossary**, **6 Tough Judge Questions (2-sentence answers)**, 45-day pilot gates, and link to interactive Clause F guide (`why-policies-fail.html`).
4. **1-Click Guided Demo Mode (`Start Guided Demo`):** Walks through the entire product story step-by-step with a plain-English narrator strip at the top (*Next → / Exit*) so presenting requires zero memorization.
5. **Submission Hub Sync (`submission-pack.html`):** Mirrors the 9/9 eval visual table, plain-English glossary, and Q&A cheat sheet for offline presentation.

## 3. Production Roadmap (Post-Hackathon)
- Connect live **Neo4j Aura** cluster (`NEO4J_URI`) with indexed constraints + automated backup.
- Plug consented **Paytm Merchant Settlement** turnover bands, **IMD Nowcast**, and DISCOM feeder outage webhooks.
- Complete **DPDP Act 2023 DPIA** + enterprise consent ledger + live **Go Digit / ICICI Lombard / Bajaj Allianz** quote/bind APIs via **PIBPL (License No. 700)**.
- Pilot **5,000 Soundbox merchants** across Bengaluru, Mysuru, and Hubballi for 45 days using the scale/stop gates.
