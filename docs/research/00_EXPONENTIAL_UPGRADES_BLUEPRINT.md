# Paytm AI-Engine Readiness Benchmark — Blueprint (v2.0.0)

Synthesized from **Paytm live judging criteria** (*AI is core / engine not wrapper, engineering depth, identifying the real problem*) + the **Paytm AI-Engine Readiness Benchmark** (production fintech & multimodal AI jury review criteria).

## The 7 High-Impact Upgrades Implemented in Paytm DukaanKavach

| # | Upgrade | Benchmark Pattern | Why It Wins Paytm Judges |
| :--- | :--- | :--- | :--- |
| **1** | **AI Guardrail + Prompt-Injection & Replay-Fraud Shield** | Multi-Tier AI + Finance Verification | Directly answers *"How do you stop prompt injection / fake claims?"* — scans vernacular notes for override phrases (`BLOCKED_POLICY_GUARD`), hashes uploaded photos with **SHA-256** to catch duplicate/replayed claim photos (`DUPLICATE_IMAGE_REPLAY`), and enforces **read-only AI** (AI cannot write ledger or set payout amount). |
| **2** | **Tamper-Evident SHA-256 Decision Trace & Back-Traceable Evidence** | Finance Verification + Citation Harness | Every quote, policy bind, pre-flight bundle, and claim triage emits a cryptographic `decision_hash` (`SHA-256`) + exact `evidence_trace` linking hazards/triage back to photo signals, voice note phrases, and IMD/grid alerts. |
| **3** | **Multi-Tier Inference Routing (`Tier 0 Rules → Tier 2 Multimodal Vision/LLM`)** | Multi-Tier AI + Right-Sizing | Ends the *"you're just calling an LLM wrapper"* critique — `if/else` handles tariff math, frequency caps & policy guards in `<1ms` at `$0.00`; Vision/LLM handles unstructured shop photos & vernacular claims. |
| **4** | **Confidence-Driven Clarifying Question + Range Narrowing** | Two-Stage Vision + Active Clarification | Addresses hidden variables not visible in a single photo (`≥6"` shelf elevation, `≥4h` cold-chain inverter backup, MCB/shutter) — returns **1 surgical follow-up question** to tighten the Sum Insured band. |
| **5** | **Temporal Context + Cross-Signal Corroboration Score** | Active Clarification + Finance Verification | Incorporates time-of-event (overnight monsoon peak, festival eve, 4h feeder outage window) and produces a quantitative `corroboration_score` (0–100) fusing photo ↔ claim note ↔ weather/grid window ↔ policy SI. |
| **6** | **Counterfactual *"Without AI vs With AI Engine"* API & Red-Team Eval** | Live Paytm Criteria + Adversarial Eval | Live endpoints (`GET /api/eval-redteam`, `GET /api/counterfactual`) proving adversarial prompt blocking, replay-photo fraud catch, missing-consent `403`, and *40-field manual form* vs *0-field AI Engine*. |
| **7** | **Conversion Mechanics & Jury Q&A Playbook** | Fintech Conversion Discipline | Directly answers *"How do you solve for conversion, not just discovery?"* (`₹14/active day` vs `₹4,368` lump sum, 1-tap UPI consent, moment-of-need trigger, Soundbox vernacular trust). |

## Hard Engineering Discipline Rules
1. **Do NOT overuse cloud AI for deterministic math** — keep IRDAI tariff pricing, consent `403`, SHA-256 hashing, and fraud caps strictly deterministic.
2. **Do NOT mix customer UI and internal console ambiguously** — clearly frame *Left = Merchant Paytm for Business Flow*, *Right = Live AI Engine & Audit Inspector (Judge View)*.
3. **Do NOT leave conversion unanswered** — lead with active-day micro-deduction conversion physics.
4. **Do NOT ship untested claims in the live demo** — verify everything with `pytest` (`13/13` passing) and state sandbox vs production boundaries clearly.
