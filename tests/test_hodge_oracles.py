"""Unit & mathematical invariant tests for all 4 core Hodge Conjecture oracles."""

from __future__ import annotations

import numpy as np
import pytest

from hodge_lab import (
    analyze_cochain_hodge,
    analyze_fermat_hypersurface,
    complete_intersection_hodge_diamond,
    compute_divisor_product_span,
    compute_rational_hodge_classes,
    construct_explicit_weil_basis,
    construct_generic_pp_abelian_variety,
    construct_indefinite_kahler_torus,
    construct_nonprojective_kahler_torus,
    construct_nonsplit_weil_fourfold,
    construct_weil_fourfold,
    cup_product_pairing_h4,
    hypersurface_hodge_diamond,
    moore_torsion_complex,
    rp2_complex,
    smith_normal_form,
    sphere_s2_complex,
    stickelberger_kernel_analysis,
    torus_t2_complex,
    verify_riemann_relations,
)


def test_k3_and_cy3_exact_hodge_diamonds():
    k3 = hypersurface_hodge_diamond(2, 4)
    assert k3.middle_hodge_vector() == [1, 20, 1]
    assert k3.betti_numbers() == [1, 0, 22, 0, 1]
    assert k3.euler_characteristic() == 24
    assert k3.check_hodge_symmetry() and k3.check_serre_duality() and k3.check_hard_lefschetz()

    cy3 = hypersurface_hodge_diamond(3, 5)
    assert cy3.middle_hodge_vector() == [1, 101, 101, 1]
    assert cy3.betti_numbers() == [1, 0, 1, 204, 1, 0, 1]
    assert cy3.euler_characteristic() == -200


def test_hirzebruch_complete_intersections_parity():
    # K3 complete intersections (2,3) in P^4 and (2,2,2) in P^5 match quartic K3 identically
    k3 = hypersurface_hodge_diamond(2, 4)
    assert complete_intersection_hodge_diamond(2, (2, 3)).h == k3.h
    assert complete_intersection_hodge_diamond(2, (2, 2, 2)).h == k3.h
    # CY3 complete intersections
    cy24 = complete_intersection_hodge_diamond(3, (2, 4))
    assert cy24.get(2, 1) == 89 and cy24.euler_characteristic() == -176
    cy33 = complete_intersection_hodge_diamond(3, (3, 3))
    assert cy33.get(2, 1) == 73 and cy33.euler_characteristic() == -144


def test_fourfold_hodge_level_jump():
    assert hypersurface_hodge_diamond(4, 3).hodge_level() == 2
    assert hypersurface_hodge_diamond(4, 4).hodge_level() == 2
    assert hypersurface_hodge_diamond(4, 5).hodge_level() == 2
    x46 = hypersurface_hodge_diamond(4, 6)
    assert x46.get(4, 0) == 1
    assert x46.hodge_level() == 4


def test_discrete_hodge_laplacian_sphere_and_torus():
    s2 = analyze_cochain_hodge(sphere_s2_complex())
    assert s2["chain_sq_zero_residual"] == 0
    assert s2["harmonic_dims_Q"] == [1, 0, 1]
    assert s2["torsion_H1_Z"] == []
    assert s2["hodge_orth_residual"] < 1e-12

    t2 = analyze_cochain_hodge(torus_t2_complex(3))
    assert t2["chain_sq_zero_residual"] == 0
    assert t2["harmonic_dims_Q"] == [1, 2, 1]
    assert t2["c1_decomp_dims"]["total"] == t2["c1_decomp_dims"]["expected"]
    assert t2["hodge_orth_residual"] < 1e-12


def test_integral_torsion_rp2_and_moore_spaces():
    rp2 = analyze_cochain_hodge(rp2_complex())
    assert rp2["chain_sq_zero_residual"] == 0
    assert rp2["harmonic_dims_Q"] == [1, 0, 0]
    assert rp2["torsion_H1_Z"] == [2]
    assert rp2["has_integral_torsion"] is True

    for p in (2, 3, 5, 7):
        mp = analyze_cochain_hodge(moore_torsion_complex(p))
        assert mp["harmonic_dims_Q"] == [1, 0, 0]
        assert mp["torsion_H1_Z"] == [p]


def test_smith_normal_form_exact():
    mat = np.array([[2, 4, 4], [-6, 6, 12], [10, -4, -16]], dtype=np.int64)
    assert smith_normal_form(mat) == [2, 6, 12]


