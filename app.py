"""Paytm DukaanKavach — FastAPI server for Moment-of-Need Merchant AI Insurance."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ai_engine import (
    _get_mistral_keys,
    assess_claim,
    evaluate_moment_trigger,
    load_sample_image_bytes,
    run_shop_underwriting,
    synthesize_soundbox_audio,
    transcribe_voice_note,
    translate_soundbox_text,
)
from data.scenarios import IRDAI_PARTNER_CATALOG, MERCHANT_SCENARIOS

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Paytm DukaanKavach API",
    description="AI-first moment-of-need merchant insurance prototype for Paytm Build for India AI Hackathon",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-session policy ledger for live pitch demo continuity
ACTIVE_POLICIES: dict[str, dict[str, Any]] = {}


class MomentTriggerRequest(BaseModel):
    merchant_id: str = "kirana_bengaluru"
    event_title: str
    event_detail: str
    daily_avg_upi_inr: int = 14800
    restock_amount_inr: int = 0
    imd_alert: str | None = None
    language: str = "kn"


class BindPolicyRequest(BaseModel):
    merchant_id: str
    merchant_name: str
    insurer_partner: str
    product_name: str
    sum_insured_inr: int
    daily_micro_deduction_inr: int
    dpdp_consent_timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class TTSRequest(BaseModel):
    text: str


class TranslateSoundboxRequest(BaseModel):
    text: str
    target_language: str = "hi"


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "ai_ready": bool(_get_mistral_keys()),
        "broker_entity": IRDAI_PARTNER_CATALOG["broker_entity"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/scenarios")
def get_scenarios() -> dict[str, Any]:
    return {
        "scenarios": MERCHANT_SCENARIOS,
        "regulatory": IRDAI_PARTNER_CATALOG,
    }


@app.post("/api/underwrite")
async def underwrite_shop(
    dpdp_consent: bool = Form(...),
    merchant_id: str = Form("kirana_bengaluru"),
    language: str = Form("kn"),
    daily_avg_upi_inr: int = Form(14800),
    restock_surge_inr: int = Form(0),
    imd_alert: str = Form(""),
    merchant_note: str = Form(""),
    sample_image_path: str = Form(""),
    image: UploadFile | None = File(None),
) -> JSONResponse:
    if not dpdp_consent:
        raise HTTPException(
            status_code=403,
            detail="DPDP Act 2023 Gate: Explicit merchant consent is required before analyzing shop photos or UPI settlement bands.",
        )

    if image is not None and image.filename:
        image_bytes = await image.read()
        mime_type = image.content_type or "image/jpeg"
    elif sample_image_path:
        try:
            image_bytes, mime_type = load_sample_image_bytes(sample_image_path)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
    else:
        raise HTTPException(status_code=400, detail="Please upload a shop photo or select a sample shop preset.")

    if len(image_bytes) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image exceeds 8MB limit.")

    try:
        result = await run_shop_underwriting(
            image_bytes=image_bytes,
            mime_type=mime_type,
            merchant_note=merchant_note,
            language=language,
            daily_avg_upi_inr=daily_avg_upi_inr,
            restock_surge_inr=restock_surge_inr,
            imd_alert=imd_alert.strip() or None,
        )
        result["merchant_id"] = merchant_id
        return JSONResponse(result)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI Underwriting Error: {exc}") from exc


@app.post("/api/moment-trigger")
async def moment_trigger(req: MomentTriggerRequest) -> JSONResponse:
    scenario = next((s for s in MERCHANT_SCENARIOS if s["id"] == req.merchant_id), MERCHANT_SCENARIOS[0])
    try:
        result = await evaluate_moment_trigger(
            merchant_name=scenario["merchant_name"],
            city=scenario["city"],
            event_title=req.event_title,
            event_detail=req.event_detail,
            daily_avg_upi_inr=req.daily_avg_upi_inr,
            restock_amount_inr=req.restock_amount_inr,
            imd_alert=req.imd_alert,
            language=req.language,
        )
        return JSONResponse(result)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Moment Trigger Error: {exc}") from exc


@app.post("/api/bind-policy")
def bind_policy(req: BindPolicyRequest) -> dict[str, Any]:
    policy_no = f"PIBPL-DK-{uuid.uuid4().hex[:8].upper()}"
    record = {
        "policy_number": policy_no,
        "status": "ACTIVE",
        "merchant_id": req.merchant_id,
        "merchant_name": req.merchant_name,
        "broker": IRDAI_PARTNER_CATALOG["broker_entity"],
        "insurer_partner": req.insurer_partner,
        "product_name": req.product_name,
        "sum_insured_inr": req.sum_insured_inr,
        "daily_micro_deduction_inr": req.daily_micro_deduction_inr,
        "collection_rail": "Paytm Daily Settlement Auto-Deduct (Active Trading Days Only)",
        "dpdp_consent_timestamp": req.dpdp_consent_timestamp,
        "issued_at": datetime.now(timezone.utc).isoformat(),
    }
    ACTIVE_POLICIES[req.merchant_id] = record
    return record


@app.post("/api/claim-assess")
async def claim_assess(
    merchant_id: str = Form("kirana_bengaluru"),
    language: str = Form("kn"),
    claim_note: str = Form(...),
    policy_sum_insured_inr: int = Form(400000),
    imd_alert: str = Form(""),
    sample_image_path: str = Form(""),
    image: UploadFile | None = File(None),
) -> JSONResponse:
    if image is not None and image.filename:
        image_bytes = await image.read()
        mime_type = image.content_type or "image/jpeg"
    elif sample_image_path:
        try:
            image_bytes, mime_type = load_sample_image_bytes(sample_image_path)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
    else:
        raise HTTPException(status_code=400, detail="Please upload a damage photo or use the sample damage photo.")

    active = ACTIVE_POLICIES.get(merchant_id)
    effective_sum_insured = active["sum_insured_inr"] if active else policy_sum_insured_inr

    try:
        result = await assess_claim(
            image_bytes=image_bytes,
            mime_type=mime_type,
            claim_note=claim_note,
            language=language,
            policy_sum_insured_inr=effective_sum_insured,
            imd_alert=imd_alert.strip() or None,
        )
        result["policy_number"] = active["policy_number"] if active else "PIBPL-DK-SANDBOX"
        return JSONResponse(result)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Claim Assessment Error: {exc}") from exc


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)) -> JSONResponse:
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio recording.")
    try:
        text = await transcribe_voice_note(
            audio_bytes=audio_bytes,
            filename=audio.filename or "voice.webm",
            mime_type=audio.content_type or "audio/webm",
        )
        return JSONResponse({"transcript": text})
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Transcription Error: {exc}") from exc


@app.post("/api/translate-soundbox")
async def translate_soundbox(req: TranslateSoundboxRequest) -> JSONResponse:
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text required for translation.")
    try:
        result = await translate_soundbox_text(req.text.strip(), req.target_language)
        return JSONResponse(result)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Translation Error: {exc}") from exc


@app.post("/api/soundbox-tts")
async def soundbox_tts(req: TTSRequest) -> Response:
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text required for Soundbox TTS.")
    try:
        audio_bytes, content_type = await synthesize_soundbox_audio(req.text.strip())
        return Response(content=audio_bytes, media_type=content_type)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"TTS Error: {exc}") from exc


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_root() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


def pick_free_unstandard_port(low: int = 39100, high: int = 59999) -> int:
    """Pick a random available high non-standard TCP port to avoid common port conflicts."""
    import random
    import socket

    for _ in range(40):
        candidate = random.randint(low, high)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", candidate))
                return candidate
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


if __name__ == "__main__":
    import os
    import uvicorn

    port = int(os.environ.get("PORT") or pick_free_unstandard_port())
    print(f"Paytm DukaanKavach running at http://127.0.0.1:{port}", flush=True)
    uvicorn.run("app:app", host="127.0.0.1", port=port, reload=False)
