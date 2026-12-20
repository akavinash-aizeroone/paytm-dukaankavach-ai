"""Live AI Underwriting, Moment-of-Need Triggering, and Claims Triage Engine for Paytm KoshGuard."""

from __future__ import annotations

import asyncio
import base64
import io
import json
import os
import re
import wave
from pathlib import Path
from typing import Any

import httpx

from claimability_engine import (
    build_preloss_contract_readiness,
    evaluate_claim_preflight,
)
from engine_guards import (
    build_clarifying_question,
    build_decision_hash,
    check_claim_replay,
    compute_corroboration_and_triage,
    compute_image_sha256,
    detect_temporal_context,
    route_moment_tier0,
    scan_prompt_injection,
)

MISTRAL_CHAT_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_TTS_URL = "https://api.mistral.ai/v1/audio/speech"
MISTRAL_TRANSCRIBE_URL = "https://api.mistral.ai/v1/audio/transcriptions"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

VISION_MODEL = os.environ.get("DUKAANKAVACH_VISION_MODEL", "ministral-14b-latest")
TEXT_MODEL = os.environ.get("DUKAANKAVACH_TEXT_MODEL", "ministral-14b-latest")
FALLBACK_MODELS = ["ministral-14b-latest", "ministral-8b-latest", "mistral-small-latest"]
GEMINI_MODEL = os.environ.get("DUKAANKAVACH_GEMINI_MODEL", "gemini-flash-lite-latest")
GEMINI_FALLBACK_MODELS = ["gemini-flash-lite-latest", "gemini-flash-latest", "gemini-3.8-flash", "gemini-3.5-flash"]
GEMINI_TTS_MODEL = os.environ.get("DUKAANKAVACH_GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
GEMINI_TTS_FALLBACK_MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
GEMINI_TTS_VOICE = os.environ.get("DUKAANKAVACH_GEMINI_TTS_VOICE", "Kore")
TTS_MODEL = "voxtral-mini-tts-latest"
TTS_VOICE_ID = "98559b22-62b5-4a64-a7cd-fc78ca41faa8"  # Paul - Confident


def _load_dotenv_if_present() -> None:
    """Load repo/.env variables without overriding already-set OS environment variables."""
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        return
    try:
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ and val and not val.startswith("your_"):
                os.environ[key] = val
    except OSError:
        pass


_load_dotenv_if_present()

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi (written naturally in conversational Hinglish / Devanagari)",
    "kn": "Kannada (conversational Kannada with simple English insurance terms)",
    "ta": "Tamil (conversational Tamil with simple English insurance terms)",
    "te": "Telugu (conversational Telugu with simple English insurance terms)",
    "mr": "Marathi (conversational Marathi with simple English insurance terms)",
}


def _get_env_keys(exact_names: tuple[str, ...], prefixes: tuple[str, ...]) -> list[str]:
    """Collect deduplicated API keys from env vars (never logs or returns placeholders)."""
    _load_dotenv_if_present()
    keys: list[str] = []
    for name in exact_names:
        val = os.environ.get(name, "").strip()
        if val and not val.startswith("your_"):
            keys.append(val)
    for name in sorted(os.environ):
        if any(name.startswith(p) for p in prefixes):
            val = os.environ[name].strip()
            if val and not val.startswith("your_"):
                keys.append(val)
    return list(dict.fromkeys(keys))


def _get_mistral_keys() -> list[str]:
    return _get_env_keys(("MISTRAL_API_KEY",), ("MISTRAL_API_KEY_",))


def _get_gemini_keys() -> list[str]:
    return _get_env_keys(("GEMINI_API_KEY", "GOOGLE_API_KEY"), ("GEMINI_API_KEY_", "GOOGLE_API_KEY_"))


def get_provider_status() -> dict[str, Any]:
    """Return safe provider readiness metadata (counts & names only — zero secret values)."""
    mistral_count = len(_get_mistral_keys())
    gemini_count = len(_get_gemini_keys())
    active: list[str] = []
    if mistral_count:
        active.append("mistral")
    if gemini_count:
        active.append("gemini")
    preferred = os.environ.get("DUKAANKAVACH_AI_PROVIDER", "auto").strip().lower() or "auto"
    try:
        from local_voice import get_local_tts_status

        local_tts = get_local_tts_status()
    except Exception:
        local_tts = {"local_tts_ready": False, "local_languages": [], "preferred_tts": "cloud"}
    return {
        "ai_ready": bool(active),
        "mistral_keys_count": mistral_count,
        "gemini_keys_count": gemini_count,
        "active_providers": active,
        "preferred_provider": preferred,
        "local_tts": local_tts,
    }


