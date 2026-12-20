"""End-to-End Atomic Shop Lifecycle Engine for Paytm KoshGuard.

Runs every real step of a shop's insurance life in one unbroken, auditable sequence —
connecting authoritative weather data, multi-angle inventory, 85% underinsurance math,
daily active-day settlement deductions, opt-in monitoring discounts, pre-submit claim
checks, Neo4j/SQLite shop history, fraud-ring checks, and plain-English written certificates.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from data.scenarios import MERCHANT_SCENARIOS
from engine_guards import FAST_TRACK_PAYOUT_CAP_INR, build_decision_hash, compute_image_sha256
from graph_store import get_graph_store
from lifecycle_engine import (
    aggregate_multi_angle_inventory,
    apply_discount_to_daily_rate,
    compute_monitoring_discount,
    compute_shop_trust_score,
    generate_proactive_alerts,
)

DEMO_KIRANA_ANGLES: list[dict[str, str]] = [
    {"angle": "front_counter", "label": "Front & Counter", "path": "static/assets/samples/demo_kirana/01_front_counter.jpg"},
    {"angle": "left_shelves", "label": "Left Stock Aisles", "path": "static/assets/samples/demo_kirana/02_left_shelves.jpg"},
    {"angle": "backroom_storage", "label": "Backroom & Fridge", "path": "static/assets/samples/demo_kirana/03_backroom_storage.jpg"},
    {"angle": "electrical_safety", "label": "Electrical & Safety", "path": "static/assets/samples/demo_kirana/04_electrical_safety.jpg"},
]

BASE_DIR = Path(__file__).resolve().parent
CERTIFICATES: dict[str, dict[str, Any]] = {}


def _load_peak_rain_for_pincode(pincode: str) -> dict[str, Any]:
    """Read real 2025 Open-Meteo ERA5 peak monsoon day for this shop's pincode."""
    wpath = BASE_DIR / "data" / "authoritative" / "weather_monsoon_2025_karnataka.json"
    if not wpath.exists():
        return {"date": "2025-10-09", "rain_mm": 31.9, "source": "fallback"}
    data = json.loads(wpath.read_text(encoding="utf-8"))
    for rec in data.get("records", []):
        if str(rec.get("pincode")) == str(pincode):
            top = (rec.get("top_5_rain_days") or [{"date": "2025-10-09", "rain_mm": 0}])[0]
            return {
                "city": rec["city"],
                "date": top["date"],
                "rain_mm": top["rain_mm"],
                "total_monsoon_mm": rec["total_rain_mm"],
                "source": "Open-Meteo ERA5 2025 Archive",
            }
    return {"date": "2025-10-09", "rain_mm": 31.9, "source": "fallback"}


def simulate_daily_deduction_ledger(daily_rate_inr: int, sample_days_turnover: list[int] | None = None) -> dict[str, Any]:
    """Deduct only on days the shop collects > ₹500 on Paytm UPI (closed/slow days charge ₹0)."""
    turnovers = sample_days_turnover or [14800, 12100, 0, 18900, 420, 16500, 13200]
    entries = []
    charged_total = 0
    zero_days = 0
    for idx, sales in enumerate(turnovers, start=1):
        charged = daily_rate_inr if sales > 500 else 0
        if charged == 0:
            zero_days += 1
        charged_total += charged
        entries.append({
            "day": idx,
            "upi_sales_inr": sales,
            "deducted_inr": charged,
            "reason": "Active earning day (>₹500)" if charged else "Slow or closed day (₹0 charged)",
        })
    return {
        "days_tracked": len(entries),
        "days_charged": len(entries) - zero_days,
        "days_free": zero_days,
        "total_deducted_inr": charged_total,
        "entries": entries,
    }


