# Paytm DukaanKavach — Case Study & Pilot Plan

**Theme 4:** Insurance, from afterthought to default (Merchant business cover + moment-of-need protection)  
**Distribution Entity:** Paytm Insurance Broking Pvt. Ltd. (PIBPL, IRDAI Direct Broker, License No. 700)  
**Author:** Amarendra Kumar Avinash

---

## 1. The Customer Problem
Most small Indian retail shops carry ₹1.5L to ₹10L+ of inventory, counter hardware, and staff exposure inside rented spaces, yet almost none hold commercial insurance.

The gap is not just about long forms. Talk to shopkeepers and the same three blockers come up:

| Shop Type | What Is at Risk | Common Shocks | Why Current Policies Fall Short |
| :--- | :--- | :--- | :--- |
| **Kirana & Grocery** | ₹1.5L–₹4.5L grains, cooking oil, packaged goods, Soundbox | Monsoon waterlogging, short-circuits | 40-field SKU forms, ₹4,000+ upfront bill, and underinsurance cuts after big restocks |
| **Local Pharmacy** | ₹3L–₹8L medicines, cold-chain fridge | Power cuts or voltage surges spoiling insulin and vaccines | Spoilage and electrical breakdown exclusions buried in English schedules |
| **Mobile & Electronics** | ₹5L–₹15L+ phones, accessories, glass counters, 2–3 staff | Festival stock-up theft, counter damage, staff injury | 7-day theft reporting surprises, high upfront premiums, slow surveyor visits |

**Product insight:** Merchants are not refusing protection. They are avoiding surprise exclusions, big upfront cash hits, and claims that feel rigged to fail. If we fix claim clarity first, buying becomes an easy decision.

---

## 2. Designing From Claims Backwards
> **Honest boundary:** DukaanKavach does not pay fraudulent or excluded claims. The goal is to cut preventable rejections on valid, covered, complete claims (targeting 99.9%+ pass-through).

Seven common reasons small-shop claims fail, and how the product prevents each one:

| # | Why Claims Usually Fail | When We Fix It | What the Product Does |
| :--- | :--- | :--- | :--- |
| 1 | Surprise exclusions (₹5,000 excess, 7-day theft rule, electrical add-ons) | Before purchase | Reads the top 3 exclusions aloud on Soundbox in the merchant's language before they confirm. |
| 2 | Underinsurance deduction after a big restock | While active | Notices unusually large supplier payouts (2.5x+) and suggests a short-term cover top-up. |
| 3 | No proof the stock or device existed before damage | Onboarding | Saves a dated snapshot of the onboarding shop photo as baseline evidence. |
| 4 | Preventable risks blamed on negligence | Before loss | Spots obvious hazards (like sacks sitting on the floor) and gives one practical fix tip plus one quick follow-up question. |
| 5 | Blurry, dark, or missing damage photos | Before filing | Checks claim photos immediately and tells the merchant exactly what to retake before sending to the insurer. |
| 6 | English wording does not match the actual event | Filing | Turns a local-language voice note into a clear, factual claim summary aligned with the policy. |
| 7 | No proof of rain or power outage at that location | Review | Attaches local weather and grid-outage advisories automatically so reviewers have context. |

---

## 3. Product Design: What AI Does vs. What Rules Do
Without AI, onboarding snaps back to a 40-field English inventory form, flat guesswork pricing, hidden exclusions, and slow manual claim triage.

Still, an AI product manager's job is knowing where **not** to call a model. DukaanKavach splits responsibilities cleanly:

- **Plain business rules handle routine decisions** (instant, predictable, near-zero cost): spotting clear 2.5x restock spikes, matching active weather alerts, suppressing low-signal days, enforcing a cap of two nudges per 30 days, checking opt-in consent, calculating regulated premiums, blocking duplicate or manipulated photos, and capping instant micro-claim payouts at ₹25,000.
- **AI handles messy real-world inputs:** reading shop photos for approximate stock value and visible risks, asking one focused follow-up question when a photo leaves something unclear (such as shelf height, inverter backup hours, or shutter security), understanding spoken notes in regional languages, and generating natural Soundbox voice announcements using local on-device speech models.
- **AI never approves payouts or changes policies.** Every recommendation goes through deterministic checks before reaching the merchant or insurer, and every decision leaves an auditable record.

