"""Dual-mode Knowledge & Fraud-Ring Graph Store for Paytm KoshGuard.

Uses **Neo4j** over Bolt when `NEO4J_URI` is reachable (isolated `:KG_*` labels so it never
collides with other databases), and falls back cleanly to a persistent **SQLite property graph**
at `data/koshguard_graph.db` with identical schema, 2-hop fraud-ring detection, and Cypher export.

Graph Schema:
  (:KG_Merchant)-[:HAS_DEVICE]->(:KG_Device)
  (:KG_Merchant)-[:IN_PINCODE]->(:KG_Pincode)<-[:AFFECTED]-(:KG_WeatherEvent)
  (:KG_Merchant)-[:HAS_BASELINE]->(:KG_PhotoHash)
  (:KG_Merchant)-[:RECEIVED_ALERT]->(:KG_Alert)
  (:KG_Merchant)-[:HOLDS_POLICY]->(:KG_Policy)-[:DISCLOSED]->(:KG_Exclusion)
  (:KG_Merchant)-[:FILED_CLAIM]->(:KG_Claim)-[:USES_PHOTO]->(:KG_PhotoHash)
  (:KG_Claim)-[:UNDER_POLICY]->(:KG_Policy)
  (:KG_Claim)-[:DECIDED_AS]->(:KG_Decision)
"""

from __future__ import annotations

import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_SQLITE_PATH = Path(__file__).resolve().parent / "data" / "koshguard_graph.db"
_lock = threading.Lock()


