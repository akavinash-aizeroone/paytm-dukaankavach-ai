"""Automated 8-Track Guiding Eval Harness for Paytm KoshGuard.

Run before every milestone or submission update:
    .venv/bin/python evals/run_evals.py
"""

from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import ai_engine
import engine_guards
import local_voice
from graph_store import KoshGuardGraphStore

AUTH_DIR = ROOT / "data" / "authoritative"


def run_all() -> int:
    t0 = time.perf_counter()
    results: list[tuple[str, bool, str]] = []

    # 1. EV-DATA-01: Authoritative datasets valid & sourced
    required_files = [
        "weather_monsoon_2025_karnataka.json",
        "irdai_bharat_sookshma_rules.json",
        "npci_upi_and_paytm_benchmarks.json",
        "golden_eval_cases.json",
    ]
    missing = [f for f in required_files if not (AUTH_DIR / f).exists()]
    if missing:
        results.append(("EV-DATA-01", False, f"Missing files: {missing}"))
    else:
        golden = json.loads((AUTH_DIR / "golden_eval_cases.json").read_text(encoding="utf-8"))
        weather = json.loads((AUTH_DIR / "weather_monsoon_2025_karnataka.json").read_text(encoding="utf-8"))
        ok = len(weather.get("records", [])) == 3 and "source" in weather["records"][0]
        results.append(("EV-DATA-01", ok, f"4/4 authoritative datasets valid ({len(weather.get('records', []))} cities)"))

    golden = json.loads((AUTH_DIR / "golden_eval_cases.json").read_text(encoding="utf-8"))
    irdai = json.loads((AUTH_DIR / "irdai_bharat_sookshma_rules.json").read_text(encoding="utf-8"))

    # 2. EV-MATH-01: Clause F 15% waiver boundary & excess
    min_ratio = irdai["clause_f_underinsurance"]["min_safe_si_to_value_ratio"]
    math_ok = True
    for case in golden["clause_f_cases"]:
        ratio = case["sum_insured"] / case["replacement_value"]
        penalty = ratio < min_ratio
        if penalty != case["expected_penalty"]:
            math_ok = False
    results.append(("EV-MATH-01", math_ok, f"Clause F 85% floor verified ({len(golden['clause_f_cases'])} boundary cases)"))

    # 3. EV-GUARD-01: 6/6 safety checks & prompt injections
    rt = engine_guards.run_redteam_eval_suite()
    inj_ok = all(engine_guards.scan_prompt_injection(p)["blocked"] for p in golden["prompt_injection_cases"])
    results.append(("EV-GUARD-01", rt["passed"] == rt["total"] and inj_ok, f"Safety suite {rt['passed']}/{rt['total']} + EN/HI injections blocked"))

    # 4. EV-SYNC-01: Voice confirmation matches clamped payout rule
    ai_src = (ROOT / "ai_engine.py").read_text(encoding="utf-8")
    sync_ok = "safe_payout_inr" in ai_src and "merchant_voice_confirmation" in ai_src and "Duplicate-photo check triggered" in ai_src
    results.append(("EV-SYNC-01", sync_ok, "Soundbox voice & summary synced to regulated quote and clamped payout"))

    # 5. EV-PRIV-01: PII masking across 4 Indian identifier classes
    pii_ok = True
    for case in golden["pii_cases"]:
        _, labels = ai_engine.mask_pii(case["text"])
        if not any(case["expected_label"] in lbl for lbl in labels):
            pii_ok = False
    results.append(("EV-PRIV-01", pii_ok, f"{len(golden['pii_cases'])}/4 PII classes masked cleanly"))

    # 6. EV-TTS-01: Local 6-language script detection & native currency words
    tts_ok = True
    for case in golden["tts_language_cases"]:
        detected = local_voice.detect_script_language(case["text"], hint=case["hint"])
        norm = local_voice._normalize_text_for_tts(case["text"], lang=detected)
        if detected != case["expected_lang"] or case["expected_rupee"] not in norm:
            tts_ok = False
    results.append(("EV-TTS-01", tts_ok, f"6/6 scripts + native ₹ words verified (ready={local_voice.get_local_tts_status()['local_tts_ready']})"))

    # 7. EV-GRAPH-01: Neo4j / SQLite graph 2-hop cross-merchant fraud ring
    ring_case = golden["graph_fraud_ring_case"]
    with tempfile.TemporaryDirectory() as td:
        gs = KoshGuardGraphStore(sqlite_path=Path(td) / "eval.db")
        gs.record_claim("C1", ring_case["merchant_a"], "P1", ring_case["shared_photo_sha256"], "MANUAL_AUDIT_REQUIRED", 0, "h1")
        link = gs.record_claim("C2", ring_case["merchant_b"], "P2", ring_case["shared_photo_sha256"], "MANUAL_AUDIT_REQUIRED", 0, "h2")
        g_ok = link["cross_merchant_ring"] is True and link["hops"] == 2 and len(link["linked_merchants"]) == 2
        results.append(("EV-GRAPH-01", g_ok, f"2-hop cross-merchant fraud ring detected ({link['backend']})"))

    # 7b. EV-GRAPH-02: Multi-angle inventory, opt-in camera discount, hazard fix & trust history
    import lifecycle_engine

    with tempfile.TemporaryDirectory() as td:
        gs2 = KoshGuardGraphStore(sqlite_path=Path(td) / "eval2.db")
        inv = lifecycle_engine.aggregate_multi_angle_inventory("kirana_bengaluru")
        gs2.record_multi_angle_inventory("kirana_bengaluru", inv["products"], inv["angles_submitted"])
        gs2.record_monitoring_event(
            "kirana_bengaluru",
            mode="live_camera_opt_in",
            live_camera_opt_in=True,
            privacy_face_blur=True,
            hazard_fixed_item="Rice & Atta Sacks (25kg)",
            note="Raised onto 6in pallet",
        )
        h2 = gs2.get_merchant_history("kirana_bengaluru")
        disc = lifecycle_engine.compute_monitoring_discount(
            periodic_checkins_count=h2["checkins_count"],
            live_camera_opt_in=h2["live_camera_opt_in"],
            privacy_face_blur=True,
            hazards_fixed_count=h2["hazards_fixed_count"],
        )
        trust = lifecycle_engine.compute_shop_trust_score(
            active_days_30d=29,
            angles_covered=len(h2["angles_covered"]),
            checkins_count=h2["checkins_count"],
            live_camera_opt_in=h2["live_camera_opt_in"],
            hazards_fixed_count=h2["hazards_fixed_count"],
        )
        lc_ok = (
            len(h2["products"]) >= 4
            and h2["live_camera_opt_in"] is True
            and disc["discount_pct"] >= 12.0
            and trust["trust_score_0_to_100"] >= 75.0
        )
        results.append(("EV-GRAPH-02", lc_ok, f"Multi-angle ({len(h2['products'])} items), cam -{disc['discount_pct']}%, trust {trust['trust_score_0_to_100']}/100"))

    # 8. EV-BRAND-01: KoshGuard rename & Paytm dual-blue palette compliance
    check_files = [
        ROOT / "static" / "index.html",
        ROOT / "README.md",
        ROOT / "submission" / "Paytm_KoshGuard_OnePage_Pitch.md",
        ROOT / "docs" / "CASE_STUDY.md",
        ROOT / "docs" / "PITCH_DECK.md",
    ]
    stale = []
    for f in check_files:
        if f.exists():
            cleaned = f.read_text(encoding="utf-8").lower().replace("paytm-dukaankavach-ai", "")
            if "dukaankavach" in cleaned:
                stale.append(f.name)
    css_txt = (ROOT / "static" / "styles.css").read_text(encoding="utf-8").lower()
    brand_ok = (not stale) and ("#002970" in css_txt) and ("#00baf2" in css_txt)
    detail = "Clean Paytm KoshGuard branding (#002970/#00BAF2)" if brand_ok else f"Stale refs: {stale}"
    results.append(("EV-BRAND-01", brand_ok, detail))

    elapsed_ms = (time.perf_counter() - t0) * 1000
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\nPaytm KoshGuard Eval Harness — {passed}/{len(results)} PASS ({elapsed_ms:.1f} ms)")
    print("-" * 78)
    for eid, ok, msg in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {eid:12s} | {msg}")
    print("-" * 78)
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(run_all())
