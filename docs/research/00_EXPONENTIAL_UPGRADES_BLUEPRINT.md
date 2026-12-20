# Lenskart Insights → Paytm DukaanKavach Exponential Upgrade Blueprint

Synthesized from the full 69m49s recording (`Voice 001.m4a`) + live Paytm judging criteria (*AI is core / engine not wrapper, engineering depth, identifying the real problem*).

## The 7 High-Impact Upgrades (Prioritized for Shortlisting 2:00 PM – 5:00 PM)

| # | Upgrade | Inspired By | Why It Wins Paytm Judges |
| :--- | :--- | :--- | :--- |
| **1** | **AI Guardrail + Prompt-Injection & Replay-Fraud Shield** | Intent OS + Day Zero Q&A | Directly answers *"How do you stop prompt injection / fake claims?"* — scans vernacular notes for injection/override phrases (`BLOCKED_POLICY_GUARD`), hashes uploaded photos with **SHA-256** to catch duplicate/replayed claim photos (`DUPLICATE_IMAGE_REPLAY`), and enforces **read-only AI** (AI cannot write ledger or set payout amount!). |
| **2** | **Tamper-Evident SHA-256 Decision Trace & Back-Traceable Evidence** | Day Zero + LensNote Q&A | Every quote, policy bind, and claim triage emits a cryptographic `decision_hash` (`SHA-256`) + exact `evidence_trace` linking hazards/triage decisions back to photo signals, voice note phrases, and IMD/grid alerts (eliminates hallucination). |
| **3** | **Multi-Tier Inference Routing (`Tier 0 Rules → Tier 1 Hybrid Peril Matcher → Tier 2 Multimodal Vision/LLM`)** | Intent OS + Sad Christmas Q&A | Kills the *"you're just calling an LLM wrapper"* critique dead! Shows *exact* routing tier, why `if/else` handles tariff/math/policy guards while Vision+AI handles unstructured shop photos & vernacular claims, plus latency (ms) and estimated token/cost saved. |
| **4** | **Confidence-Driven Clarifying Question + Range Narrowing** | Nazar Q&A | Addresses hidden variables not visible in a single photo (drainage elevation, internal wiring, cold-chain inverter backup) — returns **1 surgical follow-up question** when confidence < 0.85, showing how answers tighten the Sum Insured band. |
| **5** | **Temporal Context + Cross-Signal Corroboration Score** | Nazar + Day Zero | Incorporates time-of-event (nighttime monsoon peak, festival eve, 4h feeder outage window) and produces a quantitative `corroboration_score` (0–100) fusing photo ↔ claim note ↔ weather/grid window ↔ policy SI. |
| **6** | **Counterfactual *"Without AI vs With AI Engine"* API & Red-Team Eval Endpoint** | Live Paytm Criteria + Intent OS | Live proof endpoint (`POST /api/eval-redteam` or integrated self-test panel) demonstrating adversarial prompts, replay-photo fraud, missing-consent `403`, and side-by-side *40-field manual form* vs *<30s AI Engine*. |
| **7** | **Conversion Mechanics & Judge Q&A Cheat-Sheet** | Intent OS Q&A | Prepared, crisp answer to *"How do you solve for conversion, not just discovery?"* (`₹14/active day` vs `₹4,368` lump sum, 1-tap UPI consent, moment-of-need trigger, Soundbox vernacular trust). |

## Hard Judge Warnings to Avoid Today
1. **Do NOT overuse AI for deterministic math** (Sad Christmas critique) — keep IRDAI tariff pricing, consent `403`, SHA-256 hashing, and fraud caps strictly deterministic.
2. **Do NOT mix customer UI and internal console ambiguously** (Intent OS critique) — clearly frame *Left = Merchant Paytm for Business Flow*, *Right = Live AI Engine & Audit Inspector (Judge View)*.
3. **Do NOT leave conversion unanswered** (Intent OS critique) — lead with active-day micro-deduction conversion physics.
4. **Do NOT ship untested claims in the live demo** (Sad Christmas critique) — verify everything with `pytest` and be explicit about sandbox vs production boundaries.
