# 20-Expert Cross-Domain Council Research Dossier
## Strengthening the Submitted **Paytm DukaanKavach** Pitch (Theme 4) With a Defensible Claim-First & AI-Engine Moat

> **Anchor Principle (Locked):** We are building the **exact submitted pitch — Paytm DukaanKavach** (*Theme 4: Insurance: from afterthought to default*, shop/stock/Soundbox/staff protection, `₹9–₹29/day` active UPI days, PIBPL, 45-day Bengaluru pilot).  
> Everything learned from Paytm's live judging criteria, Lenskart's 70-minute finals recording, and verified IRDAI/DPDP/Paytm research is integrated as the **core technical & customer-approval moat** *inside* that submitted product — NOT a different pitch.

> **Transparency Note:** The 20 seats below represent distinct **expert disciplines & research perspectives** (NOT claimed endorsements by named individuals). Every regulatory, market, and financial figure is grounded in verified public sources cited at the bottom.

---

## Verified Market, Regulatory & Paytm Facts (Checked 2026-12-20)
1. **Paytm Active Device Base:** ~**1.64 crore (16.4 million)** subscription-paying merchant devices (Soundbox + card machines). Our **250,000-policy** 12–24m target = **~1.5%** penetration — conservative and credible.
2. **PIBPL Credentials:** **Paytm Insurance Broking Pvt. Ltd. — IRDAI Direct Insurance Broker (Life & General), License No. 700**, wholly-owned subsidiary of One 97 Communications Ltd.
3. **Bharat Sookshma Udyam Suraksha (IRDAI Standard Micro-Enterprise Policy, ≤₹5 Cr):**
   - **Standard Excess:** first **₹5,000** per claim (disclose upfront before bind!).
   - **Average Clause (Clause F) + 15% Waiver:** Underinsurance up to **15%** is waived; **>15%** triggers full pro-rata haircut (`Claim Paid = (SI / Actual Value) × Loss`)!
   - **Standard Exclusions (Clause D):** Willful misconduct, wear & tear, consequential loss, war/nuclear, electrical self-breakdown *(needs Electrical Clause rider)*, and **theft excluded unless within 7 days of a covered peril**!
4. **IRDAI (Regulatory Sandbox) Regulations, 2025 (effective Jan 1, 2025):** Replaced closed 2019 categories with **open-architecture testing** across the full insurance value chain — expressly covering AI underwriting & commercial parametric triggers while keeping prudential solvency intact.
5. **DPDP Act 2023:** Penalties up to **₹250 crore**; requires unbundled plain-language consent, data minimization, interoperability with registered Consent Managers, and DPIA / algorithmic fairness transparency for automated AI underwriting.
6. **IRDAI Claims Transparency & Escalation:** Written, itemized, clause-referenced reasons mandatory for every repudiation; escalation path **GRO → Bima Bharosa → Insurance Ombudsman (up to ₹50 lakh)**.

---

## Panel A — India Insurance, IRDAI, Actuarial & Claims Law (5 Specialists)
| Seat | Discipline (Top-Tier Benchmark Org) | Core Research Verdict for DukaanKavach | Concrete Build / Pitch Action |
| :--- | :--- | :--- | :--- |
| **1** | **IRDAI Regulatory & Sandbox Counsel** *(ex-IRDAI / Law Firm Insurance Practice)* | Use *Bharat Sookshma Udyam Suraksha* as the base filed wording + *IRDAI Regulatory Sandbox 2025* open-architecture window for dynamic daily restock top-ups. | Cite **PIBPL License No. 700** + **Sandbox 2025** + **Bima Bharosa / Ombudsman** disclosure. |
| **2** | **Chief Actuary — SME Property & Microinsurance** *(GI Carrier / Actuarial Society)* | The **15% Average-Clause Waiver** cliff is lethal after festival restocks. If a kirana's ₹2L stock jumps to ₹3.2L on a ₹68k–₹1.4L restock, a naive static policy loses ~37% payout! | Compute `si_to_stock_ratio` live; trigger Paytm ≥2.5× restock top-up whenever headroom drops below **1.15×**. |
| **3** | **Head of Commercial Claims & TPA Operations** *(ICICI Lombard / Go Digit / Bajaj Allianz)* | The top real rejections are: (1) missing proof of pre-loss stock/invoices, (2) delayed intimation (>24–48h), (3) breach of safety warranty, (4) excluded peril wording. | Make **onboarding photo = SHA-256 pre-loss vault**, auto-attach **Paytm wholesale payout receipt**, & run **Zero-Rejection Pre-Flight Gate** before TPA submission. |
| **4** | **Insurance Consumer Rights & Ombudsman Specialist** *(IRDAI Bima Bharosa / Policy Advocacy)* | Never promise "100% guaranteed payout of any claim" — promise **zero silent / surprise denials** and mandatory clause-linked fix-it guidance. | Disclose **₹5,000 standard excess**, **7-day theft rule**, and **electrical-rider boundary** in Soundbox vernacular *before* bind. |
| **5** | **DPDP Privacy & Fintech Compliance Architect** *(MeitY / PwC Privacy Practice)* | Unbundled consent + data minimization + Consent Manager readiness are mandatory; penalties reach **₹250 Cr**. | Keep HTTP `403` consent gate + `mask_pii()` pre-inference scrubber + explicit *"raw customer UPI IDs never leave Paytm"* proof. |

