"""Abelian Varieties, Weil Classes, Riemann Bilinear Relations & Voisin Kahler Barrier Oracle.

Constructs explicit g-dimensional complex tori T = C^g / Lambda (g = 2, 3, 4) via
period matrices Omega in C^{g x 2g} defined over explicit multi-quadratic fields
L = Q(sqrt(-d), sqrt(p_1), ..., sqrt(p_r)), verifies exact Riemann bilinear relations,
computes exact rational Hodge spaces Hdg^p(T) = H^{p,p}(T) cap H^{2p}(T, Q) via
Galois descent over Gal(L / Q(sqrt(-d))) + exact RREF rationalization + residual audit,
compares Hdg^2(A) against Sym^2 NS(A), explicitly detects exceptional Weil classes on
Weil-type abelian fourfolds (both split and open-frontier non-split discriminants),
and constructs non-projective Kahler 2-tori (Voisin barrier).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from functools import reduce
from itertools import combinations
from math import comb, gcd
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np


@dataclass(frozen=True)
class AbelianTorus:
    """Complex torus T = C^g / Lambda with period matrix Omega in C^{g x 2g}.

    `galois_conjugates` holds a list of period matrices sigma(Omega) for generators
    of Gal(L_real / Q), enabling exact Galois-descent extraction of H^{p,p} cap H^{2p}(Q).
    """

    name: str
    g: int
    omega: np.ndarray  # complex128, shape (g, 2g)
    polarization: Optional[np.ndarray] = None  # alternating (2g, 2g)
    endomorphism_J: Optional[np.ndarray] = None  # rational endomorphism J on Q^{2g}
    galois_conjugates: Tuple[np.ndarray, ...] = field(default_factory=tuple)


def verify_riemann_relations(
    omega: np.ndarray, E: np.ndarray, tol: float = 1e-11
) -> Dict[str, object]:
    """Verify the two Riemann bilinear relations for period matrix Omega and alternating form E.

    1. Isotropy:    Omega @ E^{-1} @ Omega^T == 0
    2. Positivity:  H = i * Omega @ E^{-1} @ conj(Omega)^T is strictly positive (or negative) definite.
    """
    E_f = np.asarray(E, dtype=np.float64)
    skew_err = float(np.max(np.abs(E_f + E_f.T)))
    det_E = float(np.linalg.det(E_f))
    E_inv = np.linalg.inv(E_f)

    rel1 = omega @ E_inv @ omega.T
    rel1_err = float(np.max(np.abs(rel1)))

    H = 1j * (omega @ E_inv @ omega.conj().T)
    herm_err = float(np.max(np.abs(H - H.conj().T)))
    H_sym = 0.5 * (H + H.conj().T)
    eigs = np.linalg.eigvalsh(H_sym)
    min_eig = float(np.min(eigs))
    max_eig = float(np.max(eigs))

    is_pos_def = bool(min_eig > tol)
    is_neg_def = bool(max_eig < -tol)
    is_valid_polarization = bool(
        skew_err < tol
        and abs(det_E) > tol
        and rel1_err < tol
        and herm_err < tol
        and (is_pos_def or is_neg_def)
    )

    return {
        "skew_error": skew_err,
        "det_E": det_E,
        "riemann_1_residual": rel1_err,
        "hermitian_residual": herm_err,
        "hermitian_eigenvalues": [float(x) for x in eigs],
        "min_eigenvalue": min_eig,
        "is_positive_definite": is_pos_def,
        "is_valid_polarization": is_valid_polarization,
    }


def _exterior_basis_indices(n: int, k: int) -> List[Tuple[int, ...]]:
    return list(combinations(range(n), k))


def _wedge_coordinate_matrix(
    omega: np.ndarray, degree: int
) -> Tuple[np.ndarray, List[Tuple[int, int]]]:
    """Build M_Hodge in C^{N x N} whose columns are Hodge basis forms dz_I ^ dbar_z_J
    expressed in the standard rational basis {e*_K} of Lambda^{degree} Q^{2g}.
    """
    g = omega.shape[0]
    two_g = 2 * g
    stacked = np.vstack([omega, omega.conj()])  # shape (2g, 2g)
    rat_indices = _exterior_basis_indices(two_g, degree)
    N = len(rat_indices)

    hodge_rows: List[Tuple[int, ...]] = []
    hodge_types: List[Tuple[int, int]] = []
    for r in range(degree + 1):
        s = degree - r
        if r > g or s > g:
            continue
        for I in combinations(range(g), r):
            for J in combinations(range(g), s):
                rows = I + tuple(g + j for j in J)
                hodge_rows.append(rows)
                hodge_types.append((r, s))

    assert len(hodge_rows) == N

    M = np.zeros((N, N), dtype=np.complex128)
    for col_idx, rows in enumerate(hodge_rows):
        sub_rows = stacked[list(rows), :]
        for row_idx, cols in enumerate(rat_indices):
            minor = sub_rows[:, list(cols)]
            M[row_idx, col_idx] = np.linalg.det(minor)

    return M, hodge_types


def _real_hodge_constraint_matrix(omega: np.ndarray, p: int) -> np.ndarray:
    """Return real matrix C such that v in R^N lies in H^{p,p}(T) iff C @ v == 0."""
    degree = 2 * p
    M, hodge_types = _wedge_coordinate_matrix(omega, degree)
    M_inv = np.linalg.inv(M)
    non_pp_rows = [idx for idx, (r, s) in enumerate(hodge_types) if (r, s) != (p, p)]
    P_non_pp = M_inv[non_pp_rows, :]
    return np.vstack([P_non_pp.real, P_non_pp.imag])


def _rref_float(M: np.ndarray, tol: float = 1e-9) -> np.ndarray:
    """Row-reduced echelon form of a real matrix M (rows = basis vectors)."""
    A = M.astype(np.float64).copy()
    m, n = A.shape
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = r + int(np.argmax(np.abs(A[r:, c])))
        if abs(A[piv, c]) < tol:
            continue
        if piv != r:
            A[[r, piv]] = A[[piv, r]]
        A[r] = A[r] / A[r, c]
        for i in range(m):
            if i != r and abs(A[i, c]) > tol:
                A[i] -= A[i, c] * A[r]
        r += 1
    A[np.abs(A) < tol] = 0.0
    return A[:r, :]


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else max(abs(a), abs(b))


def _rationalize_rref_rows(
    R: np.ndarray, max_denom: int = 10000, rat_tol: float = 1e-8
) -> Tuple[np.ndarray, float]:
    """Convert RREF rows of a Q-defined subspace into exact primitive integer vectors.

    Raises ValueError if any entry deviates from a rational number by more than rat_tol.
    """
    n_rows, n_cols = R.shape
    if n_rows == 0:
        return np.zeros((n_cols, 0), dtype=np.int64), 0.0

    int_cols: List[np.ndarray] = []
    max_rat_err = 0.0
    for i in range(n_rows):
        fracs: List[Fraction] = []
        for j in range(n_cols):
            val = float(R[i, j])
            f = Fraction(val).limit_denominator(max_denom)
            err = abs(val - float(f))
            max_rat_err = max(max_rat_err, err)
            if err > rat_tol:
                raise ValueError(
                    f"Subspace RREF entry ({i},{j})={val} is not rational within {rat_tol} (nearest {f}, err={err})"
                )
            fracs.append(f)
        denom_lcm = reduce(_lcm, [f.denominator for f in fracs], 1)
        ints = [int(f.numerator * (denom_lcm // f.denominator)) for f in fracs]
        g_all = reduce(gcd, [abs(x) for x in ints if x != 0], 0)
        if g_all > 1:
            ints = [x // g_all for x in ints]
        int_cols.append(np.array(ints, dtype=np.int64))

    return np.column_stack(int_cols), max_rat_err


def compute_rational_hodge_classes(
    torus: AbelianTorus, p: int, tol: float = 1e-9
) -> Dict[str, object]:
    """Compute exact rational Hodge space Hdg^p(T) = H^{p,p}(T) cap H^{2p}(T, Q).

    Uses exact Galois descent: stacks C(sigma(Omega)) over Omega and all real-field
    Galois conjugates sigma in Gal(L_real / Q), computes the exact common kernel via SVD,
    rationalizes its RREF into primitive integer vectors, and audits ||C(Omega) v||_inf.
    """
    C_base = _real_hodge_constraint_matrix(torus.omega, p)
    blocks = [C_base]
    for conj_omega in torus.galois_conjugates:
        blocks.append(_real_hodge_constraint_matrix(conj_omega, p))
    C_stack = np.vstack(blocks)

    _, s, Vt = np.linalg.svd(C_stack, full_matrices=True)
    N = C_stack.shape[1]
    rank = int(np.sum(s > tol))
    null_dim = N - rank

    if null_dim == 0:
        basis_Z = np.zeros((N, 0), dtype=np.int64)
        max_res = 0.0
        rat_err = 0.0
    else:
        null_rows = Vt[rank:, :]  # shape (null_dim, N)
        R = _rref_float(null_rows, tol=1e-8)
        basis_Z, rat_err = _rationalize_rref_rows(R)
        # Verify EVERY integer basis vector against the TRUE base constraint matrix C_base
        residuals = np.abs(C_base @ basis_Z.astype(np.float64))
        max_res = float(np.max(residuals)) if residuals.size else 0.0

    real_h_pp_dim = comb(torus.g, p) ** 2
    return {
        "name": torus.name,
        "g": torus.g,
        "p": p,
        "h_pp_dim": real_h_pp_dim,
        "ambient_h2p_dim": comb(2 * torus.g, 2 * p),
        "hdg_dim_Q": int(basis_Z.shape[1]),
        "basis_Z": basis_Z,
        "max_hodge_residual": max_res,
        "rationalization_error": rat_err,
    }


def _wedge_2forms(u: np.ndarray, v: np.ndarray, two_g: int) -> np.ndarray:
    """Exact exterior product u ^ v of two 2-forms in Lambda^2(Q^{2g}) -> Lambda^4(Q^{2g})."""
    idx2 = _exterior_basis_indices(two_g, 2)
    idx4 = _exterior_basis_indices(two_g, 4)
    idx4_map = {t: i for i, t in enumerate(idx4)}
    out = np.zeros(len(idx4), dtype=np.float64)

    for i, (a, b) in enumerate(idx2):
        ui = float(u[i])
        if ui == 0.0:
            continue
        for j, (c, d) in enumerate(idx2):
            vj = float(v[j])
            if vj == 0.0:
                continue
            if len({a, b, c, d}) < 4:
                continue
            arr = [a, b, c, d]
            inv = 0
            for x in range(4):
                for y in range(x + 1, 4):
                    if arr[x] > arr[y]:
                        inv += 1
            key = tuple(sorted(arr))
            sign = -1.0 if (inv % 2 == 1) else 1.0
            out[idx4_map[key]] += sign * ui * vj
    return out


def compute_divisor_product_span(
    ns_basis: np.ndarray, g: int, tol: float = 1e-8
) -> Dict[str, object]:
    """Compute exact dimension & span of Image(Sym^2 NS(A) -> H^4(A, Q)) via exact wedge products."""
    two_g = 2 * g
    rho = ns_basis.shape[1]
    n4 = comb(two_g, 4)
    if rho == 0:
        return {
            "ns_dim": 0,
            "sym2_image_dim": 0,
            "sym2_basis": np.zeros((n4, 0), dtype=np.float64),
        }

    wedges: List[np.ndarray] = []
    for i in range(rho):
        for j in range(i, rho):
            w = _wedge_2forms(ns_basis[:, i], ns_basis[:, j], two_g)
            wedges.append(w)
    W = np.column_stack(wedges)
    U, s, _ = np.linalg.svd(W, full_matrices=False)
    rank = int(np.sum(s > tol))
    return {
        "ns_dim": rho,
        "sym2_image_dim": rank,
        "sym2_basis": U[:, :rank],
    }


def _sign_flip_conjugates(
    builder: Callable[[Sequence[float]], np.ndarray],
    base_roots: Sequence[float],
) -> Tuple[np.ndarray, ...]:
    """Generate Galois conjugates by flipping each independent sqrt(p_k) sign individually
    plus pairwise/all-flip combinations (guaranteed to generate Gal(Q(sqrt(p_1),...,sqrt(p_r))/Q)).
    """
    r = len(base_roots)
    conjs: List[np.ndarray] = []
    # Single sign flips for every independent square root
    for idx in range(r):
        flipped = list(base_roots)
        flipped[idx] = -flipped[idx]
        conjs.append(builder(flipped))
    # Pairwise adjacent flips to break any quadratic product invariants sqrt(p_i)*sqrt(p_j)
    for idx in range(0, r - 1, 2):
        flipped = list(base_roots)
        flipped[idx] = -flipped[idx]
        flipped[idx + 1] = -flipped[idx + 1]
        conjs.append(builder(flipped))
    return tuple(conjs)


def _weil_period_matrix_general(
    Z: np.ndarray,
    sqrt_d_imag: float,
    diag_D: Sequence[float],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Construct exact Weil-type abelian fourfold period matrix Omega(Z) for K = Q(sqrt(-d))."""
    d_val = round(sqrt_d_imag * sqrt_d_imag)
    s = float(sqrt_d_imag)
    d1, d2, neg_d3, neg_d4 = [float(x) for x in diag_D]
    d3, d4 = -neg_d3, -neg_d4
    if not (d1 > 0 and d2 > 0 and d3 > 0 and d4 > 0):
        raise ValueError("diag_D must have signature (+, +, -, -)")

    D = np.diag([d1, d2, -d3, -d4])
    D_plus = np.diag([d1, d2])
    D_minus_inv = np.diag([1.0 / d3, 1.0 / d4])

    I2 = np.eye(2, dtype=np.complex128)
    A_plus = np.hstack([I2, Z])
    A_minus_1 = D_minus_inv @ Z.T @ D_plus
    A_minus = np.hstack([A_minus_1, I2])

    omega_plus = np.hstack([A_plus, -1j * s * A_plus])
    omega_minus = np.hstack([A_minus, 1j * s * A_minus])
    omega = np.vstack([omega_plus, omega_minus])

    Z4 = np.zeros((4, 4), dtype=np.float64)
    E = np.block([[Z4, D], [-D, Z4]])
    J = np.block([[Z4, -float(d_val) * np.eye(4)], [np.eye(4), Z4]])
    return omega, E, J


