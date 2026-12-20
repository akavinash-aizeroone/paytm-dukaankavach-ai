# Shortlisting & Final Jury Q&A Playbook (2:00 PM – 7:00 PM)

Built from Paytm's live judging criteria (*AI is core / engine not wrapper, engineering, identifying the problem*) + every tough judge question recorded during the Lenskart AI Hackathon finals.

---

## 1. "Is this just an LLM wrapper? What breaks if you remove AI?"
- **Direct Answer:** Remove AI and the product reverts to a **40-field English SKU valuation form**, **~30 minutes** onboarding, blind flat-rate pricing, and **7–14 day** manual English claims (`GET /api/counterfactual`).
- **Why it is an Engine, not a wrapper:**
  - **Multi-Tier Routing:** Tier-0 deterministic rules (`tier0-policy-rules-v1`) handle clear restock/IMD triggers, routine suppressions, and the 2-nudge/30-day alert-fatigue cap at **`<1ms` & `$0.00` token cost**. Unstructured shop photos, hazards, and vernacular claims escalate to **Tier-2 Multimodal Vision AI**.
  - **Read-Only AI + Deterministic Control Plane:** AI *never* writes to the policy ledger or approves a payout. It extracts structured signals; deterministic code enforces DPDP `403`, IRDAI tariff rates, payout caps (`₹25,000` instant micro-claim cap), and SHA-256 tamper-evident `decision_hash`.

## 2. "How do you solve for CONVERSION, not just discovery?" *(Huge judge trap at Lenskart!)*
- We fix **all three conversion blockers** at the counter:
  1. **Cashflow friction:** ₹14/active UPI trading day (>₹500 turnover) vs ₹4,368 annual lump sum.
  2. **Effort friction:** 0-field photo + optional voice note + 1-tap Paytm for Business bind (instead of 40-field SKU forms).
  3. **Timing & language trust:** Triggered only on real shocks (≥2.5× restock surge, IMD rain, feeder outage) and spoken in 6 vernacular languages via Soundbox.

## 3. "How do you stop prompt injection, fake payouts, or duplicate damage photos?"
- **Show live:** `GET /api/eval-redteam` passes **5/5 deterministic checks in <5 ms**:
  1. English + Hinglish prompt-injection / forced-payout patterns short-circuit *before* external AI (`BLOCKED_POLICY_GUARD`, payout locked at `₹0`).
  2. Every uploaded damage photo gets a **SHA-256 fingerprint**; reused photos trigger `DUPLICATE_IMAGE_REPLAY` → `MANUAL_AUDIT_REQUIRED`.
  3. Even if an AI model outputs `₹9,99,999`, the deterministic payout guard clamps to `min(loss, SI, ₹25,000)` and routes above-cap claims to `SURVEYOR_VIDEO_VERIFY`.
  4. Routine payouts suppress at Tier 0 (`$0` LLM cost).
  5. Phone/Aadhaar/PAN/UPI VPAs scrubbed via `mask_pii()` before external inference.

## 4. "What about risk details hidden outside a single shop photo?" *(Nazar judge question!)*
- Our engine outputs **1 surgical clarifying question** when a hidden variable matters (`clarifying_question` in `/api/underwrite`):
  - *Pharmacy / outage:* Does the medicine fridge have ≥4h inverter backup?
  - *Kirana / rain:* Is the bottom stock shelf raised ≥6 inches above drain level?
  - *Electronics:* Dual-lock shutter, CCTV, and MCB/ELCB breaker?
- Plus **temporal context** (`OVERNIGHT_MONSOON_PEAK`, `GRID_OUTAGE_WINDOW`, `FESTIVAL_PEAK_INVENTORY`) weights time-of-event exposure!

## 5. "How do you avoid overusing cloud AI where `if/else` suffices?" *(Sad Christmas judge question!)*
- We explicitly **do NOT** use an LLM for: DPDP `403` consent blocking, PII regex scrubbing, clear-cut restock/frequency-cap rules (Tier 0), SHA-256 hashing, IRDAI tariff math, or payout clamping. AI is reserved strictly for unstructured perception.

## 6. "What runs live today vs. Paytm production?"
- **Live today:** FastAPI engine, Tier-0/Tier-2 routing, DPDP `403` + PII scrubbing, `engine_guards.py` (anti-injection, replay SHA-256, payout clamp, clarifying question, temporal context), deterministic IRDAI tariff mapper, 6-language Soundbox translation, `11/11` passing `pytest` suite (`0.28s`), and `5/5` passing red-team eval suite.
- **Simulated sandbox:** Preset UPI restock/IMD feeds, in-memory `PIBPL-DK-*` ledger, and carrier bind APIs (production plugs into Paytm settlement streams + Go Digit / ICICI Lombard / Bajaj Allianz APIs via PIBPL).

## 7. Quick Demo Commands for Shortlisting
```bash
cd /Users/akavinash/agy/PayTM/repo
.venv/bin/pytest -v
# Start server (prints free port URL):
.venv/bin/python app.py
# Live judge-proof endpoints:
#   GET /api/eval-redteam      → 5/5 guardrail & anti-fraud proof
#   GET /api/counterfactual    → Without AI (40 fields) vs With AI Engine (0 fields)
```
