"""Discrete Cochain Complex, Hodge-de Rham Laplacian, and Integral Smith Normal Form Oracle.

Provides exact boundary/coboundary operators on simplicial and cellular complexes,
exact Hodge-de Rham Laplacians Delta_k = d_{k-1} d_{k-1}^T + d_k^T d_k,
orthogonal Hodge decomposition verification, and exact integer Smith Normal Form (SNF)
to contrast integral homology H_k(K, Z) (with torsion!) against rational harmonic
forms ker(Delta_k) ~= H^k(K, Q) — modeling Atiyah-Hirzebruch's (1962) torsion
obstruction to the Integral Hodge Conjecture.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

import numpy as np


@dataclass(frozen=True)
class SimplicialComplex:
    """Oriented 2-dimensional cell/simplicial complex via exact integer boundary maps."""

    name: str
    n_vertices: int
    n_edges: int
    n_faces: int
    d1_boundary: np.ndarray  # shape (n_vertices, n_edges), int64
    d2_boundary: np.ndarray  # shape (n_edges, n_faces), int64


def _build_from_triangles(
    name: str, n_vertices: int, triangles: Sequence[Tuple[int, int, int]]
) -> SimplicialComplex:
    edge_map: Dict[Tuple[int, int], int] = {}
    edges: List[Tuple[int, int]] = []

    def get_edge(u: int, v: int) -> Tuple[int, int]:
        if u < v:
            key = (u, v)
            sign = 1
        else:
            key = (v, u)
            sign = -1
        if key not in edge_map:
            edge_map[key] = len(edges)
            edges.append(key)
        return edge_map[key], sign

    face_entries: List[List[Tuple[int, int]]] = []
    for a, b, c in triangles:
        # Oriented boundary of (a, b, c) is (b, c) - (a, c) + (a, b)
        e_bc, s_bc = get_edge(b, c)
        e_ac, s_ac = get_edge(a, c)
        e_ab, s_ab = get_edge(a, b)
        face_entries.append([(e_bc, s_bc), (e_ac, -s_ac), (e_ab, s_ab)])

    n_edges = len(edges)
    n_faces = len(triangles)
    b1 = np.zeros((n_vertices, n_edges), dtype=np.int64)
    for idx, (u, v) in enumerate(edges):
        b1[v, idx] = 1
        b1[u, idx] = -1

    b2 = np.zeros((n_edges, n_faces), dtype=np.int64)
    for f_idx, entries in enumerate(face_entries):
        for e_idx, sgn in entries:
            b2[e_idx, f_idx] += sgn

    return SimplicialComplex(
        name=name,
        n_vertices=n_vertices,
        n_edges=n_edges,
        n_faces=n_faces,
        d1_boundary=b1,
        d2_boundary=b2,
    )


def sphere_s2_complex() -> SimplicialComplex:
    """Minimal triangulation of S^2 (boundary of a 3-simplex / tetrahedron)."""
    # Outwardly oriented faces of tetrahedron (0,1,2,3):
    # partial(0,1,2,3) = (1,2,3) - (0,2,3) + (0,1,3) - (0,1,2)
    triangles = [
        (1, 2, 3),
        (0, 3, 2),
        (0, 1, 3),
        (0, 2, 1),
    ]
    return _build_from_triangles("S^2 (tetrahedron)", 4, triangles)


def torus_t2_complex(grid: int = 3) -> SimplicialComplex:
    """Triangulated 2-torus T^2 on a grid x grid periodic lattice (grid >= 3)."""
    if grid < 3:
        raise ValueError("grid >= 3 required for a valid simplicial triangulation of T^2")
    n_v = grid * grid

    def vid(i: int, j: int) -> int:
        return (i % grid) * grid + (j % grid)

    triangles: List[Tuple[int, int, int]] = []
    for i in range(grid):
        for j in range(grid):
            v00 = vid(i, j)
            v10 = vid(i + 1, j)
            v01 = vid(i, j + 1)
            v11 = vid(i + 1, j + 1)
            triangles.append((v00, v10, v11))
            triangles.append((v00, v11, v01))
    return _build_from_triangles(f"T^2 ({grid}x{grid})", n_v, triangles)


def rp2_complex() -> SimplicialComplex:
    """Minimal 6-vertex triangulation of RP^2 (hemi-icosahedron: V=6, E=15, F=10).

    Has H_0(Z)=Z, H_1(Z)=Z/2Z (2-torsion!), H_2(Z)=0, while H_1(Q)=0!
    """
    triangles = [
        (0, 1, 2),
        (0, 2, 3),
        (0, 3, 4),
        (0, 4, 5),
        (0, 5, 1),
        (1, 2, 4),
        (2, 3, 5),
        (3, 4, 1),
        (4, 5, 2),
        (5, 1, 3),
    ]
    return _build_from_triangles("RP^2 (6-vertex hemi-icosahedron)", 6, triangles)


def moore_torsion_complex(p: int) -> SimplicialComplex:
    """Cellular CW-complex for the Moore space M(Z/pZ, 1): 1 vertex, 1 loop, 1 2-cell attached by degree p.

    Boundary maps: d1 = [0] (1x1), d2 = [p] (1x1).
    H_0(Z) = Z, H_1(Z) = Z/pZ, H_2(Z) = 0; whereas H_1(Q) = 0!
    """
    if p < 2:
        raise ValueError("p >= 2 required for non-trivial torsion")
    b1 = np.zeros((1, 1), dtype=np.int64)
    b2 = np.array([[p]], dtype=np.int64)
    return SimplicialComplex(
        name=f"M(Z/{p}Z, 1)",
        n_vertices=1,
        n_edges=1,
        n_faces=1,
        d1_boundary=b1,
        d2_boundary=b2,
    )


def smith_normal_form(matrix: np.ndarray) -> List[int]:
    """Compute exact non-zero invariant factors d_1 | d_2 | ... | d_r > 0 of an integer matrix over Z.

    Uses exact Python arbitrary-precision integers to avoid int64 overflow during unimodular elimination.
    """
    m, n = matrix.shape
    A = [[int(matrix[i, j]) for j in range(n)] for i in range(m)]
    diag: List[int] = []
    row = 0
    col = 0

    while row < m and col < n:
        # Find smallest non-zero absolute value in submatrix A[row:, col:]
        pivot = None
        min_abs = None
        for i in range(row, m):
            for j in range(col, n):
                val = abs(A[i][j])
                if val > 0 and (min_abs is None or val < min_abs):
                    min_abs = val
                    pivot = (i, j)
        if pivot is None:
            break

        pi, pj = pivot
        if pi != row:
            A[row], A[pi] = A[pi], A[row]
        if pj != col:
            for i in range(m):
                A[i][col], A[i][pj] = A[i][pj], A[i][col]
        if A[row][col] < 0:
            for j in range(col, n):
                A[row][j] = -A[row][j]

        # Eliminate row and column until pivot divides everything in submatrix
        while True:
            changed = False
            piv_val = A[row][col]
            # Eliminate below in col
            for i in range(row + 1, m):
                if A[i][col] != 0:
                    q = A[i][col] // piv_val
                    for j in range(col, n):
                        A[i][j] -= q * A[row][j]
                    if A[i][col] != 0:
                        A[row], A[i] = A[i], A[row]
                        if A[row][col] < 0:
                            for j in range(col, n):
                                A[row][j] = -A[row][j]
                        changed = True
                        break
            if changed:
                continue

            # Eliminate right in row
            piv_val = A[row][col]
            for j in range(col + 1, n):
                if A[row][j] != 0:
                    q = A[row][j] // piv_val
                    for i in range(row, m):
                        A[i][j] -= q * A[i][col]
                    if A[row][j] != 0:
                        for i in range(m):
                            A[i][col], A[i][j] = A[i][j], A[i][col]
                        if A[row][col] < 0:
                            for jj in range(col, n):
                                A[row][jj] = -A[row][jj]
                        changed = True
                        break
            if changed:
                continue

            # Check divisibility of remaining submatrix by A[row][col]
            piv_val = A[row][col]
            bad = None
            for i in range(row + 1, m):
                for j in range(col + 1, n):
                    if A[i][j] % piv_val != 0:
                        bad = (i, j)
                        break
                if bad is not None:
                    break
            if bad is not None:
                bi, _ = bad
                for j in range(col, n):
                    A[row][j] += A[bi][j]
                continue
            break

        diag.append(abs(A[row][col]))
        row += 1
        col += 1

    return diag


def analyze_cochain_hodge(complex_obj: SimplicialComplex, tol: float = 1e-10) -> Dict[str, object]:
    """Compute full cochain, Hodge-de Rham Laplacian, Hodge decomposition, and Z vs Q homology analysis."""
    b1 = complex_obj.d1_boundary
    b2 = complex_obj.d2_boundary

    # Exact chain complex check: b1 @ b2 == 0
    chain_residual = int(np.max(np.abs(b1 @ b2))) if b1.size and b2.size else 0

    # Coboundaries d0 = b1^T (E x V), d1 = b2^T (F x E)
    d0 = b1.T.astype(np.float64)
    d1 = b2.T.astype(np.float64)
    cochain_residual = float(np.max(np.abs(d1 @ d0))) if d0.size and d1.size else 0.0

    # Discrete Hodge-de Rham Laplacians:
    # Delta_0 = d0^T d0
    # Delta_1 = d0 d0^T + d1^T d1
    # Delta_2 = d1 d1^T
    lap0 = d0.T @ d0
    lap1 = d0 @ d0.T + d1.T @ d1
    lap2 = d1 @ d1.T

    eigs0 = np.linalg.eigvalsh(lap0)
    eigs1 = np.linalg.eigvalsh(lap1)
    eigs2 = np.linalg.eigvalsh(lap2)

    harmonic_dims = [
        int(np.sum(np.abs(eigs0) < tol)),
        int(np.sum(np.abs(eigs1) < tol)),
        int(np.sum(np.abs(eigs2) < tol)),
    ]

    # Exact integer Smith Normal Form for Z-homology & torsion
    snf1 = smith_normal_form(b1)
    snf2 = smith_normal_form(b2)
    rank1 = len(snf1)
    rank2 = len(snf2)

    betti_z = [
        complex_obj.n_vertices - rank1,
        (complex_obj.n_edges - rank1) - rank2,
        complex_obj.n_faces - rank2,
    ]
    torsion_h0 = [d for d in snf1 if d > 1]
    torsion_h1 = [d for d in snf2 if d > 1]

    # Verify orthogonal Hodge decomposition on C^1 = im(d0) (+) im(d1^T) (+) ker(Delta_1)
    def orth_basis(M: np.ndarray) -> np.ndarray:
        if M.size == 0:
            return np.zeros((M.shape[0], 0))
        U, s, _ = np.linalg.svd(M, full_matrices=False)
        r = int(np.sum(s > tol))
        return U[:, :r]

    q_exact = orth_basis(d0)
    q_coexact = orth_basis(d1.T)
    _, vecs1 = np.linalg.eigh(lap1)
    q_harm = vecs1[:, np.abs(eigs1) < tol]

    dim_sum_c1 = q_exact.shape[1] + q_coexact.shape[1] + q_harm.shape[1]
    orth_err_ec = float(np.max(np.abs(q_exact.T @ q_coexact))) if q_exact.shape[1] and q_coexact.shape[1] else 0.0
    orth_err_eh = float(np.max(np.abs(q_exact.T @ q_harm))) if q_exact.shape[1] and q_harm.shape[1] else 0.0
    orth_err_ch = float(np.max(np.abs(q_coexact.T @ q_harm))) if q_coexact.shape[1] and q_harm.shape[1] else 0.0
    hodge_orth_residual = max(orth_err_ec, orth_err_eh, orth_err_ch)

    # Smallest nonzero eigenvalue (spectral gap) of Delta_1
    nz1 = eigs1[eigs1 > tol]
    spectral_gap_1 = float(nz1[0]) if len(nz1) > 0 else 0.0
    max_eig_1 = float(eigs1[-1]) if len(eigs1) > 0 else 0.0

    euler_cells = complex_obj.n_vertices - complex_obj.n_edges + complex_obj.n_faces
    euler_betti = harmonic_dims[0] - harmonic_dims[1] + harmonic_dims[2]

    return {
        "name": complex_obj.name,
        "f_vector": [complex_obj.n_vertices, complex_obj.n_edges, complex_obj.n_faces],
        "chain_sq_zero_residual": chain_residual,
        "cochain_sq_zero_residual": cochain_residual,
        "harmonic_dims_Q": harmonic_dims,
        "betti_free_Z": betti_z,
        "snf_d1": snf1,
        "snf_d2": snf2,
        "torsion_H0_Z": torsion_h0,
        "torsion_H1_Z": torsion_h1,
        "has_integral_torsion": bool(torsion_h0 or torsion_h1),
        "euler_cells": euler_cells,
        "euler_betti": euler_betti,
        "c1_decomp_dims": {
            "exact": int(q_exact.shape[1]),
            "coexact": int(q_coexact.shape[1]),
            "harmonic": int(q_harm.shape[1]),
            "total": int(dim_sum_c1),
            "expected": complex_obj.n_edges,
        },
        "hodge_orth_residual": hodge_orth_residual,
        "spectral_gap_delta1": spectral_gap_1,
        "max_eig_delta1": max_eig_1,
    }
