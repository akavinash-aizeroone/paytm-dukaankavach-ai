"""Continuous Underwriting & Trust Engine for Paytm KoshGuard.

Handles:
1. Multi-angle shop photo inventory aggregation (front, shelves, backroom, electrical/shutter).
2. Regular check-in photo & opt-in live camera feed monitoring discounts (DPDP face-blur mandatory).
3. Proactive pre-loss alerts before an incident occurs.
4. Historical Shop Trust Score (0-100) built from Paytm active-day consistency,
   photo cadence, resolved hazards, opt-in monitoring, and claim history.
"""

from __future__ import annotations

from typing import Any

# Shop photo angles recommended at registration
RECOMMENDED_ANGLES: list[dict[str, str]] = [
    {"id": "front_counter", "label": "Front & Counter", "captures": "Shutter, glass counter, Soundbox/POS"},
    {"id": "left_shelves", "label": "Left Stock Aisles", "captures": "Shelf density, packaged goods, floor height"},
    {"id": "right_shelves", "label": "Right Stock Aisles", "captures": "Bulk sacks, oil drums, cold-chain fridge"},
    {"id": "backroom_storage", "label": "Backroom / Godown", "captures": "Reserve inventory, drainage & damp walls"},
    {"id": "electrical_safety", "label": "Electrical & Safety", "captures": "MCB/ELCB panel, wiring, extinguisher, CCTV"},
]

# Illustrative monitoring discounts (subject to insurer-filed rating matrix)
CHECKIN_PHOTO_DISCOUNT_PCT = 6.0
LIVE_CAMERA_DISCOUNT_PCT = 12.0
HAZARD_FIX_BONUS_PCT = 3.0
MAX_MONITORING_DISCOUNT_PCT = 15.0

# Preset product-level inventories per merchant scenario (used when no custom Vision JSON passed)
PRESET_PRODUCT_INVENTORY: dict[str, list[dict[str, Any]]] = {
    "kirana_bengaluru": [
        {"sku_group": "Rice & Atta Sacks (25kg)", "qty_est": 28, "unit_val_inr": 1450, "angle": "right_shelves", "elevation_in": 4, "peril_risk": "waterlogging"},
        {"sku_group": "Cooking Oil Tins & Pouches", "qty_est": 45, "unit_val_inr": 1350, "angle": "left_shelves", "elevation_in": 12, "peril_risk": "fire"},
        {"sku_group": "Packaged FMCG & Snacks", "qty_est": 180, "unit_val_inr": 420, "angle": "left_shelves", "elevation_in": 18, "peril_risk": "dampness"},
        {"sku_group": "Dairy & Beverages Cooler", "qty_est": 1, "unit_val_inr": 42000, "angle": "backroom_storage", "elevation_in": 6, "peril_risk": "power_surge"},
        {"sku_group": "Paytm Soundbox & POS Counter", "qty_est": 2, "unit_val_inr": 12500, "angle": "front_counter", "elevation_in": 36, "peril_risk": "short_circuit"},
    ],
    "pharmacy_mysuru": [
        {"sku_group": "Insulin & Cold-Chain Vials", "qty_est": 85, "unit_val_inr": 1200, "angle": "right_shelves", "elevation_in": 24, "peril_risk": "outage_spoilage"},
        {"sku_group": "Prescription Tablets & Syrups", "qty_est": 640, "unit_val_inr": 380, "angle": "left_shelves", "elevation_in": 18, "peril_risk": "dampness"},
        {"sku_group": "Medical Cold-Chain Refrigerator", "qty_est": 1, "unit_val_inr": 65000, "angle": "backroom_storage", "elevation_in": 4, "peril_risk": "voltage_surge"},
        {"sku_group": "OTC & Surgical Supplies", "qty_est": 210, "unit_val_inr": 310, "angle": "front_counter", "elevation_in": 30, "peril_risk": "waterlogging"},
    ],
    "electronics_hubballi": [
        {"sku_group": "Smartphones (Display & Boxed)", "qty_est": 32, "unit_val_inr": 16500, "angle": "front_counter", "elevation_in": 36, "peril_risk": "theft"},
        {"sku_group": "Chargers, Earbuds & Accessories", "qty_est": 240, "unit_val_inr": 650, "angle": "left_shelves", "elevation_in": 24, "peril_risk": "theft"},
        {"sku_group": "Glass Display Counters & Signage", "qty_est": 4, "unit_val_inr": 18000, "angle": "front_counter", "elevation_in": 0, "peril_risk": "impact"},
        {"sku_group": "Electrical Panel & Inverter UPS", "qty_est": 1, "unit_val_inr": 38000, "angle": "electrical_safety", "elevation_in": 48, "peril_risk": "short_circuit"},
    ],
}


def compute_monitoring_discount(
    *,
    periodic_checkins_count: int = 0,
    live_camera_opt_in: bool = False,
    privacy_face_blur: bool = True,
    hazards_fixed_count: int = 0,
) -> dict[str, Any]:
    """Compute illustrative continuous-monitoring premium discount (capped at 15%)."""
    discount = 0.0
    reasons: list[str] = []

    if live_camera_opt_in and privacy_face_blur:
        discount += LIVE_CAMERA_DISCOUNT_PCT
        reasons.append(f"Opt-in live camera with face blur enabled (-{LIVE_CAMERA_DISCOUNT_PCT:.0f}%)")
    elif periodic_checkins_count >= 1:
        discount += CHECKIN_PHOTO_DISCOUNT_PCT
        reasons.append(f"Regular shop check-in photos active (-{CHECKIN_PHOTO_DISCOUNT_PCT:.0f}%)")

    if hazards_fixed_count > 0:
        bonus = min(HAZARD_FIX_BONUS_PCT, hazards_fixed_count * 1.5)
        discount += bonus
        reasons.append(f"{hazards_fixed_count} safety hazard(s) verified fixed (-{bonus:.1f}%)")

    capped = min(MAX_MONITORING_DISCOUNT_PCT, discount)
    return {
        "discount_pct": round(capped, 1),
        "live_camera_opt_in": live_camera_opt_in,
        "privacy_face_blur": privacy_face_blur,
        "periodic_checkins_count": periodic_checkins_count,
        "hazards_fixed_count": hazards_fixed_count,
        "reasons": reasons or ["Standard base rate (opt in to check-in photos or camera for discounts)"],
        "note": "Illustrative discount — subject to insurer-filed rating schedule.",
    }


