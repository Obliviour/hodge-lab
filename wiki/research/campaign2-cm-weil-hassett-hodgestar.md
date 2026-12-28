---
id: campaign2-cm-weil-hassett-hodgestar
title: "Campaign 2 — Post-Dec-2026 CM vs. Non-CM Weil Fourfolds, Aoki-Shioda Fermat Orbits, Hassett Cubic Fourfolds, Kum^n & 4D Hodge Star (HC-031..HC-060)"
area: hodge
category: research
status: active
created: "2026-12-28"
updated: "2026-12-28"
sources:
  - arxiv-2612-32557-hodge-cm-abelian
  - arxiv-2612-01140-hodge-kumn-hk
  - arxiv-2602-19835-mumford-tate-monodromy
  - arxiv-2612-07478-likely-intersections-mt
  - hassett-2000-special-cubic-fourfolds
  - aoki-shioda-1983-fermat
  - deligne-clay-2000
  - hodge-icm-1950
  - lefschetz-1924
  - griffiths-1969
  - shioda-1979
  - weil-1977
  - cdk-1995
  - pnp-lab-bridge
  - yang-mills-lab-bridge
related:
  - ../index.md
  - campaign1-hodge-conjecture.md
  - ../graph/knowledge_graph.yaml
---

# Campaign 2 — CM vs. Non-CM Weil Fourfolds, Aoki–Shioda, Hassett Cubic Fourfolds, $\mathrm{Kum}^n$ & 4D Hodge Star (`HC-031`..`HC-060`)

> **Executive Summary:** Directly executing the Top-5 frontier queue from [`HC-030`](campaign1-hodge-conjecture.md) (`C2-F1`..`C2-F5`) enriched with December 2026 arXiv breakthroughs (`arXiv:2612.32557`, `arXiv:2612.01140`, `arXiv:2602.19835v3`, `arXiv:2612.07478`), Campaign 2 ran **30 deterministic, oracle-grounded experiments** (`scripts/run_campaign2_hodge.py`) in **14.35s**: **21 confirmed**, **5 surprising_twist** (`HC-035`, `HC-039`, `HC-044`, `HC-049`, `HC-052`), and **4 refuted** (`HC-033`, `HC-042`, `HC-048`, `HC-053`) — backed by **21 new constructive Lean 4.14.0 theorems** (`lean/HodgeLab/ExteriorHodgeStar.lean`, **46 total** audited theorems with **zero `Classical.choice`**).

---

## 1. Wave 4 (`HC-031`..`HC-040`) — Dec 2026 CM Abelian Varieties vs. Non-CM Non-Split Weil Fourfolds (`C2-F1`)

