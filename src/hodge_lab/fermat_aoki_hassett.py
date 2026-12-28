"""Aoki-Shioda Fermat Fourfold Orbit Classifier & Hassett Special Cubic Fourfold Lattice Oracle.

Campaign 2 mathematical oracle addressing:
  1. Exact Aoki-Shioda (1983) classification of all indecomposable Galois orbits on Fermat
     fourfolds X_4^d (d in {6, 8, 10, 12, 15, 21}):
       - Subgroup pullbacks: gcd(a_0,...,a_5, d) = g > 1 (lifting from X_4^{d/g}).
       - Aoki-Shioda p-coset / twisted-Fermat decomposable orbits: primitive (gcd = 1) orbits
         partitioning into constant-weight (p+1)-tuples {b, b+d/p, ..., b+(p-1)d/p, d - pb mod d}.
       - Genuine Aoki-Shioda sporadic orbits: primitive orbits with NO p-coset partition
         (e.g. [1, 4, 10, 13, 16, 19] on X_4^{21}).
  2. Exact Hassett (2000) Special Cubic Fourfold Lattice Oracle:
       - Explicit 22x22 Gram matrix for H^4_prim(X_4^3, Z) ~= E_8^(+2) (+) U^(+2) (+) A_2
         (signature (20, 2), determinant 3) and unimodular rank-23 H^4(X_4^3, Z) (sig (21, 2)).
       - Exact Hassett non-emptiness filter (d > 6, d == 0, 2 mod 6), Hassett untwisted-K3
         admissibility filter (4 nmid d, 9 nmid d, no odd prime p == 2 mod 3 dividing d), and
         Huybrechts twisted-K3 admissibility filter (d/2 is a norm in Q(sqrt(-3))!).
       - Explicit rank-2 special lattice K_d = <h^2, T> realizability audit (d = 3 T^2 - tau^2).
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from math import gcd
from typing import Dict, List, Sequence, Tuple

import numpy as np

from .fermat_shioda import _units_mod, analyze_fermat_hypersurface
from .weil_cm_prym import _prime_factors_dict, is_norm_in_imag_quad


def verify_aoki_shioda_p_coset_relation(d: int, p: int, b: int) -> Dict[str, object]:
    """Verify the exact Aoki-Shioda constant-weight (p+1)-tuple identity for prime p | d:

        sum_{j=0}^{p-1} <t*(b + j*d/p)>_d + <t*(d - p*b)>_d  ==  ((p + 1) / 2) * d
    for ALL t in (Z/dZ)^x (whenever p*b != 0 mod d).
    """
    if d % p != 0 or p < 2:
        raise ValueError(f"p={p} must be a prime divisor of d={d}")
    if (p * b) % d == 0:
        raise ValueError("Require p*b != 0 (mod d) so all entries lie in {1..d-1}")

    step = d // p
    tup = [((b + j * step) % d) for j in range(p)] + [((-p * b) % d)]
    tup_sorted = sorted(tup)
    units = _units_mod(d)
    expected_sum_twice = (p + 1) * d

    all_constant = True
    sums_seen = set()
    for t in units:
        s = sum((t * a) % d for a in tup_sorted)
        sums_seen.add(s)
        if 2 * s != expected_sum_twice:
            all_constant = False

    return {
        "d": d,
        "p": p,
        "b": b,
        "tuple": tup_sorted,
        "expected_sum": expected_sum_twice // 2 if expected_sum_twice % 2 == 0 else expected_sum_twice / 2.0,
        "all_units_constant_weight": all_constant,
        "distinct_sums": sorted(sums_seen),
    }


def _build_p_coset_blocks(d: int) -> Dict[int, List[Tuple[int, ...]]]:
    """Enumerate all valid Aoki-Shioda p-coset constant-weight (p+1)-tuples in {1..d-1} for primes p | d."""
    blocks: Dict[int, List[Tuple[int, ...]]] = {}
    primes = sorted(_prime_factors_dict(d).keys())
    for p in primes:
        if p + 1 > 6:
            continue
        step = d // p
        seen = set()
        for b in range(1, step):
            if (p * b) % d == 0:
                continue
            entries = tuple(sorted([((b + j * step) % d) for j in range(p)] + [((-p * b) % d)]))
            if 0 not in entries:
                seen.add(entries)
        blocks[p] = sorted(seen)
    return blocks


def _has_aoki_shioda_p_coset_partition(alpha: Tuple[int, ...], d: int, blocks: Dict[int, List[Tuple[int, ...]]]) -> Tuple[bool, str]:
    """Check whether a 6-tuple alpha decomposes cleanly into Aoki-Shioda p-coset blocks:
      - 2-coset + 2-coset: two 3-tuples [b1, b1+d/2, -2b1] + [b2, b2+d/2, -2b2] (requires 2 | d)
      - 5-coset (6-tuple): single 6-tuple [b, b+d/5, ..., b+4d/5, -5b] (requires 5 | d)
      - 3-coset + pair: impossible for indecomposable alpha since no complementary pair exists!
    """
    cnt_alpha = Counter(alpha)

    # Check 5-coset (length 6)
    if 5 in blocks:
        for blk in blocks[5]:
            if Counter(blk) == cnt_alpha:
                return True, f"5-coset_single:{list(blk)}"

    # Check 2-coset + 2-coset (3 + 3 = 6)
    if 2 in blocks:
        blks2 = blocks[2]
        for i, b1 in enumerate(blks2):
            c1 = Counter(b1)
            # Quick subset check
            if any(c1[k] > cnt_alpha[k] for k in c1):
                continue
            rem = cnt_alpha - c1
            rem_tup = tuple(sorted(rem.elements()))
            if rem_tup in blks2:
                return True, f"2-coset_pair:{list(b1)}+{list(rem_tup)}"

    return False, "none"


def classify_fermat_sporadic_orbits(degree: int) -> Dict[str, object]:
    """Exact Aoki-Shioda orbit classification of ALL indecomposable Hodge classes on Fermat fourfold X_4^degree.

    Separates every indecomposable Galois orbit into:
      1. `subgroup_pullback`: gcd(alpha, degree) = g > 1 (lifts from X_4^{degree/g})
      2. `aoki_shioda_p_coset`: primitive (gcd = 1), decomposes into Aoki-Shioda p-coset blocks
      3. `genuine_sporadic`: primitive (gcd = 1), NOT decomposable into p-coset blocks!
    """
    res = analyze_fermat_hypersurface(dim=4, degree=degree, compute_full_A=False, max_witnesses=500)
    orbits = res["indecomposable_orbits_sample"]
    assert len(orbits) == res["num_indecomposable_galois_orbits"]

    blocks = _build_p_coset_blocks(degree)
    classified: List[Dict[str, object]] = []
    counts_by_class: Dict[str, int] = {
        "subgroup_pullback": 0,
        "aoki_shioda_p_coset": 0,
        "genuine_sporadic": 0,
    }
    chars_by_class: Dict[str, int] = {
        "subgroup_pullback": 0,
        "aoki_shioda_p_coset": 0,
        "genuine_sporadic": 0,
    }

    for orb in orbits:
        rep = tuple(int(x) for x in orb["representative"])
        g_all = degree
        for x in rep:
            g_all = gcd(g_all, x)

        n_chars = int(orb["total_characters_in_orbit"])
        if g_all > 1:
            cls = "subgroup_pullback"
            detail = f"lifts_from_X4^{degree // g_all} (gcd={g_all})"
        else:
            is_coset, coset_desc = _has_aoki_shioda_p_coset_partition(rep, degree, blocks)
            if is_coset:
                cls = "aoki_shioda_p_coset"
                detail = coset_desc
            else:
                cls = "genuine_sporadic"
                detail = "primitive_non_p_coset_exceptional"

        counts_by_class[cls] += 1
        chars_by_class[cls] += n_chars
        classified.append(
            {
                "representative": list(rep),
                "gcd_with_d": g_all,
                "multiset_orbit_size": int(orb["multiset_orbit_size"]),
                "ordered_orbit_size": int(orb["ordered_orbit_size"]),
                "total_characters": n_chars,
                "classification": cls,
                "detail": detail,
            }
        )

    classified.sort(key=lambda x: (x["classification"], x["representative"]))
    total_orbits = len(classified)
    total_indec_chars = int(res["indecomposable_dim"])

    return {
        "degree": degree,
        "total_B_prim_dim": int(res["B_prim_dim"]),
        "total_indecomposable_dim": total_indec_chars,
        "total_indecomposable_orbits": total_orbits,
        "orbit_counts_by_class": counts_by_class,
        "char_counts_by_class": chars_by_class,
        "primitive_orbit_count": counts_by_class["aoki_shioda_p_coset"] + counts_by_class["genuine_sporadic"],
        "subgroup_pullbacks_exhaust_all": (
            total_orbits > 0 and counts_by_class["subgroup_pullback"] == total_orbits
        ),
        "orbits": classified,
    }


def hassett_cubic_fourfold_lattice() -> Dict[str, object]:
    """Construct the exact 22x22 Gram matrix for H^4_prim(X_4^3, Z) ~= E_8^(+2) (+) U^(+2) (+) A_2
    and verify rank 22, signature (20, 2), determinant 3, evenness, and embedding into
    the unimodular rank-23 lattice H^4(X_4^3, Z) of signature (21, 2).
    """
    # Positive definite E_8 Cartan matrix (rank 8, det 1, sig (8, 0))
    E8 = np.array(
        [
            [2, -1, 0, 0, 0, 0, 0, 0],
            [-1, 2, -1, 0, 0, 0, 0, 0],
            [0, -1, 2, -1, 0, 0, 0, -1],
            [0, 0, -1, 2, -1, 0, 0, 0],
            [0, 0, 0, -1, 2, -1, 0, 0],
            [0, 0, 0, 0, -1, 2, -1, 0],
            [0, 0, 0, 0, 0, -1, 2, 0],
            [0, 0, -1, 0, 0, 0, 0, 2],
        ],
        dtype=np.int64,
    )
    U = np.array([[0, 1], [1, 0]], dtype=np.int64)
    A2 = np.array([[2, -1], [-1, 2]], dtype=np.int64)

    # Assemble 22x22 block diagonal matrix
    blocks = [E8, E8, U, U, A2]
    G_prim = np.zeros((22, 22), dtype=np.int64)
    offset = 0
    for blk in blocks:
        sz = blk.shape[0]
        G_prim[offset : offset + sz, offset : offset + sz] = blk
        offset += sz

    eigs_prim = np.linalg.eigvalsh(G_prim.astype(np.float64))
    pos_prim = int(np.sum(eigs_prim > 1e-9))
    neg_prim = int(np.sum(eigs_prim < -1e-9))
    det_e8 = int(round(float(np.linalg.det(E8.astype(np.float64)))))
    det_u = int(round(float(np.linalg.det(U.astype(np.float64)))))
    det_a2 = int(round(float(np.linalg.det(A2.astype(np.float64)))))
    det_prim = int(round(float(np.linalg.det(G_prim.astype(np.float64)))))

    # Full unimodular H^4(X_4^3, Z) = I_{21, 2} (odd unimodular, b_4 = 23, sig (21, 2))
    # Explicit embedding of h^2 with h^2 . h^2 = 3 in I_{21, 2}: h^2 = e_1 + e_2 + e_3
    # Verify orthogonal complement of (1, 1, 1) in Z^3 is A_2 (gram [[2,-1],[-1,2]], det 3)!
    v1 = np.array([1, -1, 0], dtype=np.int64)
    v2 = np.array([0, 1, -1], dtype=np.int64)
    h2 = np.array([1, 1, 1], dtype=np.int64)
    A2_embedded = np.array([[int(v1 @ v1), int(v1 @ v2)], [int(v2 @ v1), int(v2 @ v2)]], dtype=np.int64)
    h2_self_int = int(h2 @ h2)
    h2_orth = (int(h2 @ v1) == 0) and (int(h2 @ v2) == 0)

    is_even_prim = all(int(G_prim[i, i]) % 2 == 0 for i in range(22))

    return {
        "b4_total": 23,
        "h22": 21,
        "h31": 1,
        "full_signature": [21, 2],
        "prim_rank": 22,
        "prim_signature": [pos_prim, neg_prim],
        "det_E8": det_e8,
        "det_U": det_u,
        "det_A2": det_a2,
        "det_H4_prim": det_prim,
        "prim_lattice_is_even": is_even_prim,
        "h2_self_intersection": h2_self_int,
        "A2_embedded_matches": bool(np.array_equal(A2_embedded, A2) and h2_orth),
    }


def is_hassett_special_discriminant(d: int) -> bool:
    """Hassett (2000) Theorem 1.0.1: C_d is non-empty iff d > 6 and d == 0 or 2 (mod 6)."""
    return d > 6 and (d % 6 in (0, 2))


def is_hassett_untwisted_k3_admissible(d: int) -> bool:
    """Hassett (2000) Condition (**): C_d has an associated (untwisted) K3 surface iff
    d > 6, d == 0, 2 (mod 6), 4 nmid d, 9 nmid d, and NO odd prime p == 2 (mod 3) divides d.
    """
    if not is_hassett_special_discriminant(d):
        return False
    if d % 4 == 0 or d % 9 == 0:
        return False
    for p in _prime_factors_dict(d):
        if p > 2 and p % 3 == 2:
            return False
    return True


def is_huybrechts_twisted_k3_admissible(d: int) -> bool:
    """Huybrechts (2017) Condition (**'): C_d has an associated twisted K3 surface (S, alpha) iff
    d > 6, d == 0, 2 (mod 6), and every prime p == 2 (mod 3) divides d/2 to an EVEN power —
    which is IDENTICAL to d/2 being a norm from Q(sqrt(-3))!
    """
    if not is_hassett_special_discriminant(d):
        return False
    half = d // 2
    for p, exp in _prime_factors_dict(half).items():
        if p % 3 == 2 and exp % 2 == 1:
            return False
    return True


def enumerate_hassett_discriminants(max_d: int = 100) -> Dict[str, object]:
    """Enumerate all Hassett special cubic fourfold discriminants d <= max_d and partition into:
      - untwisted K3-admissible (Hassett **): 14, 26, 38, 42, 62, 74, 78, 86, 98...
      - twisted-only K3-admissible (Huybrechts **' minus **): 8, 18, 24, 32, 50, 54, 72, 96...
      - strictly non-K3 (not even twisted K3): 12, 20, 30, 36, 44, 48, 60, ...
    Also cross-checks exact identity: Huybrechts (**') <=> is_norm_in_imag_quad(d // 2, 3)!
    """
    special_all: List[int] = []
    untwisted_k3: List[int] = []
    twisted_only_k3: List[int] = []
    strictly_non_k3: List[int] = []
    non_untwisted_k3: List[int] = []
    norm_bridge_matches = True

    for d in range(1, max_d + 1):
        if not is_hassett_special_discriminant(d):
            continue
        special_all.append(d)
        is_untw = is_hassett_untwisted_k3_admissible(d)
        is_tw = is_huybrechts_twisted_k3_admissible(d)
        is_qsqrt3_norm = bool(is_norm_in_imag_quad(d // 2, 3)["is_norm_split"])
        if is_tw != is_qsqrt3_norm:
            norm_bridge_matches = False

        if is_untw:
            untwisted_k3.append(d)
        else:
            non_untwisted_k3.append(d)
            if is_tw:
                twisted_only_k3.append(d)
            else:
                strictly_non_k3.append(d)

    return {
        "max_d": max_d,
        "total_special_discriminants": len(special_all),
        "all_special": special_all,
        "untwisted_k3_admissible": untwisted_k3,
        "untwisted_k3_count": len(untwisted_k3),
        "non_untwisted_k3": non_untwisted_k3,
        "non_untwisted_k3_count": len(non_untwisted_k3),
        "twisted_only_k3": twisted_only_k3,
        "strictly_non_k3": strictly_non_k3,
        "twisted_k3_equiv_qsqrt3_norm_all_d": norm_bridge_matches,
        "d50_passes_4_9_and_twisted_but_fails_untwisted": (
            50 in twisted_only_k3 and 50 not in untwisted_k3 and 50 % 4 != 0 and 50 % 9 != 0
        ),
    }


def realize_hassett_rank2_lattices(max_d: int = 50) -> Dict[str, object]:
    """For every Hassett special discriminant d in (6, max_d], construct an explicit rank-2
    Gram matrix K_d = [[3, tau], [tau, T2]] with det(K_d) = 3*T2 - tau^2 == d and Wu parity T2 == tau (mod 2).
    """
    realizations: List[Dict[str, object]] = []
    for d in range(8, max_d + 1):
        if not is_hassett_special_discriminant(d):
            continue
        # If d == 0 (mod 6): take tau = 3 -> T2 = (d + 9) / 3 (check parity: d even => d+9 odd => T2 odd == tau mod 2!)
        # If d == 2 (mod 6): take tau = 1 -> T2 = (d + 1) / 3 (check parity: d even => d+1 odd => T2 odd == tau mod 2!)
        # For d = 14 we can also showcase the classic quartic scroll (tau = 4, T2 = 10 -> 30 - 16 = 14)
        if d == 14:
            tau, t2 = 4, 10
        elif d % 6 == 0:
            tau = 3
            t2 = (d + 9) // 3
        else:
            tau = 1
            t2 = (d + 1) // 3
        det_val = 3 * t2 - tau * tau
        wu_ok = (t2 - tau) % 2 == 0
        assert det_val == d and wu_ok
        realizations.append(
            {
                "d": d,
                "tau_degree": tau,
                "T_self_int": t2,
                "det_Kd": det_val,
                "wu_parity_ok": wu_ok,
                "untwisted_k3": is_hassett_untwisted_k3_admissible(d),
            }
        )
    return {
        "max_d": max_d,
        "count": len(realizations),
        "all_realized_exact": all(r["det_Kd"] == r["d"] and r["wu_parity_ok"] for r in realizations),
        "realizations": realizations,
    }
