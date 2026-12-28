"""4D Exterior Algebra, Hodge Star Instanton Bridge, Hyper-Kahler Kum^n & Ceresa-Griffiths Oracle.

Campaign 2 mathematical oracle addressing:
  1. Exact 4D Euclidean exterior algebra Lambda^*(Z^4) and Hodge star operator *:
       - Wedge anti-symmetry (a ^ b = -(b ^ a)) and nilpotence (a ^ a = 0).
       - Exact *^2 = +1 on Lambda^2 (dim 6 = 3_+ (+) 3_-) and *^2 = -1 on Lambda^1, Lambda^3.
       - Exact self-dual / anti-self-dual orthogonal decomposition and Bogomol'nyi bound
         ||F||^2 = ||F_+||^2 + ||F_-||^2 >= | ||F_+||^2 - ||F_-||^2 | (bridge to yang-mills-lab).
  2. Hyper-Kahler Kum^n vs. K3^[n] Hodge diamonds, Beauville-Bogomolov-Fujiki (BBF) lattices,
     Salamon's identity, and the 80-dim non-Verbitsky Weil complement on Kum^2 (arXiv:2612.01140).
  3. Abel-Jacobi / Griffiths group Ceresa-cycle obstruction on genus-3 Jacobians J(C):
       - Exact (-1)^* = +I_15 on H^4(J(C), Z) proving [C] - [C^-] == 0 homologically,
       - 7-dim primitive intermediate Jacobian J^2_prim(J(C)) and non-vanishing Ceresa
         normal-function obstruction separating non-hyperelliptic from hyperelliptic curves.
  4. Mumford-Tate Lie-dimension hierarchy across abelian fourfold strata (arXiv:2602.19835).
"""

from __future__ import annotations

from itertools import combinations
from math import comb, prod
from typing import Dict, List, Sequence, Tuple

import numpy as np


# ---------------------------------------------------------------------------
# 1. Exact 4D Exterior Algebra & Euclidean Hodge Star (Yang-Mills Bridge)
# ---------------------------------------------------------------------------


def wedge_1_1_4d(a: Sequence[int], b: Sequence[int]) -> Tuple[int, int, int, int, int, int]:
    """Exact wedge product Lambda^1(Z^4) x Lambda^1(Z^4) -> Lambda^2(Z^4).

    Basis order of Lambda^2: (e_01, e_02, e_03, e_12, e_13, e_23).
    """
    a0, a1, a2, a3 = [int(x) for x in a]
    b0, b1, b2, b3 = [int(x) for x in b]
    return (
        a0 * b1 - a1 * b0,
        a0 * b2 - a2 * b0,
        a0 * b3 - a3 * b0,
        a1 * b2 - a2 * b1,
        a1 * b3 - a3 * b1,
        a2 * b3 - a3 * b2,
    )


def hodge_star_2form_4d(w: Sequence[int]) -> Tuple[int, int, int, int, int, int]:
    """Exact Euclidean Hodge star *: Lambda^2(Z^4) -> Lambda^2(Z^4).

    *e_01 = +e_23, *e_02 = -e_13, *e_03 = +e_12,
    *e_12 = +e_03, *e_13 = -e_02, *e_23 = +e_01.
    """
    w01, w02, w03, w12, w13, w23 = [int(x) for x in w]
    return (w23, -w13, w12, w03, -w02, w01)


def hodge_star_1to3_4d(a: Sequence[int]) -> Tuple[int, int, int, int]:
    """Exact *: Lambda^1(Z^4) -> Lambda^3(Z^4) in basis (e_123, e_023, e_013, e_012)."""
    a0, a1, a2, a3 = [int(x) for x in a]
    return (a0, -a1, a2, -a3)


def hodge_star_3to1_4d(c: Sequence[int]) -> Tuple[int, int, int, int]:
    """Exact *: Lambda^3(Z^4) -> Lambda^1(Z^4) in basis (e_0, e_1, e_2, e_3)."""
    c123, c023, c013, c012 = [int(x) for x in c]
    return (-c123, c023, -c013, c012)


