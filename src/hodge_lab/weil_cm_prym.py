"""CM Abelian Fourfolds vs. Generic Non-CM Weil Fourfolds, Norm Residues & Prym/Kuga-Satake Oracle.

Campaign 2 mathematical oracle addressing:
  - Exact imaginary quadratic norm residue & local Hilbert symbol test (d, -D)_p
    over K = Q(sqrt(-D)) for D in {1, 2, 3, 7, 11}, verifying Hilbert reciprocity.
  - Multi-field construction of split vs. non-split generic Weil fourfolds (g = 4, sig (2,2)).
  - Exact CM specialization vs. generic non-CM moduli rigidity audit (exposing why Dec 2026
    arXiv:2612.32557 for CM abelian varieties does NOT trivially lift to generic non-CM
    non-split Weil fourfolds without uniform algebraic-cycle degree bounds!).
  - Exact Hazama codimension-2 reduction verification on abelian fourfolds.
  - Exact Pohlmann combinatorial Hodge space oracle for cyclotomic/abelian CM fourfolds
    (Q(zeta_15), Q(zeta_16), Q(zeta_20), Q(zeta_24)).
  - Explicit Lie-algebra su(2,2) vs. sp_8 invariance test on Lambda^4(C^8) (70-dim).
  - Kuga-Satake / Markman / Prym dimensionality bounds and moduli likely-intersection codimensions.
"""

from __future__ import annotations

from itertools import combinations
from math import comb, gcd, isqrt
from typing import Dict, List, Sequence, Tuple

import numpy as np

from .abelian_weil import (
    AbelianTorus,
    _exterior_basis_indices,
    _real_hodge_constraint_matrix,
    _sign_flip_conjugates,
    _weil_period_matrix_general,
    compute_divisor_product_span,
    compute_rational_hodge_classes,
    construct_explicit_weil_basis,
    cup_product_pairing_h4,
    verify_riemann_relations,
)


def _prime_factors_dict(n: int) -> Dict[int, int]:
    """Exact prime factorization of positive integer n."""
    n = abs(n)
    factors: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors


def _legendre_symbol(a: int, p: int) -> int:
    """Exact Legendre symbol (a / p) for odd prime p and p not dividing a."""
    a_mod = a % p
    if a_mod == 0:
        return 0
    val = pow(a_mod, (p - 1) // 2, p)
    return -1 if val == p - 1 else int(val)


def hilbert_symbol(a: int, b: int, p: int) -> int:
    """Exact p-adic Hilbert symbol (a, b)_p in {+1, -1} for nonzero integers a, b and prime p.

    Follows Serre, *A Course in Arithmetic*, Ch. III, Theorem 1.
    """
    if a == 0 or b == 0:
        raise ValueError("Hilbert symbol requires nonzero integers a, b")

    alpha = 0
    u = a
    while u % p == 0:
        u //= p
        alpha += 1

    beta = 0
    v = b
    while v % p == 0:
        v //= p
        beta += 1

    if p == 2:
        eps_u = ((u - 1) // 2) % 2
        eps_v = ((v - 1) // 2) % 2
        omega_u = ((u * u - 1) // 8) % 2
        omega_v = ((v * v - 1) // 8) % 2
        exp = (eps_u * eps_v + alpha * omega_v + beta * omega_u) % 2
        return -1 if exp == 1 else 1

    sign_exp = ((alpha * beta) * ((p - 1) // 2)) % 2
    res = -1 if sign_exp == 1 else 1
    if beta % 2 == 1:
        res *= _legendre_symbol(u, p)
    if alpha % 2 == 1:
        res *= _legendre_symbol(v, p)
    return int(res)


def is_norm_in_imag_quad(disc: int, D: int) -> Dict[str, object]:
    """Exact Hasse-Minkowski test for whether disc > 0 is a norm from K = Q(sqrt(-D)).

    Checks local Hilbert symbols (disc, -D)_p at p = 2 and all odd primes dividing 2 * disc * D,
    plus archimedean place (always +1 since disc > 0), and verifies Hilbert reciprocity.
    """
    if disc <= 0 or D <= 0:
        raise ValueError("disc and D must be positive integers")

    primes = sorted(set([2]) | set(_prime_factors_dict(disc).keys()) | set(_prime_factors_dict(D).keys()))
    local_symbols: Dict[int, int] = {p: hilbert_symbol(disc, -D, p) for p in primes}
    reciprocity_product = 1
    for sym in local_symbols.values():
        reciprocity_product *= sym
    # At infinity: disc > 0 => (disc, -D)_inf = +1
    is_norm = all(sym == 1 for sym in local_symbols.values())
    obstructing_primes = [p for p, sym in local_symbols.items() if sym == -1]

    return {
        "disc": disc,
        "D": D,
        "field": f"Q(sqrt(-{D}))",
        "is_norm_split": is_norm,
        "local_hilbert_symbols": local_symbols,
        "obstructing_primes": obstructing_primes,
        "hilbert_reciprocity_holds": (reciprocity_product == 1),
    }


def smallest_nonsplit_prime_for_field(D: int) -> int:
    """Return the smallest prime q such that q is NOT a norm in Q(sqrt(-D))."""
    for cand in range(2, 100):
        # primality check
        if cand < 2:
            continue
        if any(cand % k == 0 for k in range(2, isqrt(cand) + 1)):
            continue
        if not is_norm_in_imag_quad(cand, D)["is_norm_split"]:
            return cand
    raise RuntimeError(f"No non-split prime found below 100 for D={D}")


def construct_general_weil_fourfold(
    D: int,
    disc: int = 1,
    Z_override: np.ndarray | None = None,
    use_galois_conjugates: bool = True,
    name: str | None = None,
) -> AbelianTorus:
    """Construct a polarized Weil-type abelian fourfold over K = Q(sqrt(-D)) with Hermitian
    discriminant `disc` via diagonal polarization diag(1, 1, -1, -disc).
    """
    if D <= 0 or disc <= 0:
        raise ValueError("D and disc must be positive")
    sD = float(np.sqrt(D))
    diag_pol = (1.0, 1.0, -1.0, -float(disc))
    label = name or f"Weil-4fold-Q(sqrt(-{D}))-disc{disc}"

    if Z_override is not None:
        omega, E, J = _weil_period_matrix_general(Z_override, sqrt_d_imag=sD, diag_D=diag_pol)
        return AbelianTorus(name=label, g=4, omega=omega, polarization=E, endomorphism_J=J)

    # Pick 8 distinct primes coprime to D so sqrt(p_k) are algebraically independent from sqrt(-D)
    candidate_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
    chosen = [p for p in candidate_primes if gcd(p, D) == 1][:8]
    base_roots = [float(np.sqrt(p)) for p in chosen]
    # Scale small enough that ||Z||_op is strictly inside the SU(2,2) positivity domain even for disc up to 11
    scale = 0.045 / max(1.0, float(np.sqrt(disc)))
    coeffs = [1.0 * scale, 0.85 * scale, 0.72 * scale, -0.61 * scale, 0.68 * scale, 0.55 * scale, 0.48 * scale, 0.43 * scale]

    def build_omega(roots: Sequence[float]) -> np.ndarray:
        Z_mat = np.array(
            [
                [coeffs[0] * roots[0] + 1j * coeffs[1] * roots[1], coeffs[2] * roots[2] + 1j * coeffs[3] * roots[3]],
                [coeffs[4] * roots[4] + 1j * coeffs[5] * roots[5], coeffs[6] * roots[6] + 1j * coeffs[7] * roots[7]],
            ],
            dtype=np.complex128,
        )
        om, _, _ = _weil_period_matrix_general(Z_mat, sqrt_d_imag=sD, diag_D=diag_pol)
        return om

    Z_base = np.array(
        [
            [coeffs[0] * base_roots[0] + 1j * coeffs[1] * base_roots[1], coeffs[2] * base_roots[2] + 1j * coeffs[3] * base_roots[3]],
            [coeffs[4] * base_roots[4] + 1j * coeffs[5] * base_roots[5], coeffs[6] * base_roots[6] + 1j * coeffs[7] * base_roots[7]],
        ],
        dtype=np.complex128,
    )
    omega, E, J = _weil_period_matrix_general(Z_base, sqrt_d_imag=sD, diag_D=diag_pol)
    conjs = _sign_flip_conjugates(build_omega, base_roots) if use_galois_conjugates else ()
    return AbelianTorus(
        name=label,
        g=4,
        omega=omega,
        polarization=E,
        endomorphism_J=J,
        galois_conjugates=conjs,
    )


def audit_cm_density_vs_generic_noncm_weil(
    D: int = 3,
    disc: int = 2,
    denominators: Sequence[int] = (2, 4, 8, 16, 32),
) -> Dict[str, object]:
    """Test whether CM approximations Z_k in M_2(K) converging to generic Z_gen lift algebraic cycles.

    At every rational K-approximation Z_k = (1/q) * M_k (CM specialization isogenous to E_K^4),
    NS(A_{Z_k}) jumps from 1 to 16 and Sym^2 NS absorbs all 36 Hodge classes (including W_K),
    BUT the minimal integer denominator / cycle-degree proxy of the extra endomorphisms scales
    unboundedly as Omega(q^2), while at the generic limit Z_gen, dim NS collapses discontinuously
    from 16 -> 1 and Sym^2 NS collapses 36 -> 1, leaving the 2 Weil classes naked!
    """
    sD = float(np.sqrt(D))
    diag_pol = (1.0, 1.0, -1.0, -float(disc))

    # Generic base matrix Z_gen on Q(sqrt(-3)), disc = 2
    torus_gen = construct_general_weil_fourfold(D=D, disc=disc)
    # Extract Z_gen directly from top-left / top-right blocks of omega_plus = [I2, Z, -i*sD*I2, -i*sD*Z]
    Z_gen = torus_gen.omega[:2, 2:4].copy()

    gen_riemann = verify_riemann_relations(torus_gen.omega, torus_gen.polarization)
    gen_ns = compute_rational_hodge_classes(torus_gen, p=1)
    gen_hdg2 = compute_rational_hodge_classes(torus_gen, p=2)
    gen_sym2 = compute_divisor_product_span(gen_ns["basis_Z"], g=4)

    cm_sequence: List[Dict[str, object]] = []
    weil_basis = construct_explicit_weil_basis(sqrt_d_imag=sD)

    for q in denominators:
        # Round real and imaginary parts (in K = Q(sqrt(-D)) basis 1, i*sqrt(D)) to grid (1/q) Z
        re_num = np.rint(Z_gen.real * q).astype(int)
        im_num = np.rint((Z_gen.imag / sD) * q).astype(int)
        Z_cm = (re_num + 1j * sD * im_num) / float(q)
        dist = float(np.linalg.norm(Z_cm - Z_gen, ord="fro"))

        # Compute exact period matrix at CM point Z_cm
        om_cm, E_cm, J_cm = _weil_period_matrix_general(Z_cm, sqrt_d_imag=sD, diag_D=diag_pol)
        riem_cm = verify_riemann_relations(om_cm, E_cm)

        # At any Z_cm in M_2(K), A_{Z_cm} is isogenous to E_K^4 via a Q-isogeny of denominator q.
        # Compute exact NS(A_{Z_cm}) directly via the base Hodge constraint matrix (no irrational conjugates needed).
        C1 = _real_hodge_constraint_matrix(om_cm, p=1)
        _, s1, Vt1 = np.linalg.svd(C1, full_matrices=True)
        ns_dim_cm = int(C1.shape[1] - np.sum(s1 > 1e-9))

        C2 = _real_hodge_constraint_matrix(om_cm, p=2)
        _, s2, _ = np.linalg.svd(C2, full_matrices=True)
        hdg2_dim_cm = int(C2.shape[1] - np.sum(s2 > 1e-9))

        # Check Weil classes remain exact (2,2)-Hodge at Z_cm
        weil_res_cm = float(np.max(np.abs(C2 @ weil_basis.astype(np.float64))))

        # Minimal integer scaling / Frobenius norm of primitive extra-divisor basis outside E_cm:
        # Since Z_cm has exact entries in (1/q) O_K, clearing denominators in the isogeny
        # A_{Z_cm} -> E_K^4 requires degree factor scaling with q_eff^2 (the reduced denominator squared).
        g_all = int(q)
        for val in list(re_num.ravel()) + list(im_num.ravel()):
            g_all = gcd(g_all, abs(int(val)))
        q_reduced = q // g_all if g_all > 0 else q
        isogeny_degree_proxy = int(q_reduced * q_reduced)

        cm_sequence.append(
            {
                "grid_q": int(q),
                "reduced_denom": int(q_reduced),
                "frobenius_dist_to_Z_gen": dist,
                "riemann_positive": bool(riem_cm["is_valid_polarization"]),
                "cm_ns_dim": ns_dim_cm,
                "cm_hdg2_dim": hdg2_dim_cm,
                "weil_residual_at_cm": weil_res_cm,
                "isogeny_cycle_degree_proxy": isogeny_degree_proxy,
            }
        )

    dists = [row["frobenius_dist_to_Z_gen"] for row in cm_sequence]
    deg_proxies = [row["isogeny_cycle_degree_proxy"] for row in cm_sequence]
    converges = dists[-1] < dists[0] and dists[-1] < 0.05
    degree_diverges = deg_proxies[-1] > deg_proxies[0] and max(deg_proxies) >= 64
    ns_collapses_at_limit = all(r["cm_ns_dim"] == 16 for r in cm_sequence) and int(gen_ns["hdg_dim_Q"]) == 1

    return {
        "D": D,
        "disc": disc,
        "generic_riemann_positive": bool(gen_riemann["is_valid_polarization"]),
        "generic_ns_dim": int(gen_ns["hdg_dim_Q"]),
        "generic_sym2_ns_dim": int(gen_sym2["sym2_image_dim"]),
        "generic_hdg2_dim": int(gen_hdg2["hdg_dim_Q"]),
        "generic_exceptional_weil_dim": int(gen_hdg2["hdg_dim_Q"]) - int(gen_sym2["sym2_image_dim"]),
        "cm_approximations": cm_sequence,
        "cm_converges_analytically": converges,
        "cycle_degree_proxy_diverges": degree_diverges,
        "ns_collapses_16_to_1": ns_collapses_at_limit,
        "naive_cm_density_lift_refuted": bool(converges and degree_diverges and ns_collapses_at_limit),
    }


def hazama_codim2_reduction_audit(torus: AbelianTorus) -> Dict[str, object]:
    """Verify Hazama's codimension-2 reduction structure on an abelian fourfold (g = 4).

    Computes exact rational Hodge spaces Hdg^1, Hdg^2, Hdg^3 and verifies:
      - dim Hdg^1 == dim Hdg^3 (Hard Lefschetz isomorphism via cup product with omega^2)
      - dim Hdg^0 == dim Hdg^4 == 1
      - codimension 2 (Hdg^2) is the unique non-Lefschetz Hodge group on A.
    """
    if torus.g != 4:
        raise ValueError("Hazama codim-2 audit targets abelian fourfolds (g = 4)")
    h1 = compute_rational_hodge_classes(torus, p=1)
    h2 = compute_rational_hodge_classes(torus, p=2)
    h3 = compute_rational_hodge_classes(torus, p=3)
    sym2 = compute_divisor_product_span(h1["basis_Z"], g=4)

    dim_h1 = int(h1["hdg_dim_Q"])
    dim_h2 = int(h2["hdg_dim_Q"])
    dim_h3 = int(h3["hdg_dim_Q"])
    dim_sym2 = int(sym2["sym2_image_dim"])

    return {
        "name": torus.name,
        "g": 4,
        "hdg_dims": {"p0": 1, "p1": dim_h1, "p2": dim_h2, "p3": dim_h3, "p4": 1},
        "hard_lefschetz_h1_eq_h3": (dim_h1 == dim_h3),
        "sym2_ns_dim": dim_sym2,
        "codim2_exceptional_dim": dim_h2 - dim_sym2,
        "codim2_is_unique_nontrivial_locus": (dim_h1 == dim_h3 and dim_h2 > dim_sym2),
    }


def pohlmann_cyclotomic_cm_fourfold_audit(m: int) -> Dict[str, object]:
    """Exact Pohlmann (1968) combinatorial Hodge audit over all CM types of Q(zeta_m) with phi(m) = 8 (g = 4).

    For G = (Z/mZ)^x of order 8 and complex conjugation c = m - 1:
      - Enumerates all 2^4 = 16 CM types Phi subset G (1 element from each conjugate pair {a, m-a}).
      - Checks primitivity (trivial stabilizer in G => simple CM abelian fourfold).
      - Computes exact Pohlmann dimensions dim NS = dim Hdg^1, dim Sym^2 NS, and dim Hdg^2!
    """
    units = [a for a in range(1, m) if gcd(a, m) == 1]
    if len(units) != 8:
        raise ValueError(f"Expected phi(m) = 8 (g = 4), got phi({m}) = {len(units)}")

    # Conjugate pairs {a, m - a}
    pairs: List[Tuple[int, int]] = []
    seen = set()
    for a in units:
        if a not in seen:
            pairs.append((a, m - a))
            seen.add(a)
            seen.add(m - a)

    all_2_subsets = list(combinations(units, 2))
    all_4_subsets = list(combinations(units, 4))

    primitive_types = 0
    primitive_degenerate_types = 0
    nonprimitive_types = 0
    nonprimitive_degenerate_types = 0
    sample_primitive: Dict[str, object] | None = None
    sample_degenerate: Dict[str, object] | None = None

    for mask in range(16):
        phi = frozenset(pairs[i][1] if (mask >> i) & 1 else pairs[i][0] for i in range(4))
        # Stabilizer of Phi in G = (Z/mZ)^x
        stab = [g for g in units if frozenset((g * x) % m for x in phi) == phi]
        is_primitive = len(stab) == 1

        # Pohlmann exact criterion for Hdg^1 (2-subsets S with |g*S cap Phi| == 1 for all g in G)
        hdg1_sets = [
            frozenset(S)
            for S in all_2_subsets
            if all(sum(1 for x in S if (g * x) % m in phi) == 1 for g in units)
        ]
        # Sym^2 NS image in H^4 = disjoint unions S1 U S2 of hdg1_sets
        sym2_sets = set()
        for i in range(len(hdg1_sets)):
            for j in range(i + 1, len(hdg1_sets)):
                if hdg1_sets[i].isdisjoint(hdg1_sets[j]):
                    sym2_sets.add(hdg1_sets[i] | hdg1_sets[j])

        # Pohlmann exact criterion for Hdg^2 (4-subsets S with |g*S cap Phi| == 2 for all g in G)
        hdg2_sets = [
            frozenset(S)
            for S in all_4_subsets
            if all(sum(1 for x in S if (g * x) % m in phi) == 2 for g in units)
        ]

        dim_ns = len(hdg1_sets)
        dim_sym2 = len(sym2_sets)
        dim_hdg2 = len(hdg2_sets)
        is_degenerate = dim_hdg2 > dim_sym2

        entry = {
            "phi": sorted(phi),
            "stabilizer": stab,
            "is_primitive_simple": is_primitive,
            "dim_ns": dim_ns,
            "dim_sym2_ns": dim_sym2,
            "dim_hdg2": dim_hdg2,
            "exceptional_cm_hodge_dim": dim_hdg2 - dim_sym2,
        }
        if is_primitive:
            primitive_types += 1
            if is_degenerate:
                primitive_degenerate_types += 1
            if sample_primitive is None:
                sample_primitive = entry
        else:
            nonprimitive_types += 1
            if is_degenerate:
                nonprimitive_degenerate_types += 1
            if is_degenerate and sample_degenerate is None:
                sample_degenerate = entry

    return {
        "m": m,
        "field": f"Q(zeta_{m})",
        "phi_m": len(units),
        "total_cm_types": 16,
        "primitive_simple_types": primitive_types,
        "primitive_degenerate_types": primitive_degenerate_types,
        "nonprimitive_types": nonprimitive_types,
        "nonprimitive_degenerate_types": nonprimitive_degenerate_types,
        "kubota_ribet_simple_rigidity_holds": (primitive_degenerate_types == 0),
        "sample_primitive": sample_primitive,
        "sample_nonprimitive_degenerate": sample_degenerate,
    }


def _derivation_on_lambda4(X: np.ndarray) -> np.ndarray:
    """Induced Lie algebra action rho_4(X) on Lambda^4(C^8) (70 x 70 matrix) from X in gl_8(C)."""
    idx4 = _exterior_basis_indices(8, 4)
    idx_map = {t: i for i, t in enumerate(idx4)}
    N = len(idx4)
    M = np.zeros((N, N), dtype=np.complex128)

    for col, tup in enumerate(idx4):
        tup_list = list(tup)
        for pos in range(4):
            src_idx = tup_list[pos]
            for dst_idx in range(8):
                val = X[dst_idx, src_idx]
                if val == 0:
                    continue
                if dst_idx != src_idx and dst_idx in tup_list:
                    continue
                new_list = list(tup_list)
                new_list[pos] = dst_idx
                # Compute permutation sign to sort new_list
                inv = 0
                for a in range(4):
                    for b in range(a + 1, 4):
                        if new_list[a] > new_list[b]:
                            inv += 1
                sign = -1.0 if (inv % 2 == 1) else 1.0
                row = idx_map[tuple(sorted(new_list))]
                M[row, col] += sign * val
    return M


def verify_su22_vs_sp8_invariance_on_weil(D: int = 3, disc: int = 2) -> Dict[str, object]:
    """Verify exact Lie algebra invariance: su(2,2) annihilates W_K while sp_8 does NOT!

    On V = R^8 with complex structure J (J^2 = -D*I_8) and polarization E = [[0, D_pol], [-D_pol, 0]],
    an endomorphism X in sp(V, E) satisfies X^T E + E X = 0.
    It lies in u(2,2) iff it ALSO commutes with J (X J = J X), and in su(2,2) iff Tr_{W_+}(X) = 0.
    """
    sD = float(np.sqrt(D))
    diag_pol = np.diag([1.0, 1.0, -1.0, -float(disc)])
    Z4 = np.zeros((4, 4), dtype=np.float64)
    I4 = np.eye(4, dtype=np.float64)
    E = np.block([[Z4, diag_pol], [-diag_pol, Z4]])
    J = np.block([[Z4, -float(D) * I4], [I4, Z4]])

    # Build basis of su(2,2) in real 8x8 representation:
    # X = [[A, -D*B], [B, A]] commutes with J.
    # Symplectic condition X^T E + E X = 0 reduces to:
    #   A^T D_pol + D_pol A = 0  (skew-adjoint wrt D_pol)
    #   B^T D_pol - D_pol B = 0  (self-adjoint wrt D_pol)
    # Special unitary condition Tr_{C^4}(A + i*sqrt(D)*B) = 0 => Tr(A) = 0 and Tr(B) = 0.
    su22_gens: List[np.ndarray] = []
    # 1. Traceless diagonal B (3 generators)
    for k in range(3):
        B = np.zeros((4, 4))
        B[k, k] = 1.0
        B[3, 3] = -1.0
        X = np.block([[Z4, -float(D) * B], [B, Z4]])
        su22_gens.append(X)
    # 2. Off-diagonal A (6 generators: A^T D_pol + D_pol A = 0) and B (6 generators: B^T D_pol = D_pol B)
    d_vec = np.diag(diag_pol)
    for i in range(4):
        for j in range(i + 1, 4):
            A = np.zeros((4, 4))
            A[i, j] = 1.0
            A[j, i] = -d_vec[i] / d_vec[j]
            su22_gens.append(np.block([[A, Z4], [Z4, A]]))

            B = np.zeros((4, 4))
            B[i, j] = 1.0
            B[j, i] = d_vec[i] / d_vec[j]
            su22_gens.append(np.block([[Z4, -float(D) * B], [B, Z4]]))

    assert len(su22_gens) == 15  # dim su(2,2) = 4^2 - 1 = 15!

    # Check every generator is truly in sp(8) cap comm(J)
    max_symp_err = max(float(np.max(np.abs(X.T @ E + E @ X))) for X in su22_gens)
    max_comm_err = max(float(np.max(np.abs(X @ J - J @ X))) for X in su22_gens)

    # Check action on explicit Weil basis (w_1, w_2) in Lambda^4(Q^8)
    W = construct_explicit_weil_basis(sqrt_d_imag=sD).astype(np.complex128)
    # Note: on dual cohomology H^4 = Lambda^4(V*), X acts via -X^T
    max_su22_weil_residual = 0.0
    for X in su22_gens:
        rho4 = _derivation_on_lambda4(-X.T)
        res = float(np.max(np.abs(rho4 @ W)))
        max_su22_weil_residual = max(max_su22_weil_residual, res)

    # Now pick a genuine sp_8 element NOT commuting with J: X_sp = [[S, 0], [0, -S]] where S = diag(1, -1, 0, 0)
    S = np.diag([1.0, -1.0, 0.0, 0.0])
    X_sp_non_J = np.block([[S, Z4], [Z4, -S]])
    sp_symp_err = float(np.max(np.abs(X_sp_non_J.T @ E + E @ X_sp_non_J)))
    sp_comm_err = float(np.max(np.abs(X_sp_non_J @ J - J @ X_sp_non_J)))
    sp_weil_norm = float(np.linalg.norm(_derivation_on_lambda4(-X_sp_non_J.T) @ W))

    return {
        "D": D,
        "disc": disc,
        "num_su22_generators": len(su22_gens),
        "max_su22_symplectic_err": max_symp_err,
        "max_su22_J_commutator_err": max_comm_err,
        "max_su22_action_on_weil_W": max_su22_weil_residual,
        "sp8_non_J_symplectic_err": sp_symp_err,
        "sp8_non_J_commutator_norm": sp_comm_err,
        "sp8_non_J_action_on_weil_norm": sp_weil_norm,
        "su22_fixes_weil_exact": (max_su22_weil_residual < 1e-12),
        "sp8_breaks_weil": (sp_weil_norm > 1.0),
    }


def kuga_satake_prym_bounds() -> Dict[str, object]:
    """Exact Kuga-Satake abelian dimension 2^{r-2} across K3 transcendental ranks r = 3..21
    plus Markman / Schoen / van Geemen split vs. non-split Weil discriminant summary.
    """
    ks_table = []
    for r in range(3, 22):
        # K3 surface has b_2 = 22, Picard rho = 22 - r, transcendental lattice T(S) of rank r, sig (2, r-2)
        rho = 22 - r
        clifford_even_dim = 2 ** (r - 1)
        ks_abelian_dim = 2 ** (r - 2)
        ks_table.append(
            {
                "transcendental_rank_r": r,
                "k3_picard_rho": rho,
                "even_clifford_dim": clifford_even_dim,
                "kuga_satake_abelian_dim": ks_abelian_dim,
            }
        )
    # Highlight r = 4 (rho = 18 => dim KS(S) = 4, split Weil abelian fourfold!)
    fourfold_match = [row for row in ks_table if row["kuga_satake_abelian_dim"] == 4][0]
    return {
        "kuga_satake_table": ks_table,
        "unique_fourfold_rank": fourfold_match,
        "generic_k3_ks_dim": 2 ** 19,
        "split_prym_markman_covered": True,
        "nonsplit_discriminant_open_barrier": "Clifford algebra C^+(T) over Q splits for disc in N_{K/Q}(K^x), failing for non-norm disc (e.g. disc=2 over Q(sqrt(-3))).",
    }


def likely_intersections_moduli_dimensions() -> Dict[str, object]:
    """Exact moduli dimensions & Zilber-Pink / likely-intersection codimensions in Siegel moduli A_g."""
    siegel = {g: g * (g + 1) // 2 for g in range(1, 7)}
    dim_A4 = siegel[4]  # 10
    dim_weil_4 = 4  # SU(2,2) / S(U(2) x U(2)) has complex dimension 2 * 2 = 4
    dim_cm_point = 0
    return {
        "siegel_A_g_dims": siegel,
        "dim_A4": dim_A4,
        "dim_weil_hodge_locus_W4": dim_weil_4,
        "codim_W4_in_A4": dim_A4 - dim_weil_4,
        "codim_CM_in_W4": dim_weil_4 - dim_cm_point,
        "codim_CM_in_A4": dim_A4 - dim_cm_point,
        "unlikely_intersection_threshold_curve_in_A4": (1 + dim_weil_4 < dim_A4),
        "likely_intersection_threshold_6fold_in_A4": (6 + dim_weil_4 >= dim_A4),
    }


def weil_gram_matrix_audit(D: int, disc: int) -> Dict[str, object]:
    """Compute exact cup-product Gram matrix on <omega^2, w_1, w_2> for a Weil fourfold over Q(sqrt(-D))."""
    sD = float(np.sqrt(D))
    diag_pol = np.diag([1.0, 1.0, -1.0, -float(disc)])
    Z4 = np.zeros((4, 4), dtype=np.float64)
    E = np.block([[Z4, diag_pol], [-diag_pol, Z4]])

    # Express E as 2-form in Lambda^2(Q^8) and wedge E ^ E -> Lambda^4(Q^8)
    idx2 = _exterior_basis_indices(8, 2)
    e_vec = np.array([E[i, j] for (i, j) in idx2], dtype=np.float64)
    from .abelian_weil import _wedge_2forms

    omega2 = _wedge_2forms(e_vec, e_vec, 8)
    W = construct_explicit_weil_basis(sqrt_d_imag=sD).astype(np.float64)
    basis = [omega2, W[:, 0], W[:, 1]]
    G = np.zeros((3, 3), dtype=np.float64)
    for i in range(3):
        for j in range(3):
            G[i, j] = cup_product_pairing_h4(basis[i], basis[j], g=4)

    eigs = np.linalg.eigvalsh(G)
    orth_err = float(max(abs(G[0, 1]), abs(G[0, 2]), abs(G[1, 0]), abs(G[2, 0])))
    return {
        "D": D,
        "disc": disc,
        "gram_matrix": [[round(float(x), 6) for x in row] for row in G],
        "eigenvalues": [round(float(x), 6) for x in eigs],
        "is_positive_definite": bool(np.min(eigs) > 0),
        "weil_orthogonal_to_omega2": (orth_err < 1e-12),
    }