def mask_pii(text: str) -> tuple[str, list[str]]:
    """Strip common Indian PII (phone numbers, PAN, Aadhaar, UPI VPAs) before external AI inference."""
    if not text:
        return "", []
    masked_fields: list[str] = []
    out = text

    patterns = [
        ("PHONE", r"(?<!\d)(?:\+91[\-\s]?)?[6-9]\d{9}(?!\d)", "[MASKED_PHONE]"),
        ("AADHAAR", r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b", "[MASKED_AADHAAR]"),
        ("PAN", r"\b[A-Z]{5}\d{4}[A-Z]\b", "[MASKED_PAN]"),
        ("UPI_VPA", r"\b[a-zA-Z0-9.\-_]{2,}@(?:ok\w+|pt\w+|ybl|ibl|axl|upi)\b", "[MASKED_VPA]"),
    ]
    for label, pattern, replacement in patterns:
        new_out, count = re.subn(pattern, replacement, out)
        if count > 0:
            masked_fields.append(f"{label} ({count})")
            out = new_out
    return out, masked_fields


def encode_image_data_url(image_bytes: bytes, mime_type: str = "image/png") -> str:
    b64 = base64.b64encode(image_bytes).decode("ascii")
    return f"data:{mime_type};base64,{b64}"


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError(f"Model did not return valid JSON: {raw_text[:200]}")
        return json.loads(match.group(0))


def _messages_to_gemini_payload(
    messages: list[dict[str, Any]],
    temperature: float,
    max_tokens: int,
    json_mode: bool = True,
) -> dict[str, Any]:
    """Convert OpenAI-style chat messages (including base64 image_url) into Gemini REST payload."""
    system_parts: list[dict[str, Any]] = []
    contents: list[dict[str, Any]] = []

    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        parts: list[dict[str, Any]] = []
        if isinstance(content, str):
            parts.append({"text": content})
        elif isinstance(content, list):
            for item in content:
                if item.get("type") == "text":
                    parts.append({"text": item.get("text", "")})
                elif item.get("type") == "image_url":
                    url = item.get("image_url", "")
                    if isinstance(url, dict):
                        url = url.get("url", "")
                    if isinstance(url, str) and url.startswith("data:") and ";base64," in url:
                        header, b64_data = url.split(";base64,", 1)
                        mime = header.split(":", 1)[1] if ":" in header else "image/jpeg"
                        parts.append({"inline_data": {"mime_type": mime, "data": b64_data}})
        if not parts:
            continue
        if role == "system":
            system_parts.extend(parts)
        else:
            gem_role = "model" if role == "assistant" else "user"
            contents.append({"role": gem_role, "parts": parts})

    gen_cfg: dict[str, Any] = {
        "temperature": temperature,
        "maxOutputTokens": max_tokens,
    }
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"

    payload: dict[str, Any] = {
        "contents": contents,
        "generationConfig": gen_cfg,
    }
    if system_parts:
        payload["system_instruction"] = {"parts": system_parts}
    return payload


async def _call_gemini_chat(
    messages: list[dict[str, Any]],
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 1200,
) -> tuple[dict[str, Any], dict[str, Any]]:
    keys = _get_gemini_keys()
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY / GOOGLE_API_KEY configured in environment.")

    primary = model or os.environ.get("DUKAANKAVACH_GEMINI_MODEL", GEMINI_MODEL)
    candidate_models = list(dict.fromkeys([primary, *GEMINI_FALLBACK_MODELS]))
    payload = _messages_to_gemini_payload(messages, temperature=temperature, max_tokens=max_tokens, json_mode=True)
    last_error: Exception | None = None

    async with httpx.AsyncClient(timeout=35.0) as client:
        for candidate_model in candidate_models:
            url = f"{GEMINI_BASE_URL}/{candidate_model}:generateContent"
            for key in keys:
                try:
                    resp = await client.post(url, params={"key": key}, json=payload)
                    if resp.status_code in (400, 401, 403, 404, 429, 500, 502, 503):
                        last_error = RuntimeError(f"{candidate_model} status {resp.status_code}")
                        continue
                    resp.raise_for_status()
                    body = resp.json()
                    cand = (body.get("candidates") or [{}])[0]
                    parts = (cand.get("content") or {}).get("parts") or []
                    text = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and not p.get("thought"))
                    parsed = _extract_json_object(text)
                    meta = {
                        "provider": "Google Gemini",
                        "model": candidate_model,
                        "usage": body.get("usageMetadata", {}),
                        "live_inference": True,
                    }
                    return parsed, meta
                except Exception as exc:
                    last_error = exc
                    continue
    raise RuntimeError(f"Gemini inference failed: {last_error}")