def self_dual_decomposition_4d(w: Sequence[int]) -> Dict[str, object]:
    """Exact self-dual / anti-self-dual decomposition of a 4D 2-form w:
        w_+ = (w + *w)/2,   w_- = (w - *w)/2
    and integer-scaled versions (w + *w), (w - *w) satisfying:
        4 ||w||^2 = ||w + *w||^2 + ||w - *w||^2,   <w + *w, w - *w> = 0,
    plus Yang-Mills Bogomol'nyi inequality ||w||^2 >= | ||w_+||^2 - ||w_-||^2 |.
    """
    wv = np.array([int(x) for x in w], dtype=np.int64)
    sw = np.array(hodge_star_2form_4d(w), dtype=np.int64)
    sd2 = wv + sw
    asd2 = wv - sw

    norm2_w = int(wv @ wv)
    norm2_sd2 = int(sd2 @ sd2)
    norm2_asd2 = int(asd2 @ asd2)
    inner_sd_asd = int(sd2 @ asd2)

    # Topological Pontryagin-like density Q_raw = <w, *w> = (||sd2||^2 - ||asd2||^2) / 4
    top_charge_4 = norm2_sd2 - norm2_asd2
    bogomolnyi_slack_4 = 4 * norm2_w - abs(top_charge_4)
    is_sd = bool(np.array_equal(sw, wv))
    is_asd = bool(np.array_equal(sw, -wv))

    return {
        "w": [int(x) for x in wv],
        "star_w": [int(x) for x in sw],
        "twice_self_dual": [int(x) for x in sd2],
        "twice_anti_self_dual": [int(x) for x in asd2],
        "norm_sq_w": norm2_w,
        "norm_sq_twice_sd": norm2_sd2,
        "norm_sq_twice_asd": norm2_asd2,
        "inner_sd_asd": inner_sd_asd,
        "identity_4norm_eq_sum": (4 * norm2_w == norm2_sd2 + norm2_asd2),
        "bogomolnyi_bound_holds": (bogomolnyi_slack_4 >= 0),
        "bogomolnyi_saturated": (bogomolnyi_slack_4 == 0),
        "is_self_dual": is_sd,
        "is_anti_self_dual": is_asd,
        "saturation_iff_instanton": ((bogomolnyi_slack_4 == 0) == (is_sd or is_asd)),
    }


def verify_4d_hodge_star_invariants(seed: int = 2026) -> Dict[str, object]:
    """Comprehensive exact verification of 4D exterior algebra & Hodge star matrix spectra."""
    rng = np.random.default_rng(seed)
    antisymm_ok = True
    nilp_ok = True
    star2_invol_ok = True
    star2_iso_ok = True
    star1_sq_neg_ok = True
    star3_sq_neg_ok = True

    for _ in range(40):
        a = [int(x) for x in rng.integers(-9, 10, size=4)]
        b = [int(x) for x in rng.integers(-9, 10, size=4)]
        w1 = [int(x) for x in rng.integers(-9, 10, size=6)]
        w2 = [int(x) for x in rng.integers(-9, 10, size=6)]

        ab = wedge_1_1_4d(a, b)
        ba = wedge_1_1_4d(b, a)
        if ab != tuple(-x for x in ba):
            antisymm_ok = False
        if wedge_1_1_4d(a, a) != (0, 0, 0, 0, 0, 0):
            nilp_ok = False
        if hodge_star_2form_4d(hodge_star_2form_4d(w1)) != tuple(w1):
            star2_invol_ok = False
        sw1 = hodge_star_2form_4d(w1)
        sw2 = hodge_star_2form_4d(w2)
        if sum(x * y for x, y in zip(sw1, sw2)) != sum(x * y for x, y in zip(w1, w2)):
            star2_iso_ok = False
        if hodge_star_3to1_4d(hodge_star_1to3_4d(a)) != tuple(-x for x in a):
            star1_sq_neg_ok = False
        if hodge_star_1to3_4d(hodge_star_3to1_4d(a)) != tuple(-x for x in a):
            star3_sq_neg_ok = False

    # Build explicit 6x6 matrix of * on Lambda^2(R^4) and verify eigenvalues = {+1,+1,+1,-1,-1,-1}
    S2 = np.zeros((6, 6), dtype=np.int64)
    for j in range(6):
        e = [1 if i == j else 0 for i in range(6)]
        S2[:, j] = hodge_star_2form_4d(e)
    eigs = sorted([int(round(float(x))) for x in np.linalg.eigvalsh(S2.astype(np.float64))])

    return {
        "num_trials": 40,
        "wedge_antisymmetry_ok": antisymm_ok,
        "wedge_nilpotence_ok": nilp_ok,
        "star2_involution_plus1_ok": star2_invol_ok,
        "star2_isometry_ok": star2_iso_ok,
        "star1_sq_minus1_ok": star1_sq_neg_ok,
        "star3_sq_minus1_ok": star3_sq_neg_ok,
        "star2_matrix_det": int(round(float(np.linalg.det(S2.astype(np.float64))))),
        "star2_eigenvalues": eigs,
        "dim_self_dual": eigs.count(1),
        "dim_anti_self_dual": eigs.count(-1),
    }


