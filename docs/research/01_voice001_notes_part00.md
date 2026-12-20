# Lenskart Hackathon Recording — Notes (Part 00: 00:00–24:00)

**Source:** `/Users/akavinash/Downloads/Lenskart /Voice 001.m4a` (`voice001_part00.mp3`)  
**Context:** Finalist demos + live jury Q&A at a Lenskart AI Hackathon (Dec 19, 2026).  
**Top 5 Finalists Announced:** LensNote (Vipul, Sandeep, Rajat), Intent OS (Somrita), Day Zero (Srija & Sudarshan), Sad Christmas (Sathurthu Saran), Nazar (Srijayan & Keerthi).

---

## Demo 1 — Intent OS (Somrita) · Agentic Shopping & Multi-Tier AI Engine
- **What impressed judges:**
  - Multimodal input: voice (Hindi/Hinglish), text, or photo upload.
  - **Multi-Tier Inference Architecture:** Do NOT hit an LLM on every query.
    - **Tier 0:** Static deterministic rules / exact policy filters (zero LLM cost, <10ms).
    - **Tier 1:** Hybrid search (lexical + semantic vector, e.g., Qdrant — *"but red"* stays lexical, nuanced intent goes semantic).
    - **Tier 2:** Heavy reasoning LLM only on low-confidence / unseen phrasing.
  - **Heavy Indexing / Learning Time, Light Query Time:** Use LLM offline to build ontology, entity graph, and learned rules; keep live query path fast & cheap.
  - **Continuous Learning Loop:** When a novel vernacular phrase is resolved once by LLM, distill it into a reusable rule/mapping for next time (e.g., streaming pipeline / rule cache).
  - **Static Guard Policies + Injection Protection + Durable Human-in-the-Loop:** Hard policy checks block prompt-injection / manipulation; ambiguous actions pause in a durable approval queue.
  - **Built-in Red-Teaming & Evals:** Automated adversarial test suite attacking the agent before users do.
- **What judges pushed back on (CRITICAL LESSONS FOR PAYTM):**
  1. **Conversion vs. Discovery gap:** Judge asked *"How are you solving for conversion, not just discovery?"* Presenter had no answer — **major miss!**
  2. **Clarity between customer app vs. internal platform:** Judge was confused by mixing customer UI and dev/platform internals without clearly separating them.
  3. **Balancing exploration vs. direct Q&A:** Show how users stay grounded in the core workflow while interacting conversationally.

## Demo 2 — LensNote (Vipul, Sandeep, Rajat · Atomic Glass) · Offline Meeting Notes
- **What impressed judges:**
  - **Live realistic scripted role-play** with Hindi/English code-switching, exact dates, counts, and budgets.
  - **Structured extraction** instead of raw transcript wall: *Summary · Decisions · Action Items · Owners · Open Questions · Speaker Diarization*.
  - **Airplane-mode / offline reliability proof** (zero network dependency for core models).
- **What judges pushed back on:**
  - Judge wanted unmistakable clarity on the **real input device / distribution rail** (glasses mic vs phone mic) — always anchor clearly on Paytm's real rail (**Soundbox + Paytm for Business**).

---

## Direct Transfers to Paytm DukaanKavach
| Lenskart Insight | Concrete Paytm DukaanKavach Upgrade |
| :--- | :--- |
| Multi-tier Tier 0 → Tier 1 → Tier 2 | **Tier 0 Deterministic Rules + Cached Hazard Ontology → Tier 1 Lexical/Keyword Peril Matcher → Tier 2 Vision/LLM** (with latency, tier badge, & cost saved shown live!) |
| Continuous learning of vernacular phrases | Auto-distill vernacular claim/voice notes into structured peril mappings + deterministic confidence log |
| Guard policies + Red-Teaming | **Built-in Adversarial Red-Team / Prompt-Injection & Claim-Fraud Test Suite** (live endpoint + UI panel + pytest tests!) |
| Durable Human-in-the-Loop | Clear `AUTO_ELIGIBLE_FASTTRACK` vs `SURVEYOR_VIDEO_VERIFY` vs `BLOCKED_POLICY_GUARD` routing with confidence score |
| **Solve Conversion explicitly** | Show **Conversion Mechanics Panel**: lump-sum ₹4,368 vs ₹14/active day, 1-tap UPI settlement consent, Soundbox vernacular trust, & counterfactual *"Without AI vs With AI Engine"* |
| Avoid dual-UI confusion | Keep **Merchant Flow** unmistakably primary and label the right panel clearly as **Live AI Engine Inspector (Judge View)** |
