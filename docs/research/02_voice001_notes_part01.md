# Lenskart Hackathon Recording — Notes (Part 01: 24:00–48:00)

**Source:** `/Users/akavinash/Downloads/Lenskart /Voice 001.m4a` (`voice001_part01.mp3`)

---

## LensNote Q&A (Engineering Depth Lessons)
- **Judge asked:** *"Are you using a plain vanilla model, or did you build a harness around it?"*
  - Winning answer: noise suppression + VAD + parallel specialist models (English vs Hinglish) + **back-trace verification** (5/5 extracted decisions traced to exact source lines so the LLM can't hallucinate!) + latency/footprint benchmarking (`INT8` quantization, model size discipline).
- **Direct Paytm Lesson:** Explicitly showcase the **AI Engine Harness** — PII scrubbing, cross-modal evidence corroboration, confidence-gated routing, and **back-traceable citations** (every hazard/claim decision links to exact photo region + voice phrase + IMD/grid alert!).

## Demo 3 — Nazar (Kirthivasan, Piramal Finance & Srijayan, ThoughtWorks) · Offline Food Vision Logger
- **What impressed judges:**
  - **Two-Stage Vision Pipeline:** Segmentation (FastSAM → count & isolate items) → Classification (MobileCLIP → per-item label + confidence score).
  - **Low-spec hardware proof:** Runs in <500ms on iPhone / works offline on 7-year-old 4 GB RAM Samsung A31 in airplane mode.
  - **Confidence-driven clarifying question:** When confidence is low (e.g., *Amritsari kulcha vs butter naan* / *oil or ghee*), **ask ONE follow-up question** and learn from the correction!
  - **Benchmarking table** comparing candidate models on latency vs accuracy.
- **What judges pushed back on (CRITICAL LESSONS FOR PAYTM):**
  1. **Wide ungrounded estimate ranges:** Judge flagged 50% swing (160–240 kcal). **In DukaanKavach:** always show **how evidence narrows the sum-insured/risk band** (baseline shop type → +photo count → +UPI turnover band → +1 clarifying question!).
  2. **Hidden variables not visible in a photo:** *"Cooking method/ghee isn't visible in a photo!"* → In insurance, **shop drainage height, wiring inside walls, fridge backup inverter** aren't visible in one photo → ask 1 targeted clarifying question!
  3. **Cross-user scaling / network effect:** Single-user corrections aren't enough — explain **anonymized cross-merchant pattern learning** (DPDP-scrubbed embeddings/hazard priors pooled across Bengaluru kiranas!).
  4. **Temporal context:** Judge explicitly asked *"Did you factor in **time**?"* → In DukaanKavach, factor in **time-of-event** (nighttime monsoon peak, festival eve restock, 4h scheduled feeder outage window)!

## Demo 4 — Day Zero (Srija, Microsoft & Sudarshan, Wells Fargo) · Invoice/Payment Verification *(intro)*
- **Winning fintech framing line (steal this spirit for Paytm!):**
  > *"Not blind agentic guessing with money — **LLM-aided extraction + deterministic calculation** for regulated financial decisions."*
  - Matches DukaanKavach's separation of **AI Engine** (vision/voice/trigger/claim extraction) vs **Deterministic Regulated Control Plane** (`compute_regulated_quote` + DPDP `403` consent gate + `PIBPL-DK-*` ledger).