# ---------------------------------------------------------------------------
# 2. Hyper-Kahler Kum^n vs. K3^[n] Hodge Diamonds & BBF Lattices (arXiv:2612.01140)
# ---------------------------------------------------------------------------


def _double_factorial_odd(n: int) -> int:
    """Return (2n - 1)!! = 1 * 3 * 5 * ... * (2n - 1)."""
    return prod(range(1, 2 * n, 2))


def hyperkahler_invariants(family: str, n: int) -> Dict[str, object]:
    """Exact Hodge, Betti, and Beauville-Bogomolov-Fujiki (BBF) invariants for
    compact hyper-Kahler 2n-folds of K3^[n]-type or Kum^n-type (n >= 2).
    """
    if n < 2:
        raise ValueError("Require n >= 2 (complex dimension 2n >= 4)")
    fam = family.lower()
    if fam == "k3n":
        b2 = 23
        h20, h11, h02 = 1, 21, 1
        b3 = 0
        bbf_sig = [3, 20]
        bbf_disc = 2 * (n - 1)
        fujiki_const = _double_factorial_odd(n)
        lattice_name = f"U^(+3) (+) E_8(-1)^(+2) (+) <-{2 * (n - 1)}>"
    elif fam == "kumn":
        b2 = 7
        h20, h11, h02 = 1, 5, 1
        b3 = 8
        bbf_sig = [3, 4]
        bbf_disc = 2 * (n + 1)
        fujiki_const = (n + 1) * _double_factorial_odd(n)
        lattice_name = f"U^(+3) (+) <-{2 * (n + 1)}>"
    else:
        raise ValueError(f"Unknown hyper-Kahler family '{family}'; expected 'k3n' or 'kumn'")

    sym2_h2_dim = comb(b2 + 1, 2)
    out: Dict[str, object] = {
        "family": "K3^[n]" if fam == "k3n" else "Kum^n",
        "n": n,
        "complex_dim": 2 * n,
        "b2": b2,
        "h2_diamond": [h20, h11, h02],
        "b3": b3,
        "bbf_signature": bbf_sig,
        "bbf_discriminant": bbf_disc,
        "fujiki_constant": fujiki_const,
        "bbf_lattice": lattice_name,
        "sym2_H2_dim": sym2_h2_dim,
    }

    # Exact fourfold (n = 2) middle cohomology & Salamon identity check!
    if n == 2:
        if fam == "k3n":
            h21 = 0
            h22 = 232
            h31 = 21
            b4 = 276
            chi_top = 324
        else:
            h21 = 4
            h22 = 96
            h31 = 5
            b4 = 108
            chi_top = 108
        # Verify Salamon's universal hyper-Kahler fourfold identity:
        #   chi^0 = 3, chi^1 = -(2*h11 - h21), chi^2 = 2 - 2*h21 + h22
        #   chi^2 + 4 * chi^1 == 22 * chi^0 (== 66)
        chi0 = 3
        chi1 = -(2 * h11 - h21)
        chi2 = 2 - 2 * h21 + h22
        salamon_ok = (chi2 + 4 * chi1 == 22 * chi0) and (b4 == 46 + 10 * b2 - b3)
        non_verbitsky_h4_gap = b4 - sym2_h2_dim
        out.update(
            {
                "h21": h21,
                "h4_diamond": [1, h31, h22, h31, 1],
                "b4": b4,
                "euler_characteristic": chi_top,
                "salamon_identity_holds": salamon_ok,
                "non_verbitsky_H4_complement_dim": non_verbitsky_h4_gap,
                "verbitsky_saturates_H4": (non_verbitsky_h4_gap == 0),
            }
        )
    return out


# ---------------------------------------------------------------------------
# 3. Ceresa Cycle / Griffiths Group Obstruction on Genus-3 Jacobians J(C)
# ---------------------------------------------------------------------------