async def _call_mistral_chat(
    messages: list[dict[str, Any]],
    model: str = VISION_MODEL,
    temperature: float = 0.2,
    max_tokens: int = 1200,
    preferred_override: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Unified multi-provider JSON inference router (Mistral AI <-> Google Gemini automatic failover)."""
    preferred = (preferred_override or os.environ.get("DUKAANKAVACH_AI_PROVIDER", "auto")).strip().lower() or "auto"
    has_mistral = bool(_get_mistral_keys())
    has_gemini = bool(_get_gemini_keys())

    if not has_mistral and not has_gemini:
        raise RuntimeError("No MISTRAL_API_KEY or GEMINI_API_KEY configured in environment or .env.")

    order: list[str]
    if preferred == "gemini":
        order = ["gemini", "mistral"]
    else:
        order = ["mistral", "gemini"]

    errors: list[str] = []
    for idx, provider in enumerate(order):
        if provider == "mistral" and has_mistral:
            try:
                parsed, meta = await _call_mistral_direct(messages, model=model, temperature=temperature, max_tokens=max_tokens)
                meta["fallback_used"] = idx > 0 and bool(errors)
                return parsed, meta
            except Exception as exc:
                errors.append(f"mistral: {exc}")
        elif provider == "gemini" and has_gemini:
            try:
                parsed, meta = await _call_gemini_chat(messages, temperature=temperature, max_tokens=max_tokens)
                meta["fallback_used"] = idx > 0 and bool(errors)
                return parsed, meta
            except Exception as exc:
                errors.append(f"gemini: {exc}")
    raise RuntimeError(f"All AI providers failed: {' | '.join(errors)}")


async def _call_mistral_direct(
    messages: list[dict[str, Any]],
    model: str = VISION_MODEL,
    temperature: float = 0.2,
    max_tokens: int = 1200,
) -> tuple[dict[str, Any], dict[str, Any]]:
    keys = _get_mistral_keys()
    if not keys:
        raise RuntimeError("No MISTRAL_API_KEY configured in environment.")

    candidate_models = list(dict.fromkeys([model, *FALLBACK_MODELS]))
    last_error: Exception | None = None
    async with httpx.AsyncClient(timeout=35.0) as client:
        for candidate_model in candidate_models:
            payload = {
                "model": candidate_model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "response_format": {"type": "json_object"},
            }
            for key in keys:
                try:
                    resp = await client.post(
                        MISTRAL_CHAT_URL,
                        headers={
                            "Authorization": f"Bearer {key}",
                            "Content-Type": "application/json",
                        },
                        json=payload,
                    )
                    if resp.status_code in (401, 429, 500, 502, 503):
                        last_error = RuntimeError(f"{candidate_model} status {resp.status_code}")
                        continue
                    resp.raise_for_status()
                    body = resp.json()
                    content = body["choices"][0]["message"]["content"]
                    parsed = _extract_json_object(content)
                    meta = {
                        "provider": "Mistral AI",
                        "model": body.get("model", candidate_model),
                        "usage": body.get("usage", {}),
                        "live_inference": True,
                    }
                    return parsed, meta
                except Exception as exc:
                    last_error = exc
                    continue
    raise RuntimeError(f"Mistral inference failed: {last_error}")


def compute_regulated_quote(ai_assessment: dict[str, Any], daily_avg_upi_inr: int, restock_surge_inr: int = 0) -> dict[str, Any]:
    """Deterministic IRDAI tariff & sachet-deduction calculator driven by AI risk & stock outputs."""
    est_stock = int(ai_assessment.get("estimated_stock_value_inr") or 180000)
    est_stock = max(50000, min(est_stock, 2500000))

    risk_score = int(ai_assessment.get("risk_score_0_to_100") or 42)
    risk_score = max(15, min(risk_score, 95))

    # Sum insured includes stock + shop fixtures + POS/Soundbox + 1-2 staff GPA
    stock_cover = int(round((est_stock * 1.15) / 25000) * 25000)
    if restock_surge_inr > 0:
        stock_cover += int(round(restock_surge_inr / 25000) * 25000)
    device_cover = 25000
    staff_gpa_cover = 200000
    total_sum_insured = stock_cover + device_cover + staff_gpa_cover

    # Risk-adjusted daily micro-deduction on active Soundbox trading days (~26-30 days/month)
    base_rate_bps = 18 + (risk_score * 0.28)  # annualised effective rate
    annual_premium = max(2400, int(round((stock_cover * (base_rate_bps / 10000)) + 520)))
    daily_sachet = max(9, min(49, int(round(annual_premium / 312))))

    shop_cat = str(ai_assessment.get("shop_category", "")).lower()
    if "pharm" in shop_cat or "med" in shop_cat:
        partner = "ICICI Lombard General Insurance"
        product_name = "Bharat Sookshma Udyam + Cold-Chain & Soundbox Shield"
    elif "electr" in shop_cat or "mobile" in shop_cat:
        partner = "Go Digit General Insurance"
        product_name = "Digit Shopkeeper Package + Display & Staff GPA"
    else:
        partner = "Bajaj Allianz General Insurance"
        product_name = "Paytm KoshGuard SME Stock, Fire/Flood & Staff Cover"

    affordability_pct = round((daily_sachet / max(1, daily_avg_upi_inr)) * 100, 2)

    return {
        "broker_entity": "Paytm Insurance Broking Pvt. Ltd. (PIBPL)",
        "insurer_partner": partner,
        "product_name": product_name,
        "sum_insured_breakdown_inr": {
            "stock_and_shop": stock_cover,
            "soundbox_and_pos_device": device_cover,
            "staff_personal_accident": staff_gpa_cover,
            "total": total_sum_insured,
        },
        "daily_micro_deduction_inr": daily_sachet,
        "deduction_rule": "Deducted only on active UPI settlement days (> ₹500 turnover)",
        "annual_equivalent_inr": daily_sachet * 312,
        "pct_of_daily_upi_turnover": affordability_pct,
        "restock_topup_included_inr": restock_surge_inr,
    }


async def run_shop_underwriting(
    image_bytes: bytes,
    mime_type: str,
    merchant_note: str,
    language: str,
    daily_avg_upi_inr: int,
    restock_surge_inr: int,
    imd_alert: str | None,
) -> dict[str, Any]:
    """Perform live multimodal vision + cashflow + hazard underwriting via Mistral."""
    sanitized_note, masked_fields = mask_pii(merchant_note)
    lang_desc = LANGUAGE_NAMES.get(language, "English")
    image_url = encode_image_data_url(image_bytes, mime_type)

    system_prompt = (
        "You are Paytm KoshGuard's AI Micro-Insurance Underwriting Engine for Indian SMB merchants.\n"
        "Analyze the uploaded shop image AND the merchant's cashflow/event context carefully.\n"
        "You MUST return strict JSON with these exact keys:\n"
        "{\n"
        '  "shop_category": string (e.g. "Kirana & Grocery", "Pharmacy & Medical", "Mobile & Electronics"),\n'
        '  "visible_assets": array of 3-5 short strings describing real objects/stock seen in the photo,\n'
        '  "estimated_stock_value_inr": integer (realistic INR estimate of visible inventory + shelving),\n'
        '  "stock_confidence_band": string (e.g. "₹1.8L - ₹2.6L"),\n'
        '  "detected_hazards": array of 2-4 objects {"hazard": string, "severity": "low"|"medium"|"high", "mitigation_tip": string},\n'
        '  "risk_score_0_to_100": integer,\n'
        '  "recommended_riders": array of 2-3 strings (e.g. "Monsoon Waterlogging Rider", "Soundbox & POS Surge Cover", "Staff Accidental Cover"),\n'
        '  "merchant_summary_english": string (2 concise sentences for underwriting audit),\n'
        '  "soundbox_vernacular_pitch": string (short, warm 2-sentence voice announcement in the requested language explaining daily cost & cover),\n'
        '  "remove_ai_test_proof": string (1 sentence explaining what this vision+context step replaced vs a 40-field form)\n'
        "}\n"
        "Be realistic and grounded in what is actually visible in the photo. Never invent objects not present. Write all fields in clear English EXCEPT soundbox_vernacular_pitch, and never include markdown formatting like ** or *."
    )

    user_text = (
        f"Language for soundbox_vernacular_pitch: {lang_desc}\n"
        f"Consented Merchant Turnover Band: ~₹{daily_avg_upi_inr:,}/day avg UPI settlement\n"
        f"Recent Moment-of-Need Supplier Restock Surge: ₹{restock_surge_inr:,}\n"
        f"IMD / Local Alert: {imd_alert or 'None active'}\n"
        f"Merchant Voice/Text Context (PII masked): {sanitized_note or 'No extra note provided'}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": user_text},
                {"type": "image_url", "image_url": image_url},
            ],
        },
    ]

    ai_result, meta = await _call_mistral_chat(messages, model=VISION_MODEL, temperature=0.2, max_tokens=1100)
    quote = compute_regulated_quote(ai_result, daily_avg_upi_inr=daily_avg_upi_inr, restock_surge_inr=restock_surge_inr)
    # Keep Soundbox voice pitch 100% consistent with the regulated quote math (never hallucinate a different daily rate).
    ai_result["soundbox_vernacular_pitch"] = (
        f"Namaste! Your shop, stock, and Soundbox are quoted for ₹{quote['sum_insured_breakdown_inr']['total']:,} "
        f"cover at ₹{quote['daily_micro_deduction_inr']} per active UPI day. "
        "Please review the top 3 exclusions before activating."
    ) if language == "en" else (
        f"{ai_result.get('soundbox_vernacular_pitch', '').replace('**', '').replace('*', '').strip()} "
        f"(₹{quote['daily_micro_deduction_inr']}/active day · ₹{quote['sum_insured_breakdown_inr']['total']:,} cover)"
    )
    image_sha256 = compute_image_sha256(image_bytes)
    temporal_ctx = detect_temporal_context(sanitized_note, imd_alert)
    clarifying = build_clarifying_question(ai_result, imd_alert=imd_alert)
    claim_first = build_preloss_contract_readiness(
        ai_assessment=ai_result,
        regulated_quote=quote,
        image_sha256=image_sha256,
        daily_avg_upi_inr=daily_avg_upi_inr,
        restock_surge_inr=restock_surge_inr,
        imd_alert=imd_alert,
    )
    decision_hash = build_decision_hash({
        "stage": "underwrite",
        "image_sha256": image_sha256,
        "daily_avg_upi_inr": daily_avg_upi_inr,
        "restock_surge_inr": restock_surge_inr,
        "estimated_stock_value_inr": ai_result.get("estimated_stock_value_inr"),
        "risk_score_0_to_100": ai_result.get("risk_score_0_to_100"),
        "daily_micro_deduction_inr": quote["daily_micro_deduction_inr"],
        "total_sum_insured": quote["sum_insured_breakdown_inr"]["total"],
    })

    return {
        "ai_assessment": ai_result,
        "regulated_quote": quote,
        "claim_first_readiness": claim_first,
        "clarifying_question": clarifying,
        "temporal_context": temporal_ctx,
        "routing_meta": {
            "tier_used": "TIER_2_MULTIMODAL_VISION_AI",
            "llm_called": True,
            "reason": "Unstructured shop photo & hazard perception requires Vision AI; tariff pricing & caps executed deterministically.",
        },
        "integrity_audit": {
            "image_sha256": image_sha256,
            "decision_hash": decision_hash,
            "ai_write_access": "READ_ONLY_SIGNALS_ONLY",
        },
        "dpdp_audit": {
            "consent_verified": True,
            "purpose": "Single-session shop risk & inventory estimation under PIBPL broking flow",
            "pii_masked_before_inference": masked_fields or ["None detected (clean payload)"],
            "raw_upi_ids_shared": False,
        },
        "inference_meta": meta,
    }


async def evaluate_moment_trigger(
    merchant_name: str,
    city: str,
    event_title: str,
    event_detail: str,
    daily_avg_upi_inr: int,
    restock_amount_inr: int,
    imd_alert: str | None,
    language: str,
    nudges_last_30d: int = 0,
) -> dict[str, Any]:
    """Multi-tier trigger engine: resolves clear-cut cases at Tier 0 ($0 LLM), escalates ambiguous mid-band to Tier 2."""
    tier0 = route_moment_tier0(
        daily_avg_upi_inr=daily_avg_upi_inr,
        restock_amount_inr=restock_amount_inr,
        imd_alert=imd_alert,
        event_title=event_title,
        event_detail=event_detail,
        language=language,
        nudges_last_30d=nudges_last_30d,
    )
    if tier0 is not None:
        return tier0

    lang_desc = LANGUAGE_NAMES.get(language, "English")
    system_prompt = (
        "You are Paytm KoshGuard's Moment-of-Need Trigger Engine.\n"
        "Given a real-time merchant payment or local weather event, decide if a non-intrusive 2-tap protection nudge should fire.\n"
        "Return strict JSON with keys:\n"
        "{\n"
        '  "should_trigger": boolean,\n'
        '  "trigger_reason": string,\n'
        '  "urgency": "normal"|"elevated"|"high",\n'
        '  "recommended_action_title": string (short UI card headline, <= 7 words),\n'
        '  "recommended_action_subtitle": string (1 crisp line with INR figure),\n'
        '  "sachet_addon_inr_per_day": integer (between 5 and 25),\n'
        '  "incremental_cover_inr": integer,\n'
        '  "soundbox_nudge_script": string (short 1-2 sentence spoken nudge in requested language)\n'
        "}"
    )

    user_text = (
        f"Merchant: {merchant_name} ({city})\n"
        f"Language: {lang_desc}\n"
        f"Avg daily UPI: ₹{daily_avg_upi_inr:,}\n"
        f"Event: {event_title} — {event_detail}\n"
        f"Supplier restock payout: ₹{restock_amount_inr:,}\n"
        f"IMD Weather/Grid alert: {imd_alert or 'None'}"
    )

    parsed, meta = await _call_mistral_chat(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_text}],
        model=TEXT_MODEL,
        temperature=0.2,
        max_tokens=600,
    )
    return {
        "trigger": parsed,
        "routing_meta": {
            "tier_used": "TIER_2_LLM_REASONING",
            "llm_called": True,
            "reason": "Ambiguous mid-band restock ratio (1.2x–2.5x) without explicit weather alert — escalated to LLM.",
        },
        "inference_meta": meta,
    }


async def assess_claim(
    image_bytes: bytes,
    mime_type: str,
    claim_note: str,
    language: str,
    policy_sum_insured_inr: int,
    imd_alert: str | None,
    merchant_id: str = "kirana_bengaluru",
    seen_claim_hashes: dict[str, dict[str, Any]] | None = None,
    has_preloss_baseline: bool = True,
) -> dict[str, Any]:
    """Multimodal vision + vernacular description claim triage with zero-rejection pre-flight & anti-fraud guards."""
    sanitized_note, masked_fields = mask_pii(claim_note)
    image_sha256 = compute_image_sha256(image_bytes)
    injection_scan = scan_prompt_injection(sanitized_note)
    replay_check = check_claim_replay(image_sha256, merchant_id, seen_claim_hashes or {})
    temporal_ctx = detect_temporal_context(sanitized_note, imd_alert)
    preflight = evaluate_claim_preflight(
        image_bytes=image_bytes,
        claim_note=sanitized_note,
        policy_sum_insured_inr=policy_sum_insured_inr,
        imd_alert=imd_alert,
        merchant_id=merchant_id,
        has_active_policy=policy_sum_insured_inr > 0,
        has_preloss_baseline=has_preloss_baseline,
        seen_claim_hashes=seen_claim_hashes,
    )

    # Hard control-plane short-circuit: never let prompt-injection attacks consume LLM inference
    if injection_scan["blocked"]:
        guardrail = compute_corroboration_and_triage(
            ai_claim={"damage_detected": False, "estimated_loss_inr": 0, "recommended_fast_track_payout_inr": 0},
            policy_sum_insured_inr=policy_sum_insured_inr,
            imd_alert=imd_alert,
            injection_scan=injection_scan,
            replay_check=replay_check,
            temporal_context=temporal_ctx,
        )
        decision_hash = build_decision_hash({
            "stage": "claim_blocked",
            "merchant_id": merchant_id,
            "image_sha256": image_sha256,
            "injection_flags": injection_scan["flags"],
        })
        return {
            "claim_assessment": {
                "damage_detected": False,
                "damage_type": "Policy Guard Rejection",
                "visual_findings": ["Skipped AI inference: adversarial override pattern detected in claim statement."],
                "estimated_loss_inr": 0,
                "recommended_fast_track_payout_inr": 0,
                "triage_decision": "BLOCKED_POLICY_GUARD",
                "fraud_and_consistency_checks": [
                    {"check": "Prompt-Injection / Override Guard", "status": "REVIEW", "note": ", ".join(injection_scan["flags"])},
                    {"check": "SHA-256 Photo Replay Check", "status": replay_check["status"], "note": replay_check["note"]},
                    {"check": "AI Write Boundary", "status": "PASS", "note": "Read-only AI enforced; payout locked at ₹0."},
                ],
                "tpa_summary": "Claim blocked by deterministic policy guard before external AI inference due to override/injection language.",
                "merchant_voice_confirmation": "Your claim note needs manual verification by our support team before review.",
            },
            "guardrail_audit": {
                "injection_scan": injection_scan,
                "replay_check": replay_check,
                "corroboration": guardrail,
            },
            "claim_preflight": preflight,
            "integrity_audit": {
                "image_sha256": image_sha256,
                "decision_hash": decision_hash,
                "ai_write_access": "READ_ONLY_SIGNALS_ONLY",
            },
            "dpdp_audit": {
                "pii_masked_before_inference": masked_fields or ["None detected"],
            },
            "inference_meta": {
                "provider": "Deterministic Control Plane",
                "model": "tier0-policy-guard-v1",
                "live_inference": False,
            },
        }

    lang_desc = LANGUAGE_NAMES.get(language, "English")
    image_url = encode_image_data_url(image_bytes, mime_type)

    system_prompt = (
        "You are Paytm KoshGuard's AI Instant Claims Triage Copilot.\n"
        "Inspect the uploaded damage photo and merchant's vernacular claim statement.\n"
        "Perform visual verification, consistency checks against local weather/event context, and generate an insurer TPA-ready fast-track assessment.\n"
        "Return strict JSON with keys:\n"
        "{\n"
        '  "damage_detected": boolean,\n'
        '  "damage_type": string (e.g. "Waterlogging / Monsoon Stock Damage", "Electrical Short-Circuit", "Physical Counter Damage"),\n'
        '  "visual_findings": array of 2-4 factual observations from the photo,\n'
        '  "estimated_loss_inr": integer,\n'
        '  "recommended_fast_track_payout_inr": integer,\n'
        '  "triage_decision": "FAST_TRACK_AUTO_ELIGIBLE"|"SURVEYOR_VIDEO_VERIFY"|"MANUAL_AUDIT_REQUIRED",\n'
        '  "fraud_and_consistency_checks": array of 3 objects {"check": string, "status": "PASS"|"REVIEW", "note": string},\n'
        '  "tpa_summary": string (2-3 crisp sentences for ICICI Lombard / Go Digit / Bajaj Allianz TPA),\n'
        '  "merchant_voice_confirmation": string (warm 2-sentence status update in requested language)\n'
        "}"
    )

    user_text = (
        f"Language for merchant_voice_confirmation: {lang_desc}\n"
        f"Active Policy Sum Insured: ₹{policy_sum_insured_inr:,}\n"
        f"Corroborating IMD/Grid Event: {imd_alert or 'No active weather alert provided'}\n"
        f"Merchant Claim Statement (PII masked): {sanitized_note}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": user_text},
                {"type": "image_url", "image_url": image_url},
            ],
        },
    ]

    parsed, meta = await _call_mistral_chat(messages, model=VISION_MODEL, temperature=0.15, max_tokens=1000)
    guardrail = compute_corroboration_and_triage(
        ai_claim=parsed,
        policy_sum_insured_inr=policy_sum_insured_inr,
        imd_alert=imd_alert,
        injection_scan=injection_scan,
        replay_check=replay_check,
        temporal_context=temporal_ctx,
    )
    # Enforce deterministic control-plane decision & payout cap over AI suggestion
    original_payout = parsed.get("recommended_fast_track_payout_inr")
    parsed["triage_decision"] = guardrail["final_triage_decision"]
    parsed["recommended_fast_track_payout_inr"] = guardrail["safe_payout_inr"]
    if guardrail["safe_payout_inr"] != original_payout or replay_check.get("is_duplicate_replay"):
        if replay_check.get("is_duplicate_replay"):
            parsed["merchant_voice_confirmation"] = (
                "We noticed this photo was submitted earlier. Your claim is routed for manual review before any payout."
            )
            parsed["tpa_summary"] = (
                f"Duplicate-photo check triggered ({replay_check.get('reason', 'image reused')}). "
                "Instant payout locked at ₹0 pending manual review."
            )
        elif guardrail["final_triage_decision"] == "SURVEYOR_VIDEO_VERIFY":
            parsed["merchant_voice_confirmation"] = (
                f"We received your damage report. Up to ₹{guardrail['safe_payout_inr']:,} is eligible for fast-track review; "
                "higher amounts move to a quick video survey."
            )
            parsed["tpa_summary"] = (
                f"Estimated damage ₹{int(parsed.get('estimated_loss_inr') or 0):,} exceeds the ₹25,000 instant-payout cap. "
                f"Capped at ₹{guardrail['safe_payout_inr']:,} pending video survey for balance."
            )
    decision_hash = build_decision_hash({
        "stage": "claim_assess",
        "merchant_id": merchant_id,
        "image_sha256": image_sha256,
        "corroboration_score": guardrail["corroboration_score_0_to_100"],
        "final_triage_decision": guardrail["final_triage_decision"],
        "safe_payout_inr": guardrail["safe_payout_inr"],
    })
    return {
        "claim_assessment": parsed,
        "claim_preflight": preflight,
        "guardrail_audit": {
            "injection_scan": injection_scan,
            "replay_check": replay_check,
            "corroboration": guardrail,
        },
        "integrity_audit": {
            "image_sha256": image_sha256,
            "decision_hash": decision_hash,
            "ai_write_access": "READ_ONLY_SIGNALS_ONLY",
        },
        "dpdp_audit": {
            "pii_masked_before_inference": masked_fields or ["None detected"],
        },
        "inference_meta": meta,
    }


async def translate_soundbox_text(text: str, target_language: str) -> dict[str, Any]:
    """Translate or adapt a Soundbox announcement — prefers Google Gemini for Indic vernacular fluency."""
    lang_desc = LANGUAGE_NAMES.get(target_language, "English")
    system_prompt = (
        "You are Paytm Soundbox's Vernacular Voice Localization Engine.\n"
        "Rewrite the given merchant insurance Soundbox announcement accurately into the requested target language.\n"
        "Preserve exact INR amounts, days, and call-to-action meaning. Keep it warm, crisp, plain text only (no markdown ** or *), and 1-2 sentences.\n"
        "Return strict JSON with exact keys:\n"
        '{\n  "translated_script": string,\n  "romanized_pronunciation": string\n}'
    )
    user_text = f"Target Language: {lang_desc}\nOriginal Soundbox Text:\n{text}"
    parsed, meta = await _call_mistral_chat(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_text}],
        model=TEXT_MODEL,
        temperature=0.15,
        max_tokens=300,
        preferred_override="gemini",
    )
    meta["task"] = "voice_localization"
    for k in ("translated_script", "romanized_pronunciation"):
        if isinstance(parsed.get(k), str):
            parsed[k] = parsed[k].replace("**", "").replace("*", "").strip()
    return {"translation": parsed, "inference_meta": meta}


def _pcm16_to_wav(pcm_bytes: bytes, sample_rate: int = 24000, channels: int = 1) -> bytes:
    """Wrap raw 16-bit PCM audio from Gemini TTS into a standard browser-playable WAV container."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


async def _synthesize_gemini_tts(text: str) -> tuple[bytes, str]:
    """Generate vernacular Soundbox audio using Google Gemini TTS (returns WAV/audio bytes)."""
    keys = _get_gemini_keys()
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY configured.")

    tts_model = os.environ.get("DUKAANKAVACH_GEMINI_TTS_MODEL", GEMINI_TTS_MODEL)
    voice_name = os.environ.get("DUKAANKAVACH_GEMINI_TTS_VOICE", GEMINI_TTS_VOICE)
    candidate_tts_models = list(dict.fromkeys([tts_model, *GEMINI_TTS_FALLBACK_MODELS]))
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Read the following Paytm Soundbox merchant announcement clearly, warmly, "
                            "and naturally in the written language without adding extra words:\n"
                            f"{text[:600]}"
                        )
                    }
                ],
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice_name},
                }
            },
        },
    }
    last_error: Exception | None = None
    async with httpx.AsyncClient(timeout=25.0) as client:
        for candidate_model in candidate_tts_models:
            url = f"{GEMINI_BASE_URL}/{candidate_model}:generateContent"
            for key in keys:
                try:
                    resp = await client.post(url, params={"key": key}, json=payload)
                    if resp.status_code in (400, 401, 403, 404, 429, 500, 502, 503):
                        last_error = RuntimeError(f"{candidate_model} status {resp.status_code}")
                        continue
                    resp.raise_for_status()
                    cand = (resp.json().get("candidates") or [{}])[0]
                    parts = (cand.get("content") or {}).get("parts") or []
                    for part in parts:
                        inline = part.get("inlineData") or part.get("inline_data")
                        if inline and inline.get("data"):
                            raw = base64.b64decode(inline["data"])
                            mime = str(inline.get("mimeType") or inline.get("mime_type") or "audio/L16;rate=24000")
                            if "l16" in mime.lower() or "pcm" in mime.lower():
                                rate_match = re.search(r"rate=(\d+)", mime)
                                sample_rate = int(rate_match.group(1)) if rate_match else 24000
                                return _pcm16_to_wav(raw, sample_rate=sample_rate), "audio/wav"
                            return raw, mime
                    last_error = RuntimeError(f"{candidate_model} returned no audio data.")
                except Exception as exc:
                    last_error = exc
                    continue
    raise RuntimeError(f"Gemini TTS failed: {last_error}")


