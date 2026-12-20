# Lenskart Hackathon Recording — Notes (Part 02: 48:00–69:49)

**Source:** `/Users/akavinash/Downloads/Lenskart /Voice 001.m4a` (`voice001_part02.mp3`)

---

## Demo 4 — Day Zero (Srija, Microsoft & Sudarshan, Wells Fargo) · Finance Verification Engine
- **Architecture (strongest fintech blueprint in the room):**
  1. **Typed Intake:** Pydantic-validated uploads (PDF/CSV/ZIP).
  2. **AI-Aided Extraction (Read-Only):** OCR/LLM extracts structured line items — **never writes directly to ledger or triggers payment**.
  3. **Context Graph Matching:** Cross-links entities (PO ↔ PR ↔ GRN ↔ invoice) in DuckDB/NetworkX to catch duplicates and mismatches.
  4. **Deterministic Screening Rules:** Configurable rule checks + manual GST/amount cross-verification.
  5. **Payment Guard + Tamper-Evident Audit:** Every decision gets a **SHA-256 hash** binding inputs + decision trace; zero payment executes without guard approval / human-in-the-loop.
  6. **Overview Dashboard:** Groups items into *Direct/Auto-Cleared*, *Pending Evidence*, and *Exceptions* (batch reviewable!).
  7. **Measured Speed & Unit Cost:** *2,000 invoices processed in 28 seconds at <$0.10 total AI cost!*
- **What judges asked:**
  - *"How do you guard against **prompt injection** or a **poison-pill invoice**?"* → Two layers: (1) prompt/input screening + caching, (2) **strict read-only AI access boundary** (AI cannot mutate DB or execute payout).
  - *"If we remove the human reviewer to go autonomous, what changes?"* → Frontier reasoning model only on the ~7% exception subset (cost-effective tiered escalation!).

## Demo 5 — Sad Christmas (Sathurthu Saran) · Factory QC Video Inspector
- **What worked:** Grounding DINO + lightweight classifier on real factory footage, clicking flagged frames jumps directly to exact video timestamp, human-in-the-loop manager review.
- **What judges pushed back on (CRITICAL LESSON):**
  - **Overusing cloud AI where `if/else` suffices!** Peer/judge questioned: *"Why send bounding box coordinates to Amazon Nova cloud when deterministic `if/else` can check left vs right?"*
  - **Never claim future capabilities inside the live demo.** Be razor-honest about what works *today* vs roadmap (Paytm DukaanKavach already nails this — double down on it!).
  - **Hardware/demo reliability:** Keep the live demo fast, deterministic, and independent of slow cloud timeouts.