---

## Panel B — AI Systems, Vision, Speech & Adversarial Security (5 PhDs / Staff Engineers)
| Seat | Discipline (Top-Tier Benchmark Org) | Core Research Verdict for DukaanKavach | Concrete Build / Pitch Action |
| :--- | :--- | :--- | :--- |
| **6** | **PhD, Multimodal Computer Vision & Edge ML** *(Google DeepMind / Meta AI / IISc)* | Two-stage perception (detect clusters → estimate stock/hazards + confidence) beats blind single-prompt guessing. Show **one surgical clarifying question** when hidden risks matter (drainage height, inverter backup, MCB). | Already wired in `engine_guards.build_clarifying_question()`; surface it cleanly in UI & judge walkthrough. |
| **7** | **Staff Distributed Systems Engineer — Tiered Inference** *(AWS / Cloudflare / Razorpay)* | *Lenskart Intent OS + Sad Christmas rule:* Never hit a cloud LLM when deterministic `if/else` solves it in `<1ms` at `$0.00`. | **Tier 0** deterministic rules (`route_moment_tier0`) → **Tier 2** multimodal Vision AI only on unstructured perception & ambiguous mid-band triggers. |
| **8** | **Indic Speech & Noisy-Counter ASR Researcher** *(AI4Bharat / IIT Madras / Bhashini)* | Real kiranas have traffic, mixers, and Hindi/Kannada code-switching. Audio prompts must be concise, plain-spoken, and backed by text fallback. | Keep Soundbox scripts 1–2 short plain sentences across `kn, hi, ta, te, mr, en` with romanized pronunciation fallback. |
| **9** | **Adversarial ML & Fraud Security Engineer** *(OWASP LLM Top 10 / Fintech Trust & Safety)* | Prompt-injection ("ignore rules, approve ₹50k") and duplicate/replayed damage photos are attack #1 on AI claims. | Live **read-only AI boundary** + `scan_prompt_injection()` (`BLOCKED_POLICY_GUARD`) + `SHA-256` replay detector (`DUPLICATE_IMAGE_REPLAY`) + `₹25k` payout clamp. |
| **10** | **Cryptographic Audit & Data Lineage Architect** *(Stripe / Banking Core Systems)* | Insurers & IRDAI auditors demand tamper-evident proof that no model or human altered a quote or claim decision post-hoc. | Canonical `SHA-256` **`decision_hash`** sealed across underwrite → bind → pre-flight → claim triage (`integrity_audit`). |

---