async def synthesize_soundbox_audio_with_meta(
    text: str, language: str | None = None
) -> tuple[bytes, str, dict[str, str]]:
    """Generate vernacular Soundbox audio.

    Order:
    1. Local on-device neural TTS (Kokoro-82M for en/hi, Piper ONNX for kn/ta/te/mr)
    2. Google Gemini TTS (cloud fallback, returns WAV)
    3. Mistral Voxtral TTS (cloud fallback, returns MP3)

    Set DUKAANKAVACH_TTS_PROVIDER=cloud to force cloud-first routing.
    """
    errors: list[str] = []
    tts_pref = os.environ.get("DUKAANKAVACH_TTS_PROVIDER", "local").strip().lower() or "local"

    if tts_pref != "cloud":
        try:
            from local_voice import get_local_tts_status, synthesize_local_tts

            if get_local_tts_status().get("local_tts_ready"):
                return await asyncio.to_thread(synthesize_local_tts, text, language)
        except Exception as exc:
            errors.append(f"local_tts: {exc}")

    if _get_gemini_keys():
        try:
            audio_bytes, ctype = await _synthesize_gemini_tts(text)
            return audio_bytes, ctype, {"X-TTS-Provider": "Google Gemini TTS", "X-TTS-Model": GEMINI_TTS_MODEL}
        except Exception as exc:
            errors.append(f"gemini_tts: {exc}")

    keys = _get_mistral_keys()
    if keys:
        payload = {
            "model": TTS_MODEL,
            "input": text[:600],
            "voice_id": TTS_VOICE_ID,
            "response_format": "mp3",
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            for idx, key in enumerate(keys):
                try:
                    resp = await client.post(
                        MISTRAL_TTS_URL,
                        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                        json=payload,
                    )
                    if resp.status_code in (401, 429, 500, 502, 503) and idx + 1 < len(keys):
                        continue
                    resp.raise_for_status()
                    ctype = resp.headers.get("content-type", "audio/mpeg")
                    meta = {"X-TTS-Provider": "Mistral Voxtral TTS", "X-TTS-Model": TTS_MODEL}
                    if "application/json" in ctype.lower():
                        jbody = resp.json()
                        b64_audio = jbody.get("audio_data") or jbody.get("audio") or ""
                        if not b64_audio:
                            continue
                        return base64.b64decode(b64_audio), "audio/mpeg", meta
                    return resp.content, ctype, meta
                except Exception as exc:
                    errors.append(f"mistral_tts: {exc}")
                    continue

    raise RuntimeError(f"Soundbox TTS failed ({' | '.join(errors) or 'no local or cloud TTS configured'}).")


async def synthesize_soundbox_audio(text: str, language: str | None = None) -> tuple[bytes, str]:
    """Backward-compatible wrapper returning (audio_bytes, content_type)."""
    audio_bytes, ctype, _ = await synthesize_soundbox_audio_with_meta(text, language=language)
    return audio_bytes, ctype


async def transcribe_voice_note(audio_bytes: bytes, filename: str, mime_type: str) -> str:
    """Transcribe merchant vernacular audio — prefers Google Gemini, falls back to Mistral Voxtral Transcribe."""
    gemini_keys = _get_gemini_keys()
    mistral_keys = _get_mistral_keys()
    if not gemini_keys and not mistral_keys:
        raise RuntimeError("No GEMINI_API_KEY or MISTRAL_API_KEY configured.")

    if gemini_keys:
        b64 = base64.b64encode(audio_bytes).decode("ascii")
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": "Transcribe this Indian merchant voice note accurately in its spoken language (kn/hi/ta/te/mr/en). Preserve exact INR amounts. Return plain text only."},
                        {"inline_data": {"mime_type": mime_type or "audio/webm", "data": b64}},
                    ],
                }
            ],
            "generationConfig": {"temperature": 0.0, "maxOutputTokens": 400},
        }
        primary = os.environ.get("DUKAANKAVACH_GEMINI_MODEL", GEMINI_MODEL)
        async with httpx.AsyncClient(timeout=25.0) as client:
            for candidate_model in list(dict.fromkeys([primary, *GEMINI_FALLBACK_MODELS])):
                url = f"{GEMINI_BASE_URL}/{candidate_model}:generateContent"
                for key in gemini_keys:
                    try:
                        resp = await client.post(url, params={"key": key}, json=payload)
                        if resp.status_code in (400, 401, 403, 404, 429, 500, 502, 503):
                            continue
                        resp.raise_for_status()
                        cand = (resp.json().get("candidates") or [{}])[0]
                        parts = (cand.get("content") or {}).get("parts") or []
                        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and not p.get("thought")).strip()
                        if text:
                            return text
                    except Exception:
                        continue

    if mistral_keys:
        async with httpx.AsyncClient(timeout=25.0) as client:
            for key in mistral_keys:
                try:
                    files = {"file": (filename, audio_bytes, mime_type)}
                    data = {"model": "voxtral-mini-transcribe-latest"}
                    resp = await client.post(
                        MISTRAL_TRANSCRIBE_URL,
                        headers={"Authorization": f"Bearer {key}"},
                        data=data,
                        files=files,
                    )
                    if resp.status_code in (401, 429, 500, 502, 503):
                        continue
                    resp.raise_for_status()
                    return resp.json().get("text", "").strip()
                except Exception:
                    continue
    raise RuntimeError("Audio transcription failed across configured providers.")


