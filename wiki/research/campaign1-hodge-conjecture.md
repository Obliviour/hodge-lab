---
id: campaign1-hodge-conjecture
title: "Campaign 1 — Hodge Conjecture Research OS (HC-001..HC-030)"
area: hodge
category: research
status: active
created: "2026-12-26"
updated: "2026-12-26"
sources:
  - deligne-clay-2000
  - hodge-icm-1950
  - lefschetz-1924
  - atiyah-hirzebruch-1962
  - griffiths-1969
  - shioda-1979
  - weil-1977
  - voisin-2002
  - cdk-1995
  - pnp-lab-bridge
  - yang-mills-lab-bridge
related:
  - ../index.md
  - ../graph/knowledge_graph.yaml
---

# Campaign 1 — Hodge Conjecture Research OS (`HC-001`..`HC-030`)

> **Executive Summary:** Across 30 deterministic, oracle-grounded experiments executed in ~3.1s (`scripts/run_campaign1_hodge.py`), Campaign 1 achieved **22 confirmed**, **4 surprising_twist**, and **4 refuted** verdicts — deliberately exposing the four load-bearing structural walls of the Hodge Conjecture (integral torsion, Kähler non-projectivity, composite-degree Stickelberger kernels, and exceptional Weil classes) — backed by **25 constructive Lean 4.14.0 theorems** with **zero `Classical.choice`**.

---

## 1. Wave 1 (`HC-001`..`HC-010`) — Hodge Diamonds, Discrete Laplacians & Integral Torsion

- **Exact Griffiths–Hirzebruch Parity (`HC-001`..`HC-005`, `HC-008`):** Cross-verified exact Hodge diamonds for K3 quartic $X_2^4$ (`[1, 20, 1]`, $\chi = 24$), quintic Calabi–Yau $X_3^5$ ($h^{1,1}=1, h^{2,1}=101, \chi = -200$), cubic fourfold $X_4^3$ (`[0, 1, 21, 1, 0]`, $\chi = 27$), quartic fourfold $X_4^4$ (`[0, 21, 142, 21, 0]`, $\chi = 188$), and five complete intersections including $X_2(2,3)$, $X_2(2,2,2)$, $X_3(2,4)$, and $X_3(3,3)$. All 25 hypersurfaces ($1 \le n, d \le 5$) satisfy Hodge symmetry, Serre duality, Poincaré duality, and Hard Lefschetz.
- **Discrete Hodge–de Rham Theorem (`HC-006`, `HC-010`):** On triangulated $S^2$ and $T^2$ ($3\times 3, 4\times 4, 5\times 5$), $\partial_1 \partial_2 = 0$, $\dim \ker \Delta_k = b_k(\mathbb{Q})$, and orthogonal Hodge decomposition holds to residual $< 10^{-15}$, while $\lambda_1(\Delta_1) \sim c/L^2$ decays smoothly under refinement.
- **HONEST REFUTATION — Integral Torsion Obstruction (`HC-007`):** Naive integral/torsion-free Hodge claim **REFUTED**. Exact integer Smith Normal Form detects $H_1(\mathbb{R}P^2, \mathbb{Z}) = \mathbb{Z}/2\mathbb{Z}$ and $H_1(M(\mathbb{Z}/p\mathbb{Z},1), \mathbb{Z}) = \mathbb{Z}/p\mathbb{Z}$ ($p=2,3,5$) while $\dim \ker \Delta_1 = b_1(\mathbb{Q}) = 0$. This models Atiyah–Hirzebruch (1962): integral torsion classes vanish in $H^*(X, \mathbb{C})$ (making them vacuously Hodge) yet obstruct integral algebraicity, explaining why the Clay statement strictly requires $\mathbb{Q}$-coefficients.
- **SURPRISING TWIST — Hodge Level Jump at $d=6$ (`HC-009`):** On fourfolds $X_4^d$, $h^{2,2}/b_4$ drops sharply from $91.3\%$ ($d=3$) to $61.5\%$ ($d=10$, approaching the Eulerian limit $66/120 = 55.0\%$), and at $d=6$ (the Calabi–Yau fourfold $X_4^6$) $h^{4,0}$ switches on, abruptly jumping the Hodge level from 2 to 4.