- **Exact Norm-Residue & Multi-Field Weil Census (`HC-031`, `HC-032`, `HC-040`):** Verified local Hilbert symbols $(d, -D)_p$ and exact Hilbert reciprocity across 150 pairs for $D \in \{1, 2, 3, 7, 11\}$, identifying minimal non-split discriminants $q_{\min} = \{1 \mapsto 3, 2 \mapsto 5, 3 \mapsto 2, 7 \mapsto 3, 11 \mapsto 2\}$. Across all **10 polarized Weil fourfolds** (5 split + 5 open-frontier non-split), exact Galois descent confirms Riemann positivity, $\dim \mathrm{NS} = 1$, $\dim \operatorname{Sym}^2 \mathrm{NS} = 1$, and $\dim \mathrm{Hdg}^2 = 3$ (2 naked exceptional Weil classes, positive-definite Gram matrix orthogonal to $\omega^2$).
- **HONEST REFUTATION — Naive CM-Density Algebraic-Cycle Lift (`HC-033`):** Although Dec 19, 2026 `arXiv:2612.32557` proves the Hodge Conjecture for all **CM abelian varieties** (which are analytically dense in every Shimura variety), naive specialization/lifting from CM approximations $Z_k \to Z_{\text{gen}}$ is **REFUTED**. Along rational CM grids $Z_k = \frac{1}{q} M_k \to Z_{\text{gen}}$ ($q = 2, 4, 8, 16, 32$, Frobenius distance $\to 0.032$), every CM point has $\dim \mathrm{NS} = 16$ and $\dim \mathrm{Hdg}^2 = 36$ absorbing $W_K$, yet the minimal isogeny/cycle-degree proxy explodes unboundedly as $q^2$ (`4 -> 16 -> 64 -> 256 -> 1024`), while at the generic non-CM limit $Z_{\text{gen}}$ the Picard rank collapses discontinuously $16 \to 1$ — blocking any Chow/Hilbert-scheme limit without uniform degree bounds!
- **Hazama Codim-2 Reduction, $\mathfrak{su}(2,2)$ Monodromy, Kuga–Satake & Likely Intersections (`HC-034`, `HC-036`, `HC-037`, `HC-038`):** Verified $\mathrm{Hdg}^1 = \mathrm{Hdg}^3 = 1$ (isolating codimension 2 as the sole open locus on $g=4$); verified that all **15 matrix generators of $\mathfrak{su}(2,2) = \mathrm{MT}(A_Z)^{\mathrm{der}}$** annihilate $(w_1, w_2)$ on $\Lambda^4(\mathbb{C}^8)$ to **exact `0.0`** while $\mathfrak{sp}_8$ breaks $W_K$ (`norm = 14.97`); pinned down Kuga–Satake matching $g=4$ uniquely at K3 transcendental rank $r = 4$ ($\rho = 18$, split discriminant); and mapped Weil codimension $6$ inside $\dim \mathcal{A}_4 = 10$ (`arXiv:2612.07478`).
- **SURPRISING TWIST — Cyclotomic CM Fourfold Rigidity (`HC-035`):** Exhaustive Pohlmann combinatorial audit across **all 64/64 CM types** of all four degree-8 cyclotomic CM fields ($\mathbb{Q}(\zeta_{15}), \mathbb{Q}(\zeta_{16}), \mathbb{Q}(\zeta_{20}), \mathbb{Q}(\zeta_{24})$) found **0 degenerate CM classes** — even non-primitive CM types enlarge $\mathrm{NS}$ enough for $\operatorname{Sym}^2 \mathrm{NS}$ to absorb 100% of $\mathrm{Hdg}^2$ (Kubota–Ribet rigidity; genuine degenerate CM fourfolds require non-abelian Galois closure or higher genus).
- **SURPRISING TWIST — `disc = 2` Splits Over $\mathbb{Q}(\sqrt{-7})$ (`HC-039`):** While `disc = 2` is non-split (open!) over $\mathbb{Q}(\sqrt{-3})$ and $\mathbb{Q}(\sqrt{-11})$, it **splits** over $\mathbb{Q}(\sqrt{-7})$ via $2 = (\frac{1}{2})^2 + 7(\frac{1}{2})^2$, shifting the minimal open non-split discriminant for $D = 7$ to `disc = 3`.

---

## 2. Wave 5 (`HC-041`..`HC-050`) — Aoki–Shioda Fermat Fourfolds (`C2-F2`) & Hassett Special Cubic Fourfolds (`C2-F3`)

