"""Exact Hodge Diamond, Griffiths Jacobian Ring, and Hirzebruch chi_y-genus Oracle.

Computes exact Hodge numbers h^{p,q}(X) for:
  1. Smooth projective hypersurfaces X_n^d subset P^{n+1} via Griffiths'
     Jacobian ring Hilbert-Poincare series:
         P_{R(F)}(t) = ((1 - t^{d-1}) / (1 - t))^{n+2}
         h_prim^{p, n-p}(X_n^d) = [t^{(p+1)d - (n+2)}] P_{R(F)}(t)
  2. Smooth complete intersections X_n(d_1, ..., d_r) subset P^{n+r} via
     Hirzebruch's exact chi_y-genus generating function over exact rationals.

All arithmetic is 100% exact integer / Fraction arithmetic (zero floating-point rounding).
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Sequence, Tuple


@dataclass(frozen=True)
class HodgeDiamond:
    """Exact Hodge diamond of an n-dimensional smooth projective variety."""

    name: str
    dim: int
    h: Tuple[Tuple[int, ...], ...]  # h[p][q] = h^{p,q} for 0 <= p, q <= dim

    def get(self, p: int, q: int) -> int:
        if 0 <= p <= self.dim and 0 <= q <= self.dim:
            return self.h[p][q]
        return 0

    def betti(self, k: int) -> int:
        if k < 0 or k > 2 * self.dim:
            return 0
        return sum(self.get(p, k - p) for p in range(self.dim + 1))

    def betti_numbers(self) -> List[int]:
        return [self.betti(k) for k in range(2 * self.dim + 1)]

    def euler_characteristic(self) -> int:
        return sum(((-1) ** k) * self.betti(k) for k in range(2 * self.dim + 1))

    def chi_y_coeffs(self) -> List[int]:
        """Return [chi^0, chi^1, ..., chi^n] where chi^p = sum_q (-1)^q h^{p,q}."""
        return [
            sum(((-1) ** q) * self.h[p][q] for q in range(self.dim + 1))
            for p in range(self.dim + 1)
        ]

    def check_hodge_symmetry(self) -> bool:
        return all(
            self.h[p][q] == self.h[q][p]
            for p in range(self.dim + 1)
            for q in range(self.dim + 1)
        )

    def check_serre_duality(self) -> bool:
        n = self.dim
        return all(
            self.h[p][q] == self.h[n - p][n - q]
            for p in range(n + 1)
            for q in range(n + 1)
        )

    def check_poincare_duality(self) -> bool:
        n = self.dim
        return all(self.betti(k) == self.betti(2 * n - k) for k in range(2 * n + 1))

    def check_hard_lefschetz(self) -> bool:
        """Hard Lefschetz implies h^{p,q} <= h^{p+1,q+1} whenever p + q < n."""
        n = self.dim
        for p in range(n):
            for q in range(n):
                if p + q < n and self.h[p][q] > self.h[p + 1][q + 1]:
                    return False
        return True

    def middle_hodge_vector(self) -> List[int]:
        """Return [h^{n,0}, h^{n-1,1}, ..., h^{0,n}]."""
        n = self.dim
        return [self.h[n - q][q] for q in range(n + 1)]

    def hodge_level(self) -> int:
        """Hodge level of middle cohomology H^n(X): max |p - q| with h_prim^{p,q} > 0."""
        n = self.dim
        max_diff = 0
        for p in range(n + 1):
            q = n - p
            prim = self.h[p][q] - (1 if p == q else 0)
            if prim > 0:
                max_diff = max(max_diff, abs(p - q))
        return max_diff

    def to_dict(self) -> Dict[str, object]:
        return {
            "name": self.name,
            "dim": self.dim,
            "h": [list(row) for row in self.h],
            "middle_hodge": self.middle_hodge_vector(),
            "betti": self.betti_numbers(),
            "euler_characteristic": self.euler_characteristic(),
            "hodge_level": self.hodge_level(),
            "hodge_symmetry": self.check_hodge_symmetry(),
            "serre_duality": self.check_serre_duality(),
            "poincare_duality": self.check_poincare_duality(),
            "hard_lefschetz": self.check_hard_lefschetz(),
        }


def _poly_mul_int(a: List[int], b: List[int]) -> List[int]:
    res = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j, bj in enumerate(b):
            res[i + j] += ai * bj
    return res


def _poly_pow_int(base: List[int], exp: int) -> List[int]:
    result = [1]
    cur = list(base)
    e = exp
    while e > 0:
        if e & 1:
            result = _poly_mul_int(result, cur)
        e >>= 1
        if e > 0:
            cur = _poly_mul_int(cur, cur)
    return result


def griffiths_jacobian_hilbert_series(dim: int, degree: int) -> List[int]:
    """Exact coefficients of P_{R(F)}(t) = (1 + t + ... + t^{d-2})^{dim+2}."""
    if dim < 1 or degree < 1:
        raise ValueError("dim >= 1 and degree >= 1 required")
    if degree == 1:
        return [1]
    base = [1] * (degree - 1)
    return _poly_pow_int(base, dim + 2)


def hypersurface_hodge_diamond(dim: int, degree: int, name: str | None = None) -> HodgeDiamond:
    """Exact Hodge diamond of a smooth hypersurface X_dim^degree subset P^{dim+1}."""
    if dim < 1 or degree < 1:
        raise ValueError("dim >= 1 and degree >= 1 required")
    coeffs = griffiths_jacobian_hilbert_series(dim, degree)
    grid = [[0] * (dim + 1) for _ in range(dim + 1)]

    # Off-middle cohomology: Lefschetz hyperplane theorem -> delta_{p,q}
    for p in range(dim + 1):
        grid[p][p] = 1

    # Middle cohomology p + q = dim: Griffiths Jacobian ring formula
    if degree >= 2:
        for p in range(dim + 1):
            q = dim - p
            idx = (p + 1) * degree - (dim + 2)
            prim = coeffs[idx] if 0 <= idx < len(coeffs) else 0
            grid[p][q] = prim + (1 if p == q else 0)

    label = name or f"X_{dim}^{degree}"
    return HodgeDiamond(name=label, dim=dim, h=tuple(tuple(r) for r in grid))


# --- Exact bivariate truncated power series in z (coeffs are polynomials in y over Fraction) ---

def _y_add(a: List[Fraction], b: List[Fraction]) -> List[Fraction]:
    n = max(len(a), len(b))
    out = [Fraction(0)] * n
    for i in range(len(a)):
        out[i] += a[i]
    for i in range(len(b)):
        out[i] += b[i]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _y_sub(a: List[Fraction], b: List[Fraction]) -> List[Fraction]:
    return _y_add(a, [-c for c in b])


def _y_mul(a: List[Fraction], b: List[Fraction]) -> List[Fraction]:
    if (len(a) == 1 and a[0] == 0) or (len(b) == 1 and b[0] == 0):
        return [Fraction(0)]
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _y_div_by_1_plus_y(a: List[Fraction]) -> List[Fraction]:
    """Exact polynomial division of a(y) by (1 + y); raises if remainder != 0."""
    rem = list(a)
    if len(rem) <= 1:
        if rem and rem[0] != 0:
            raise ValueError("Polynomial not divisible by (1 + y)")
        return [Fraction(0)]
    quot = [Fraction(0)] * (len(rem) - 1)
    for i in range(len(rem) - 1, 0, -1):
        c = rem[i]
        quot[i - 1] = c
        rem[i] -= c
        rem[i - 1] -= c
    if rem[0] != 0:
        raise ValueError(f"Non-zero remainder dividing by (1+y): {rem[0]}")
    while len(quot) > 1 and quot[-1] == 0:
        quot.pop()
    return quot


def _z_mul(
    A: List[List[Fraction]], B: List[List[Fraction]], max_z: int
) -> List[List[Fraction]]:
    out = [[Fraction(0)] for _ in range(max_z + 1)]
    for i in range(min(len(A), max_z + 1)):
        if len(A[i]) == 1 and A[i][0] == 0:
            continue
        for j in range(min(len(B), max_z + 1 - i)):
            if len(B[j]) == 1 and B[j][0] == 0:
                continue
            out[i + j] = _y_add(out[i + j], _y_mul(A[i], B[j]))
    return out


def _z_inv(A: List[List[Fraction]], max_z: int) -> List[List[Fraction]]:
    """Invert formal power series A(z) with A[0] = 1 (constant polynomial 1)."""
    if A[0] != [Fraction(1)]:
        raise ValueError(f"Series constant term must be 1, got {A[0]}")
    inv = [[Fraction(0)] for _ in range(max_z + 1)]
    inv[0] = [Fraction(1)]
    for k in range(1, max_z + 1):
        acc = [Fraction(0)]
        for j in range(1, min(k + 1, len(A))):
            acc = _y_add(acc, _y_mul(A[j], inv[k - j]))
        inv[k] = [-c for c in acc]
    return inv


def _binom_power_1_plus_zy(d: int, max_z: int) -> List[List[Fraction]]:
    """Series (1 + z*y)^d truncated to z^{max_z}."""
    from math import comb

    out = [[Fraction(0)] for _ in range(max_z + 1)]
    for k in range(min(d, max_z) + 1):
        c = Fraction(comb(d, k))
        poly = [Fraction(0)] * k + [c]
        out[k] = poly
    return out


def _binom_power_1_minus_z(d: int, max_z: int) -> List[List[Fraction]]:
    """Series (1 - z)^d truncated to z^{max_z}."""
    from math import comb

    out = [[Fraction(0)] for _ in range(max_z + 1)]
    for k in range(min(d, max_z) + 1):
        c = Fraction(((-1) ** k) * comb(d, k))
        out[k] = [c]
    return out


def hirzebruch_chi_y_complete_intersection(dim: int, degrees: Sequence[int]) -> List[int]:
    """Compute exact chi_y(X_dim(d_1,...,d_r)) = sum_{p=0}^dim chi^p y^p via Hirzebruch's formula.

    Generating function:
        sum_{n>=0} chi_y(X_n(d_1,...,d_r)) z^{n+r}
            = 1 / ((1 + z y)(1 - z)) * prod_j ((1+zy)^{d_j} - (1-z)^{d_j}) / ((1+zy)^{d_j} + y(1-z)^{d_j})
    """
    r = len(degrees)
    target_z = dim + r
    # Factor 1 / ((1 + z y)(1 - z)) = sum_{k>=0} (sum_{p=0}^k (-y)^p) z^k
    series: List[List[Fraction]] = []
    for k in range(target_z + 1):
        series.append([Fraction((-1) ** p) for p in range(k + 1)])

    y_poly = [Fraction(0), Fraction(1)]
    for d in degrees:
        if d < 1:
            raise ValueError("All degrees must be >= 1")
        p_plus = _binom_power_1_plus_zy(d, target_z)
        p_minus = _binom_power_1_minus_z(d, target_z)
        num = [_y_sub(p_plus[k], p_minus[k]) for k in range(target_z + 1)]
        den = [
            _y_add(p_plus[k], _y_mul(y_poly, p_minus[k])) for k in range(target_z + 1)
        ]
        # Cancel common factor (1 + y) from every z-coefficient of num and den
        num_red = [_y_div_by_1_plus_y(poly) for poly in num]
        den_red = [_y_div_by_1_plus_y(poly) for poly in den]
        den_inv = _z_inv(den_red, target_z)
        frac_series = _z_mul(num_red, den_inv, target_z)
        series = _z_mul(series, frac_series, target_z)

    poly_y = series[target_z]
    coeffs: List[int] = []
    for p in range(dim + 1):
        val = poly_y[p] if p < len(poly_y) else Fraction(0)
        if val.denominator != 1:
            raise RuntimeError(f"Expected integer chi^p, got {val}")
        coeffs.append(int(val.numerator))
    return coeffs


def complete_intersection_hodge_diamond(
    dim: int, degrees: Sequence[int], name: str | None = None
) -> HodgeDiamond:
    """Exact Hodge diamond of a smooth complete intersection X_dim(d_1,...,d_r) subset P^{dim+r}."""
    chi_coeffs = hirzebruch_chi_y_complete_intersection(dim, degrees)
    grid = [[0] * (dim + 1) for _ in range(dim + 1)]
    for p in range(dim + 1):
        grid[p][p] = 1
    for p in range(dim + 1):
        q = dim - p
        # chi^p = (-1)^p + (-1)^{dim-p} h_prim^{p, dim-p}
        prim = ((-1) ** (dim - p)) * (chi_coeffs[p] - ((-1) ** p))
        if prim < 0:
            raise RuntimeError(f"Negative primitive Hodge number h_prim^{p},{q} = {prim}")
        grid[p][q] = prim + (1 if p == q else 0)
    deg_str = ",".join(str(d) for d in degrees)
    label = name or f"X_{dim}({deg_str})"
    return HodgeDiamond(name=label, dim=dim, h=tuple(tuple(r) for r in grid))