---

## 2. Wave 2 (`HC-011`..`HC-020`) — Fermat Hypersurface Shioda Character-Sum Lab

- **Fermat Surfaces & Shioda's Prime-Degree Theorem (`HC-011`, `HC-012`, `HC-020`):** Fermat quartic K3 ($X_2^4$) saturates maximal Picard number $\rho = 20/20$. For all prime degrees $p \in \{3, 5, 7, 11, 13\}$ on fourfolds $X_4^p$, **100%** of $\mathfrak{B}_4^p$ is completely decomposable into complementary pairs (spanned by linear $\mathbb{P}^2 \subset X_4^p$), with 0 indecomposable classes.
- **HONEST REFUTATION — Composite-Degree Indecomposable / Sporadic Hodge Classes (`HC-013`, `HC-016`, `HC-017`, `HC-018`):** Naive universal decomposability is **REFUTED** immediately at $d=6$: $X_4^6$ produces 30 indecomposable characters (witness `[1, 1, 4, 4, 4, 4]` and `[2, 2, 2, 2, 5, 5]`). Across composite degrees, sporadic indecomposable counts grow to `180` ($d=8$, 1 orbit), `360` ($d=10$, 1 orbit), `3,570` ($d=12$, 7 orbits, e.g. `[1, 1, 7, 7, 10, 10]`), `2,160` ($d=15$, 2 orbits), and `8,640` ($d=21$, 3 orbits, e.g. `[1, 4, 10, 13, 16, 19]`, computed in $< 0.2$s).
- **Exact Stickelberger Mechanism (`HC-014`):** Computing the exact $\mathbb{Q}$-nullity of the Shioda weight constraint matrix $M_d$ proves $\operatorname{nullity}_{\mathbb{Q}}(M_d) = 0$ for all primes and $d=4$ (linked to Dirichlet $L(1, \chi) \ne 0$), and $> 0$ for $d \in \{6, 8, 9, 10, 12, 15, 21\}$.
- **SURPRISING TWIST — Prime-Power Inductive Rescue at $d=9$ (`HC-015`):** Although $d=9$ has Stickelberger nullity 1 and linear subspaces miss `2,880` of `8,000` Hodge classes (only 64% standard), **100%** of all `8,000` characters on $X_4^9$ contain at least one complementary pair and reduce via Shioda's $X_0^9 \times X_2^9$ induction to Lefschetz $(1,1)$ divisors on $X_2^9$ — leaving **0** indecomposable 6-tuples on $X_4^9$, unlike $X_4^8$ (180 indecomposables)!
- **SURPRISING TWIST — Non-Monotone Totient Oscillation (`HC-019`):** The Hodge fraction $|\mathrm{Hdg}^2| / h^{2,2}$ on $X_4^d$ oscillates sharply with $\phi(d)$, rebounding from $0.690$ ($d=5, \phi=4$) **up** to $1.000$ ($d=6, \phi=2$) and from $0.163$ ($d=11, \phi=10$) **up** to $0.600$ ($d=12, \phi=4$).

---

## 3. Wave 3 (`HC-021`..`HC-030`) — Abelian Fourfolds, Weil Classes & Voisin's Kähler Barrier