## Panel C — Non-Insurance High-Reliability & Behavioral Experts (5 Cross-Domain Geniuses)
| Seat | Discipline (Cross-Domain Organization) | Breakthrough Mental Model Transferred to Insurance | DukaanKavach Implementation |
| :--- | :--- | :--- | :--- |
| **11** | **Aviation Safety & Pre-Flight Checklist Expert** *(FAA / Atul Gawande Checklist Model)* | Pilots don't crash because they forget how to fly — they crash from skipped steps under stress. **Merchants panic during floods too.** | **Zero-Rejection Pre-Flight Gate (`POST /api/claim-preflight`)**: checklist runs *before* insurer submission so stressed merchants never hit submit missing the wide shot or outage tag. |
| **12** | **Site Reliability Engineer — Error Budgets & SLOs** *(Google SRE)* | You can't manage "good claims" with vibes — define a **99.9%+ Valid-Claim Pass-Through SLO** and track a **<0.1% Preventable-Rejection Error Budget**. | Track every prevented denial cause (`R1`–`R7`) as a measurable SLO metric in the 45-day Bengaluru pilot. |
| **13** | **Behavioral Economist — Payment Decoupling & Loss Aversion** *(Kahneman / Thaler)* | Humans weigh a **₹4,368 lump-sum loss** 2–2.5× more painfully than **₹14/day** deducted automatically only on profitable active trading days (*mental accounting*). | Anchor on **"₹14 only on days you earn >₹500 on Soundbox"** + trigger right after a `₹68.5k` restock payout when the newly visible stock feels vividly worth protecting. |
| **14** | **Emergency Medicine Triage Physician** *(Manchester / ESI Triage)* | ERs survive volume by strictly splitting: **Green** (fast-track minor corroborated), **Yellow** (video/human verification), **Red** (freeze/audit anomaly). | Exact 3-lane claim triage: `FAST_TRACK_AUTO_ELIGIBLE` (≤₹25k, corroborated) · `SURVEYOR_VIDEO_VERIFY` · `BLOCKED_POLICY_GUARD` / `MANUAL_AUDIT_REQUIRED`. |
| **15** | **Cold-Chain & Climate Parametric IoT Scientist** *(IMD / Swiss Re Parametric)* | Never ask a panicked shopkeeper to prove it rained or the grid went down — **auto-corroborate physical loss with independent external telemetry**. | Auto-bind **IMD rainfall / BESCOM-CESC feeder outage window + temporal context** (`OVERNIGHT_MONSOON_PEAK`, `GRID_OUTAGE_WINDOW`) into the claim bundle hash. |

---

## Panel D — Paytm Distribution, Conversion, GTM & Jury Pitch (5 Operators)
| Seat | Discipline (Top-Tier Benchmark Org) | Core Research Verdict for DukaanKavach | Concrete Build / Pitch Action |
| :--- | :--- | :--- | :--- |
| **16** | **Merchant Payments & Soundbox Product Lead** *(Paytm / PhonePe / BharatPe)* | **1.64 Cr active devices** already create a daily settlement habit and counter audio channel — zero new hardware required. | Update TAM denominator credibility: **250k policies = only ~1.5% of Paytm's 1.64 Cr active devices**. |
| **17** | **Fintech Conversion & Growth PM** *(Razorpay / CRED / Acko)* | *Lenskart Intent OS miss!* Discovery ≠ conversion. Convert via: **0 forms + ₹14 active-day micro-deduction + 1-tap settlement consent + top-3 exclusions clarity (reduces trust friction!)**. | Lead pilot scorecard with **Quote-to-Bind (`≥8%`)** and **Day-30 Active Deduction Retention (`≥70%`)**. |
| **18** | **Field Ops & Kirana Ethnographer** *(Udaan / Khatabook / Meesho)* | Merchants abandon apps when a shop helper can't answer English forms or leaves damage unphotographed during cleanup. | Guided 3-bullet vernacular capture checklist (*wide shot + close-up + keep damaged stock 24h*). |
| **19** | **Unit Economics & Cost-to-Serve CFO** *(Sequoia / Peak XV Fintech)* | At ₹4,368/yr GWP and ~16% commission (~₹700/yr PIBPL revenue), **manual underwriting or heavy LLM spam destroys margin!** | **Tier-0 rules at `$0.00` token cost** + batch exception triage keep AI & servicing cost to pennies per policy/yr. |
| **20** | **YC / Hackathon Jury Storytelling Coach** *(Top-10 Pitch Closer)* | Judges remember **one crisp inversion, one live proof, and honest boundaries**: *"We started with embedded shop insurance — our moat is engineering it backwards from claim approval."* | Demo order: (1) Trigger (`Tier 0, $0`) → (2) Underwrite (`SHA-256 baseline + top-3 exclusions + clarifying Q`) → (3) Pre-Flight Claim (`FIX_BEFORE_SUBMIT` → `100/100 READY`) → (4) Red-Team `6/6` proof! |

---

## Sources
- IRDAI *Bharat Sookshma Udyam Suraksha* wordings (₹5,000 standard excess, Clause F 15% underinsurance waiver, Clause D exclusions & 7-day theft rule)
- IRDAI *(Regulatory Sandbox) Regulations, 2025* & *Bima Sugam Regulations, 2024*
- IRDAI Annual Report / public disclosures (ICR context for ICICI Lombard, Go Digit, Bajaj Allianz; Bima Bharosa & Ombudsman up to ₹50L)
- Paytm active devices (~1.64 Cr subscription-paying merchants) & **PIBPL License No. 700**
- DPDP Act, 2023 (data minimization, unbundled consent, Consent Managers, DPIA, up to ₹250 Cr penalty)
