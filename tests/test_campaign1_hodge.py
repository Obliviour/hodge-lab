"""Regression & integrity tests for Campaign 1 JSON artifacts, Wiki ledger, and Lean 4 TCB."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data" / "campaign_1"


def test_campaign1_files_and_counts():
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    assert summary["total_experiments"] == 30
    assert summary["wave_counts"] == {"wave_1": 10, "wave_2": 10, "wave_3": 10}

    all_records = []
    for w in (1, 2, 3):
        wave_data = json.loads((DATA_DIR / f"wave_{w}.json").read_text(encoding="utf-8"))
        assert len(wave_data) == 10
        all_records.extend(wave_data)

    ids = [r["id"] for r in all_records]
    assert ids == [f"HC-{i:03d}" for i in range(1, 31)]


def test_campaign1_honest_refutations_and_twists_present():
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    assert set(summary["refuted_ids"]) == {"HC-007", "HC-013", "HC-022", "HC-024"}
    assert set(summary["surprising_twist_ids"]) == {"HC-009", "HC-015", "HC-019", "HC-025"}
    assert summary["verdict_counts"]["confirmed"] == 22
    assert summary["verdict_counts"]["surprising_twist"] == 4
    assert summary["verdict_counts"]["refuted"] == 4


def test_hypothesis_ledger_synced_with_campaign1_json():
    ledger = yaml.safe_load((REPO_ROOT / "wiki" / "research" / "hypothesis_ledger.yaml").read_text(encoding="utf-8"))
    hyps = [h for h in ledger["hypotheses"] if h.get("campaign") == 1]
    assert len(hyps) == 30

    json_records = []
    for w in (1, 2, 3):
        json_records.extend(json.loads((DATA_DIR / f"wave_{w}.json").read_text(encoding="utf-8")))

    for h, r in zip(hyps, json_records):
        assert h["id"] == r["id"]
        assert h["verdict"] == r["verdict"]
        assert h["title"] == r["title"]


def test_knowledge_graph_has_cross_millennium_bridges():
    kg = yaml.safe_load((REPO_ROOT / "wiki" / "graph" / "knowledge_graph.yaml").read_text(encoding="utf-8"))
    bridges = [b for node in kg["nodes"] for b in node.get("bridges_to", [])]
    assert "pnp:c5-geom-polytope" in bridges
    assert "pnp:c5-geom-spectral" in bridges
    assert "pnp:vp-vs-vnp" in bridges
    assert any(b.startswith("yang-mills:") for b in bridges)


def test_wiki_lint_passes_zero_errors():
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "wiki_lint.py")],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "errors=0" in proc.stdout


def test_lean_tcb_lexer_catches_forbidden_patterns():
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import agent_gate

    assert agent_gate.scan_lean_source("theorem foo : True := by sorry") != []
    assert agent_gate.scan_lean_source("axiom bad : False") != []
    assert agent_gate.scan_lean_source("theorem bar : 1 = 1 := by native_decide") != []
    # Comments mentioning forbidden words must be ignored
    assert agent_gate.scan_lean_source("-- zero sorry, zero axiom, zero native_decide\ntheorem ok : True := trivial") == []
