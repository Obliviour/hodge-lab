"""Fermat Hypersurface Shioda Character-Sum Oracle (Shioda 1979; Aoki-Shioda 1983).

For the smooth Fermat hypersurface of even dimension n = 2m and degree d >= 3:
    X_n^d : x_0^d + x_1^d + ... + x_{n+1}^d = 0  subset  P^{n+1}

Primitive middle cohomology decomposes into 1-dimensional eigenspaces indexed by:
    A_n^d = { alpha = (a_0,...,a_{n+1}) in {1,...,d-1}^{n+2} : sum a_i == 0 (mod d) }

with Hodge weight ||alpha|| = (1/d) sum a_i in {1,...,n+1}.
A character alpha belongs to the rational Hodge space B_n^d iff:
    for all t in (Z/dZ)^x:  ||t * alpha|| == n/2 + 1.

Uses sorted-multiset enumeration + exact multinomial weights so even d = 21 on
fourfolds (n = 4, 6 coordinates) executes in well under 0.5 seconds.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import factorial, gcd
from typing import Dict, List, Sequence, Tuple


def _multinomial(counts: Sequence[int], total: int) -> int:
    denom = 1
    for c in counts:
        denom *= factorial(c)
    return factorial(total) // denom


def _is_completely_decomposable(sorted_alpha: Tuple[int, ...], d: int) -> bool:
    """True iff alpha can be partitioned entirely into complementary pairs (a, d - a)."""
    cnt = Counter(sorted_alpha)
    for a, c in cnt.items():
        if a * 2 == d:
            if c % 2 != 0:
                return False
        else:
            if cnt[d - a] != c:
                return False
    return True


def _has_complementary_pair(sorted_alpha: Tuple[int, ...], d: int) -> bool:
    """True iff alpha contains at least one pair (a_i, a_j) with a_i + a_j = d."""
    cnt = Counter(sorted_alpha)
    for a, c in cnt.items():
        if a * 2 == d:
            if c >= 2:
                return True
        else:
            if cnt[d - a] >= 1:
                return True
    return False


def _units_mod(d: int) -> List[int]:
    return [t for t in range(1, d) if gcd(t, d) == 1]


def _units_half_mod(d: int) -> List[int]:
    """Representative half of (Z/dZ)^x modulo {+-1}, since t and d-t always satisfy ||(-t)a|| = (n+2) - ||ta||."""
    units = _units_mod(d)
    seen = set()
    half = []
    for t in units:
        if t not in seen:
            half.append(t)
            seen.add(t)
            seen.add(d - t)
    return half


def _canonical_galois_orbit(sorted_alpha: Tuple[int, ...], d: int, units: List[int]) -> Tuple[Tuple[int, ...], int]:
    """Return canonical representative and orbit size of sorted_alpha under (Z/dZ)^x (modulo S_{n+2})."""
    orbit = {tuple(sorted((t * a) % d for a in sorted_alpha)) for t in units}
    return min(orbit), len(orbit)


def _exact_ordered_galois_orbit_size(alpha: Tuple[int, ...], d: int, units: List[int]) -> int:
    """Exact orbit size of an ordered tuple alpha in B_n^d under (Z/dZ)^x."""
    orbit = {tuple((t * a) % d for a in alpha) for t in units}
    return len(orbit)


def analyze_fermat_hypersurface(
    dim: int,
    degree: int,
    compute_full_A: bool = True,
    max_witnesses: int = 8,
) -> Dict[str, object]:
    """Exact enumeration of Shioda Hodge characters B_dim^degree for even dim = 2m."""
    if dim % 2 != 0 or dim < 2:
        raise ValueError("dim must be an even integer >= 2 (e.g., 2 or 4)")
    if degree < 3:
        raise ValueError("degree >= 3 required")

    k = dim + 2  # number of coordinates (4 for surface, 6 for fourfold)
    target_weight = dim // 2 + 1  # 2 for surface, 3 for fourfold
    target_sum = target_weight * degree

    units = _units_mod(degree)
    # t = 1 is already checked by sum == target_sum; check remaining half-units != 1
    check_units = [t for t in _units_half_mod(degree) if t != 1]

    # Precompute multiplication table: mul_tab[t_idx][a] = (t * a) % d
    mul_tabs = [[(t * a) % degree for a in range(degree)] for t in check_units]

    weight_counts: Dict[int, int] = {w: 0 for w in range(1, dim + 2)}
    total_B = 0
    completely_decomposable_count = 0
    inductively_decomposable_count = 0
    indecomposable_count = 0

    indecomposable_multisets: List[Tuple[Tuple[int, ...], int]] = []
    decomposable_multisets_count = 0
    indecomp_galois_orbits: Dict[Tuple[int, ...], Dict[str, object]] = {}
    ordered_orbit_sizes_divisible = True
    phi_d = len(units)

    # Recursive generator over sorted tuples (a_0 <= a_1 <= ... <= a_{k-1}) in {1..d-1}^k
    cur = [0] * k

    def rec_all(pos: int, start_val: int, running_sum: int) -> None:
        nonlocal total_B, completely_decomposable_count
        nonlocal inductively_decomposable_count, indecomposable_count
        nonlocal decomposable_multisets_count, ordered_orbit_sizes_divisible

        if pos == k - 1:
            # Last entry determined mod degree so sum == 0 (mod degree)
            rem = (-running_sum) % degree
            if rem == 0 or rem < start_val:
                return
            cur[pos] = rem
            s = running_sum + rem
            w = s // degree
            # Compute multinomial multiplicity
            # Fast count of consecutive equal values in sorted cur
            mult_denom = 1
            run = 1
            for idx in range(1, k):
                if cur[idx] == cur[idx - 1]:
                    run += 1
                else:
                    mult_denom *= factorial(run)
                    run = 1
            mult_denom *= factorial(run)
            mult = factorial(k) // mult_denom

            weight_counts[w] += mult
            if w != target_weight:
                return

            # Check Shioda Hodge condition for all check_units
            for tab in mul_tabs:
                ts = 0
                for idx in range(k):
                    ts += tab[cur[idx]]
                if ts != target_sum:
                    return

            # Passed! Member of B_n^d
            tup = tuple(cur)
            total_B += mult
            is_comp = _is_completely_decomposable(tup, degree)
            has_pair = True if is_comp else _has_complementary_pair(tup, degree)

            if is_comp:
                completely_decomposable_count += mult
                inductively_decomposable_count += mult
                decomposable_multisets_count += 1
            elif has_pair:
                inductively_decomposable_count += mult
                decomposable_multisets_count += 1
            else:
                indecomposable_count += mult
                indecomposable_multisets.append((tup, mult))
                rep, m_orb_size = _canonical_galois_orbit(tup, degree, units)
                ord_orb_size = _exact_ordered_galois_orbit_size(tup, degree, units)
                if phi_d % ord_orb_size != 0:
                    ordered_orbit_sizes_divisible = False
                if rep not in indecomp_galois_orbits:
                    indecomp_galois_orbits[rep] = {
                        "representative": list(rep),
                        "multiset_orbit_size": m_orb_size,
                        "ordered_orbit_size": ord_orb_size,
                        "total_characters_in_orbit": 0,
                    }
                indecomp_galois_orbits[rep]["total_characters_in_orbit"] = (
                    int(indecomp_galois_orbits[rep]["total_characters_in_orbit"]) + mult
                )
            return

        # If not computing full A, prune using target_sum bounds!
        rem_slots = k - pos
        if not compute_full_A:
            min_possible = running_sum + start_val * rem_slots
            max_possible = running_sum + (degree - 1) * rem_slots
            if min_possible > target_sum or max_possible < target_sum:
                return

        for v in range(start_val, degree):
            cur[pos] = v
            rec_all(pos + 1, v, running_sum + v)

    rec_all(0, 1, 0)

    total_A = sum(weight_counts.values())
    h_prim_mm = weight_counts[target_weight]
    h_total_mm = h_prim_mm + 1
    hdg_dim = total_B + 1

    witnesses = [
        {"alpha": list(tup), "multiplicity": mult}
        for tup, mult in indecomposable_multisets[:max_witnesses]
    ]

    return {
        "dim": dim,
        "degree": degree,
        "phi_d": phi_d,
        "total_A_prim": total_A if compute_full_A else None,
        "weight_counts": weight_counts if compute_full_A else {target_weight: h_prim_mm},
        "h_prim_mm": h_prim_mm,
        "h_total_mm": h_total_mm,
        "B_prim_dim": total_B,
        "hdg_total_dim": hdg_dim,
        "hdg_fraction_of_hmm": hdg_dim / h_total_mm if h_total_mm > 0 else 0.0,
        "completely_decomposable_dim": completely_decomposable_count,
        "inductively_decomposable_dim": inductively_decomposable_count,
        "indecomposable_dim": indecomposable_count,
        "indecomposable_fraction_of_B": (indecomposable_count / total_B) if total_B > 0 else 0.0,
        "num_indecomposable_multisets": len(indecomposable_multisets),
        "num_indecomposable_galois_orbits": len(indecomp_galois_orbits),
        "all_ordered_orbit_sizes_divide_phi_d": ordered_orbit_sizes_divisible,
        "indecomposable_witnesses": witnesses,
        "indecomposable_orbits_sample": list(indecomp_galois_orbits.values())[:max_witnesses],
    }


def _rref_rank_fraction(mat: List[List[Fraction]]) -> int:
    """Exact rank of a matrix over Q via Fraction Gaussian elimination."""
    if not mat or not mat[0]:
        return 0
    m = len(mat)
    n = len(mat[0])
    A = [list(row) for row in mat]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv_p = Fraction(1, 1) / A[r][c]
        for j in range(c, n):
            A[r][j] *= inv_p
        for i in range(m):
            if i != r and A[i][c] != 0:
                factor = A[i][c]
                for j in range(c, n):
                    A[i][j] -= factor * A[r][j]
        r += 1
        if r == m:
            break
    return r


def stickelberger_kernel_analysis(degree: int) -> Dict[str, object]:
    """Exact Q-linear rank & nullity of the Shioda weight constraint matrix M_d.

    For conjugate pairs {a, d-a} with 1 <= a < d/2, let delta_a = n_a - n_{d-a}.
    A tuple satisfies ||t * alpha|| = (n+2)/2 for all t in (Z/dZ)^x iff:
        sum_{1 <= a < d/2} ( <t*a>_d - <t*(d-a)>_d ) * delta_a == 0   for all t in (Z/dZ)^x / {+-1}.

    When nullity(M_d) == 0, every Hodge character MUST have delta_a = 0 for all a,
    forcing 100% complete decomposability (as in Shioda's Prime-Degree Theorem!).
    When nullity(M_d) > 0, non-zero integer vectors in ker(M_d) generate indecomposable /
    sporadic Hodge classes!
    """
    half_units = _units_half_mod(degree)
    pairs = list(range(1, (degree + 1) // 2))  # a with 1 <= a < d/2
    n_vars = len(pairs)
    n_eqs = len(half_units)

    mat: List[List[Fraction]] = []
    for t in half_units:
        row: List[Fraction] = []
        for a in pairs:
            ta = (t * a) % degree
            t_neg = (t * (degree - a)) % degree
            # Note: if gcd(a, d) > 1, ta could still be non-zero since gcd(t, d) = 1 and a in 1..d-1
            row.append(Fraction(ta - t_neg))
        mat.append(row)

    rank = _rref_rank_fraction(mat)
    nullity = n_vars - rank
    return {
        "degree": degree,
        "phi_d": 2 * n_eqs if degree > 2 else 1,
        "num_conjugate_pairs": n_vars,
        "num_independent_galois_eqs": n_eqs,
        "matrix_rank_Q": rank,
        "kernel_nullity_Q": nullity,
        "forces_100pct_decomposable": (nullity == 0),
    }