def construct_weil_fourfold(
    Z: Optional[np.ndarray] = None,
    name: str = "Weil-4fold-Q(i)",
    use_galois_conjugates: bool = True,
) -> AbelianTorus:
    """Construct a principally polarized Weil-type abelian fourfold over K = Q(i), signature (2,2)."""
    if Z is not None:
        omega, E, J = _weil_period_matrix_general(Z, sqrt_d_imag=1.0, diag_D=(1, 1, -1, -1))
        return AbelianTorus(name=name, g=4, omega=omega, polarization=E, endomorphism_J=J)

    # 8 independent real square roots scaled so ||Z||_op < 0.5 (strictly inside SU(2,2) domain)
    base_roots = [
        np.sqrt(2), np.sqrt(3), np.sqrt(5), np.sqrt(7),
        np.sqrt(11), np.sqrt(13), np.sqrt(17), np.sqrt(19),
    ]
    coeffs = [0.08, 0.06, 0.05, -0.04, 0.045, 0.035, 0.03, 0.032]

    def build_omega(roots: Sequence[float]) -> np.ndarray:
        Z_mat = np.array(
            [
                [coeffs[0] * roots[0] + 1j * coeffs[1] * roots[1], coeffs[2] * roots[2] + 1j * coeffs[3] * roots[3]],
                [coeffs[4] * roots[4] + 1j * coeffs[5] * roots[5], coeffs[6] * roots[6] + 1j * coeffs[7] * roots[7]],
            ],
            dtype=np.complex128,
        )
        om, _, _ = _weil_period_matrix_general(Z_mat, sqrt_d_imag=1.0, diag_D=(1, 1, -1, -1))
        return om

    Z_base = np.array(
        [
            [coeffs[0] * base_roots[0] + 1j * coeffs[1] * base_roots[1], coeffs[2] * base_roots[2] + 1j * coeffs[3] * base_roots[3]],
            [coeffs[4] * base_roots[4] + 1j * coeffs[5] * base_roots[5], coeffs[6] * base_roots[6] + 1j * coeffs[7] * base_roots[7]],
        ],
        dtype=np.complex128,
    )
    omega, E, J = _weil_period_matrix_general(Z_base, sqrt_d_imag=1.0, diag_D=(1, 1, -1, -1))
    conjs = _sign_flip_conjugates(build_omega, base_roots) if use_galois_conjugates else ()
    return AbelianTorus(
        name=name, g=4, omega=omega, polarization=E, endomorphism_J=J, galois_conjugates=conjs
    )


