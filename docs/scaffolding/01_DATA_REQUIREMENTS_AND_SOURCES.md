# Paytm KoshGuard — Data Requirements & Authoritative Sources

This document maps **every dataset Paytm KoshGuard requires**, separated by what runs on **real public/authoritative data today**, what is **synthetic test data for evaluation**, and what requires **consented Paytm/insurer production rails**.

---

## 1. Data Domains Required to Run KoshGuard

| # | Domain | Fields / Granularity | Status Today | Primary Source |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Merchant Profile & Device Telemetry** | `merchant_id`, `soundbox_id`, shop type, pincode, 30d active trading days (`>₹500` turnover), turnover band | Preset test shops (`data/scenarios.py`) + benchmarked against NPCI/Paytm | Paytm for Business (production); NPCI UPI P2M benchmarks (public) |
| 2 | **Settlement & Supplier Payout Signals** | Payout amount, timestamp, counterparty category (wholesale/FMCG/pharma), ratio vs. 30d median (`≥2.5×` restock surge) | Simulated events grounded in realistic shop ticket sizes | Paytm Merchant Settlement API (consented production) |
| 3 | **Hyperlocal Weather & Flood Risk** | Daily/hourly rainfall (`mm`), rain hours, max wind (`km/h`), pincode/lat-lon coordinates | **Real 2025 ERA5 monsoon archive saved** (`data/authoritative/weather_monsoon_2025_karnataka.json`) | Open-Meteo ERA5 Historical API; IMD Nowcast/AWS in production |
| 4 | **Power / Grid Outage Advisories** | Feeder ID, pincode, outage start/end window, scheduled vs. unplanned | Simulated test windows for Mysuru pharmacy cold-chain | BESCOM / CESCOM / HESCOM feeder notices (production) |
| 5 | **Insurance Policy Wordings & Clauses** | Sum Insured cap (`₹5 Cr`), compulsory excess (`₹5,000`), Clause F `15%` waiver (`85%` floor), 13 standard perils, 7-day theft rule | **Verified & structured** (`data/authoritative/irdai_bharat_sookshma_rules.json`) | IRDAI *Bharat Sookshma Udyam Suraksha* circulars & insurer prospectuses |
| 6 | **Regulatory, Broker & Grievance Data** | Broker license (`PIBPL No. 700`), Sandbox 2025 window, DPDP Act 2023 penalty schedule, GRO → Bima Bharosa → Ombudsman (`₹50L`) | **Verified & structured** | IRDAI, CIOINS Ombudsman portal, MeitY DPDP Act 2023 |
| 7 | **Visual Evidence (Onboarding & FNOL)** | Shop baseline photo, damage photo, `SHA-256` hash, timestamp, EXIF/geo match (production) | Sample shop & damage images (`static/assets/samples/`) | Live camera capture (production) |
| 8 | **Vernacular Voice & Localization Corpus** | Announcements & transcripts across `en, hi, kn, ta, te, mr`; native currency tokens (`₹` → `ರೂಪಾಯಿ`, `ரூபாய்`, etc.) | **Live local neural models** (`Kokoro-82M` + `Piper ONNX`, 490 MB) | Open-weight ONNX releases + merchant audio (consented production) |
| 9 | **Privacy & PII Test Patterns** | Synthetic Indian phone (`+91`), Aadhaar (12-digit), PAN (`ABCDE1234F`), UPI VPA (`name@ptsbi`) | Synthetic golden test cases (`data/authoritative/golden_eval_cases.json`) | Generated synthetic fixtures (never real customer PII) |
| 10 | **Knowledge & Fraud-Ring Graph** | Nodes & edges linking `Merchant`, `Device`, `Policy`, `PhotoHash`, `Claim`, `WeatherEvent`, `AuditDecision`, `Exclusion` | **Dual-mode Neo4j + SQLite graph** (`graph_store.py`) | Neo4j Bolt (production/live) + local SQLite fallback |

---

## 2. Authoritative Data Saved in `repo/data/authoritative/`

1. **`weather_monsoon_2025_karnataka.json`** — Real daily precipitation archive (`2025-06-01` to `2025-10-31`) from **Open-Meteo ERA5 Reanalysis** (`sha256: dbf014394f87e263`):
   - **Bellandur, Bengaluru (`560103`):** `691.2 mm` total · `10` days `≥15 mm` · peak `2025-10-09 (31.9 mm)`.
   - **Vijayanagar, Mysuru (`570017`):** `832.6 mm` total · `12` days `≥15 mm` · `3` days `≥35 mm` · peak `2025-10-10 (59.5 mm)`.
   - **Vidyanagar, Hubballi (`580021`):** `1,011.2 mm` total · `15` days `≥15 mm` · `2` days `≥35 mm` · peak `2025-09-27 (64.6 mm)`.
2. **`irdai_bharat_sookshma_rules.json`** — Standardized *Bharat Sookshma Udyam Suraksha* parameters:
   - Max SI at single location: `₹5,00,00,000` (`₹5 Cr`).
   - Standard compulsory excess: `₹5,000` per claim.
   - **Clause F (Underinsurance):** 15% waiver (safe if SI ≥ `85%` of replacement value; proportional cut below `85%`).
   - **Theft rule:** Covered only within **7 days** of, and proximately caused by, an insured peril.
   - **13 standard covered perils** + **Ombudsman cap `₹50,00,000`** + **Bima Bharosa** grievance portal.
3. **`npci_upi_and_paytm_benchmarks.json`** — Verified macro & Paytm distribution data:
   - **NPCI UPI FY2025–26:** `241.62B` annual transactions worth `₹314.23 lakh Cr` (~`62.6%` P2M merchant share); Oct 2026 peak `25.47B` txns / `₹31.53L Cr`; Nov 2026 `24.72B` txns / `₹31.13L Cr`.
   - **UPI MDR policy (2026):** `0%` MDR preserved for P2M payments `≤₹2,000` and small merchants `<₹1L/month` (~`96%` of P2M transactions remain free).
   - **Paytm merchant devices (One97 FY26):** **1.51 crore** cumulative subscription-paying devices as of March 2026 (`Q4 FY26`), with `₹552 Cr` FY26 net profit on `₹8,437 Cr` operating revenue. *(Earlier planning decks used `~1.64 Cr` as a forward/later-year figure; all documents now state both clearly with dates.)*
4. **`golden_eval_cases.json`** — Curated deterministic eval cases driving `evals/run_evals.py`.

---

## 3. Data Privacy, Retention & Production Readiness Rules
- **Consent before read:** No turnover band or shop photo is processed unless explicit opt-in consent is true (`HTTP 403`).
- **Pre-inference minimization:** Phone numbers, Aadhaar, PAN, and UPI VPAs are stripped before any external AI API call.
- **No raw personal UPI history:** Only aggregated daily bands (`₹12k–₹18k/day`) leave the settlement layer.
- **Retention:** Onboarding baseline photos live for policy term + claim limitation period; temporary TTS audio is synthesized in-memory and never persisted to disk.
- **Synthetic-only test data:** All `golden_eval_cases.json` identifiers (phones, Aadhaar, PAN, VPAs) are clearly fake test fixtures.
