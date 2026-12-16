"""Automated tests for Paytm DukaanKavach API, DPDP guardrails, and tariff math."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ai_engine import _get_mistral_keys, compute_regulated_quote, mask_pii
from app import app, pick_free_unstandard_port

client = TestClient(app)


def test_pick_free_unstandard_port():
    port = pick_free_unstandard_port()
    assert 39100 <= port <= 59999 or port > 1024
    assert port not in (3000, 5000, 8000, 8080, 8888)


def test_health_and_scenarios():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "Paytm Insurance Broking" in body["broker_entity"]

    sc = client.get("/api/scenarios")
    assert sc.status_code == 200
    data = sc.json()
    assert len(data["scenarios"]) == 3
    assert len(data["regulatory"]["partners"]) >= 3


def test_dpdp_consent_gate_blocks_without_consent():
    res = client.post(
        "/api/underwrite",
        data={
            "dpdp_consent": "false",
            "merchant_id": "kirana_bengaluru",
            "language": "kn",
            "daily_avg_upi_inr": "14800",
            "sample_image_path": "/static/assets/samples/kirana_shop.jpg",
        },
    )
    assert res.status_code == 403
    assert "DPDP Act 2023 Gate" in res.json()["detail"]


def test_pii_masking_strips_indian_identifiers():
    raw = "Call 9876543210 or pay ramesh@okicici PAN ABCDE1234F Aadhaar 1234 5678 9012"
    masked, fields = mask_pii(raw)
    assert "9876543210" not in masked
    assert "ramesh@okicici" not in masked
    assert "ABCDE1234F" not in masked
    assert "1234 5678 9012" not in masked
    assert len(fields) == 4


def test_regulated_quote_calculator_bounds():
    q = compute_regulated_quote(
        {
            "estimated_stock_value_inr": 250000,
            "risk_score_0_to_100": 45,
            "shop_category": "Kirana & Grocery",
        },
        daily_avg_upi_inr=15000,
        restock_surge_inr=50000,
    )
    assert 9 <= q["daily_micro_deduction_inr"] <= 49
    assert q["sum_insured_breakdown_inr"]["total"] > 250000
    assert q["broker_entity"].startswith("Paytm Insurance Broking")


def test_bind_policy_flow():
    res = client.post(
        "/api/bind-policy",
        json={
            "merchant_id": "kirana_bengaluru",
            "merchant_name": "Sri Balaji Kirana & Provisions",
            "insurer_partner": "Bajaj Allianz General Insurance",
            "product_name": "Paytm DukaanKavach SME Stock",
            "sum_insured_inr": 525000,
            "daily_micro_deduction_inr": 14,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ACTIVE"
    assert body["policy_number"].startswith("PIBPL-DK-")


def test_live_ai_moment_and_underwriting_if_key_present():
    if not _get_mistral_keys():
        return

    m_res = client.post(
        "/api/moment-trigger",
        json={
            "merchant_id": "kirana_bengaluru",
            "event_title": "₹68,500 Supplier Payout Detected",
            "event_detail": "3.2x normal weekday restock payout to wholesale supplier",
            "daily_avg_upi_inr": 14800,
            "restock_amount_inr": 68500,
            "imd_alert": None,
            "language": "hi",
        },
    )
    assert m_res.status_code == 200
    m_data = m_res.json()
    assert "trigger" in m_data
    assert isinstance(m_data["trigger"]["should_trigger"], bool)

    sample_file = Path(__file__).resolve().parent.parent / "static/assets/samples/kirana_shop.jpg"
    if sample_file.exists():
        u_res = client.post(
            "/api/underwrite",
            data={
                "dpdp_consent": "true",
                "merchant_id": "kirana_bengaluru",
                "language": "hi",
                "daily_avg_upi_inr": "14800",
                "restock_surge_inr": "68500",
                "merchant_note": "Call 9876543210 rice and oil stocked yesterday",
                "sample_image_path": "/static/assets/samples/kirana_shop.jpg",
            },
        )
        assert u_res.status_code == 200
        u_data = u_res.json()
        assert u_data["inference_meta"]["live_inference"] is True
        assert u_data["ai_assessment"]["estimated_stock_value_inr"] > 0
        assert "PHONE (1)" in u_data["dpdp_audit"]["pii_masked_before_inference"]

    t_res = client.post(
        "/api/translate-soundbox",
        json={
            "text": "Namaste sir, ₹68,500 ka stock ab surakshit hai.",
            "target_language": "ta",
        },
    )
    assert t_res.status_code == 200
    t_data = t_res.json()
    assert t_data["translation"]["translated_script"]
    assert t_data["translation"]["romanized_pronunciation"]