def test_fermat_griffiths_exact_parity():
    for n in (2, 4):
        for d in (3, 4, 5, 6):
            hd = hypersurface_hodge_diamond(n, d)
            sh = analyze_fermat_hypersurface(n, d, compute_full_A=True)
            assert sh["h_prim_mm"] == hd.get(n // 2, n // 2) - 1
            assert sh["total_A_prim"] == hd.betti(n) - 1


def test_fermat_shioda_prime_degree_vs_composite():
    # Primes 3, 5, 7 have 0 indecomposables and 100% complete decomposability
    for p in (3, 5, 7):
        res = analyze_fermat_hypersurface(4, p, compute_full_A=False)
        assert res["indecomposable_dim"] == 0
        assert res["completely_decomposable_dim"] == res["B_prim_dim"]
        assert stickelberger_kernel_analysis(p)["kernel_nullity_Q"] == 0

    # Composite d=6 breaks decomposability with [1,1,4,4,4,4]
    res6 = analyze_fermat_hypersurface(4, 6, compute_full_A=False)
    assert res6["indecomposable_dim"] == 30
    assert stickelberger_kernel_analysis(6)["kernel_nullity_Q"] == 1

    # Prime power d=9 surprise: non-standard classes exist, yet 100% inductively decomposable!
    res9 = analyze_fermat_hypersurface(4, 9, compute_full_A=False)
    assert res9["B_prim_dim"] == 8000
    assert res9["completely_decomposable_dim"] == 5120
    assert res9["inductively_decomposable_dim"] == 8000
    assert res9["indecomposable_dim"] == 0


def test_fermat_sporadic_orbits_d12_d15_d21():
    r12 = analyze_fermat_hypersurface(4, 12, compute_full_A=False)
    assert r12["indecomposable_dim"] == 3570
    assert r12["num_indecomposable_galois_orbits"] == 7

    r15 = analyze_fermat_hypersurface(4, 15, compute_full_A=False)
    assert r15["indecomposable_dim"] == 2160
    assert r15["num_indecomposable_galois_orbits"] == 2

    r21 = analyze_fermat_hypersurface(4, 21, compute_full_A=False)
    assert r21["B_prim_dim"] == 215120
    assert r21["indecomposable_dim"] == 8640
    assert r21["num_indecomposable_galois_orbits"] == 3


def test_voisin_nonprojective_kahler_torus():
    np_t = construct_nonprojective_kahler_torus()
    h1 = compute_rational_hodge_classes(np_t, 1)
    assert h1["h_pp_dim"] == 4
    assert h1["hdg_dim_Q"] == 0

    ind_t = construct_indefinite_kahler_torus()
    h1_ind = compute_rational_hodge_classes(ind_t, 1)
    rr_ind = verify_riemann_relations(ind_t.omega, ind_t.polarization)
    assert h1_ind["hdg_dim_Q"] == 1
    assert rr_ind["riemann_1_residual"] < 1e-12
    assert rr_ind["is_valid_polarization"] is False


def test_abelian_threefold_no_weil_classes():
    pp3 = construct_generic_pp_abelian_variety(3)
    rr = verify_riemann_relations(pp3.omega, pp3.polarization)
    assert rr["is_valid_polarization"] is True
    h1 = compute_rational_hodge_classes(pp3, 1)
    h2 = compute_rational_hodge_classes(pp3, 2)
    sp = compute_divisor_product_span(h1["basis_Z"], 3)
    assert h1["hdg_dim_Q"] == 1
    assert sp["sym2_image_dim"] == h2["hdg_dim_Q"] == 1


def test_weil_fourfold_split_and_nonsplit_exceptional_classes():
    for torus_fn in (construct_weil_fourfold, construct_nonsplit_weil_fourfold):
        w4 = torus_fn()
        rr = verify_riemann_relations(w4.omega, w4.polarization)
        assert rr["is_valid_polarization"] is True
        h1 = compute_rational_hodge_classes(w4, 1)
        h2 = compute_rational_hodge_classes(w4, 2)
        sp = compute_divisor_product_span(h1["basis_Z"], 4)
        assert h1["hdg_dim_Q"] == 1
        assert sp["sym2_image_dim"] == 1
        assert h2["hdg_dim_Q"] == 3
        assert h2["max_hodge_residual"] < 1e-12


def test_weil_cm_degeneration_and_cup_pairing():
    w4_cm = construct_weil_fourfold(Z=np.zeros((2, 2), dtype=np.complex128))
    h1_cm = compute_rational_hodge_classes(w4_cm, 1)
    h2_cm = compute_rational_hodge_classes(w4_cm, 2)
    sp_cm = compute_divisor_product_span(h1_cm["basis_Z"], 4)
    assert h1_cm["hdg_dim_Q"] == 16
    assert h2_cm["hdg_dim_Q"] == 36
    assert sp_cm["sym2_image_dim"] == 36

    wb = construct_explicit_weil_basis(1.0)
    assert wb.shape == (70, 2)
    assert cup_product_pairing_h4(wb[:, 0], wb[:, 0]) == pytest.approx(8.0)
    assert cup_product_pairing_h4(wb[:, 1], wb[:, 1]) == pytest.approx(8.0)
    assert cup_product_pairing_h4(wb[:, 0], wb[:, 1]) == pytest.approx(0.0)