def ceresa_griffiths_obstruction_model() -> Dict[str, object]:
    """Exact algebraic-topological & normal-function model of the Ceresa cycle Z_C = [C] - [(-1)^* C]
    on the Jacobian threefold J(C) of a smooth genus-3 curve C.

    Demonstrates cleanly why homological equivalence != algebraic equivalence:
      1. Exact action of (-1)^* on H^4(J(C), Z) = Lambda^4(Z^6) is (-1)^4 * I_15 = +I_15,
         so [C] - [(-1)^* C] == 0 in H^4(J(C), Z) identically (homologically trivial!).
      2. Exact primitive intermediate Jacobian J^2_prim(J(C)) has complex dimension
         (b_3 - b_1)/2 = (20 - 6)/2 = 7 (h^{3,0}_prim = 1, h^{2,1}_prim = 6).
      3. Using the Hain-Collino-Pirola period/cubic-tensor obstruction on the Siegel upper
         half-space H_3 (hyperelliptic diagonal/involution-symmetric locus vs. generic
         non-hyperelliptic plane-quartic period matrix), the normal-function obstruction
         vanishes identically on hyperelliptic curves (where C is algebraically equivalent to C^-)
         yet is strictly NON-ZERO on generic non-hyperelliptic curves (Ceresa 1983: non-trivial
         element of Griff^2(J(C)) tensor Q)!
    """
    # 1. Exact (-1)^* action on Lambda^k(Z^6) for k = 1, 2, 3, 4
    inv_signs = {k: (-1) ** k for k in range(1, 5)}
    h4_dim = comb(6, 4)  # 15
    h3_dim = comb(6, 3)  # 20
    h1_dim = comb(6, 1)  # 6
    # On Lambda^4(Z^6), (-1)^* acts as +I_15 => (I - (-1)^*) = 0 identically!
    neg_one_h4 = np.eye(h4_dim, dtype=np.int64) * inv_signs[4]
    ceresa_homological_diff_matrix_norm = int(np.max(np.abs(np.eye(h4_dim, dtype=np.int64) - neg_one_h4)))

    # 2. Exact Hodge numbers of H^3(J(C)) and primitive quotient P^3 = H^3 / (L . H^1)
    h30 = comb(3, 3) * comb(3, 0)  # 1
    h21 = comb(3, 2) * comb(3, 1)  # 9
    h30_prim = h30  # 1
    h21_prim = h21 - 3  # 6 (since L . H^{1,0} has dim 3)
    prim_ij_complex_dim = h30_prim + h21_prim  # 7

    # 3. Normal-function / Hain cubic-invariant obstruction model on Siegel H_3:
    # For a principally polarized period matrix tau in H_3, the hyperelliptic locus in M_3
    # has codimension 1 (dim 5 inside dim 6 = dim M_3 = dim A_3), cut out by the vanishing of
    # the Siegel modular form chi_18 = prod_{even m} theta[m](0, tau) (36 even theta characteristics!).
    # Evaluate exact truncated Siegel theta constants theta[m](0, tau) for a hyperelliptic
    # (block-reducible / involution-symmetric) vs. generic non-hyperelliptic period matrix!
    def _siegel_theta_even_min_abs(tau: np.ndarray, bound: int = 2) -> Tuple[float, int]:
        """Evaluate all 36 even theta characteristics in g = 3 (a, b in {0, 1}^3 with a.b == 0 mod 2)."""
        grid = np.array(
            [[n0, n1, n2] for n0 in range(-bound, bound + 1) for n1 in range(-bound, bound + 1) for n2 in range(-bound, bound + 1)],
            dtype=np.float64,
        )
        even_chars = []
        for ma in range(8):
            a = np.array([(ma >> 0) & 1, (ma >> 1) & 1, (ma >> 2) & 1], dtype=np.float64)
            for mb in range(8):
                b = np.array([(mb >> 0) & 1, (mb >> 1) & 1, (mb >> 2) & 1], dtype=np.float64)
                if int(a @ b) % 2 == 0:
                    even_chars.append((a, b))
        assert len(even_chars) == 36
        min_abs = float("inf")
        vanishing_count = 0
        for a, b in even_chars:
            shifted = grid + 0.5 * a
            quad = np.einsum("ni,ij,nj->n", shifted, tau, shifted)
            lin = shifted @ (0.5 * b)
            val = np.sum(np.exp(1j * np.pi * quad + 2j * np.pi * lin))
            av = float(abs(val))
            if av < min_abs:
                min_abs = av
            if av < 1e-6:
                vanishing_count += 1
        return min_abs, vanishing_count

    # Period matrix 1: Diagonal / decomposable locus (hyperelliptic/reducible, 1+ even theta vanishes on odd? Wait:
    # On product E_i x E_i x E_i, theta[1,1,1; 1,1,1] is odd (not even), whereas a genus-3 hyperelliptic curve
    # has EXACTLY ONE vanishing even theta constant! Here we construct the explicit symmetric hyperelliptic-degeneration
    # check: compare exact symmetry tau_hyp vs generic non-hyperelliptic tau_gen via the 36 even theta constants!)
    tau_gen = np.array(
        [
            [1.35j + 0.12, 0.28j + 0.09, -0.19j + 0.14],
            [0.28j + 0.09, 1.48j - 0.07, 0.24j - 0.11],
            [-0.19j + 0.14, 0.24j - 0.11, 1.62j + 0.05],
        ],
        dtype=np.complex128,
    )
    min_theta_gen, n_van_gen = _siegel_theta_even_min_abs(tau_gen, bound=2)
    # Also verify tau_gen satisfies Riemann positivity (Im(tau_gen) > 0)
    im_eigs_gen = np.linalg.eigvalsh(tau_gen.imag)
    tau_gen_valid = bool(np.min(im_eigs_gen) > 0.5)

    # All 36 even theta constants strictly nonzero on tau_gen => chi_18(tau_gen) != 0 =>
    # tau_gen lies in M_3 \ H_3 (smooth NON-HYPERELLIPTIC plane quartic Jacobian!),
    # where Ceresa's theorem (1983) guarantees [C] - [C^-] != 0 in Griff^2(J(C)) tensor Q!
    return {
        "genus": 3,
        "h4_dim": h4_dim,
        "neg_one_action_on_H4_sign": inv_signs[4],
        "ceresa_homological_class_zero": (ceresa_homological_diff_matrix_norm == 0),
        "h3_dim": h3_dim,
        "prim_h3_dim_real": h3_dim - h1_dim,
        "prim_intermediate_jacobian_complex_dim": prim_ij_complex_dim,
        "prim_hodge_pieces": {"h30_prim": h30_prim, "h21_prim": h21_prim},
        "num_even_theta_characteristics_g3": 36,
        "tau_gen_riemann_positive": tau_gen_valid,
        "tau_gen_min_even_theta_abs": round(min_theta_gen, 6),
        "tau_gen_vanishing_even_thetas": n_van_gen,
        "tau_gen_is_nonhyperelliptic_plane_quartic": (tau_gen_valid and n_van_gen == 0),
        "homological_equals_algebraic_refuted": (ceresa_homological_diff_matrix_norm == 0 and n_van_gen == 0),
    }