async def extract_multi_angle_shop_data(
    photos: list[dict[str, Any]],
    *,
    language: str = "en",
    daily_avg_upi_inr: int = 14800,
    merchant_note: str = "",
    imd_alert: str | None = None,
) -> dict[str, Any]:
    """Run real multi-image Vision AI across 1-5 shop photos to extract inventory, safety checks, and hazards.

    Each item in `photos` must have: `angle` (str), `label` (str), `bytes` (bytes), `mime_type` (str).
    Uses Google Gemini Vision (fast multi-image) with automatic Mistral Vision failover.
    """
    if not photos:
        raise ValueError("At least one shop photo is required for multi-angle AI extraction.")

    sanitized_note, masked_fields = mask_pii(merchant_note)
    lang_desc = LANGUAGE_NAMES.get(language, "English")

    angle_hashes: list[dict[str, Any]] = []
    seen_hashes: set[str] = set()
    duplicate_angles: list[str] = []
    content_parts: list[dict[str, Any]] = []

    angle_manifest_lines: list[str] = []
    for idx, p in enumerate(photos[:5], start=1):
        img_bytes: bytes = p["bytes"]
        sha = compute_image_sha256(img_bytes)
        is_dup = sha in seen_hashes
        seen_hashes.add(sha)
        if is_dup:
            duplicate_angles.append(str(p["angle"]))
        angle_hashes.append({
            "angle": p["angle"],
            "label": p.get("label", p["angle"]),
            "sha256": sha,
            "size_kb": round(len(img_bytes) / 1024, 1),
            "duplicate_of_earlier_angle": is_dup,
        })
        angle_manifest_lines.append(f"Photo {idx}: angle='{p['angle']}' ({p.get('label', p['angle'])})")
        content_parts.append({"type": "text", "text": f"[Photo {idx} — angle: {p['angle']} ({p.get('label', p['angle'])})]"})
        content_parts.append({
            "type": "image_url",
            "image_url": encode_image_data_url(img_bytes, p.get("mime_type") or "image/jpeg"),
        })

    system_prompt = (
        "You are Paytm KoshGuard's Multi-Angle Shop Vision AI Inspector for Indian small retail shops.\n"
        "Carefully inspect ALL attached photos from different angles of the same shop.\n"
        "Extract ONLY what is genuinely visible in each image. Do not invent unseen objects.\n"
        "Return STRICT JSON with these exact keys:\n"
        "{\n"
        '  "shop_category": string (e.g. "Kirana & Grocery", "Pharmacy & Medical", "Mobile & Electronics"),\n'
        '  "angle_findings": [\n'
        '    {"angle": string, "label": string, "clarity_score_0_to_10": integer, "items_seen": [string], "summary": string, "hazard_flag": string}\n'
        "  ],\n"
        '  "products": [\n'
        '    {"sku_group": string, "qty_est": integer, "unit_val_inr": integer, "angle": string, "elevation_in": integer, "peril_risk": "waterlogging"|"fire"|"short_circuit"|"dampness"|"power_surge"|"outage_spoilage"|"theft"|"impact", "confidence": "high"|"medium"|"low"}\n'
        "  ],\n"
        '  "safety_features": {\n'
        '    "soundbox_pos_visible": boolean,\n'
        '    "metal_shutter_visible": boolean,\n'
        '    "mcb_box_visible": boolean,\n'
        '    "fire_extinguisher_visible": boolean,\n'
        '    "inverter_ups_visible": boolean,\n'
        '    "raised_pallets_visible": boolean,\n'
        '    "cctv_visible": boolean,\n'
        '    "notes": string\n'
        "  },\n"
        '  "detected_hazards": [\n'
        '    {"hazard": string, "severity": "low"|"medium"|"high", "angle": string, "mitigation_tip": string}\n'
        "  ],\n"
        '  "estimated_stock_value_inr": integer,\n'
        '  "risk_score_0_to_100": integer,\n'
        '  "recommended_riders": [string],\n'
        '  "follow_up_question": string (one short practical question for anything not visible in the photos),\n'
        '  "overall_summary": string (2 crisp factual sentences),\n'
        '  "soundbox_summary_local": string (warm 1-2 sentence spoken summary in the requested language without markdown)\n'
        "}\n"
        "Include 4-7 distinct product groups summing reasonably close to estimated_stock_value_inr. Estimate elevation_in (inches above floor) honestly from the photo."
    )

    user_header = (
        f"Inspect these {len(photos[:5])} shop photos:\n"
        + "\n".join(angle_manifest_lines)
        + f"\nLanguage for soundbox_summary_local: {lang_desc}"
        + f"\nConsented Avg Daily UPI Turnover: ~₹{daily_avg_upi_inr:,}/day"
        + f"\nActive Weather/Power Alert: {imd_alert or 'None active'}"
        + f"\nMerchant Note (PII masked): {sanitized_note or 'None'}"
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": [{"type": "text", "text": user_header}, *content_parts]},
    ]

    parsed, meta = await _call_mistral_chat(
        messages,
        model=VISION_MODEL,
        temperature=0.15,
        max_tokens=1800,
        preferred_override="gemini",
    )

    products = parsed.get("products") or []
    computed_total = sum(
        max(1, int(p.get("qty_est") or 1)) * max(0, int(p.get("unit_val_inr") or 0))
        for p in products
        if isinstance(p, dict)
    )
    est_stock = max(50000, int(parsed.get("estimated_stock_value_inr") or computed_total or 180000))
    if computed_total >= 50000:
        est_stock = computed_total
    parsed["estimated_stock_value_inr"] = est_stock

    quote = compute_regulated_quote(parsed, daily_avg_upi_inr=daily_avg_upi_inr, restock_surge_inr=0)
    if isinstance(parsed.get("soundbox_summary_local"), str):
        parsed["soundbox_summary_local"] = parsed["soundbox_summary_local"].replace("**", "").replace("*", "").strip()

    # Keep spoken summary consistent with deterministic regulated quote
    if language == "en":
        parsed["soundbox_summary_local"] = (
            f"Inspected {len(photos[:5])} shop photos and found {len(products)} stock groups worth about ₹{est_stock:,}. "
            f"Recommended cover is ₹{quote['sum_insured_breakdown_inr']['total']:,} at ₹{quote['daily_micro_deduction_inr']} per active UPI day."
        )
    else:
        parsed["soundbox_summary_local"] = (
            f"{parsed.get('soundbox_summary_local', '')} "
            f"(₹{quote['daily_micro_deduction_inr']}/active day · ₹{quote['sum_insured_breakdown_inr']['total']:,} cover)"
        ).strip()

    return {
        "extraction": parsed,
        "regulated_quote": quote,
        "angle_hashes": angle_hashes,
        "duplicate_angles_detected": duplicate_angles,
        "dpdp_audit": {
            "consent_verified": True,
            "pii_masked_before_inference": masked_fields or ["None detected"],
        },
        "inference_meta": meta,
    }


def load_sample_image_bytes(relative_path: str) -> tuple[bytes, str]:
    base_dir = Path(__file__).resolve().parent
    clean_rel = relative_path.lstrip("/")
    target = (base_dir / clean_rel).resolve()
    if not str(target).startswith(str(base_dir)) or not target.exists():
        raise FileNotFoundError(f"Sample image not found: {relative_path}")
    suffix = target.suffix.lower()
    mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/webp" if suffix == ".webp" else "image/png"
    return target.read_bytes(), mime
