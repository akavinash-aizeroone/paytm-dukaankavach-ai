# Paytm DukaanKavach (v2.0.0) — One-Page Pitch

**Paytm Build for India AI Hackathon – Bengaluru · Theme 4**

## 1. Team and Theme
- **Team / Participant:** Amarendra Kumar Avinash (Solo)
- **Theme:** 4. Insurance: from afterthought to default *(Insurance for the merchant's business + Insurance at the moment of need)*
- **GitHub:** https://github.com/akavinash-aizeroone/paytm-dukaankavach-ai

## 2. Customer and Problem
Small Indian kiranas, pharmacies, and micro-retailers hold ₹1.5L–₹10L+ of stock, Soundbox/POS hardware, and staff liability inside rented shops—yet avoid insurance because of **one dominant fear**: when monsoon flooding, short-circuits, or stock theft hit, claims get rejected or slashed on buried exclusions (`7-day` theft clause, `₹5,000` compulsory excess), *Bharat Sookshma's* Clause F average-clause haircut (`>15%` underinsurance), missing pre-loss proof, blurry photos, or slow English paperwork. Forty-field SKU forms and ₹3,500–₹6,000 upfront lump sums compound the friction.

## 3. The Idea (Claim-First & AI-Core Engine)
**Paytm DukaanKavach** embeds shop, stock, Soundbox/POS, and staff personal accident cover into Paytm for Business—**engineered backwards from claim approval** (`99.9%+` valid-claim pass-through target, `<0.1%` preventable rejection, while strictly blocking fraud, replays, and excluded perils under IRDAI) and priced at **₹9–₹29/day on active UPI trading days only**.
- **Multi-Tier AI Engine (not a wrapper):** Tier-0 deterministic rules handle clear `≥2.5×` restock/IMD triggers, routine suppressions, and the `2-nudge/30-day` alert-fatigue cap in `<1ms` at `$0.00` LLM cost; Tier-2 Vision/LLM runs strictly on unstructured perception.
- **Pre-Loss Claim Readiness:** Onboarding shop photos become `SHA-256` pre-loss baseline proof; Vision AI flags hazards, asks 1 surgical clarifying question for hidden risks (`≥6"` shelf elevation, `≥4h` cold-chain inverter, MCB/shutter), and announces the top 3 plain-language exclusions on Soundbox in 6 vernacular languages *before* bind.
- **Zero-Rejection Pre-Flight Gate & Read-Only AI Triage:** `POST /api/claim-preflight` scores evidence `0–100` with exact fix steps *before* reaching the insurer TPA. Deterministic guards block English/Hinglish prompt injection (`BLOCKED_POLICY_GUARD`), catch `SHA-256` photo replays (`DUPLICATE_IMAGE_REPLAY`), clamp instant micro-payouts at `₹25,000`, auto-attach IMD/grid corroboration, and seal every decision with a tamper-evident `SHA-256` hash (`6/6` live red-team suite).

## 4. Market and Capture
- **Target Segment:** Active UPI/Soundbox kirana, pharmacy, and electronics merchants in Tier 1–3 cities (~12M retail storefronts).
- **Verified Denominator & Capture (12–24 Months):** Paytm operates **~1.64 crore (16.4M)** subscription-paying active merchant devices. Converting just **~1.5% (~250,000 policies)** at an illustrative **₹14/active day (`₹364/mo` · `₹4,368/yr`)** yields **₹109.2 Cr annualized GWP** (sensitivity `₹78–₹140 Cr` across `₹10–₹18/day`) and **~₹17.5 Cr/year** PIBPL broking revenue (~16% illustrative commission).

## 5. Why Paytm
Paytm reaches the counter via **Soundbox** (vernacular audio prompts & pre-bind exclusion disclosure), **Paytm for Business** (daily settlement habit, lowering paid CAC), and **consented UPI settlement rails** (restock-surge average-clause detection + active-day micro-deductions on days with `>₹500` turnover).

## 6. Regulatory and Partner Route
- **Distribution:** **Paytm Insurance Broking Pvt. Ltd. (PIBPL — IRDAI Direct Broker, Life & General, License No. 700)**; zero balance-sheet underwriting risk.
- **Wordings & Sandbox:** *Bharat Sookshma Udyam Suraksha* (`≤₹5 Cr`; `₹5,000` excess, Clause F `15%` underinsurance waiver, Clause D `7-day` theft rule) + GPA + Electrical/Parametric Weather riders; dynamic restock top-ups under **IRDAI (Regulatory Sandbox) Regulations, 2025**.
- **Claims Transparency & DPDP Act 2023:** Clause-referenced written reasons (no silent denials), **GRO → Bima Bharosa → Ombudsman (`₹50L`)**; unbundled opt-in consent (`HTTP 403`), PII masking, Consent Manager interoperability, and DPIA readiness (`₹250 Cr` penalty regime).

## 7. First Pilot (45 Days)
5,000 active Soundbox merchants in Bengaluru (flood zones) and Mysuru/Hubballi, triggered on `≥2.5×` restock payouts or IMD/grid alerts (`≤2` nudges/30d).
- **Prove:** `≥8.0%` quote-to-bind · `≥70.0%` D30 active retention · `≥99.9%` valid-claim pass-through SLO · `≥95.0%` first-pass pre-flight completeness · `<24h` triage.
- **Kill:** `<3.0%` bind · `>45.0%` D30 churn · `>5 days` median triage.

## 8. What You Need
1 PM, 1 AI/ML Engineer, 1 Paytm for Business Full-Stack Engineer, 1 Insurance Partnerships/Compliance Lead; consented merchant turnover band APIs, IMD/grid webhook feeds, enterprise consent ledger & KMS vault, and 1–2 GI partner quote/bind APIs (Go Digit / ICICI Lombard / Bajaj Allianz).