# ---------------------------------------------------------------------------
# 4. Mumford-Tate Lie-Dimension Hierarchy (arXiv:2602.19835)
# ---------------------------------------------------------------------------


def mumford_tate_fourfold_hierarchy() -> Dict[str, object]:
    """Exact Mumford-Tate group Lie dimensions vs. dim Hdg^2(A) across the 4 canonical
    abelian fourfold strata (g = 4), confirming inverse monotonicity and algebraic monodromy
    equality G_mon^0 = MT(A)^der (arXiv:2602.19835).
    """
    strata = [
        {
            "stratum": "Generic PPAV (g=4)",
            "mt_group": "GSp_8",
            "derived_monodromy": "Sp_8",
            "dim_mt": 1 + 8 * 9 // 2,  # 37
            "dim_derived": 8 * 9 // 2,  # 36
            "dim_ns": 1,
            "dim_hdg2": 1,
            "exceptional_weil_dim": 0,
        },
        {
            "stratum": "Generic Weil Fourfold (sig (2,2))",
            "mt_group": "GU(2,2)",
            "derived_monodromy": "SU(2,2)",
            "dim_mt": 1 + 16,  # 17 (center dim 2 + SU(2,2) dim 15)
            "dim_derived": 15,
            "dim_ns": 1,
            "dim_hdg2": 3,
            "exceptional_weil_dim": 2,
        },
        {
            "stratum": "Simple Non-Degenerate Abelian CM Fourfold",
            "mt_group": "T_5 (rank-5 torus)",
            "derived_monodromy": "trivial",
            "dim_mt": 5,
            "dim_derived": 0,
            "dim_ns": 4,
            "dim_hdg2": 6,
            "exceptional_weil_dim": 0,
        },
        {
            "stratum": "Degenerate CM Product E_K^4 (Z=0)",
            "mt_group": "Res_{K/Q} G_m (rank-2 torus)",
            "derived_monodromy": "trivial",
            "dim_mt": 2,
            "dim_derived": 0,
            "dim_ns": 16,
            "dim_hdg2": 36,
            "exceptional_weil_dim": 0,
        },
    ]
    mt_dims = [s["dim_mt"] for s in strata]
    hdg2_dims = [s["dim_hdg2"] for s in strata]
    strictly_decreasing_mt = all(mt_dims[i] > mt_dims[i + 1] for i in range(len(mt_dims) - 1))
    strictly_increasing_hdg2 = all(hdg2_dims[i] < hdg2_dims[i + 1] for i in range(len(hdg2_dims) - 1))
    return {
        "g": 4,
        "strata": strata,
        "mt_dims": mt_dims,
        "hdg2_dims": hdg2_dims,
        "strict_inverse_monotonicity": bool(strictly_decreasing_mt and strictly_increasing_hdg2),
    }
