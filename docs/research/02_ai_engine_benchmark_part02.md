# Paytm AI-Engine Readiness Benchmark — Part 02: AI Harness, Vision & Active Clarification

**Context:** Reference engineering & jury criteria distilled for **Paytm DukaanKavach** (Theme 4).

---

## Harness Engineering Depth
- **Jury Question:** *"Are you calling a plain vanilla model, or did you build a harness around it?"*
  - Build preprocessing, PII masking, parallel/tiered routing, **back-trace verification** (every hazard/claim decision traces to exact visual/text/weather evidence — zero hallucinations), and model latency/cost discipline.

## Pattern 3 — Two-Stage Vision & Confidence-Driven Active Clarification
- **Two-Stage Perception:** Detect/segment shop risk clusters first → classify stock, POS hardware, and hazards with confidence bounds.
- **Confidence-Driven Clarifying Question:** When critical risk factors are hidden outside a single photo, ask **ONE surgical follow-up question** (`build_clarifying_question()`):
  - *Pharmacy / outage:* Does the medicine fridge have `≥4h` inverter backup?
  - *Kirana / rain:* Is the bottom stock shelf raised `≥6"` above road/drain level?
  - *Electronics:* Dual-lock shutter, CCTV, and MCB/ELCB breaker?
- **Narrow Wide Ranges with Evidence:** Show how shop type → photo → UPI turnover band → clarifying question tightens the Sum Insured band.
- **Temporal Context:** Factor in time-of-event (`OVERNIGHT_MONSOON_PEAK`, `GRID_OUTAGE_WINDOW`, `FESTIVAL_PEAK_INVENTORY`).
- **Cross-Merchant Network Effect:** Explain DPDP-scrubbed anonymized hazard-pattern learning across merchants (zero raw PII shared).

## Winning Fintech Framing
> *"Not blind agentic guessing with money — **AI-aided perception + deterministic regulated calculation** for financial decisions."*
