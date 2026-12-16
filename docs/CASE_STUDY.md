# Paytm DukaanKavach — Case Study & Pilot Plan

**Theme 4:** *Insurance: from afterthought to default* (Merchant's business + Moment of need)  
**Distribution Entity:** Paytm Insurance Broking Pvt. Ltd. (PIBPL) · **Author:** Amarendra Kumar Avinash

---

## 1. Problem & Behavioral Evidence
Small Indian retail shops routinely hold ₹1.5L–₹10L+ of inventory, display fixtures, POS/Soundbox hardware, and counter staff liability, yet carry minimal commercial insurance.

| Segment | Typical Assets at Risk | Uninsured Shocks | Why Standard SME Policies Fail |
| :--- | :--- | :--- | :--- |
| **Kirana & Provisions** | ₹1.5L–₹4.5L grains, cooking oil, FMCG stock, Soundbox | Monsoon floor waterlogging, electrical short-circuits | 40-field SKU valuation forms; ₹4,000+ upfront premium clashes with restock working capital |
| **Neighbourhood Pharmacy** | ₹3L–₹8L medicines, cold-chain insulin refrigerator | Grid outage / voltage surge spoiling cold-chain stock | Spoilage riders buried in English policy schedules |
| **Mobile & Electronics** | ₹5L–₹15L+ handsets, accessories, glass counters, 2–3 staff | Festival stock-up theft, counter damage, staff accidents | High upfront premium and slow manual surveyor cycles |

**Core observation:** Merchants reject upfront documentation and lump-sum cash outflows, not protection itself. Conversion improves when protection appears at high-risk moments and deducts in small daily increments aligned with shop turnover.

---

## 2. Why AI Is Necessary (Counterfactual Check)
If the AI layer is removed, the product reverts to a manual multi-page SME valuation form and English claim workflow:

1. **Multimodal Shop Underwriting (`/api/underwrite`):** Vision + text inference inspects shop photos and optional voice notes to identify shop category, visible inventory clusters, and physical hazards (floor-level perishable goods, exposed wiring, missing fire extinguisher), pairing those signals with consented UPI turnover bands to size cover.
2. **Moment-of-Need Trigger Filtering (`/api/moment-trigger`):** Evaluates supplier restock payouts and local IMD/grid advisories to decide when to prompt (`FIRE NUDGE`) vs stay quiet (`SUPPRESS`).
3. **Vernacular Claims & Soundbox Localization (`/api/claim-assess`, `/api/translate-soundbox`):** Cross-checks damage photos and local-language descriptions against Sum Insured and weather/grid advisories to draft an insurer review summary and translate Soundbox scripts across Kannada, Hindi, Tamil, Telugu, Marathi, and English.

---

## 3. Illustrative Market Sizing & 12–24 Month Capture
*All sizing figures below are illustrative planning estimates, not audited Paytm internal metrics.*

- **Target Segment:** Urban and semi-urban kiranas, pharmacies, and micro-retailers actively accepting UPI/Soundbox payments (~12M retail storefronts across India).
- **Illustrative Unit Premium:** ₹14/active trading day × 26 active days/month × 12 months = **₹4,368/year** (₹364/month) per insured merchant.
- **12–24 Month Capture Scenario:** Converting **250,000 active Soundbox/QR merchants** (~2%–3% of a multi-million active merchant base) equals:
  - **Annualized GWP:** 250,000 × ₹4,368 = **₹109.2 Cr/year** (sensitivity range **₹78 Cr–₹140 Cr** across ₹10–₹18/active day).
  - **PIBPL Broking Revenue (~16% illustrative SME/PA commission):** ~₹700/merchant/year ≈ **₹17.5 Cr/year**.

---

## 4. Why Paytm & Prototype vs. Production Boundaries

### Distribution & Cashflow Advantages
- **Soundbox Counter Audio:** Conveys vernacular prompts and claim updates without relying on English reading fluency.
- **Active-Day Settlement Deductions:** Deducting ₹9–₹29 only on trading days with >₹500 UPI turnover avoids lump-sum sticker shock.
- **Lower Incremental Acquisition Cost:** Surfaced inside Paytm for Business where merchants already reconcile daily settlements (reduces paid acquisition spend, though onboarding, support, and claims servicing still carry operating cost).

### Honest Scope: Prototype vs. Production Integration

| Capability | Working in This Prototype Today | Required for Paytm Production Launch |
| :--- | :--- | :--- |
| **Shop Photo Risk & Asset Estimation** | Live multimodal vision inference + JSON validation | Calibration against historical insurer loss-cost tables |
| **DPDP Consent & PII Masking** | Enforced HTTP `403` block without consent; regex scrubbing of phone/Aadhaar/PAN/VPA | Integration with Paytm enterprise consent ledger & KMS vault |
| **Tariff & Quote Pricing** | Deterministic rate & Sum Insured mapper (`compute_regulated_quote`) | Live quote/bind APIs with Go Digit / ICICI Lombard / Bajaj Allianz via PIBPL |
| **UPI Restock & IMD Triggers** | Simulated merchant presets + live AI trigger evaluation | Live Paytm settlement stream + IMD/grid webhook ingestion |
| **Daily Settlement Deduction & Policy Ledger** | In-memory sandbox ledger (`PIBPL-DK-*`) | Paytm Merchant Settlement engine + IRDAI policy issuance webhook |

---

## 5. Regulatory, Licensing & Risk Controls

- **Distribution:** Solicited exclusively through **Paytm Insurance Broking Pvt. Ltd. (PIBPL)** under IRDAI broking/corporate-agent rules; Paytm carries zero underwriting risk on its balance sheet.
- **Carrier Wordings:** Filed SME Shopkeeper Package + Group Personal Accident + Parametric Weather riders; dynamic daily restock top-ups structured under pre-agreed endorsement bands or IRDAI Regulatory Sandbox.
- **DPDP Act 2023:** Explicit opt-in consent before reading turnover bands or photos; no raw customer-level UPI histories sent to external models.
- **Key Risks & Mitigations:**
  - *Photo spoofing:* Enforce live in-app camera capture + EXIF/timestamp + Soundbox location match.
  - *Alert fatigue:* Hard cap of 2 moment nudges per merchant per 30 days.
  - *Claim inflation:* Cap instant auto-eligible triage to weather/grid-corroborated micro-claims; route higher-value claims to video surveyor (`SURVEYOR_VIDEO_VERIFY`).

---

## 6. 45-Day Pilot Plan & Prove/Kill Gate

- **Cohort:** 5,000 active Soundbox merchants across Bengaluru (monsoon/flood pockets) and Mysuru/Hubballi.
- **Rollout:** Weeks 1–2 opt-in onboarding on restock spikes (≥2.5x supplier payout); Weeks 3–4 IMD weather/grid triggers + Kannada/Hindi Soundbox prompts; Weeks 5–6 retention & claim SLA audit.

| Metric | Prove Target | Kill Threshold |
| :--- | :--- | :--- |
| **Quote-to-Bind Conversion (Triggered Cohort)** | **≥ 8.0%** | **< 3.0%** |
| **Day-30 Active Deduction Retention** | **≥ 70.0%** | **< 45.0%** |
| **Median Claim Triage Turnaround** | **< 24 hours** | **> 5 days** |
