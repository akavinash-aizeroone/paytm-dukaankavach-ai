# Paytm DukaanKavach — One-Page Product Pitch

**Paytm Build for India AI Hackathon, Bengaluru · Theme 4: Insurance, from afterthought to default**  
**By:** Amarendra Kumar Avinash (Solo) · **Repo:** https://github.com/akavinash-aizeroone/paytm-dukaankavach-ai

---

## The Problem
Most small kiranas, pharmacies, and mobile shops hold ₹1.5L to ₹10L+ of stock, Soundbox or POS hardware, and daily cash-flow exposure inside rented storefronts. Yet very few buy commercial insurance.

When you talk to shopkeepers, the hesitation comes down to three things. First, they do not trust claims will actually get paid. Buried clauses like a ₹5,000 excess, a 7-day theft waiting rule, or an underinsurance deduction catch owners off guard after a loss. Second, standard SME policies ask them to fill 40-field English forms listing inventory by SKU. Third, paying ₹3,500 to ₹6,000 upfront pulls cash straight out of daily restocking.

## The Product
**Paytm DukaanKavach** puts simple shop, stock, hardware, and staff accident cover inside Paytm for Business. Merchants pay **₹9 to ₹29 a day, only on active UPI trading days** (days with turnover above ₹500). No annual lump sum, no 40-field form.

Instead of selling a policy and hoping claims work out later, the product is designed starting from what makes a valid claim get paid:

1. **Clear rules before purchase.** The onboarding shop photo is saved as dated proof that the stock and hardware existed before any loss. Before the merchant taps to buy, Soundbox reads the top three exclusions out loud in their own language (Kannada, Hindi, Tamil, Telugu, Marathi, or English).
2. **Right-sized cover during peak stock.** When Paytm notices an unusually large supplier payout (2.5x or more than normal), it offers a short-term cover top-up so the shop does not fall into an underinsurance penalty later.
3. **Catch claim issues before submission.** When a merchant uploads a damage photo, the app checks photo clarity, missing angles, and duplicate images before anything goes to the insurer. If something is missing, it tells the merchant exactly what to fix right away.
4. **Honest claim review.** The app pairs the damage photo with local weather or power-outage records and prepares a clean summary for the insurer. It never approves fraud or excluded events, and every rejection must state a written, policy-linked reason.

## Where AI Helps (and Where Simple Rules Stay in Charge)
AI is only used where human judgment used to slow things down: reading a messy shop photo to spot stock value and risks (like floor-level sacks before monsoon rain), asking one quick follow-up question when a photo cannot show something (like shelf height or inverter backup), understanding vernacular voice notes, and speaking clear audio updates on Soundbox using local on-device voices.

Routine decisions stay in plain business rules. Clear restock spikes, weather triggers, notification limits (at most two nudges per 30 days), pricing math, consent checks, and instant-claim caps (₹25,000 maximum before human video review) do not call AI at all. That keeps costs low, responses fast, and decisions auditable.

## Why Paytm
- **Reach at the counter:** Paytm already operates roughly **1.64 crore (16.4M)** active merchant devices (Soundbox and card machines).
- **Daily habit:** Surfacing cover inside Paytm for Business avoids expensive acquisition channels.
- **Audio trust:** Soundbox delivers updates in the merchant's spoken language, without forcing them to read English policy PDFs.
- **Cash-flow fit:** Small active-day deductions come out of daily settlements only when the shop actually earns.

## Market & Revenue Estimate
Paytm's device footprint and broking license are verified public facts. Adoption and pricing below are planning estimates:

- **Target segment:** Active kirana, pharmacy, and electronics shops across Tier 1 to 3 cities (~12M storefronts).
- **Illustrative pricing:** ₹14/active day × 26 active days/month × 12 months = **₹4,368/year** (₹364/month).
- **12–24 month capture:** Converting **~1.5%** of active Paytm devices (~250,000 policies) generates **₹109.2 Cr in annual gross premium** (₹78 Cr to ₹140 Cr across ₹10 to ₹18/day).
- **Paytm broking revenue:** At an illustrative ~16% broking commission, that equals roughly **₹17.5 Cr/year**, with no underwriting risk on Paytm's balance sheet.

## Regulatory Route
Policies are distributed through **Paytm Insurance Broking Pvt. Ltd. (PIBPL)**, an IRDAI-licensed direct broker (Life & General, License No. 700), underwritten by partner insurers on *Bharat Sookshma Udyam Suraksha* (₹5,000 excess, 15% underinsurance waiver, 7-day theft rule) plus standard personal accident and weather/electrical riders. Short-term dynamic restock top-ups would launch under the **IRDAI Regulatory Sandbox (2025)**.

Customer consent is explicit and unbundled under India's **DPDP Act 2023**, personal details (phone, Aadhaar, PAN, UPI ID) are masked before any external AI call, and disputes follow the standard path: Insurer GRO → Bima Bharosa → Insurance Ombudsman (up to ₹50 lakh).

## 45-Day Pilot Plan
Test with **5,000 active Soundbox merchants** in Bengaluru (flood-prone zones), Mysuru, and Hubballi, prompted only on major restock spikes or local weather/power alerts.

- **Success targets:** ≥8% quote-to-bind · ≥70% Day-30 retention · ≥99% valid-claim pass-through on eligible, complete claims · ≥95% complete first-time claim submissions · <24h median triage.
- **Stop conditions:** <3% bind rate · >45% Day-30 churn · >5 days median claim triage.

## Team & Dependencies to Launch
1 Product Manager, 1 AI/ML Engineer, 1 Paytm for Business Full-Stack Engineer, and 1 Insurance Partnerships & Compliance Lead. Key integrations: consented turnover-band signals, local weather and grid-outage feeds, an enterprise consent ledger, and quote/bind APIs from 1–2 general insurance partners (for example Go Digit, ICICI Lombard, or Bajaj Allianz).
