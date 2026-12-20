# Paytm AI-Engine Readiness Benchmark — Part 01: Multi-Tier Routing & Edge Reliability

**Context:** Reference engineering & jury criteria distilled for **Paytm DukaanKavach** (Theme 4).

---

## Pattern 1 — Multi-Tier Inference & Conversion Discipline
- **Multi-Tier Inference Architecture:** Do NOT hit an LLM on every query.
  - **Tier 0:** Static deterministic rules / exact policy filters (zero LLM cost, `<1ms`).
  - **Tier 1:** Hybrid retrieval (lexical + semantic matching for exact terms vs nuanced vernacular intent).
  - **Tier 2:** Heavy reasoning / multimodal Vision LLM strictly on low-confidence or unstructured perception.
- **Heavy Learning Time, Light Query Time:** Build ontologies, rule caches, and hazard priors offline; keep the live merchant counter path fast and cheap.
- **Static Guard Policies + Injection Protection + Human-in-the-Loop:** Hard policy checks block prompt-injection / manipulation; ambiguous actions pause in a durable review queue.
- **Built-in Red-Teaming & Evals:** Automated adversarial test suite attacking underwriting & claim agents before fraudsters or judges do.
- **Jury Questions to Nail:**
  1. **Conversion vs. Discovery:** *"How do you solve for **conversion**, not just discovery?"* → Active-day micro-deduction (`₹14/day` vs `₹4,368` lump sum), 1-tap UPI consent, moment-of-need trigger, Soundbox vernacular confirmation.
  2. **Clear UI Separation:** Keep *Merchant Paytm for Business Flow* unmistakably primary and label the right panel *Live AI Engine & Audit Inspector*.

## Pattern 2 — Offline Edge Speech & Structured Output Reliability
- **Live realistic code-switched demo script** (Hindi/Kannada + English, exact INR amounts, dates, inventory counts).
- **Structured extraction** instead of text walls: *Assets · Hazards · Quotes · Top-3 Exclusions · Audit Hash*.
- **Offline / zero-key resilience:** Deterministic Tier-0 triggers, Pre-Flight Gate, DPDP `403`, and Red-Team `6/6` work even without external API connectivity.
- **Anchor firmly on Paytm's real rail:** **Soundbox + Paytm for Business + PIBPL (License No. 700)**.

## Transfers to Paytm DukaanKavach
| Benchmark Pattern | Paytm DukaanKavach Implementation |
| :--- | :--- |
| Multi-tier Tier 0 → Tier 2 | `engine_guards.route_moment_tier0()` (`<1ms`, `$0` LLM) → Tier-2 Vision/LLM only on unstructured/ambiguous inputs |
| Guard policies + Red-Teaming | `scan_prompt_injection()` + `GET /api/eval-redteam` (`6/6` live proof) |
| Durable Human-in-the-Loop | `FAST_TRACK_AUTO_ELIGIBLE` vs `SURVEYOR_VIDEO_VERIFY` vs `BLOCKED_POLICY_GUARD` |
| Conversion-first design | Active-day settlement micro-deduction (`>₹500` turnover), `0` forms, 1-tap bind |