---

## 4. Market Size & Unit Economics
*Paytm's active device count and PIBPL license are verified public facts. Conversion, pricing, and commission figures below are illustrative planning estimates.*

- **Addressable base:** Roughly 12 million kirana, pharmacy, and micro-retail storefronts across India.
- **Paytm distribution footprint:** About **1.64 crore (16.4 million)** subscription-paying active merchant devices.
- **Illustrative pricing:** ₹14 per active day × 26 active days/month × 12 months = **₹4,368/year** (₹364/month).
- **12–24 month scenario (~1.5% penetration):** 250,000 active policies × ₹4,368 = **₹109.2 Cr annual gross premium** (sensitivity: ₹78 Cr to ₹140 Cr across ₹10 to ₹18/day).
- **Broking revenue (~16% illustrative commission):** Roughly ₹700 per merchant per year, or **~₹17.5 Cr/year**, with low serving cost because routine checks skip paid AI calls.

---

## 5. Regulatory Route & Consumer Protection
- **Distribution:** Offered through **Paytm Insurance Broking Pvt. Ltd. (PIBPL)**, an IRDAI Direct Broker (Life & General, License No. 700). Paytm earns broking commission and does not carry underwriting risk.
- **Policy structure:** Built on *Bharat Sookshma Udyam Suraksha* (covers up to ₹5 Cr; ₹5,000 standard excess, 15% underinsurance waiver, 7-day theft reporting rule), plus personal accident and weather/electrical riders. Dynamic short-term restock top-ups would be piloted under **IRDAI (Regulatory Sandbox) Regulations, 2025**.
- **Fair claims & privacy:** No silent denials—every rejection requires a written, clause-linked reason. Escalation follows **GRO → Bima Bharosa → Insurance Ombudsman (up to ₹50 lakh)**. Under India's **DPDP Act 2023**, consent is explicit and unbundled, personal identifiers (phone, Aadhaar, PAN, UPI ID) are masked before external AI calls, and privacy impact reviews precede launch.

---

## 6. Prototype Scope vs. Production Plan
- **Working today (`v2.2.0`):** Full interactive mobile flow, photo-based risk inspection and quoting, pre-submit claim checks, local on-device neural Soundbox voice in 6 languages (English, Hindi, Kannada, Tamil, Telugu, Marathi — no cloud voice cost), duplicate-photo and tampering checks, consent gating, and automated safety tests (16/16 passing).
- **Simulated for the hackathon:** Preset merchant settlement feeds, weather/outage advisories, active-day deduction ledger, and insurer bind APIs. Production connects live Paytm settlement rails and 1–2 insurer partner APIs (such as Go Digit, ICICI Lombard, or Bajaj Allianz).

---

## 7. 45-Day Pilot Plan
- **Cohort:** 5,000 active Soundbox merchants across Bengaluru (flood-prone areas), Mysuru, and Hubballi.
- **Rollout:** Weeks 1–2 opt-in onboarding with baseline shop photos and spoken exclusion summaries; Weeks 3–4 live weather/power prompts and peak-restock top-ups; Weeks 5–6 retention check, claim completeness review, and insurer SLA audit.

| Metric | Target to Scale | Stop / Rethink Threshold |
| :--- | :--- | :--- |
| Quote-to-bind (prompted merchants) | **≥ 8.0%** | **< 3.0%** |
| Day-30 active deduction retention | **≥ 70.0%** | **< 45.0%** |
| Valid-claim pass-through (eligible, complete) | **≥ 99.9%** | *Any silent or preventable denial* |
| Complete claims on first submission | **≥ 95.0%** | **< 75.0%** |
| Median claim triage time | **< 24 hours** | **> 5 days** |
