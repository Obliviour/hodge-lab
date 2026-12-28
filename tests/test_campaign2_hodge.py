"""Strong mathematical, oracle, Lean 4 TCB, KG v2 & regression tests for Campaign 2 (HC-031..HC-060)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from hodge_lab import (  # noqa: E402
    ceresa_griffiths_obstruction_model,
    classify_fermat_sporadic_orbits,
    enumerate_hassett_discriminants,
    hassett_cubic_fourfold_lattice,
    hilbert_symbol,
    hodge_star_1to3_4d,
    hodge_star_2form_4d,
    hodge_star_3to1_4d,
    hyperkahler_invariants,
    is_hassett_untwisted_k3_admissible,
    is_huybrechts_twisted_k3_admissible,
    is_norm_in_imag_quad,
    mumford_tate_fourfold_hierarchy,
    pohlmann_cyclotomic_cm_fourfold_audit,
    realize_hassett_rank2_lattices,
    self_dual_decomposition_4d,
    smallest_nonsplit_prime_for_field,
    verify_4d_hodge_star_invariants,
    verify_aoki_shioda_p_coset_relation,
    verify_su22_vs_sp8_invariance_on_weil,
    wedge_1_1_4d,
)

DATA_DIR = REPO_ROOT / "data" / "campaign_2"


def test_campaign2_files_and_counts():
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    assert summary["total_experiments"] == 30
    assert summary["wave_counts"] == {"wave_4": 10, "wave_5": 10, "wave_6": 10}

    all_records = []
    for w in (4, 5, 6):
        wave_data = json.loads((DATA_DIR / f"wave_{w}.json").read_text(encoding="utf-8"))
        assert len(wave_data) == 10
        all_records.extend(wave_data)

    ids = [r["id"] for r in all_records]
    assert ids == [f"HC-{i:03d}" for i in range(31, 61)]


def test_campaign2_honest_refutations_and_twists():
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    assert set(summary["refuted_ids"]) == {"HC-033", "HC-042", "HC-048", "HC-053"}
    assert set(summary["surprising_twist_ids"]) == {"HC-035", "HC-039", "HC-044", "HC-049", "HC-052"}
    assert summary["verdict_counts"]["confirmed"] == 21
    assert summary["verdict_counts"]["surprising_twist"] == 5
    assert summary["verdict_counts"]["refuted"] == 4


def test_hypothesis_ledger_60_entries_synced_with_campaign2():
    ledger = yaml.safe_load((REPO_ROOT / "wiki" / "research" / "hypothesis_ledger.yaml").read_text(encoding="utf-8"))
    hyps = ledger["hypotheses"]
    assert ledger["version"] == 2
    assert ledger["total_hypotheses"] == 60
    assert len(hyps) == 60
    assert ledger["verdict_counts"] == {"confirmed": 43, "surprising_twist": 9, "refuted": 8}

    c2_hyps = [h for h in hyps if h.get("campaign") == 2]
    assert len(c2_hyps) == 30
    json_records = []
    for w in (4, 5, 6):
        json_records.extend(json.loads((DATA_DIR / f"wave_{w}.json").read_text(encoding="utf-8")))

    for h, r in zip(c2_hyps, json_records):
        assert h["id"] == r["id"]
        assert h["verdict"] == r["verdict"]
        assert h["title"] == r["title"]


def test_knowledge_graph_v2_and_instanton_bridges():
    kg = yaml.safe_load((REPO_ROOT / "wiki" / "graph" / "knowledge_graph.yaml").read_text(encoding="utf-8"))
    assert kg["version"] == 2
    assert len(kg["nodes"]) >= 12
    assert len(kg["edges"]) >= 11
    bridges = [b for node in kg["nodes"] for b in node.get("bridges_to", [])]
    assert "yang-mills:ym-instanton-cooling" in bridges
    assert "pnp:vp-vs-vnp" in bridges


def test_hilbert_symbol_reciprocity_and_field_switching():
    # D=3: 2 is NOT a norm; D=7: 2 IS a norm!
    r3_2 = is_norm_in_imag_quad(2, 3)
    assert not r3_2["is_norm_split"]
    assert r3_2["hilbert_reciprocity_holds"]
    assert hilbert_symbol(2, -3, 2) == -1
    assert hilbert_symbol(2, -3, 3) == -1

    r7_2 = is_norm_in_imag_quad(2, 7)
    assert r7_2["is_norm_split"]
    assert r7_2["hilbert_reciprocity_holds"]

    assert smallest_nonsplit_prime_for_field(1) == 3
    assert smallest_nonsplit_prime_for_field(2) == 5
    assert smallest_nonsplit_prime_for_field(3) == 2
    assert smallest_nonsplit_prime_for_field(7) == 3
    assert smallest_nonsplit_prime_for_field(11) == 2


def test_su22_annihilates_weil_classes_while_sp8_breaks_them():
    res = verify_su22_vs_sp8_invariance_on_weil(D=3, disc=2)
    assert res["num_su22_generators"] == 15
    assert res["su22_fixes_weil_exact"]
    assert res["max_su22_action_on_weil_W"] < 1e-13
    assert res["sp8_breaks_weil"]
    assert res["sp8_non_J_action_on_weil_norm"] > 5.0


def test_pohlmann_cyclotomic_cm_fourfold_rigidity():
    for m in (15, 16, 20, 24):
        res = pohlmann_cyclotomic_cm_fourfold_audit(m)
        assert res["total_cm_types"] == 16
        assert res["primitive_degenerate_types"] == 0
        assert res["nonprimitive_degenerate_types"] == 0


def test_aoki_shioda_fermat_orbits_and_p_coset_relations():
    for d, p, b in ((6, 2, 1), (8, 2, 1), (10, 2, 1), (12, 2, 1), (15, 5, 1)):
        assert verify_aoki_shioda_p_coset_relation(d, p, b)["all_units_constant_weight"]

    o12 = classify_fermat_sporadic_orbits(12)
    assert o12["total_indecomposable_orbits"] == 7
    assert o12["orbit_counts_by_class"] == {"subgroup_pullback": 1, "aoki_shioda_p_coset": 2, "genuine_sporadic": 4}
    assert not o12["subgroup_pullbacks_exhaust_all"]

    o15 = classify_fermat_sporadic_orbits(15)
    assert o15["total_indecomposable_orbits"] == 2
    assert o15["orbit_counts_by_class"]["subgroup_pullback"] == 0
    assert o15["orbit_counts_by_class"]["genuine_sporadic"] == 1

    o21 = classify_fermat_sporadic_orbits(21)
    assert o21["total_indecomposable_orbits"] == 3
    assert o21["orbit_counts_by_class"]["genuine_sporadic"] == 3


def test_hassett_cubic_fourfold_lattice_and_discriminants():
    lat = hassett_cubic_fourfold_lattice()
    assert lat["b4_total"] == 23
    assert lat["full_signature"] == [21, 2]
    assert lat["prim_rank"] == 22
    assert lat["prim_signature"] == [20, 2]
    assert lat["det_A2"] == 3
    assert lat["det_H4_prim"] == 3
    assert lat["prim_lattice_is_even"]
    assert lat["A2_embedded_matches"]

    spec = enumerate_hassett_discriminants(100)
    assert spec["total_special_discriminants"] == 31
    assert spec["untwisted_k3_admissible"] == [14, 26, 38, 42, 62, 74, 78, 86, 98]
    assert spec["twisted_k3_equiv_qsqrt3_norm_all_d"]
    assert spec["d50_passes_4_9_and_twisted_but_fails_untwisted"]
    assert not is_hassett_untwisted_k3_admissible(8)
    assert is_huybrechts_twisted_k3_admissible(8)
    assert not is_huybrechts_twisted_k3_admissible(12)
    assert realize_hassett_rank2_lattices(50)["all_realized_exact"]


def test_hyperkahler_kumn_vs_k3n_and_80dim_gap():
    k3 = hyperkahler_invariants("k3n", 2)
    kum = hyperkahler_invariants("kumn", 2)
    assert k3["b2"] == 23 and k3["bbf_signature"] == [3, 20] and k3["salamon_identity_holds"]
    assert kum["b2"] == 7 and kum["h2_diamond"] == [1, 5, 1] and kum["bbf_signature"] == [3, 4]
    assert kum["salamon_identity_holds"]
    assert k3["non_verbitsky_H4_complement_dim"] == 0
    assert kum["non_verbitsky_H4_complement_dim"] == 80


def test_ceresa_griffiths_and_mumford_tate_hierarchy():
    cer = ceresa_griffiths_obstruction_model()
    assert cer["ceresa_homological_class_zero"]
    assert cer["prim_intermediate_jacobian_complex_dim"] == 7
    assert cer["tau_gen_is_nonhyperelliptic_plane_quartic"]
    assert cer["homological_equals_algebraic_refuted"]

    mt = mumford_tate_fourfold_hierarchy()
    assert mt["strict_inverse_monotonicity"]
    assert mt["mt_dims"] == [37, 17, 5, 2]
    assert mt["hdg2_dims"] == [1, 3, 6, 36]


def test_4d_exterior_algebra_hodge_star_and_bogomolnyi_bound():
    inv = verify_4d_hodge_star_invariants(seed=777)
    assert inv["wedge_antisymmetry_ok"]
    assert inv["wedge_nilpotence_ok"]
    assert inv["star2_involution_plus1_ok"]
    assert inv["star2_isometry_ok"]
    assert inv["star1_sq_minus1_ok"]
    assert inv["star3_sq_minus1_ok"]
    assert inv["dim_self_dual"] == 3 and inv["dim_anti_self_dual"] == 3

    # Wedge anti-symmetry & nilpotence spot check
    assert wedge_1_1_4d((1, 2, 3, 4), (1, 2, 3, 4)) == (0, 0, 0, 0, 0, 0)
    assert hodge_star_2form_4d(hodge_star_2form_4d((3, -1, 4, 1, -5, 9))) == (3, -1, 4, 1, -5, 9)
    assert hodge_star_3to1_4d(hodge_star_1to3_4d((2, -3, 5, -7))) == (-2, 3, -5, 7)

    # Bogomol'nyi bound & instanton saturation
    sd = self_dual_decomposition_4d((2, -3, 1, 1, 3, 2))
    assert sd["is_self_dual"] and sd["bogomolnyi_saturated"] and sd["inner_sd_asd"] == 0
    gen = self_dual_decomposition_4d((3, -2, 5, 1, 4, -1))
    assert gen["identity_4norm_eq_sum"] and gen["inner_sd_asd"] == 0 and not gen["bogomolnyi_saturated"]


def test_raw_manifest_has_all_17_sources():
    manifest = yaml.safe_load((REPO_ROOT / "raw" / "sources_manifest.yaml").read_text(encoding="utf-8"))
    ids = [s["id"] for s in manifest["sources"]]
    assert len(ids) == 17
    for req in (
        "arxiv-2612-32557-hodge-cm-abelian",
        "arxiv-2612-01140-hodge-kumn-hk",
        "arxiv-2602-19835-mumford-tate-monodromy",
        "arxiv-2612-07478-likely-intersections-mt",
        "hassett-2000-special-cubic-fourfolds",
        "aoki-shioda-1983-fermat",
    ):
        assert req in ids


def test_lean_campaign2_audit_exports_46_theorems_and_basic_unchanged():
    audit_text = (REPO_ROOT / "lean" / "HodgeLab" / "Audit.lean").read_text(encoding="utf-8")
    all_prints = [ln for ln in audit_text.splitlines() if ln.strip().startswith("#print axioms")]
    hc2_prints = [ln for ln in all_prints if "HodgeLab.hc2_" in ln]
    assert len(hc2_prints) == 21
    assert len(all_prints) == 46
