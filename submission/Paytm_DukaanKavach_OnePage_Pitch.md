# Paytm DukaanKavach — One-Page Pitch Submission

**Paytm Build for India AI Hackathon – Bengaluru**

## 1. Team and Theme
- **Team / Participant:** Amarendra Kumar Avinash (Solo)
- **Theme:** 4. Insurance: from afterthought to default *(Insurance for the merchant's business + Insurance at the moment of need)*

## 2. Customer and Problem
Small Indian kiranas, pharmacies, and micro-retailers hold ₹1.5L–₹10L+ of stock, Soundbox/POS hardware, and staff liability inside rented shops with minimal coverage. When monsoon flooding, short-circuits, or stock theft occur, merchants rely on informal borrowing or personal savings. Standard SME shopkeeper policies fail because merchants cannot complete 40-field SKU valuation forms in English, ₹3,500–₹6,000 upfront premiums clash with daily restock cashflows, and paper claims take weeks.

## 3. The Idea
**Paytm DukaanKavach** embeds shop, stock, Soundbox/POS, and staff personal accident protection into Paytm for Business—underwritten via multimodal AI and priced as a consent-backed **₹9–₹29/day deduction on active UPI trading days only**.
- **How AI is core (remove AI and it reverts to forms):** (a) *Zero-Form Vision Underwriting:* Merchant uploads shop photos + an optional vernacular voice note; Vision AI estimates visible stock, flags hazards (floor-level stock, exposed wiring), and pairs with consented UPI turnover bands to size cover. (b) *Moment-of-Need Triggering:* Evaluates wholesale restock payouts (e.g., 3.2x supplier spike) and IMD rain/grid advisories to decide when to prompt vs suppress. (c) *Vernacular Claims & Soundbox Voice:* Cross-checks damage photos and local-language claims against weather/grid advisories to draft an insurer review summary and localize Soundbox audio across 6 languages.

## 4. Market and Capture
- **Target Segment:** Active UPI/Soundbox kirana, pharmacy, and electronics merchants in Tier 1–3 cities (~12M retail storefronts across India).
- **Illustrative Capture (12–24 Months):** Converting **2%–3% of Paytm's active Soundbox/QR merchant base (~250,000 policies)** at an illustrative **₹14/active day (₹364/month · ₹4,368/year)** yields **₹109.2 Cr annualized GWP** (sensitivity ₹78–₹140 Cr across ₹10–₹18/day) and ~₹17.5 Cr/year in PIBPL broking revenue (~16% commission).

## 5. Why Paytm
Paytm reaches the shop counter through **Soundbox** (vernacular audio prompts without requiring English fluency), **Paytm for Business** (daily settlement reconciliation habit, lowering paid acquisition cost), and **consented UPI settlement rails** (enabling both restock-surge detection and active-trading-day micro-deductions).

## 6. Regulatory and Partner Route
- **Distribution:** Solicited exclusively via **Paytm Insurance Broking Pvt. Ltd. (PIBPL)** under IRDAI norms; Paytm takes zero underwriting risk.
- **Carriers & Wordings:** Underwritten by IRDAI-licensed GI carriers (Go Digit, ICICI Lombard, Bajaj Allianz) using filed SME Shopkeeper + Group Personal Accident + Parametric Weather wordings (endorsement bands / IRDAI Sandbox for dynamic restock top-ups).
- **DPDP Act 2023:** Explicit opt-in consent gate (enforced with HTTP `403` when unchecked) plus pre-inference masking of phone numbers, Aadhaar, PAN, and UPI VPAs.

## 7. First Pilot
- **45-Day Test:** 5,000 active Soundbox merchants in Bengaluru (flood-prone corridors) and Mysuru/Hubballi, triggered only on ≥2.5x restock payouts or IMD weather/grid alerts.
- **Prove-or-Kill Metric:** **Quote-to-Bind Conversion** & **Day-30 Active Micro-Deduction Retention**. Prove at ≥8% bind and ≥70% Day-30 retention (kill at <3% bind or >45% Day-30 churn).

## 8. What You Need
1 PM, 1 AI/ML Engineer, 1 Paytm for Business Full-Stack Engineer, 1 Insurance Partnerships/Compliance Lead; consented merchant turnover band APIs, IMD hyperlocal weather feed, vision/speech inference budget, and 1–2 GI partner quote/bind APIs (replacing the prototype's simulated ledger and preset events).
