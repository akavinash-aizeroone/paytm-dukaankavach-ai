# Live Judging Criteria — Paytm Build for India AI Hackathon (Bengaluru)

**Captured:** 2026-12-20 12:24 IST (from user live update during Hackhours / Mentoring)

## Core Judging Pillars (Verbatim User Note)
> "AI is core if AI is out no product exists - AI has to be engine (not wrapper/wrapper only), engineering, identifying problem - these are main judging criteria"

## Breakdown & Direct Audit Lens for Paytm DukaanKavach
1. **AI Is Core / Engine (NOT a Wrapper):**
   - **Test:** *If you remove the AI, does the product collapse completely?*
   - **Strengths today:** Multimodal vision underwriting estimates visible stock/hazards from raw shop photos + vernacular audio; claim triage cross-checks damage photos against weather/grid advisories & policy SI.
   - **Wrapper risk to eliminate:** Calling a single LLM prompt and parsing JSON can look like a "thin wrapper" to sharp Paytm judges unless backed by **real AI-native engine mechanics**:
     - Multi-stage vision + cross-modal evidence fusion (shop photo ↔ UPI turnover band ↔ IMD/grid advisory ↔ deterministic IRDAI tariff rules ↔ hazard-weighted pricing delta)
     - **Counterfactual / Ablation proof** right in the UI & pitch: show live what happens *without AI* (40-field manual SKU form, ~20–30 min, English-only, blind flat-rate quote, missed hazards) vs *with AI Engine* (<30 sec, hazard-adjusted SI/deductible, localized Soundbox script, explainable visual evidence bounding/flags)
     - **Anti-fraud / cross-signal consistency engine** (photo ↔ claim text ↔ weather/grid window ↔ policy sum insured ↔ duplicate/replay/metadata checks)
     - **Closed-loop feedback / uncertainty routing** (confidence threshold → auto-eligible vs `SURVEYOR_VIDEO_VERIFY` human-in-the-loop escalation)

2. **Engineering Depth:**
   - Real schema validation, deterministic math invariants, DPDP consent gate (`HTTP 403`) + pre-inference PII scrubber with audit trail, structured fallback/retry handling, reproducible automated tests (`pytest`), measurable latency/confidence & failure modes.
   - Clear separation of **AI Engine** (perception, extraction, cross-modal matching, triage) vs **Deterministic Control Plane** (IRDAI tariff tables, caps, consent gate, settlement ledger).

3. **Identifying the Real Problem:**
   - Sharp, grounded customer pain (not generic "AI for insurance"): Indian kiranas, pharmacies, and electronics shops reject *40-field English SKU forms + ₹4k+ lump-sum upfront cash outflows + slow English paper claims*, NOT protection itself.
   - Moment-of-need trigger tied to Paytm's real rail (wholesale restock surge, IMD rain alert, grid outage affecting cold-chain insulin) + active-trading-day micro-deductions (`₹9–₹29/day`).
