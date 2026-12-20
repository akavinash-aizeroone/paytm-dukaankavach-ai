# Paytm KoshGuard — On-Track Verification Matrix (Phase 2)

*Run this checklist before every milestone, demo, or submission update to prove the project has not drifted from its guiding scaffold.*

---

## 1. Automated Gate (Run Every Change)
```bash
cd /Users/akavinash/agy/PayTM/repo
.venv/bin/python evals/run_evals.py       # 8-track guiding eval harness
.venv/bin/pytest -v -k "not test_live_ai" # fast deterministic suite
node --check static/app.js                # UI syntax check
```

## 2. Drift & Failure Signals (Stop If Any Trigger)

| Signal | Why It Matters | Required Fix |
| :--- | :--- | :--- |
| Soundbox speaks a different `₹` amount than the card | Destroys shopkeeper trust & breaks regulatory transparency | Sync voice string deterministically in `ai_engine.py` |
| Screenshot shows `> ₹25,000` instant payout | Contradicts pitch & fraud-cap design | Re-capture live screenshot after fixing rule layer |
| Residual `DukaanKavach` brand string in UI / PDFs | Looks rushed / inconsistent in front of reviewers | Fix via `EV-BRAND-01` and rebuild affected PDF |
| Unattributed statistic (missing quarter or source) | Hurts PM credibility during Q&A | Label as *Verified (source + date)*, *Illustrative*, or *Simulated* |
| Raw backend enum (`FIRE_NUDGE`, `SHA-256`) on merchant card | Clutters merchant UI with internal identifiers | Map through `humanize()` in `app.js` |
| External PII leak before AI call | DPDP Act 2023 violation | Block in `mask_pii()` and add case to `golden_eval_cases.json` |
| Off-brand gradients / glow / fake Paytm logo | Breaks Paytm brand kit | Restore `#002970`, `#00BAF2`, `#FFFFFF` + official SVGs |
| Duplicate damage photo passes unnoticed | Fraud-ring leakage | Verify `graph_store.py` 2-hop `USES_PHOTO` query catches it |

## 3. Release Sign-Off Table

| Check | Evidence Required | Owner |
| :--- | :--- | :--- |
| Data provenance | All files in `data/authoritative/` list source URL & fetch date | PM / Data |
| Neo4j / graph audit | `GET /api/graph-summary` returns live node/edge counts & fraud-ring check | Eng |
| Live `v3.0` UI visuals | Fresh screenshots checked visually (no truncation, no `**markdown**`) | PM / Design |
| PDFs | One-Page Pitch = `1` page; Pitch Deck = `7` slides, brand-verified | PM |
| Security & secrets | `.env` gitignored; `NEO4J_PASSWORD` / API keys never printed or committed | Eng |

## 4. Production Promotion Checklist (Beyond Hackathon)
- Replace SQLite graph fallback with dedicated **Neo4j Aura / Enterprise cluster** (`NEO4J_URI` set, Bolt TLS enabled, constraints indexed).
- Connect live **Paytm Merchant Settlement** band stream + **IMD Nowcast** + DISCOM feeder webhooks.
- Complete **DPDP DPIA** + enterprise consent ledger + insurer quote/bind APIs (Go Digit / ICICI Lombard / Bajaj Allianz) under **PIBPL License No. 700**.
- Move dynamic restock top-ups through **IRDAI Regulatory Sandbox (2025)**.
