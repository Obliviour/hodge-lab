# Agentic Frontier Investigation Playbook (`hodge-lab`)

> **How to trigger:** Tell your coding agent *"run an agentic Hodge investigation on [topic]"*, *"execute a blindspot pass and run a 30-experiment campaign"*, or *"formalize the cleanest structural lemma in Lean 4"*.

## 1. Six-Stage Autonomous Research Protocol

`hodge-lab` applies the 6-stage evidence-grounded investigation protocol adapted to the **Hodge Conjecture**:

| Stage | Name | Concrete Execution in `hodge-lab` |
| :--- | :--- | :--- |
| **Stage 0** | **Blindspot Pass** | Audit 4 quadrants (Known Knowns: Lefschetz (1,1), prime Fermat; Known Unknowns: general Weil fourfolds, cubic/quartic fourfolds; Unknown Knowns: Stickelberger character-sum kernel; Unknown Unknowns: non-split discriminant Weil loci, integral vs. Kähler obstructions). Append primary references to `raw/sources_manifest.yaml`. |
| **Stage 1** | **Elo Tournament** | Filter candidate hypotheses on 5 criteria (`Systematic`, `General`, `Surprising`, `Oracle-Falsifiable`, `Non-Trivial`) before writing code. Demand explicit falsification conditions. |
| **Stage 2** | **Immutable Verification Oracle** | Lock deterministic Python/NumPy exact oracles (`hodge_diamond.py`, `cochain_hodge.py`, `fermat_shioda.py`, `abelian_weil.py`) and Lean 4.14.0 kernel (`autoImplicit := false`, zero `Classical.choice`). |
| **Stage 3** | **Keep-or-Revert Execution** | Execute fixed-budget, deterministic micro-experiments (`HC-001`..`HC-030`) saved to `data/campaign_1/`. Record honest `confirmed`, `surprising_twist`, and `refuted` verdicts. |
| **Stage 4** | **Bilevel Meta-Review + Lean 4** | Diagnose mechanism wins (Griffiths rings, Shioda prime decomposition, Riemann positivity) vs. structural walls (integral torsion, Kähler non-projectivity, Stickelberger composite kernel, Weil classes). Formalize the cleanest structural theorems in `lean/HodgeLab/`. |
| **Stage 5** | **Chain-of-Evidence (CoE) Audit & Gate** | Run 4-check ScientistOne CoE audit (Score Verification, Spec Compliance, Reference Verification, Method-Code Alignment), update `wiki/`, `hypothesis_ledger.yaml`, and `knowledge_graph.yaml`, and pass 4/4 `scripts/agent_gate.py`. |

## 2. Falsification Discipline

A Hodge Conjecture research lab must never collapse into tautological confirmation. Every campaign MUST test genuine structural boundaries where naive conjectures fail:
1. **Integral vs. Rational Coefficients:** Atiyah–Hirzebruch torsion obstructions refute the Integral Hodge Conjecture.
2. **Kähler vs. Projective Geometry:** Generic complex 2-tori with $\mathrm{NS}(T) = 0$ (and Voisin's Kähler counterexamples) refute naive Kähler generalizations.
3. **Inductive Decomposability vs. Sporadic Hodge Classes:** Composite-degree Fermat fourfolds ($d=6, 8, 9, 10, 12, 15, 21$) refute naive universal decomposability via the Stickelberger character-sum kernel.
4. **Divisor Generation vs. Exceptional Hodge Classes:** Generic Weil-type abelian fourfolds refute $\mathrm{Sym}^2 \mathrm{NS}(A) = \mathrm{Hdg}^2(A)$, exposing 2-dimensional exceptional Weil classes.

## 3. Cross-Millennium Bridges

- **To `pnp-lab`:** Discrete Hodge Laplacian spectral gaps & harmonic forms bridge to `pnp:c5-geom-spectral`; Griffiths Jacobian ring Hilbert series & exterior-algebra multilinear spaces bridge to `pnp:vp-vs-vnp` and `pnp:c5-geom-polytope`.
- **To `yang-mills-lab`:** Hodge–de Rham Laplacian $\Delta = d d^* + d^* d$ and self-dual/anti-self-dual 2-forms in 4 real dimensions bridge directly to Yang–Mills curvature instantons and gauge cohomology (`yang-mills:ym-instanton-hodge`).