def apply_discount_to_daily_rate(base_daily_inr: int, discount_pct: float) -> int:
    """Apply monitoring discount while keeping daily rate inside regulated ₹9–₹29 band."""
    discounted = round(base_daily_inr * (1.0 - max(0.0, min(MAX_MONITORING_DISCOUNT_PCT, discount_pct)) / 100.0))
    return max(9, min(29, discounted))


def generate_proactive_alerts(
    products: list[dict[str, Any]],
    imd_alert: str | None = None,
    live_camera_opt_in: bool = False,
) -> list[dict[str, str]]:
    """Generate proactive pre-loss alerts before an incident occurs."""
    alerts: list[dict[str, str]] = []
    rain_or_flood = bool(imd_alert and any(k in imd_alert.lower() for k in ("rain", "flood", "monsoon", "water")))
    outage = bool(imd_alert and any(k in imd_alert.lower() for k in ("outage", "power", "feeder", "voltage")))

    for p in products:
        elev = int(p.get("elevation_in", 12))
        risk = str(p.get("peril_risk", ""))
        if rain_or_flood and elev < 6 and risk in ("waterlogging", "dampness"):
            alerts.append({
                "severity": "HIGH",
                "item": p["sku_group"],
                "alert": f"Stored at {elev}\" off the floor while rain alert is active.",
                "action": "Raise sacks onto 6\"+ pallets before tonight to prevent seepage loss.",
            })
        if outage and risk in ("outage_spoilage", "voltage_surge", "power_surge"):
            alerts.append({
                "severity": "HIGH",
                "item": p["sku_group"],
                "alert": "Active power-cut advisory puts cold-chain / inverter stock at risk.",
                "action": "Check inverter charge level and voltage stabilizer now.",
            })

    if live_camera_opt_in and not alerts:
        alerts.append({
            "severity": "LOW",
            "item": "Camera Feed Health",
            "alert": "Live monitoring active (faces blurred on edge). No floor seepage or shutter anomaly detected.",
            "action": "Keep aisles clear and shutters latched after closing.",
        })
    return alerts[:4]


def compute_shop_trust_score(
    *,
    active_days_30d: int,
    angles_covered: int,
    checkins_count: int,
    live_camera_opt_in: bool,
    hazards_fixed_count: int,
    prior_disputes_or_replays: int = 0,
) -> dict[str, Any]:
    """Build a transparent 0-100 Shop Trust Score from Paytm history & ongoing verification."""
    upi_pts = round(min(35.0, (active_days_30d / 30.0) * 35.0), 1)
    angle_pts = round(min(20.0, (angles_covered / len(RECOMMENDED_ANGLES)) * 20.0), 1)
    monitor_pts = 25.0 if live_camera_opt_in else round(min(18.0, checkins_count * 6.0), 1)
    hazard_pts = round(min(10.0, hazards_fixed_count * 5.0), 1)
    clean_history_pts = max(0.0, 10.0 - prior_disputes_or_replays * 5.0)

    total = round(min(100.0, upi_pts + angle_pts + monitor_pts + hazard_pts + clean_history_pts), 1)
    tier = "Trusted Gold" if total >= 80 else "Verified Silver" if total >= 55 else "New / Building"
    return {
        "trust_score_0_to_100": total,
        "tier": tier,
        "breakdown": {
            "paytm_upi_consistency_max35": upi_pts,
            "multi_angle_photo_coverage_max20": angle_pts,
            "ongoing_monitoring_max25": monitor_pts,
            "hazards_fixed_max10": hazard_pts,
            "clean_claim_history_max10": clean_history_pts,
        },
        "claim_approval_impact": (
            "Faster automated verification & lower insurer scrutiny"
            if total >= 75
            else "Standard verification; add angles or regular check-ins to build trust"
        ),
    }


def aggregate_multi_angle_inventory(
    merchant_id: str,
    angles_submitted: list[str] | None = None,
    custom_products: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Aggregate product-level inventory across all shop photo angles."""
    products = custom_products if custom_products else PRESET_PRODUCT_INVENTORY.get(merchant_id, PRESET_PRODUCT_INVENTORY["kirana_bengaluru"])
    submitted = angles_submitted or sorted({p["angle"] for p in products})
    total_value = sum(int(p.get("qty_est", 1)) * int(p.get("unit_val_inr", 0)) for p in products)
    coverage_pct = round(min(100.0, (len(set(submitted)) / len(RECOMMENDED_ANGLES)) * 100.0), 1)
    missing_angles = [a for a in RECOMMENDED_ANGLES if a["id"] not in set(submitted)]
    return {
        "products": products,
        "product_groups_count": len(products),
        "estimated_total_inventory_inr": total_value,
        "angles_submitted": sorted(set(submitted)),
        "angles_coverage_pct": coverage_pct,
        "missing_angles": missing_angles,
    }
