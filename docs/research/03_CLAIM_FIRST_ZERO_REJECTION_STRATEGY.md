# Claim-First Strategy: Engineering 99.99% Valid-Claim Approval at Scale

**Paytm DukaanKavach — Core Product Reframe (2026-12-20)**

## 1. The Real Problem (In the Merchant's Own Words)
Indian kiranas, pharmacies, and electronics retailers do not just avoid insurance because of 40-field forms. Their #1 fear is:

> *"Jab nuksaan hota hai, insurance company koi chhota sa clause nikaal kar claim reject kar deti hai."*  
> (*"When loss actually happens, insurers reject the claim on buried exclusions, missing proof, underinsurance, or slow English paperwork."*)

## 2. The Product Inversion: "Sell-First" → "Claim-First, Approval-Engineered"
Traditional insurers optimize **underwriting sales** and leave claim proof to chance.  
**Paytm DukaanKavach designs the ENTIRE lifecycle backwards from ONE goal: getting every valid claim approved with near-zero preventable rejection.**

> **Honesty & IRDAI Boundary (Critical for Judges!):**  
> Never claim *"100% approval of fraudulent or excluded claims."* That violates IRDAI norms and destroys actuarial viability.  
> Our engineered target is **99.99% pass-through on valid, covered, evidence-complete claims** (eliminating *preventable* rejections — NOT fraud or uncovered perils).

## 3. The 7 Preventable Reasons Valid SME Claims Fail — Eliminated by Design

| # | Why Insurers Reject Valid SME Claims | Lifecycle Stage | DukaanKavach Architectural Fix |
| :--- | :--- | :--- | :--- |
| 1 | **Buried exclusions / cover mismatch** | Pre-Bind | **Plain-language Top-3 Exclusions Mirror** read on Soundbox in merchant's language *before* 1-tap bind |
| 2 | **Average-Clause Underinsurance Haircut** | Policy Life | **Restock-Surge Auto-Top-Up** triggered when Paytm sees ≥2.5× supplier payout (keeps SI tracking real stock) |
| 3 | **No Pre-Loss Proof of Stock / Shop State** | Underwriting | **Baseline Photo Vault (`SHA-256`)** timestamps onboarding photo as cryptographic pre-loss evidence |
| 4 | **Preventable Hazard Ignored Until Loss** | Pre-Loss | **Vision AI Hazard Remediation** spots floor-level stock / exposed wiring / missing extinguisher *before* claim day |
| 5 | **Missing, Blurry, or Wrong-Angle Claim Proof** | FNOL / Claim | **Zero-Rejection Pre-Flight Gate (`POST /api/claim-preflight`)** scores evidence completeness *before* insurer submission & tells the merchant the exact missing shot! |
| 6 | **English Jargon / Wrong Peril Wording** | FNOL / Claim | **Vernacular Voice → TPA Fact Packet** converts local voice into clean factual phrasing aligned to filed policy wording |
| 7 | **Unverified Event Timing / Delay Dispute** | Corroboration | **Auto-Attached Parametric Signals** (IMD rainfall + feeder outage window + Paytm zero-sale settlement drop) |

## 4. North-Star Metrics (What We Measure at Scale)
1. **Valid-Claim Approval Rate (Eligible, Evidence-Complete):** Target **`≥ 99.9%`** (zero silent or paperwork-technical denials)
2. **Preventable Rejection Rate (Missing Proof / Clause Surprise / Underinsurance):** Target **`< 0.1%`**
3. **First-Pass Claim Completeness (Pre-Flight Gate Pass on 1st Try):** Target **`≥ 95%`**
4. **Median Claim Triage Turnaround:** **`< 24 hours`** (micro-claims ≤ ₹25,000 corroborated auto-eligible; higher → video surveyor)

## 5. 60-Second Winning Pitch Script (Lead With the Claim!)
> *"Ask any Bellandur kirana owner why they don't buy shop insurance. It's not the ₹14 a day — it's **fear the claim will get rejected when floodwater hits**.  
> So we built **Paytm DukaanKavach backwards from claim approval**.  
> Every step exists to eliminate the 7 preventable reasons valid claims fail: onboarding shop photos become SHA-256 **pre-loss proof**; Vision AI flags hazards & speaks **the top 3 exclusions in Kannada before bind**; Paytm restock spikes prevent **underinsurance haircuts**; and our **Zero-Rejection Pre-Flight Gate** checks every photo, IMD weather alert, and wording gap **before** the claim ever reaches the insurer — blocking prompt injection and duplicate-photo fraud while ensuring legitimate merchants get **near-100% valid-claim pass-through**.  
> Remove AI, and merchants fall right back into 40-field English forms, surprise exclusions, and rejected claims."*
