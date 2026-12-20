# Q&A Playbook for Shortlisting & Final Jury (`v2.2.0`)

Written in plain **AI Product Manager** language: lead with the customer and business decision, bring in technical detail only when a judge asks for it.

---

## 1. "Is this just a wrapper around an LLM? What breaks if you remove AI?"
- **Short answer:** Take out AI and the merchant is back to a 40-field English inventory form (~30 minutes), flat guesswork pricing, and slow manual claim reviews (7–14 days).
- **Why it is thoughtfully designed:** We intentionally do *not* throw AI at every step. Plain business rules handle clear 2.5x restock spikes, weather triggers, notification limits (max 2 nudges/30 days), consent checks, regulated pricing math, duplicate-photo checks, and the ₹25,000 instant-claim cap. AI only runs where unstructured inputs require judgment: reading shop photos, asking one focused follow-up question, translating vernacular voice notes, and speaking natural local audio.

## 2. "How do you drive actual conversion, not just awareness?"
We address the three reasons shopkeepers walk away:
1. **Cash flow:** ₹14 on active UPI trading days (>₹500 turnover) instead of ₹4,368 upfront.
2. **Effort:** One shop photo plus optional voice note instead of 40 English SKU fields.
3. **Trust & language:** Prompted only when risk actually spikes, with the top 3 exclusions read aloud in 6 regional languages via local on-device Soundbox voice.

## 3. "How do you handle fraud, fake payouts, and prompt manipulation?"
- Click **Run Safety Checks (6/6)** live in the demo (`GET /api/eval-redteam`).
- Suspicious instructions in English or Hinglish are stopped before reaching any AI model.
- Reused damage photos are caught automatically and routed to manual review.
- Even if a model misestimates loss, business rules cap instant micro-claims at ₹25,000 and route larger amounts to video survey.
- Phone numbers, Aadhaar, PAN, and UPI IDs are masked before any external AI call.

## 4. "What about risks a single photo can't see?"
The app asks **one quick follow-up question** based on shop type:
- *Pharmacy:* Does the medicine fridge have at least 4 hours of inverter backup?
- *Kirana:* Are bottom stock sacks raised at least 6 inches off the floor?
- *Electronics:* Do you have dual-lock shutters, CCTV, and an MCB/ELCB breaker?

## 5. "Why local voice models instead of paying for cloud TTS?"
- On our `v2.2.0` build, all 6 languages run **locally on a laptop** (~490 MB total, no cloud voice bill): **Kokoro-82M** for English and Hindi, and **Piper Indic ONNX** for Kannada, Tamil, Telugu, and Marathi.
- Kannada, Tamil, Telugu, and Marathi generate in ~0.3–0.5 seconds. Hindi and English run in ~2–3 seconds with natural prosody. Cloud TTS (Gemini → Mistral) acts purely as a backup.

## 6. "What works live today vs. what needs Paytm production?"
- **Live today:** Interactive mobile flow, photo-based quoting, pre-submit claim checks, local 6-language Soundbox voice with Play/Pause/Resume, consent gating, PII masking, duplicate-photo checks, Mistral ↔ Gemini failover, 6/6 safety checks, and **16/16 passing tests**.
- **Simulated for hackathon:** Preset UPI restock feeds, weather/outage advisories, daily deduction ledger, and insurer bind APIs (production connects live Paytm settlement rails and 1–2 GI partners via PIBPL).

## 7. Quick Demo Commands
```bash
cd /Users/akavinash/agy/PayTM/repo
.venv/bin/pytest -v          # 16 passed
PORT=47319 .venv/bin/python app.py
```
