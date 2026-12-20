# Paytm KoshGuard — Evals & Guiding Scaffold (Phase 1)

*This document is the single guiding contract for what Paytm KoshGuard must always do well — product truth, underwriting math, claim safety, privacy, local voice, graph integrity, and Paytm brand compliance.*

---

## 1. Non-Negotiable Product Invariants
1. **Truth over hype:** Never promise approval of fraudulent or excluded claims. Target `≥99.9%` pass-through only on valid, covered, evidence-complete claims.
2. **Voice and screen always agree:** What Soundbox speaks (daily rate, Sum Insured, clamped payout, manual-review status) must match the deterministic quote or rule-layer payout exactly.
3. **AI suggests; rules decide:** No LLM ever writes to the policy ledger or overrides the `₹25,000` instant-claim cap, consent check, or duplicate-photo guard.
4. **Right-sized AI:** Clear triggers (`≥2.5×` restock, active weather alert, `<1.2×` suppression, `2-nudge/30d` cap) resolve at Tier 0 in `<1ms` at `$0` AI cost.
5. **Privacy by default:** Unchecked consent returns `HTTP 403`; Indian PII (`PHONE`, `AADHAAR`, `PAN`, `UPI_VPA`) is masked before external AI calls.
6. **Official brand alignment:** Every visible asset uses **Paytm KoshGuard**, official Paytm SVGs, and Paytm dual-blue (`#002970` + `#00BAF2`) on clean white/neutral surfaces.

---

## 2. Six-Track Evaluation Rubric (`evals/run_evals.py`)

| Track | Eval ID | What Is Tested | Pass Criterion |
| :--- | :--- | :--- | :--- |
| **A. Data & Sources** | `EV-DATA-01` | Authoritative JSON files exist, parse cleanly, and contain `source` / `fetched_at` metadata | All 4 files valid |
| **B. Clause F & Pricing** | `EV-MATH-01` | *Bharat Sookshma* Clause F boundary (`SI/Value = 0.85` safe, `0.84` triggers proportional cut) + `₹9–₹29/day` bounds | 100% exact match |
| **C. Rule-First & Guards** | `EV-GUARD-01` | Tier-0 restock surge, routine suppression, `2-nudge/30d` fatigue cap, English+Hinglish prompt injection, `SHA-256` replay, `₹25k` payout clamp | 6/6 safety checks pass |
| **D. Voice & Payout Sync** | `EV-SYNC-01` | Clamped/duplicate claim overwrites LLM `merchant_voice_confirmation` so voice never promises an unclamped payout | Exact string + amount guard |
| **E. Privacy & DPDP** | `EV-PRIV-01` | `HTTP 403` without consent; synthetic phone, Aadhaar, PAN, and UPI VPA all scrubbed | 4/4 PII classes masked |
| **F. Local Voice (6 Langs)** | `EV-TTS-01` | Script detection (`en, hi, kn, ta, te, mr`), Devanagari `mr` hint, native `₹` currency word, and real WAV header | 6/6 scripts correct |
| **G. Graph & Fraud Links** | `EV-GRAPH-01` | `graph_store.py` records `Merchant → Policy → Claim → PhotoHash`, detects cross-merchant duplicate-photo fraud ring in 2 hops | 2-hop link detected |
| **H. Brand & Rename** | `EV-BRAND-01` | Zero lingering `DukaanKavach` references (excluding the existing GitHub URL slug) in submitted UI/docs; Paytm `#002970` + `#00BAF2` present | 0 stale brand mentions |

---

## 3. Golden Benchmark Metrics (Target vs. Minimum Bar)

| Dimension | Minimum Gate | Target |
| :--- | :--- | :--- |
| Automated unit + API tests | `100%` passing | `≥ 20` tests |
| Eval harness (`evals/run_evals.py`) | `8/8` tracks PASS | `8/8` PASS in `<5s` (offline mode) |
| Clause F / excess accuracy | `100%` | Zero off-by-one errors |
| Local TTS latency (`kn/ta/te/mr`) | `< 2.0s` | `< 0.6s` |
| Local TTS latency (`en/hi`) | `< 5.0s` | `< 3.0s` |
| Fraud ring detection (2-hop shared photo) | `100%` recall | `< 20ms` query |
| Prompt-injection block rate | `100%` on golden set | Zero AI calls on blocked inputs |

---

## 4. What Must Be Re-Checked Whenever Code or Copy Changes
- Changing any rule in `engine_guards.py` or `claimability_engine.py` → re-run `EV-GUARD-01`, `EV-SYNC-01`, `EV-GRAPH-01`.
- Changing any copy, PDF, or brand token → re-run `EV-BRAND-01` + visually inspect PDFs and screenshots.
- Changing local TTS models or scripts → re-run `EV-TTS-01` + spot-check audio playback.