- **Exact Aoki–Shioda Classification of $X_4^{12}, X_4^{15}, X_4^{21}$ (`HC-041`, `HC-043`, `HC-045`):** Verified the exact $p$-coset constant-weight identity $\sum_{j=0}^{p-1}\langle t(b + j d/p)\rangle_d + \langle t(d - pb)\rangle_d = \frac{p+1}{2} d$, which explains **100%** of indecomposables on $X_4^6$ (30), $X_4^8$ (180), and $X_4^{10}$ (360). On $X_4^{12}$ (7 orbits, 3,570 classes), exactly **1 orbit** (`[2,2,8,8,8,8]`, 30 chars) pulls back from $X_4^6$, **2 orbits** (540 chars) are 2-coset pairs, and **4 orbits** (3,000 chars = 84.0%) are genuinely sporadic primitive classes. Genuine non-$p$-coset sporadic orbits emerge precisely when Stickelberger $\mathbb{Q}$-nullity reaches $\ge 3$ ($d = 12, 15, 21$).
- **HONEST REFUTATION — Subgroup-Pullback Exhaustion (`HC-042`):** Refuted decisively: pullbacks ($\gcd(\alpha, d) > 1$) cover only 1/7 orbits on $X_4^{12}$ and **0/2 orbits on $X_4^{15}$** and **0/3 orbits on $X_4^{21}$** (prime factors 3, 5, 7 carry zero indecomposables by Shioda's Prime-Degree Theorem).
- **SURPRISING TWIST — 100% Genuine Sporadic Saturation on $X_4^{21}$ (`HC-044`):** On $X_4^{15}$, 1 orbit (`[1,4,7,10,10,13]`, 720 chars) is a 5-coset block while `[1,2,7,11,12,12]` (1,440 chars = 66.7%) is genuinely sporadic; on $X_4^{21}$, **all 3 orbits (8,640/8,640 classes = 100.0%)** — including `[1,4,10,13,16,19]` — are genuinely sporadic!
- **Hassett Special Cubic Fourfolds $\mathcal{C}_d$ (`HC-046`, `HC-047`, `HC-050`):** Constructed the exact $22 \times 22$ integer Gram matrix for $H^4_{\text{prim}}(X_4^3, \mathbb{Z}) \cong E_8^{\oplus 2} \oplus U^{\oplus 2} \oplus A_2$ (even, signature $(20, 2)$, $\det = 3 = \det(A_2)$, inside unimodular signature-$(21, 2)$ $H^4(X_4^3, \mathbb{Z})$). Enumerated all **31 Hassett special discriminants** $d \in (6, 100]$ ($d \equiv 0, 2 \pmod 6$), separating the **9 Hassett untwisted-K3 admissible** values (`14, 26, 38, 42, 62, 74, 78, 86, 98`) from **22 non-untwisted-K3** values, and realized explicit rank-2 lattices $K_d = \langle h^2, T \rangle$ for every $d \le 50$.
- **HONEST REFUTATION — Universal Untwisted-K3 Association (`HC-048`):** Refuted cleanly: **22 of 31 (71.0%)** special divisors for $d \le 100$ fail Hassett's untwisted-K3 condition `(**)`, beginning immediately at $d = 8$ (cubics containing a plane, $4 \mid 8$) and $d = 12$ ($4 \mid 12$).
- **SURPRISING TWIST — Unified $\mathbb{Q}(\sqrt{-3})$ Norm Bridge & $d = 50$ (`HC-049`):** Across **31/31** special discriminants $d \le 100$, Huybrechts' twisted-K3 admissibility condition `(**')` is **IDENTICAL** to Wave 4's norm condition $d/2 \in N(\mathbb{Q}(\sqrt{-3})^\times)$! This unifies Wave 4 and Wave 5 via the same norm group, isolating **$d = 50 = 2 \cdot 5^2$** as the smallest discriminant with $4 \nmid d, 9 \nmid d$ that is twisted-K3 admissible ($25 \in N$) yet fails untwisted-K3 admissibility (`5 | 50`), separating twisted-only `{8, 18, 24, 32, 50, 54, 56, 72, 96}` from strictly non-K3 `{12, 20, 30, 36, 44, 48, 60, 66, 68, 80, 84, 90, 92}`.

---

## 3. Wave 6 (`HC-051`..`HC-060`) — Hyper-Kähler $\mathrm{Kum}^n$, Griffiths Group (`C2-F4`) & 4D Hodge Star Instanton Bridge (`C2-F5`)

- **Hyper-Kähler $\mathrm{Kum}^n$ vs. $K3^{[n]}$ (`HC-051`) & SURPRISING TWIST (`HC-052`):** Audited $b_2$, BBF lattices, Fujiki constants, and Salamon's identity ($\chi^2 + 4\chi^1 = 22 \chi^0 = 66$) across $n = 2 \dots 6$. Exposed a dramatic structural gap explaining Dec 2, 2026 `arXiv:2612.01140`: on $K3^{[2]}$, the Verbitsky subalgebra $\operatorname{Sym}^2 H^2$ has dimension $\binom{24}{2} = 276 = b_4$ (**100% saturation, 0 gap**), whereas on $\mathrm{Kum}^2$, $\dim \operatorname{Sym}^2 H^2 = \binom{8}{2} = 28 \ll 108 = b_4$ — exposing an **80-dimensional (74.1%) non-Verbitsky Weil-type complement**!
- **HONEST REFUTATION — Homological = Algebraic Equivalence (`HC-053`):** On the genus-3 Jacobian $J(C)$, $(-1)^*$ acts as $+I_{15}$ on $H^4(J(C), \mathbb{Z})$, forcing the Ceresa cycle $[C] - [C^-] = 0$ identically in homology; yet our Riemann-positive non-hyperelliptic period matrix $\tau_{\text{gen}}$ has all 36 even theta constants strictly nonzero ($\min |\theta| = 0.1342$), placing it off the hyperelliptic locus where Ceresa's theorem yields a non-trivial class in $\mathrm{Griff}^2(J(C)) \otimes \mathbb{Q}$ inside the 7-dim primitive intermediate Jacobian $J^2_{\text{prim}}(J(C))$.
- **Mumford–Tate Hierarchy & 4D Hodge Star Instanton Bridge (`HC-054`, `HC-055`, `HC-056`, `HC-057`, `HC-058`):** Confirmed strict inverse monotonicity $\dim \mathrm{MT}(A) = [37, 17, 5, 2]$ vs. $\dim \mathrm{Hdg}^2(A) = [1, 3, 6, 36]$ (`arXiv:2602.19835`). Verified 4D exterior algebra anti-symmetry, nilpotence, $\star^2 = +I_6$ on $\Lambda^2$ ($\dim 6 = 3_+ \oplus 3_-$), $\star^2 = -I_4$ on $\Lambda^1, \Lambda^3$, and exact Yang–Mills Bogomol'nyi bound $4\|F\|^2 = \|F + \star F\|^2 + \|F - \star F\|^2$ saturated iff $F = \pm \star F$, matching all **21 new constructive Lean 4.14.0 theorems** in [`lean/HodgeLab/ExteriorHodgeStar.lean`](../../lean/HodgeLab/ExteriorHodgeStar.lean).
- **CoE Audit & Campaign 3 Frontier Queue (`HC-059`, `HC-060`):** 4/4 ScientistOne CoE checks passed across all Campaign 2 experiments (0 NaNs, 0 schema errors, 0 unknown citations, 7/7 oracle modules aligned); Top-5 Elo-ranked Campaign 3 frontier queue recorded in [`data/campaign_2/wave_6.json`](../../data/campaign_2/wave_6.json).

---

## 4. Constructive Lean 4.14.0 Formalization Summary (`ExteriorHodgeStar.lean` — 21 New Theorems)

All **46 audited theorems** (`25` Campaign 1 + `21` Campaign 2 in [`lean/HodgeLab/Audit.lean`](../../lean/HodgeLab/Audit.lean)) compile under Lean `4.14.0` with `autoImplicit := false`, `relaxedAutoImplicit := false`, **zero `sorry`**, **zero `admit`**, **zero `native_decide`**, **zero custom `axiom`**, and **zero `Classical.choice`**:
1. **4D Exterior Algebra (4 theorems):** `hc2_wedge11_antisymm`, `hc2_wedge11_nilpotent`, `hc2_wedge11_add_left`, `hc2_wedge11_add_right`.
2. **4D Hodge Star & Yang–Mills Instanton Decomposition (12 theorems):** `hc2_star2_invol` ($\star^2 = +1$), `hc2_star2_add`, `hc2_star2_neg`, `hc2_star2_isometry`, `hc2_star2_normSq`, `hc2_selfDual_eigen`, `hc2_antiSelfDual_eigen`, `hc2_selfDual_decomp` ($2\omega = (\omega + \star\omega) + (\omega - \star\omega)$), `hc2_selfDual_orth_antiSelfDual` ($\langle \omega + \star\omega, \omega - \star\omega \rangle = 0$), `hc2_yang_mills_bogomolnyi_identity`, `hc2_star1_sq_neg` ($\star^2 = -1$ on $\Lambda^1$), `hc2_star3_sq_neg` ($\star^2 = -1$ on $\Lambda^3$).
3. **Hassett Cubic Fourfold Arithmetic (3 theorems):** `hc2_hassett_disc_mod6` ($d \equiv 0, 2 \pmod 6$ from Wu parity), `hc2_hassett_admissible_witnesses` ($d = 14, 26, 38, 42$ vs. $d = 8, 50$), `hc2_cubic_fourfold_lattice_invariants` ($b_4 = 23$, sig $(21, 2)$, $\det(A_2) = 3$).
4. **Non-Split Weil Norm Obstruction over $\mathbb{Q}(\sqrt{-3})$ (2 theorems):** `hc2_nonsplit_norm_zsqrt3` ($\forall x, y \in \mathbb{Z}, x^2 + 3y^2 \ne 2$) and `hc2_nonsplit_descent_qsqrt3` ($\forall x, y, z \in \mathbb{Z}, x^2 + 3y^2 = 2z^2 \implies 3 \mid x \land 3 \mid z$).