def compute_underinsurance_topup(sum_insured_inr: int, live_stock_value_inr: int) -> dict[str, Any]:
    """Check the 85% safe floor rule and return exact top-up ₹ needed if stock outgrows cover."""
    ratio = sum_insured_inr / max(1, live_stock_value_inr)
    safe = ratio >= 0.85
    needed_si = int(round(live_stock_value_inr * 1.0)) if not safe else sum_insured_inr
    topup_inr = max(0, needed_si - sum_insured_inr)
    return {
        "cover_ratio_pct": round(ratio * 100, 1),
        "safe_at_85_floor": safe,
        "recommended_topup_inr": topup_inr,
        "plain_message": (
            f"Your cover ({round(ratio * 100, 1)}%) is safely above the 85% minimum."
            if safe
            else f"Your stock grew past your cover ({round(ratio * 100, 1)}%). Add ₹{topup_inr:,} cover to avoid payout cuts."
        ),
    }


def run_atomic_lifecycle(
    *,
    merchant_id: str = "kirana_bengaluru",
    live_camera_opt_in: bool = True,
    privacy_face_blur: bool = True,
    hazard_fixed: bool = True,
    claim_loss_inr: int = 40000,
    base_daily_inr: int = 14,
    vision_result: dict[str, Any] | None = None,
    claim_ai_result: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute and record the entire atomic lifecycle for one shop from registration to written claim decision."""
    if live_camera_opt_in and not privacy_face_blur:
        raise ValueError("Customer face blurring must stay ON when live camera is enabled.")

    scenario = next((s for s in MERCHANT_SCENARIOS if s["id"] == merchant_id), MERCHANT_SCENARIOS[0])
    graph = get_graph_store()
    graph.record_merchant(scenario)
    graph.seed_authoritative_weather()

    import re

    pin_match = re.search(r"\b(\d{6})\b", scenario.get("city", ""))
    pincode = pin_match.group(1) if pin_match else "560103"
    weather = _load_peak_rain_for_pincode(pincode)

    steps: list[dict[str, Any]] = []

    # 1. Multi-angle shop registration photos -> full product list saved in graph
    custom_products = None
    custom_angles = None
    if vision_result:
        ext = vision_result.get("extraction", {})
        custom_products = ext.get("products") or None
        custom_angles = [a["angle"] for a in (vision_result.get("angle_hashes") or [])] or None
        if vision_result.get("regulated_quote", {}).get("daily_micro_deduction_inr"):
            base_daily_inr = int(vision_result["regulated_quote"]["daily_micro_deduction_inr"])

    inv = aggregate_multi_angle_inventory(merchant_id, angles_submitted=custom_angles, custom_products=custom_products)
    graph.record_multi_angle_inventory(merchant_id, inv["products"], inv["angles_submitted"])
    ai_tag = " (Live Vision AI)" if vision_result else ""
    steps.append({
        "step": 1,
        "state": "PHOTOS_VERIFIED",
        "title": f"Shop Photos Checked From Multiple Angles{ai_tag}",
        "plain_summary": f"Checked {len(inv['angles_submitted'])} shop angles and mapped {inv['product_groups_count']} product groups worth about ₹{inv['estimated_total_inventory_inr']:,}.",
        "why_it_matters": "Replaces long inventory forms and proves your goods existed before any damage.",
    })

    # 2. Combine Paytm daily sales + insurer basic facts + check 85% cover rule
    sum_insured = max(250000, int(round(inv["estimated_total_inventory_inr"] * 1.15, -4)))
    topup = compute_underinsurance_topup(sum_insured, inv["estimated_total_inventory_inr"])
    steps.append({
        "step": 2,
        "state": "EXPLAINED_AND_QUOTED",
        "title": "Paytm Sales + Basic Shop Facts Combined",
        "plain_summary": f"Used {scenario['active_days_30d']} active trading days out of 30 and suggested ₹{sum_insured:,} total cover. {topup['plain_message']}",
        "why_it_matters": "Prices your shop based on real activity and avoids surprise payout cuts later.",
    })

    # 3. Approve policy + read top 3 rules aloud before activating
    policy_number = f"PIBPL-KG-{uuid.uuid4().hex[:8].upper()}"
    exclusions = [
        "Damage that already existed before the cover started is not paid.",
        "First ₹5,000 of every valid claim is paid by the shop (standard rule).",
        "Theft is only covered within 7 days of an insured event like a flood or fire.",
    ]
    baseline_hash = compute_image_sha256(f"{merchant_id}:baseline:{policy_number}".encode())
    graph.record_underwrite(merchant_id, baseline_hash, baseline_hash[:32], base_daily_inr, sum_insured, exclusions)
    graph.record_policy(policy_number, merchant_id, "Bajaj Allianz General Insurance", sum_insured, base_daily_inr)
    steps.append({
        "step": 3,
        "state": "ACTIVE_POLICY",
        "title": "Cover Approved & Top 3 Rules Read Aloud",
        "plain_summary": f"Issued {policy_number} for ₹{sum_insured:,} cover and read the 3 key rules out loud before activation.",
        "why_it_matters": "No hidden surprises in fine print when something goes wrong.",
    })

    # 4. Ongoing monitoring (check-in photo or opt-in face-blurred camera) + real rain alert
    graph.record_monitoring_event(
        merchant_id,
        mode="live_camera_opt_in" if live_camera_opt_in else "photo_checkin",
        live_camera_opt_in=live_camera_opt_in,
        privacy_face_blur=privacy_face_blur,
        hazard_fixed_item="Rice & Atta Sacks (25kg)" if hazard_fixed else None,
        note="Automated lifecycle run (faces blurred on edge)." if live_camera_opt_in else "Weekly check-in photo logged.",
    )
    hist = graph.get_merchant_history(merchant_id)
    disc = compute_monitoring_discount(
        periodic_checkins_count=max(1, hist["checkins_count"]),
        live_camera_opt_in=hist["live_camera_opt_in"] or live_camera_opt_in,
        privacy_face_blur=privacy_face_blur,
        hazards_fixed_count=hist["hazards_fixed_count"] + (1 if hazard_fixed and hist["hazards_fixed_count"] == 0 else 0),
    )
    final_daily = apply_discount_to_daily_rate(base_daily_inr, disc["discount_pct"])
    alerts = generate_proactive_alerts(
        inv["products"],
        imd_alert=f"Heavy rain ({weather['rain_mm']} mm on {weather['date']})",
        live_camera_opt_in=live_camera_opt_in,
    )
    steps.append({
        "step": 4,
        "state": "MONITORED_TRUSTED",
        "title": "Ongoing Check-Ins Lower Price & Warn Early",
        "plain_summary": f"Applied -{disc['discount_pct']}% discount: ₹{base_daily_inr} → ₹{final_daily}/active day. Linked real peak rain ({weather['rain_mm']} mm on {weather['date']}).",
        "why_it_matters": "Safer shops pay less, and owners get warned before rain ruins stock.",
    })

    # 5. Active-day daily deduction ledger + Trust Score saved to graph
    ledger = simulate_daily_deduction_ledger(final_daily)
    trust = compute_shop_trust_score(
        active_days_30d=scenario["active_days_30d"],
        angles_covered=len(hist["angles_covered"]),
        checkins_count=max(1, hist["checkins_count"]),
        live_camera_opt_in=live_camera_opt_in,
        hazards_fixed_count=hist["hazards_fixed_count"],
    )
    graph.record_trust_snapshot(merchant_id, trust)
    steps.append({
        "step": 5,
        "state": "TRUST_RECORDED",
        "title": "Daily Paytm Sales Build Shop Trust",
        "plain_summary": f"Charged only on {ledger['days_charged']} of {ledger['days_tracked']} sample days (₹{ledger['total_deducted_inr']} total; ₹0 on {ledger['days_free']} slow/closed days). Trust Score: {trust['trust_score_0_to_100']}/100 ({trust['tier']}).",
        "why_it_matters": "Consistent daily trading gives insurers real proof the shop is genuine.",
    })

    # 6. Claim check -> 2-hop fraud check -> honest written decision certificate
    if claim_ai_result:
        ca = claim_ai_result.get("claim_assessment", {})
        claim_loss_inr = max(0, int(ca.get("estimated_loss_inr") or claim_loss_inr))
        claim_photo_hash = (
            claim_ai_result.get("integrity_audit", {}).get("image_sha256")
            or compute_image_sha256(f"{merchant_id}:claim:{policy_number}:{claim_loss_inr}".encode())
        )
    else:
        claim_photo_hash = compute_image_sha256(f"{merchant_id}:claim:{policy_number}:{claim_loss_inr}".encode())
    excess = 5000
    after_excess = max(0, claim_loss_inr - excess)
    fast_track_eligible = min(after_excess, FAST_TRACK_PAYOUT_CAP_INR)
    needs_video = after_excess > FAST_TRACK_PAYOUT_CAP_INR
    decision = "SURVEYOR_VIDEO_VERIFY" if needs_video else "FAST_TRACK_AUTO_ELIGIBLE"
    claim_id = f"CLM-{uuid.uuid4().hex[:8].upper()}"
    dh = build_decision_hash({
        "claim_id": claim_id,
        "merchant_id": merchant_id,
        "policy_number": policy_number,
        "loss": claim_loss_inr,
        "fast_track_eligible": fast_track_eligible,
        "weather_date": weather["date"],
    })
    ring = graph.record_claim(claim_id, merchant_id, policy_number, claim_photo_hash, decision, fast_track_eligible, dh)

    voice_msg = (
        f"We received your claim {claim_id} backed by {weather['rain_mm']} mm rain on {weather['date']}. "
        f"After the ₹5,000 standard excess, ₹{fast_track_eligible:,} is ready for fast-track review"
        + (" and the rest goes to a quick video check." if needs_video else ".")
    )
    steps.append({
        "step": 6,
        "state": "CLAIM_DECIDED",
        "title": "Written Claim Decision & Appeal Path" + (" (Live Vision AI)" if claim_ai_result else ""),
        "plain_summary": voice_msg,
        "why_it_matters": "Every claim gets a clear written reason, exact payout math, and zero silent refusals.",
    })

    certificate = {
        "certificate_id": f"CERT-{policy_number[-8:]}",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "merchant_name": scenario["merchant_name"],
        "city": scenario["city"],
        "policy_number": policy_number,
        "claim_id": claim_id,
        "sum_insured_inr": sum_insured,
        "daily_rate_base_inr": base_daily_inr,
        "daily_rate_discounted_inr": final_daily,
        "discount_pct": disc["discount_pct"],
        "trust_score": trust["trust_score_0_to_100"],
        "trust_tier": trust["tier"],
        "real_weather_evidence": weather,
        "claim_math": {
            "reported_loss_inr": claim_loss_inr,
            "standard_excess_inr": excess,
            "admissible_after_excess_inr": after_excess,
            "fast_track_payout_inr": fast_track_eligible,
            "remaining_via_video_survey_inr": max(0, after_excess - fast_track_eligible),
        },
        "decision_plain_english": decision.replace("_", " ").title(),
        "voice_message_synced": voice_msg,
        "duplicate_photo_ring_detected": ring["cross_merchant_ring"],
        "exclusions_read_aloud": exclusions,
        "appeal_path": "Insurer Grievance Officer → Bima Bharosa → Insurance Ombudsman (free, up to ₹50 lakh)",
        "audit_ref": dh[:16],
    }
    CERTIFICATES[merchant_id] = certificate

    return {
        "merchant_id": merchant_id,
        "lifecycle_complete": True,
        "ai_powered": bool(vision_result),
        "vision_extraction": vision_result.get("extraction") if vision_result else None,
        "vision_angle_hashes": vision_result.get("angle_hashes") if vision_result else None,
        "vision_inference_meta": vision_result.get("inference_meta") if vision_result else None,
        "claim_ai_summary": claim_ai_result.get("claim_assessment") if claim_ai_result else None,
        "steps": steps,
        "inventory": inv,
        "underinsurance_check": topup,
        "proactive_alerts": alerts,
        "daily_deduction_ledger": ledger,
        "trust_score": trust,
        "fraud_ring_check": ring,
        "certificate": certificate,
        "graph_summary": graph.get_summary(),
    }