class KoshGuardGraphStore:
    def __init__(self, sqlite_path: Path | None = None) -> None:
        self.sqlite_path = sqlite_path or DEFAULT_SQLITE_PATH
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        self._neo4j_driver: Any = None
        self.backend = "sqlite_property_graph"
        self._init_sqlite()
        self._try_connect_neo4j()

    def _try_connect_neo4j(self) -> None:
        uri = os.environ.get("NEO4J_URI", "").strip()
        user = os.environ.get("NEO4J_USER", "").strip()
        password = os.environ.get("NEO4J_PASSWORD", "").strip()
        if not (uri and user and password):
            return
        if os.environ.get("KOSHGUARD_FORCE_SQLITE_GRAPH", "").strip() == "1":
            return
        try:
            from neo4j import GraphDatabase

            driver = GraphDatabase.driver(uri, auth=(user, password), connection_timeout=1.5)
            driver.verify_connectivity()
            self._neo4j_driver = driver
            self.backend = "neo4j_bolt"
            with driver.session() as s:
                for label in ("KG_Merchant", "KG_Policy", "KG_Claim", "KG_PhotoHash", "KG_Pincode", "KG_Decision"):
                    s.run(f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) REQUIRE n.id IS UNIQUE")
        except Exception:
            self._neo4j_driver = None
            self.backend = "sqlite_property_graph"

    def _init_sqlite(self) -> None:
        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS kg_nodes (
                    label TEXT NOT NULL,
                    node_id TEXT NOT NULL,
                    props_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (label, node_id)
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS kg_edges (
                    rel_type TEXT NOT NULL,
                    src_label TEXT NOT NULL,
                    src_id TEXT NOT NULL,
                    dst_label TEXT NOT NULL,
                    dst_id TEXT NOT NULL,
                    props_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (rel_type, src_label, src_id, dst_label, dst_id)
                )"""
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_kg_edges_dst ON kg_edges (rel_type, dst_label, dst_id)"
            )
            conn.commit()

    def _merge_node(self, label: str, node_id: str, props: dict[str, Any] | None = None) -> None:
        clean_props = {"id": node_id, **(props or {})}
        now = datetime.now(timezone.utc).isoformat()
        with _lock, sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """INSERT INTO kg_nodes (label, node_id, props_json, updated_at)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(label, node_id) DO UPDATE SET
                     props_json = excluded.props_json,
                     updated_at = excluded.updated_at""",
                (label, node_id, json.dumps(clean_props, default=str), now),
            )
            conn.commit()
        if self._neo4j_driver is not None:
            try:
                with self._neo4j_driver.session() as s:
                    s.run(
                        f"MERGE (n:{label} {{id: $id}}) SET n += $props, n.updated_at = $now",
                        id=node_id,
                        props=clean_props,
                        now=now,
                    )
            except Exception:
                pass

    def _merge_edge(
        self,
        rel_type: str,
        src_label: str,
        src_id: str,
        dst_label: str,
        dst_id: str,
        props: dict[str, Any] | None = None,
    ) -> None:
        clean_props = props or {}
        now = datetime.now(timezone.utc).isoformat()
        with _lock, sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """INSERT OR REPLACE INTO kg_edges
                   (rel_type, src_label, src_id, dst_label, dst_id, props_json, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (rel_type, src_label, src_id, dst_label, dst_id, json.dumps(clean_props, default=str), now),
            )
            conn.commit()
        if self._neo4j_driver is not None:
            try:
                with self._neo4j_driver.session() as s:
                    s.run(
                        f"MERGE (a:{src_label} {{id: $src_id}}) "
                        f"MERGE (b:{dst_label} {{id: $dst_id}}) "
                        f"MERGE (a)-[r:{rel_type}]->(b) "
                        f"SET r += $props, r.created_at = $now",
                        src_id=src_id,
                        dst_id=dst_id,
                        props=clean_props,
                        now=now,
                    )
            except Exception:
                pass

    def record_merchant(self, scenario: dict[str, Any]) -> None:
        mid = scenario["id"]
        self._merge_node(
            "KG_Merchant",
            mid,
            {
                "name": scenario.get("merchant_name"),
                "city": scenario.get("city"),
                "daily_avg_upi_inr": scenario.get("daily_avg_upi_inr"),
            },
        )
        sb = scenario.get("soundbox_id")
        if sb:
            self._merge_node("KG_Device", sb, {"type": "Paytm Soundbox"})
            self._merge_edge("HAS_DEVICE", "KG_Merchant", mid, "KG_Device", sb)
        city = scenario.get("city", "")
        import re

        pin_match = re.search(r"\b(\d{6})\b", city)
        if pin_match:
            pin = pin_match.group(1)
            self._merge_node("KG_Pincode", pin, {"city": city})
            self._merge_edge("IN_PINCODE", "KG_Merchant", mid, "KG_Pincode", pin)

    def seed_authoritative_weather(self, json_path: Path | None = None) -> int:
        path = json_path or (Path(__file__).resolve().parent / "data" / "authoritative" / "weather_monsoon_2025_karnataka.json")
        if not path.exists():
            return 0
        data = json.loads(path.read_text(encoding="utf-8"))
        count = 0
        for rec in data.get("records", []):
            pin = str(rec["pincode"])
            self._merge_node("KG_Pincode", pin, {"city": rec["city"], "lat": rec["lat"], "lon": rec["lon"]})
            for day in rec.get("top_5_rain_days", []):
                wid = f"ERA5-{pin}-{day['date']}"
                self._merge_node(
                    "KG_WeatherEvent",
                    wid,
                    {
                        "date": day["date"],
                        "rain_mm": day["rain_mm"],
                        "rain_hours": day.get("rain_hours"),
                        "source": "Open-Meteo ERA5",
                    },
                )
                self._merge_edge("AFFECTED", "KG_WeatherEvent", wid, "KG_Pincode", pin, {"rain_mm": day["rain_mm"]})
                count += 1
        return count

    def record_alert(self, merchant_id: str, event_title: str, decision: str, llm_called: bool) -> str:
        import hashlib

        aid = f"ALT-{hashlib.sha256(f'{merchant_id}:{event_title}:{decision}'.encode()).hexdigest()[:10]}"
        self._merge_node("KG_Alert", aid, {"title": event_title, "decision": decision, "llm_called": llm_called})
        self._merge_edge("RECEIVED_ALERT", "KG_Merchant", merchant_id, "KG_Alert", aid)
        return aid

    def record_underwrite(
        self,
        merchant_id: str,
        image_sha256: str,
        decision_hash: str,
        daily_rate: int,
        sum_insured: int,
        exclusions: list[str] | None = None,
    ) -> None:
        self._merge_node("KG_PhotoHash", image_sha256, {"kind": "baseline"})
        self._merge_edge("HAS_BASELINE", "KG_Merchant", merchant_id, "KG_PhotoHash", image_sha256)
        did = f"DEC-{decision_hash[:12]}"
        self._merge_node(
            "KG_Decision",
            did,
            {"stage": "underwrite", "decision_hash": decision_hash, "daily_rate": daily_rate, "sum_insured": sum_insured},
        )
        self._merge_edge("UNDERWRITE_DECISION", "KG_Merchant", merchant_id, "KG_Decision", did)
        for idx, exc in enumerate(exclusions or []):
            eid = f"EXC-{decision_hash[:8]}-{idx + 1}"
            self._merge_node("KG_Exclusion", eid, {"text": exc})
            self._merge_edge("DISCLOSED_BEFORE_BUY", "KG_Decision", did, "KG_Exclusion", eid)

    def record_policy(self, policy_number: str, merchant_id: str, insurer: str, sum_insured: int, daily_rate: int) -> None:
        self._merge_node(
            "KG_Policy",
            policy_number,
            {"insurer": insurer, "sum_insured_inr": sum_insured, "daily_rate_inr": daily_rate},
        )
        self._merge_edge("HOLDS_POLICY", "KG_Merchant", merchant_id, "KG_Policy", policy_number)

    def record_claim(
        self,
        claim_id: str,
        merchant_id: str,
        policy_number: str,
        image_sha256: str,
        decision: str,
        payout_inr: int,
        decision_hash: str,
    ) -> dict[str, Any]:
        self._merge_node("KG_PhotoHash", image_sha256, {"kind": "claim_evidence"})
        self._merge_node(
            "KG_Claim",
            claim_id,
            {"decision": decision, "payout_inr": payout_inr, "decision_hash": decision_hash},
        )
        self._merge_edge("FILED_CLAIM", "KG_Merchant", merchant_id, "KG_Claim", claim_id)
        self._merge_edge("USES_PHOTO", "KG_Claim", claim_id, "KG_PhotoHash", image_sha256)
        if policy_number:
            self._merge_edge("UNDER_POLICY", "KG_Claim", claim_id, "KG_Policy", policy_number)
        did = f"DEC-{decision_hash[:12]}"
        self._merge_node("KG_Decision", did, {"stage": "claim", "decision": decision, "payout_inr": payout_inr})
        self._merge_edge("DECIDED_AS", "KG_Claim", claim_id, "KG_Decision", did)
        return self.find_shared_photo_links(image_sha256)

    def find_shared_photo_links(self, photo_sha256: str) -> dict[str, Any]:
        """2-hop fraud-ring query: find all merchants & claims linked to the same photo hash."""
        if self._neo4j_driver is not None:
            try:
                with self._neo4j_driver.session() as s:
                    rows = s.run(
                        """
                        MATCH (m:KG_Merchant)-[:FILED_CLAIM]->(c:KG_Claim)-[:USES_PHOTO]->(:KG_PhotoHash {id: $h})
                        RETURN m.id AS merchant_id, c.id AS claim_id
                        """,
                        h=photo_sha256,
                    ).data()
                    merchants = sorted({r["merchant_id"] for r in rows})
                    return {
                        "backend": "neo4j_bolt",
                        "photo_sha256": photo_sha256,
                        "linked_claims": [r["claim_id"] for r in rows],
                        "linked_merchants": merchants,
                        "cross_merchant_ring": len(merchants) >= 2,
                        "hops": 2 if len(rows) >= 2 else 0,
                    }
            except Exception:
                pass

        with _lock, sqlite3.connect(self.sqlite_path) as conn:
            rows = conn.execute(
                """
                SELECT fc.src_id AS merchant_id, up.src_id AS claim_id
                FROM kg_edges up
                JOIN kg_edges fc
                  ON fc.rel_type = 'FILED_CLAIM'
                 AND fc.dst_label = 'KG_Claim'
                 AND fc.dst_id = up.src_id
                WHERE up.rel_type = 'USES_PHOTO'
                  AND up.dst_label = 'KG_PhotoHash'
                  AND up.dst_id = ?
                ORDER BY up.created_at ASC
                """,
                (photo_sha256,),
            ).fetchall()
        merchants = sorted({r[0] for r in rows})
        return {
            "backend": "sqlite_property_graph",
            "photo_sha256": photo_sha256,
            "linked_claims": [r[1] for r in rows],
            "linked_merchants": merchants,
            "cross_merchant_ring": len(merchants) >= 2,
            "hops": 2 if len(rows) >= 2 else 0,
        }

    def get_summary(self) -> dict[str, Any]:
        with _lock, sqlite3.connect(self.sqlite_path) as conn:
            node_counts = {
                lbl: cnt
                for lbl, cnt in conn.execute("SELECT label, COUNT(*) FROM kg_nodes GROUP BY label ORDER BY label")
            }
            edge_counts = {
                rel: cnt
                for rel, cnt in conn.execute("SELECT rel_type, COUNT(*) FROM kg_edges GROUP BY rel_type ORDER BY rel_type")
            }
        return {
            "backend": self.backend,
            "neo4j_configured": bool(os.environ.get("NEO4J_URI")),
            "total_nodes": sum(node_counts.values()),
            "total_edges": sum(edge_counts.values()),
            "nodes_by_label": node_counts,
            "edges_by_type": edge_counts,
        }

    def export_cypher(self) -> str:
        """Export current graph as idempotent Neo4j Cypher statements."""
        lines = []
        with _lock, sqlite3.connect(self.sqlite_path) as conn:
            for label, node_id, props_json in conn.execute("SELECT label, node_id, props_json FROM kg_nodes"):
                props = json.dumps(json.loads(props_json), ensure_ascii=False)
                lines.append(f"MERGE (n:{label} {{id: {json.dumps(node_id)}}}) SET n += {props};")
            for rel, sl, sid, dl, did, props_json in conn.execute(
                "SELECT rel_type, src_label, src_id, dst_label, dst_id, props_json FROM kg_edges"
            ):
                props = json.dumps(json.loads(props_json), ensure_ascii=False)
                lines.append(
                    f"MATCH (a:{sl} {{id: {json.dumps(sid)}}}), (b:{dl} {{id: {json.dumps(did)}}}) "
                    f"MERGE (a)-[r:{rel}]->(b) SET r += {props};"
                )
        return "\n".join(lines)


_graph_singleton: KoshGuardGraphStore | None = None


def get_graph_store() -> KoshGuardGraphStore:
    global _graph_singleton
    if _graph_singleton is None:
        _graph_singleton = KoshGuardGraphStore()
    return _graph_singleton
