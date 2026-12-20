# Paytm AI-Engine Readiness Benchmark — Part 03: Read-Only AI Finance Verification & Right-Sizing

**Context:** Reference engineering & jury criteria distilled for **Paytm DukaanKavach** (Theme 4).

---

## Pattern 4 — Read-Only AI Financial Verification Engine
1. **Typed Intake:** Pydantic-validated inputs, upload size caps (`8 MB`), and DPDP `HTTP 403` consent gate.
2. **AI-Aided Extraction (Read-Only):** Vision/LLM extracts structured hazards, assets, and damage signals — **never writes directly to policy ledgers or executes payouts**.
3. **Cross-Signal Matching:** Cross-links photo ↔ claim note ↔ IMD rainfall / grid outage window ↔ policy SI ↔ `SHA-256` replay check.
4. **Deterministic Screening Rules:** Configurable IRDAI rules (`Bharat Sookshma` excess, Clause F `15%` ratio, ₹25k fast-track cap).
5. **Payment Guard + Tamper-Evident Audit:** Canonical **`SHA-256` `decision_hash`** binds inputs + outputs across underwrite → bind → pre-flight → claim triage.
6. **Three-Lane Exception Triage:** Group cleanly into *Fast-Track Eligible*, *Video Surveyor Review*, and *Policy Guard / Audit Hold*.
7. **Measured Speed & Cost Story:** Report exact Tier-0 (`<1ms`, `$0.00`) vs Tier-2 usage.

- **Key Security Questions:**
  - *"How do you guard against prompt injection or poison-pill claims?"* → Two layers: (1) English/Hinglish override scanner (`BLOCKED_POLICY_GUARD`), (2) strict **read-only AI boundary** + deterministic payout clamping.
  - *"How do you scale autonomously?"* → Reserve frontier/multimodal reasoning strictly for the small ambiguous/exception subset.

## Pattern 5 — Right-Sizing Cloud AI vs. Deterministic Code
- **Never invoke cloud AI where `if/else` suffices** (tariff math, DPDP `403`, frequency caps, SHA-256 hashing, payout clamps).
- **Stay brutally honest in live demos** about what runs live today vs. production carrier/settlement hooks.