def construct_nonsplit_weil_fourfold(
    name: str = "Weil-4fold-Q(sqrt(-3))-disc2-OPEN",
) -> AbelianTorus:
    """Construct a generic Weil-type abelian fourfold over K = Q(sqrt(-3)) with non-split discriminant 2.

    Since 2 == 2 (mod 3), 2 is NOT a norm from Q(sqrt(-3)).
    The algebraicity of the 2-dimensional Weil class space on this generic fourfold
    is a LIVE OPEN CASE of the Hodge Conjecture!
    """
    # Use primes coprime to 3 so they are algebraically independent from sqrt(-3)
    base_roots = [
        np.sqrt(2), np.sqrt(5), np.sqrt(7), np.sqrt(11),
        np.sqrt(13), np.sqrt(17), np.sqrt(19), np.sqrt(23),
    ]
    coeffs = [0.06, 0.05, 0.045, -0.035, 0.04, 0.03, 0.028, 0.025]
    s3 = np.sqrt(3.0)

    def build_omega(roots: Sequence[float]) -> np.ndarray:
        Z_mat = np.array(
            [
                [coeffs[0] * roots[0] + 1j * coeffs[1] * roots[1], coeffs[2] * roots[2] + 1j * coeffs[3] * roots[3]],
                [coeffs[4] * roots[4] + 1j * coeffs[5] * roots[5], coeffs[6] * roots[6] + 1j * coeffs[7] * roots[7]],
            ],
            dtype=np.complex128,
        )
        om, _, _ = _weil_period_matrix_general(Z_mat, sqrt_d_imag=s3, diag_D=(1, 1, -1, -2))
        return om

    Z_base = np.array(
        [
            [coeffs[0] * base_roots[0] + 1j * coeffs[1] * base_roots[1], coeffs[2] * base_roots[2] + 1j * coeffs[3] * base_roots[3]],
            [coeffs[4] * base_roots[4] + 1j * coeffs[5] * base_roots[5], coeffs[6] * base_roots[6] + 1j * coeffs[7] * base_roots[7]],
        ],
        dtype=np.complex128,
    )
    omega, E, J = _weil_period_matrix_general(Z_base, sqrt_d_imag=s3, diag_D=(1, 1, -1, -2))
    conjs = _sign_flip_conjugates(build_omega, base_roots)
    return AbelianTorus(
        name=name, g=4, omega=omega, polarization=E, endomorphism_J=J, galois_conjugates=conjs
    )


