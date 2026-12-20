# Paytm DukaanKavach (v2.0.0) — Case Study & Pilot Plan

**Theme 4:** *Insurance: from afterthought to default* (Merchant's business + Moment of need)  
**Distribution Entity:** Paytm Insurance Broking Pvt. Ltd. (PIBPL — IRDAI Direct Broker, License No. 700) · **Author:** Amarendra Kumar Avinash

---

## 1. Problem & Root Rejection Reality
Small Indian retail shops routinely hold ₹1.5L–₹10L+ of inventory, fixtures, Soundbox/POS hardware, and counter staff liability, yet carry minimal cover. Their #1 barrier isn't just 40-field forms—it is **fear that when disaster hits, the claim gets rejected or slashed**.

| Segment | Typical Assets at Risk | Uninsured Shocks | Why Standard SME Policies Fail |
| :--- | :--- | :--- | :--- |
| **Kirana & Provisions** | ₹1.5L–₹4.5L grains, cooking oil, FMCG stock, Soundbox | Monsoon floor waterlogging, electrical short-circuits | 40-field SKU forms; ₹4,000+ upfront premium; **Clause F average-clause haircut** after restocks |
| **Neighbourhood Pharmacy** | ₹3L–₹8L medicines, cold-chain insulin refrigerator | Grid outage / voltage surge spoiling cold-chain stock | Spoilage & electrical self-breakdown exclusions buried in English policy schedules |
| **Mobile & Electronics** | ₹5L–₹15L+ handsets, accessories, glass counters, 2–3 staff | Festival stock-up theft, counter damage, staff accidents | **Clause D 7-day theft rule** surprises; high upfront premium; slow manual surveyor cycles |

**Core thesis:** Merchants reject *opaque exclusions, lump-sum cash shocks, and preventable claim denials*—not protection itself. Designing backwards from claim approval eliminates the 7 preventable failure points before a loss ever occurs.

---

## 2. Claim-First Zero-Rejection Moat (7 Preventable Denial Killers)
> **Regulatory Honesty:** DukaanKavach does *not* approve fraudulent or excluded claims. Our engineered SLO is **99.9%+ valid-claim pass-through** (`<0.1%` preventable rejection) on legitimate, covered, evidence-complete claims.

| ID | Preventable Rejection Cause | Stage | DukaanKavach Architectural Eliminator |
| :--- | :--- | :--- | :--- |
| `R1` | Buried exclusions (₹5k excess, 7-day theft, electrical rider) | Pre-Bind | Top-3 Plain-Language Exclusions Mirror spoken on Soundbox *before* 1-tap bind |
| `R2` | Clause F average-clause haircut (`>15%` underinsurance) | Policy Life | Paytm `≥2.5×` restock surge triggers temporary SI top-up to stay above `1.15×` stock |
| `R3` | No pre-loss proof of stock / hardware existence | Underwriting | Onboarding shop photo sealed with **`SHA-256` baseline hash** + timestamp |
| `R4` | Preventable hazard cited as negligence | Pre-Loss | Vision AI flags hazards + 1-line mitigation tip + 1 surgical clarifying question |
| `R5` | Missing, blurry, or wrong-angle FNOL photo | Pre-Flight | **`POST /api/claim-preflight`** (`$0` LLM) scores `0–100` & gives exact fix steps *before* TPA |
| `R6` | English jargon mismatching filed peril wording | Filing | Vernacular voice/note mapped into factual TPA packet aligned to policy peril |
| `R7` | Unverified rain/outage timing or pincode impact | Corroboration | Auto-attaches IMD rain alert, feeder outage window & temporal context into `SHA-256` bundle |

---

## 3. Why AI Is the Engine (Not a Wrapper)
Remove AI and the product collapses to a **40-field English SKU form (~30 min), blind flat-rate quote, surprise exclusions, and 7–14 day paper claims** (`GET /api/counterfactual`).

- **Multi-Tier Routing (Zero Waste):**
  - **Tier 0 Deterministic Rules (`<1ms`, `$0.00` LLM):** Handles clear `≥2.5×` restock surges, active IMD/grid alerts, routine suppressions (`<1.2×`), and the `2-nudge/30-day` alert-fatigue cap.
  - **Tier 2 Multimodal Vision/LLM:** Runs *strictly* on unstructured perception (shop photo hazards, vernacular claims, ambiguous `1.2×–2.5×` triggers).
- **Read-Only AI Boundary:** AI *never* writes to the policy ledger or approves payouts. Deterministic code enforces DPDP `403`, IRDAI tariff math, `BLOCKED_POLICY_GUARD` prompt-injection blocking, `DUPLICATE_IMAGE_REPLAY` `SHA-256` photo checks, `₹25,000` instant micro-claim payout clamping, and canonical `SHA-256` `decision_hash` auditing.
- **Hidden-Risk Clarifying Question:** Asks 1 surgical question when a single photo cannot verify drainage height (`≥6"`), cold-chain inverter backup (`≥4h`), or shutter/CCTV/MCB status.

---

## 4. Market Sizing & Verified Paytm Denominator
*Paytm device base and PIBPL license are verified public facts; capture & premium figures are illustrative planning estimates.*

- **Target Segment:** Urban & semi-urban kiranas, pharmacies, and micro-retailers (~12M retail storefronts across India).
- **Verified Paytm Footprint:** **~1.64 crore (16.4 million)** subscription-paying active merchant devices (Soundbox + card machines).
- **Illustrative Unit Premium:** `₹14/active day × 26 active days/mo × 12 mo` = **₹4,368/year** (`₹364/month`).
- **12–24 Month Capture (~1.5% penetration):** **250,000 policies** × `₹4,368` = **₹109.2 Cr/year GWP** (sensitivity **₹78–₹140 Cr** across `₹10–₹18/day`).
- **PIBPL Broking Revenue (~16% commission):** `~₹700/merchant/year` ≈ **₹17.5 Cr/year**, protected by pennies-per-policy Tier-0 AI cost-to-serve.

---

## 5. Regulatory, Licensing & Prototype Boundaries

- **Distribution:** **Paytm Insurance Broking Pvt. Ltd. (PIBPL — IRDAI Direct Insurance Broker, Life & General, License No. 700)**; zero underwriting risk on Paytm's balance sheet.
- **Base Wordings & Sandbox:** *Bharat Sookshma Udyam Suraksha* (`≤₹5 Cr`; `₹5,000` standard compulsory excess, **Clause F `15%` underinsurance waiver**, **Clause D `7-day` theft rule**) + Group Personal Accident + Electrical & Parametric Weather riders. Dynamic daily restock top-ups operate under **IRDAI (Regulatory Sandbox) Regulations, 2025** (open-architecture scope effective Jan 1, 2025).
- **Claims Transparency & Escalation:** Mandatory itemized, clause-referenced written reasons (no silent denials); escalation path **GRO → Bima Bharosa → Insurance Ombudsman (up to ₹50 lakh)**.
- **DPDP Act 2023:** Unbundled opt-in consent (`HTTP 403` when unchecked), regex PII scrubbing (`PHONE`, `AADHAAR`, `PAN`, `UPI_VPA`), Consent Manager interoperability & DPIA readiness (`₹250 Cr` penalty regime).

---

## 6. 45-Day Pilot Plan & Prove/Kill Gate
- **Cohort:** 5,000 active Soundbox merchants in Bengaluru (flood zones) and Mysuru/Hubballi.
- **Rollout:** Weeks 1–2 opt-in onboarding with `SHA-256` pre-loss vault & top-3 exclusions disclosure; Weeks 3–4 IMD weather/grid triggers & Clause F top-ups; Weeks 5–6 retention, pre-flight completeness & claim SLA audit.

| Metric | Prove Target | Kill Threshold |
| :--- | :--- | :--- |
| **Quote-to-Bind Conversion (Triggered Cohort)** | **≥ 8.0%** | **< 3.0%** |
| **Day-30 Active Deduction Retention** | **≥ 70.0%** | **< 45.0%** |
| **Valid-Claim Pass-Through SLO (Eligible, Complete)** | **≥ 99.9%** | *Any silent/preventable denial* |
| **First-Submission Claim Completeness (Pre-Flight)** | **≥ 95.0%** | **< 75.0%** |
| **Median Claim Triage Turnaround** | **< 24 hours** | **> 5 days** |