- **Lefschetz $(1,1)$ Calibration & Abelian Threefolds (`HC-021`, `HC-023`):** Galois-descent period oracle recovers exact Picard numbers $\rho \in \{1, 2, 3, 4\}$ on polarized abelian surfaces ($g=2$) and confirms $\operatorname{Sym}^2 \mathrm{NS}(A) = \mathrm{Hdg}^2(A)$ on generic and CM abelian threefolds ($g=3$), verifying $g=4$ as the minimal dimension for Weil classes.
- **HONEST REFUTATION — Voisin's Kähler vs. Projective Barrier (`HC-022`):** Naive Kähler extension **REFUTED**. Our generic non-projective Kähler 2-torus has $h^{1,1}=4$ yet $\mathrm{NS}(T) = \mathrm{Hdg}^1(T) = 0$ (zero algebraic curves!). Even with $\mathrm{NS}=1$ (indefinite torus), Hermitian signature is $(-, +)$, failing Riemann positivity. Projectivity is non-negotiable.
- **HONEST REFUTATION — Exceptional Weil Classes Outside $\operatorname{Sym}^2 \mathrm{NS}$ (`HC-024`, `HC-026`, `HC-027`, `HC-028`):** Naive divisor-generation conjecture **REFUTED** on both split ($K = \mathbb{Q}(i)$, $D = \operatorname{diag}(1,1,-1,-1)$) and **live open-frontier non-split** ($K = \mathbb{Q}(\sqrt{-3})$, $D = \operatorname{diag}(1,1,-1,-2)$, discriminant $2 \notin N_{K/\mathbb{Q}}(K^\times)$) Weil abelian fourfolds: both satisfy exact Riemann positivity, yet $\dim \mathrm{NS} = 1 \implies \dim \operatorname{Sym}^2 \mathrm{NS} = 1 < 3 = \dim \mathrm{Hdg}^2(A_Z)$, exposing **2 linearly independent exceptional Weil classes**. The explicit $Z$-independent basis $(w_1, w_2) \in \mathbb{Z}^{70\times 2}$ remains horizontally invariant across 5 randomized $\mathrm{SU}(2,2)$ moduli points (residual $< 10^{-14}$) and satisfies exact Hodge–Riemann orthogonality (`Gram = diag(24, 8, 8)`).
- **SURPRISING TWIST — Special CM Locus Absorption at $Z = 0$ (`HC-025`):** Evaluating the exact same family at $Z = 0$ ($E_i^4$) jumps $\mathrm{NS}$ from $1 \to 16$ and $\mathrm{Hdg}^2$ from $3 \to 36$, and $\operatorname{Sym}^2 \mathrm{NS}$ absorbs all 36 classes — illustrating why special CM loci look deceptively tractable while generic deformations along the CDK (1995) Hodge locus expose naked Weil classes.
- **Chain-of-Evidence Audit & Campaign 2 Queue (`HC-029`, `HC-030`):** 4/4 ScientistOne CoE checks passed across all experiments; Top-5 Elo-ranked Campaign 2 targets recorded in [`data/campaign_1/wave_3.json`](../../data/campaign_1/wave_3.json).

---

## 4. Constructive Lean 4.14.0 Verification (`lean/HodgeLab/`)

All **25 exported theorems** in [`lean/HodgeLab/Audit.lean`](../../lean/HodgeLab/Audit.lean) compile under Lean `v4.14.0` (`autoImplicit := false`, `relaxedAutoImplicit := false`) with **ZERO `sorry`, ZERO `admit`, ZERO `native_decide`, ZERO custom `axiom`, and ZERO `Classical.choice`**:
- **Discrete Hodge–de Rham Theory (`CochainComplex.lean`, 15 theorems):** Inner-product symmetry & definiteness, transpose adjointness, $\langle v, \Delta_1 v\rangle = \|d_0^T v\|^2 + \|d_1 v\|^2 \ge 0$, self-adjointness, harmonic-iff-closed-and-coclosed, pairwise orthogonality of exact/coexact/harmonic subspaces, Euler–Poincaré rank-nullity invariance, concrete simplicial triangle $d_1 d_0 = 0$, and integral 2-torsion vs. torsion-free vanishing.
- **Hodge Symmetry, Poincaré Duality & Fermat Shioda (`FermatShioda.lean`, 10 theorems):** Hodge+Serre diamond involution, constructive Poincaré duality $b_k = b_{2n-k}$, Fermat negation weight sum, middle-weight preservation under $t=-1$, complementary-pair modular scaling invariance `(t*a)%d + (t*(d-a))%d = d`, verified witnesses for $X_4^3$ (decomposable) and $X_4^6, X_4^{12}, X_4^{21}$ (indecomposable), plus Keep-or-Revert monotonicity.
