# `hodge-lab` — Hodge Conjecture Research OS

An evidence-grounded, falsifiable computational and formal-verification laboratory for the **Hodge Conjecture** (Clay Millennium Prize Problem), built on the 6-stage **Blindspot → Elo Tournament → Verification Oracle → Keep-or-Revert → Bilevel Meta-Review → Chain-of-Evidence** protocol with constructive **Lean 4.14.0** proofs.

## Campaign 1 Highlights (`HC-001` .. `HC-030`)

Executed deterministically in ~3.1s via `.venv/bin/python scripts/run_campaign1_hodge.py`:

| Metric | Value |
| :--- | :--- |
| Total Experiments | **30** (`HC-001`..`HC-030`, Waves 1–3) |
| Verdicts | **22 confirmed**, **4 surprising_twist**, **4 refuted** |
| Constructive Lean 4.14.0 Theorems | **25** (ZERO `sorry`, ZERO `native_decide`, ZERO custom `axiom`, ZERO `Classical.choice`) |
| Gatekeeper (`scripts/agent_gate.py`) | **4/4 PASS** (Lean TCB + `lake build` + `#print axioms`, `pytest`, `wiki_lint.py`, `raw/` immutability) |

### Four Structural Walls Exposed by Honest Falsification
1. **Integral Torsion Wall (`HC-007`, REFUTED):** Exact integer Smith Normal Form exposes $H_1(\mathbb{R}P^2, \mathbb{Z}) = \mathbb{Z}/2\mathbb{Z}$ and $M(\mathbb{Z}/p\mathbb{Z}, 1)$ torsion that vanishes in $\ker \Delta_1 = H^1(-, \mathbb{Q}) = 0$, modeling Atiyah–Hirzebruch's (1962) refutation of the Integral Hodge Conjecture.
2. **Composite-Degree Stickelberger Wall (`HC-013`, REFUTED; `HC-015`, TWIST):** While prime-degree Fermat fourfolds $X_4^p$ ($p=3,5,7,11,13$) are 100% standard (zero indecomposables) and $X_4^9$ is inductively rescued via $X_0^9 \times X_2^9$, composite degrees $d \in \{6, 8, 10, 12, 15, 21\}$ generate genuine indecomposable sporadic Hodge orbits (up to 8,640 characters / 3 Galois orbits on $X_4^{21}$).
3. **Voisin's Kähler vs. Projective Wall (`HC-022`, REFUTED):** Explicit generic non-projective Kähler 2-torus has $h^{1,1}=4$ yet $\mathrm{NS}(T) = 0$ (zero algebraic curves!), and an indefinite-signature torus fails Riemann positivity.
4. **Exceptional Weil Class Wall (`HC-024`, REFUTED; `HC-025`, TWIST; `HC-026`, OPEN FRONTIER):** Generic polarized Weil abelian fourfolds ($g=4$) over $\mathbb{Q}(i)$ and **non-split** $\mathbb{Q}(\sqrt{-3})$ (discriminant $2$) have $\dim \operatorname{Sym}^2 \mathrm{NS} = 1 < 3 = \dim \mathrm{Hdg}^2$, exposing 2 linearly independent primitive Weil classes outside the divisor ring.

## Quickstart

```bash
# Run all 30 deterministic Campaign 1 experiments
.venv/bin/python scripts/run_campaign1_hodge.py

# Run full test suite
.venv/bin/pytest -v

# Run deterministic LLM Wiki linter
.venv/bin/python scripts/wiki_lint.py

# Run mandatory 4/4 Multi-Agent Safety Gatekeeper (incl. Lean 4.14.0 build + axiom audit)
PATH="$HOME/.elan/bin:$PATH" .venv/bin/python scripts/agent_gate.py
```

## Cross-Millennium Bridges
- **`pnp-lab`:** Discrete Hodge Laplacian spectral gaps bridge to `pnp:c5-geom-spectral`; Griffiths Jacobian ring Hilbert series and exterior-algebra subspaces bridge to `pnp:vp-vs-vnp` and `pnp:c5-geom-polytope`.
- **`yang-mills-lab`:** Discrete Hodge–de Rham Laplacian $\Delta = d d^* + d^* d$ and self-dual 2-forms bridge directly to Yang–Mills curvature instantons and lattice mass gaps (`yang-mills:ym-instanton-hodge`).