def construct_explicit_weil_basis(sqrt_d_imag: float = 1.0) -> np.ndarray:
    """Explicitly construct the 2 rational integer basis vectors w_1, w_2 in Z^{70}
    spanning the Weil class subspace W_K = (Lambda^4 W_+ (+) Lambda^4 W_-) cap H^4(A, Q).

    Completely independent of the moduli matrix Z!
    """
    s = float(sqrt_d_imag)
    I4 = np.eye(4, dtype=np.complex128)
    W_minus = np.hstack([I4, -1j * s * I4])
    idx4 = _exterior_basis_indices(8, 4)
    vec_c = np.zeros(len(idx4), dtype=np.complex128)
    for idx, cols in enumerate(idx4):
        vec_c[idx] = np.linalg.det(W_minus[:, list(cols)])

    w1 = np.rint(vec_c.real).astype(np.int64)
    w2 = np.rint(vec_c.imag / s).astype(np.int64)
    g1 = reduce(gcd, [abs(int(x)) for x in w1 if x != 0])
    g2 = reduce(gcd, [abs(int(x)) for x in w2 if x != 0])
    return np.column_stack([w1 // g1, w2 // g2])


def cup_product_pairing_h4(u: np.ndarray, v: np.ndarray, g: int = 4) -> float:
    """Exact cup-product intersection pairing <u, v> = (u ^ v)[0..7] on H^4(A, Q) for g = 4."""
    if g != 4:
        raise ValueError("cup_product_pairing_h4 implemented for g = 4")
    idx4 = _exterior_basis_indices(8, 4)
    idx4_map = {t: i for i, t in enumerate(idx4)}
    full = set(range(8))
    total = 0.0
    for i, A in enumerate(idx4):
        ui = float(u[i])
        if ui == 0.0:
            continue
        B = tuple(sorted(full - set(A)))
        j = idx4_map[B]
        vj = float(v[j])
        if vj == 0.0:
            continue
        arr = list(A) + list(B)
        inv = 0
        for x in range(8):
            for y in range(x + 1, 8):
                if arr[x] > arr[y]:
                    inv += 1
        sign = -1.0 if (inv % 2 == 1) else 1.0
        total += sign * ui * vj
    return total


def construct_nonprojective_kahler_torus(
    name: str = "Generic-NonProjective-Kahler-T2",
) -> AbelianTorus:
    """Generic complex 2-torus T = C^2 / (Z^2 + tau Z^2) with non-symmetric algebraically independent tau.

    Compact Kahler manifold, yet NS(T) = Hdg^1(T) = 0 -> zero divisors, zero polarizations, NOT projective!
    """
    base_roots = [
        np.sqrt(2), np.sqrt(3), np.sqrt(5), np.sqrt(7),
        np.sqrt(11), np.sqrt(13), np.sqrt(17), np.sqrt(19),
    ]

    def build_omega(r: Sequence[float]) -> np.ndarray:
        tau = np.array(
            [
                [0.4 * r[0] + 1j * (1.5 + 0.2 * r[1]), 0.3 * r[2] + 1j * 0.2 * r[3]],
                [0.25 * r[4] + 1j * 0.15 * r[5], 0.35 * r[6] + 1j * (1.8 + 0.2 * r[7])],
            ],
            dtype=np.complex128,
        )
        return np.hstack([np.eye(2, dtype=np.complex128), tau])

    omega = build_omega(base_roots)
    conjs = _sign_flip_conjugates(build_omega, base_roots)
    return AbelianTorus(name=name, g=2, omega=omega, polarization=None, galois_conjugates=conjs)


def construct_indefinite_kahler_torus(
    name: str = "Indefinite-Signature-Kahler-T2",
) -> AbelianTorus:
    """Complex 2-torus with dim Hdg^1(T) = 1 whose unique rational (1,1)-class is INDEFINITE (signature (1,1)).

    Satisfies the first Riemann relation Omega E^{-1} Omega^T = 0, yet FAILS positivity!
    Hence compact Kahler with a non-trivial (1,1)-Hodge class, yet STILL NON-PROJECTIVE!
    """
    base_roots = [np.sqrt(2), np.sqrt(3), np.sqrt(5), np.sqrt(7), np.sqrt(11)]

    def build_omega(r: Sequence[float]) -> np.ndarray:
        tau = np.array(
            [
                [0.5 * r[0] + 1j * (2.0 + 0.3 * r[1]), 0.4 * r[2]],
                [-0.4 * r[2], 0.45 * r[3] + 1j * (2.5 + 0.3 * r[4])],
            ],
            dtype=np.complex128,
        )
        return np.hstack([np.eye(2, dtype=np.complex128), tau])

    omega = build_omega(base_roots)
    conjs = _sign_flip_conjugates(build_omega, base_roots)
    D = np.diag([1.0, -1.0])
    Z2 = np.zeros((2, 2), dtype=np.float64)
    E = np.block([[Z2, D], [-D, Z2]])
    return AbelianTorus(name=name, g=2, omega=omega, polarization=E, galois_conjugates=conjs)


def construct_generic_pp_abelian_variety(g: int, name: str | None = None) -> AbelianTorus:
    """Construct a generic principally polarized abelian variety of dimension g (g = 2 or 3)."""
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    n_sym = g * (g + 1) // 2
    base_roots = [float(np.sqrt(primes[k])) for k in range(2 * n_sym)]

    def build_omega(r: Sequence[float]) -> np.ndarray:
        tau = np.zeros((g, g), dtype=np.complex128)
        idx = 0
        for i in range(g):
            for j in range(i, g):
                re_val = 0.25 * r[idx]
                im_val = (2.0 + 0.15 * r[idx + 1]) if i == j else (0.12 * r[idx + 1])
                tau[i, j] = re_val + 1j * im_val
                tau[j, i] = tau[i, j]
                idx += 2
        return np.hstack([np.eye(g, dtype=np.complex128), tau])

    omega = build_omega(base_roots)
    conjs = _sign_flip_conjugates(build_omega, base_roots)
    Zg = np.zeros((g, g), dtype=np.float64)
    Ig = np.eye(g, dtype=np.float64)
    E = np.block([[Zg, Ig], [-Ig, Zg]])
    return AbelianTorus(
        name=name or f"Generic-PPAV-g{g}",
        g=g,
        omega=omega,
        polarization=E,
        galois_conjugates=conjs,
    )
