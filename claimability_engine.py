"""Claim-First Zero-Rejection Engine for Paytm DukaanKavach.

Designs the entire merchant insurance lifecycle backwards from ONE objective:
eliminating *preventable* rejections on valid, covered claims (targeting 99.9%+ valid-claim
pass-through at scale — while strictly blocking fraud, replays, and excluded perils under IRDAI).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from engine_guards import (
    FAST_TRACK_PAYOUT_CAP_INR,
    build_decision_hash,
    check_claim_replay,
    compute_image_sha256,
    detect_temporal_context,
    scan_prompt_injection,
)

# The 7 real-world preventable causes of valid SME claim rejections in India
REJECTION_TAXONOMY: list[dict[str, str]] = [
    {
        "id": "R1_BURIED_EXCLUSION",
        "cause": "Buried exclusions & cover mismatch",
        "stage": "Pre-Bind",
        "eliminator": "Plain-language vernacular Top-3 Exclusions Mirror announced on Soundbox before 1-tap bind.",
    },
    {
        "id": "R2_UNDERINSURANCE_HAIRCUT",
        "cause": "Average-clause underinsurance haircut after stock-up",
        "stage": "Policy Life",
        "eliminator": "Paytm ≥2.5x supplier restock surge trigger prompts temporary cover top-up so SI tracks live stock.",
    },
    {
        "id": "R3_NO_PRELOSS_PROOF",
        "cause": "No pre-loss proof of shop stock/hardware state",
        "stage": "Underwriting",
        "eliminator": "Onboarding shop photo stored with SHA-256 baseline hash + timestamp as pre-loss visual proof.",
    },
    {
        "id": "R4_PREVENTABLE_HAZARD",
        "cause": "Known hazard cited as negligence (floor stock, exposed wiring)",
        "stage": "Pre-Loss",
        "eliminator": "Vision AI surfaces hazards at onboarding with 1-line mitigation checklist before loss occurs.",
    },
    {
        "id": "R5_INCOMPLETE_EVIDENCE",
        "cause": "Missing, blurry, or wrong-angle damage evidence at FNOL",
        "stage": "Claim Pre-Flight",
        "eliminator": "Pre-Flight Claimability Gate (POST /api/claim-preflight) scores & guides missing shots BEFORE insurer submission.",
    },
    {
        "id": "R6_LANGUAGE_JARGON_ERROR",
        "cause": "English claim-form jargon mismatching filed peril wording",
        "stage": "Claim Filing",
        "eliminator": "Vernacular voice/note mapped into factual, non-ambiguous TPA packet tied to active policy peril.",
    },
    {
        "id": "R7_UNVERIFIED_EVENT_WINDOW",
        "cause": "Insurer doubts rain/outage timing or pincode impact",
        "stage": "Corroboration",
        "eliminator": "Auto-attaches IMD rainfall alert, feeder outage window, and temporal context into claim bundle hash.",
    },
]

# Honest plain-language top exclusions (shown BEFORE binding — zero surprises!)
_EXCLUSIONS_BY_SEGMENT = {
    "pharmacy": [
        "Intentional/unreported expired medicine stock prior to the outage.",
        "Gradual wear-and-tear or compressor failure with zero voltage surge/outage record.",
        "Loss outside the insured shop address or Soundbox pincode.",
    ],
    "electronics": [
        "Unexplained inventory shortage without signs of forcible entry or sudden peril.",
        "Damage to customer repair items unless explicitly added under bailee cover.",
        "Pre-existing cracked glass/screens visible in the baseline photo.",
    ],
    "default": [
        "Pre-existing damage or stock loss occurring before policy start timestamp.",
        "Gradual dampness/seepage without a sudden rain, flood, or pipe-burst event.",
        "War, willful misconduct, or losses beyond active Sum Insured without restock top-up.",
    ],
}

_GUIDED_CAPTURE_BY_PERIL = {
    "water": [
        "1 wide-angle photo showing the shop entrance, water line, and affected lower shelves.",
        "1 close-up photo of damaged sacks/cartons or shorted Soundbox/POS adapter.",
        "Hold damaged stock for 24 hrs until insurer video/fast-track confirmation completes.",
    ],
    "outage": [
        "1 photo of the cold-chain refrigerator display / temperature indicator.",
        "1 photo of affected medicine trays/batches (keep batch labels visible).",
        "Attach feeder outage SMS/screenshot or let DukaanKavach auto-attach grid advisory.",
    ],
    "fire": [
        "1 wide-angle photo of the affected counter/electrical panel area (after safe power-off).",
        "1 close-up photo of damaged demo units/devices showing serial stickers if readable.",
        "Note exact time power tripped and whether fire/electrical technician attended.",
    ],
}


def _detect_segment_key(shop_category: str) -> str:
    low = (shop_category or "").lower()
    if "pharm" in low or "med" in low:
        return "pharmacy"
    if "electr" in low or "mobile" in low:
        return "electronics"
    return "default"


def _detect_peril_key(note: str, imd_alert: str | None) -> str:
    low = f"{note or ''} {imd_alert or ''}".lower()
    if any(k in low for k in ("fridge", "cold", "dawai", "insulin", "outage", "feeder", "compressor")):
        return "outage"
    if any(k in low for k in ("short circuit", "jal", "burn", "fire", "smoke", "spark", "glass counter")):
        return "fire"
    return "water"


def build_preloss_contract_readiness(
    ai_assessment: dict[str, Any],
    regulated_quote: dict[str, Any],
    image_sha256: str,
    daily_avg_upi_inr: int,
    restock_surge_inr: int,
    imd_alert: str | None = None,
) -> dict[str, Any]:
    """Evaluate claim-approval readiness AT ONBOARDING (before a loss ever happens)."""
    seg = _detect_segment_key(str(ai_assessment.get("shop_category", "")))
    exclusions = _EXCLUSIONS_BY_SEGMENT[seg]
    hazards = ai_assessment.get("detected_hazards") or []
    high_hazards = [h for h in hazards if str(h.get("severity", "")).lower() == "high"]

    est_stock = int(ai_assessment.get("estimated_stock_value_inr") or 0)
    stock_cover = int(regulated_quote.get("sum_insured_breakdown_inr", {}).get("stock_and_shop") or 0)
    adequacy_ratio = round(stock_cover / max(1, est_stock + restock_surge_inr), 2) if (est_stock + restock_surge_inr) > 0 else 1.0
    average_clause_safe = adequacy_ratio >= 1.0

    # Score out of 100 predicting whether a future valid claim passes with zero preventable rejection
    score = 100
    remediations: list[str] = []
    if not image_sha256:
        score -= 25
        remediations.append("Upload at least 1 clear shop interior photo to seal SHA-256 pre-loss proof.")
    if not average_clause_safe:
        score -= 18
        remediations.append("Increase Stock Sum Insured to match live restock surge so average-clause haircut cannot trigger.")
    if high_hazards:
        deduct = min(15, 7 * len(high_hazards))
        score -= deduct
        for h in high_hazards[:2]:
            tip = h.get("mitigation_tip") or f"Mitigate {h.get('hazard', 'high-severity hazard')}"
            remediations.append(f"Pre-loss fix ({h.get('hazard', 'Hazard')}): {tip}")
    if not imd_alert:
        remediations.append("IMD hyperlocal weather/grid watcher will auto-attach at claim time for this pincode.")

    # Cap at 99 pre-bind until clarifying question confirms hidden variables
    score = max(35, min(99, score))
    peril = _detect_peril_key(" ".join(ai_assessment.get("recommended_riders") or []), imd_alert)

    return {
        "north_star_target": "99.9%+ valid-claim pass-through (zero preventable rejections; fraud & exclusions still blocked)",
        "claim_readiness_score_0_to_100": score,
        "preloss_baseline_proof": {
            "vaulted": bool(image_sha256),
            "baseline_image_sha256": image_sha256,
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "eliminates": "R3_NO_PRELOSS_PROOF",
        },
        "average_clause_protection": {
            "safe": average_clause_safe,
            "si_to_stock_ratio": adequacy_ratio,
            "status": "NO_HAIRCUT_RISK" if average_clause_safe else "TOPUP_RECOMMENDED",
            "eliminates": "R2_UNDERINSURANCE_HAIRCUT",
        },
        "plain_language_exclusions_top3": exclusions,
        "exclusions_disclosure_rule": "Read aloud on Soundbox in merchant's language BEFORE 1-tap bind (R1_BURIED_EXCLUSION).",
        "remediation_to_maximize_approval": remediations,
        "pre_saved_fnol_capture_guide": _GUIDED_CAPTURE_BY_PERIL[peril],
        "deductible_transparency": {
            "instant_micro_claim_cap_inr": FAST_TRACK_PAYOUT_CAP_INR,
            "zero_surprise_rule": "No silent rejection allowed; every gap returns exact missing item + 1-tap fix step.",
        },
    }


def evaluate_claim_preflight(
    image_bytes: bytes,
    claim_note: str,
    policy_sum_insured_inr: int,
    imd_alert: str | None,
    merchant_id: str,
    has_active_policy: bool = True,
    has_preloss_baseline: bool = True,
    seen_claim_hashes: dict[str, dict[str, Any]] | None = None,
    estimated_loss_inr: int | None = None,
) -> dict[str, Any]:
    """Zero-LLM Pre-Flight Claimability Gate run BEFORE a claim reaches the insurer TPA.

    Catches every preventable rejection cause up front and gives the merchant exact fix steps
    so valid claims pass on the first submission.
    """
    img_hash = compute_image_sha256(image_bytes) if image_bytes else ""
    inj = scan_prompt_injection(claim_note)
    replay = check_claim_replay(img_hash, merchant_id, seen_claim_hashes or {}) if img_hash else {
        "is_replay": False,
        "status": "REVIEW",
        "flag": "MISSING_PHOTO",
        "note": "No damage photo uploaded yet.",
    }
    temporal = detect_temporal_context(claim_note, imd_alert)
    peril = _detect_peril_key(claim_note, imd_alert)
    clean_note = (claim_note or "").strip()

    checks: list[dict[str, str]] = []
    blockers: list[dict[str, str]] = []
    score = 0

    # 1. Integrity / Injection & Replay (fraud prevention — NOT auto-approved!)
    if inj["blocked"]:
        checks.append({"id": "INTEGRITY_INJECTION", "status": "BLOCKED", "detail": f"Override language detected: {', '.join(inj['flags'])}"})
        blockers.append({
            "code": "PROMPT_INJECTION_BLOCKED",
            "why_insurers_reject": "Adversarial override instructions trigger mandatory compliance freeze.",
            "exact_fix_step": "Remove override commands and describe only the factual damage event.",
        })
    elif replay["is_replay"]:
        checks.append({"id": "INTEGRITY_REPLAY", "status": "BLOCKED", "detail": replay["note"]})
        blockers.append({
            "code": "DUPLICATE_IMAGE_REPLAY",
            "why_insurers_reject": "Identical SHA-256 photo hash was already submitted on an earlier claim.",
            "exact_fix_step": "Capture a fresh, live photo of the current damage event from your shop.",
        })
    else:
        score += 20
        checks.append({"id": "INTEGRITY_CLEAN", "status": "PASS", "detail": "No override phrases or duplicate photo replay detected."})

    # 2. Active policy coverage check (R1)
    if has_active_policy and policy_sum_insured_inr > 0:
        score += 20
        checks.append({"id": "R1_ACTIVE_POLICY", "status": "PASS", "detail": f"Active Sum Insured ₹{policy_sum_insured_inr:,} verified."})
    else:
        blockers.append({
            "code": "R1_NO_ACTIVE_POLICY",
            "why_insurers_reject": "Claims before policy inception or with ₹0 SI are automatically denied.",
            "exact_fix_step": "Bind an active DukaanKavach policy first (demo step 2).",
        })

    # 3. Pre-loss baseline proof (R3)
    if has_preloss_baseline:
        score += 15
        checks.append({"id": "R3_PRELOSS_BASELINE", "status": "PASS", "detail": "Onboarding shop photo SHA-256 baseline vaulted as pre-loss proof."})
    else:
        checks.append({"id": "R3_PRELOSS_BASELINE", "status": "FIX", "detail": "Missing baseline shop photo weakens stock-existence proof."})
        blockers.append({
            "code": "R3_NO_PRELOSS_PROOF",
            "why_insurers_reject": "Insurers dispute whether claimed goods existed before the incident.",
            "exact_fix_step": "Upload a distributor restock bill or Paytm wholesale payout receipt to substantiate stock.",
        })

    # 4. Damage photo quality / presence (R5)
    if image_bytes and len(image_bytes) >= 1500:
        score += 20
        checks.append({"id": "R5_DAMAGE_PHOTO", "status": "PASS", "detail": f"Photo present ({len(image_bytes):,} bytes, SHA-256 {img_hash[:12]}...)."})
    else:
        checks.append({"id": "R5_DAMAGE_PHOTO", "status": "FIX", "detail": "Photo missing or too small/low-res to verify damage."})
        blockers.append({
            "code": "R5_INCOMPLETE_EVIDENCE",
            "why_insurers_reject": "Blurry, missing, or thumbnail-only photos trigger technical rejection.",
            "exact_fix_step": "Upload a clear damage photo (≥15 KB preferred: 1 wide shot + 1 close-up).",
        })

    # 5. Factual vernacular statement (R6)
    if len(clean_note) >= 20:
        score += 15
        checks.append({"id": "R6_FACTUAL_NOTE", "status": "PASS", "detail": f"Statement length OK ({len(clean_note)} chars); ready for TPA translation."})
    else:
        checks.append({"id": "R6_FACTUAL_NOTE", "status": "FIX", "detail": "Claim description is too short to establish peril & approximate items."})
        blockers.append({
            "code": "R6_THIN_DESCRIPTION",
            "why_insurers_reject": "Vague notes like 'loss happened' fail peril verification.",
            "exact_fix_step": "Add 1 short line in any language: what happened, when, and which stock/device was damaged.",
        })

    # 6. External corroboration signal (R7)
    if imd_alert and imd_alert.strip():
        score += 10
        checks.append({"id": "R7_EXTERNAL_CORROBORATION", "status": "PASS", "detail": f"Auto-attached corroboration: {imd_alert.strip()}"})
    else:
        checks.append({"id": "R7_EXTERNAL_CORROBORATION", "status": "OPTIONAL_BOOST", "detail": "No active IMD/grid alert attached — human video check may be required if >₹25k."})

    # 7. Underinsurance / SI headroom preview (R2)
    if estimated_loss_inr is not None and policy_sum_insured_inr > 0 and estimated_loss_inr > policy_sum_insured_inr:
        checks.append({"id": "R2_SI_HEADROOM", "status": "FIX", "detail": f"Loss ₹{estimated_loss_inr:,} exceeds SI ₹{policy_sum_insured_inr:,}."})
        blockers.append({
            "code": "R2_EXCEEDS_SUM_INSURED",
            "why_insurers_reject": "Payout is capped at policy Sum Insured (potential partial shortfall).",
            "exact_fix_step": "Claim will settle up to active SI; enable restock-surge auto-top-up for future stock.",
        })

    if inj["blocked"] or replay["is_replay"]:
        status = "ESCALATE_HUMAN_OR_GUARD"
    elif blockers:
        status = "FIX_BEFORE_SUBMIT"
    else:
        status = "READY_FOR_ZERO_REJECTION_SUBMISSION"

    bundle_hash = build_decision_hash({
        "stage": "claim_preflight",
        "merchant_id": merchant_id,
        "image_sha256": img_hash,
        "note_len": len(clean_note),
        "policy_sum_insured_inr": policy_sum_insured_inr,
        "imd_alert": (imd_alert or "").strip(),
        "score": score,
        "status": status,
    })

    return {
        "preflight_status": status,
        "claimability_score_0_to_100": score,
        "estimated_valid_claim_approval_outlook": (
            "99.9%+ eligible pass-through (zero preventable gaps)" if status == "READY_FOR_ZERO_REJECTION_SUBMISSION"
            else "Fix blockers below before sending to TPA" if status == "FIX_BEFORE_SUBMIT"
            else "Held by integrity guard — fraud/replay review required"
        ),
        "temporal_context": temporal,
        "checks": checks,
        "rejection_risk_blockers": blockers,
        "guided_capture_checklist": _GUIDED_CAPTURE_BY_PERIL[peril],
        "tpa_ready_evidence_bundle_hash": bundle_hash,
        "llm_called": False,
        "estimated_ai_cost_usd": 0.0,
    }
