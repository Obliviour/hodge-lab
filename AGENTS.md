# AGENTS.md — Hodge Conjecture Research Lab (`hodge-lab`)

> **Keep this file concise (< 120 lines).** Detailed investigation protocol lives in [`agents/AGENTIC_INVESTIGATION_PLAYBOOK.md`](agents/AGENTIC_INVESTIGATION_PLAYBOOK.md).

## 1. Mission & Conceptual Hierarchy
- **Main Area:** **The Hodge Conjecture** — mapping the boundary between topological/analytic $(p,p)$-Hodge classes $\mathrm{Hdg}^p(X) = H^{p,p}(X) \cap H^{2p}(X, \mathbb{Q})$ and rational linear combinations of algebraic cycle classes on smooth projective complex varieties $X$.
- **Core Tracks:** (1) Hodge Diamonds, Griffiths Jacobian Rings & Lefschetz Hyperplane/Hard Lefschetz; (2) Discrete Hodge–de Rham Laplacians & Integral vs. Rational Torsion Obstructions (Atiyah–Hirzebruch); (3) Fermat Hypersurface Shioda Character Sums & Composite-Degree Sporadic Hodge Classes; (4) Abelian Fourfolds, Exceptional Weil Classes & Voisin's Kähler vs. Projective Barrier; (5) Constructive Lean 4.14.0 Verification.
- **Working Style:** Exact arithmetic oracles (Griffiths rings, Smith Normal Form, Shioda character sums, Riemann period matrices), honest falsification (recording `refuted` and `surprising_twist` verdicts), and zero-axiom constructive Lean 4 proofs.

## 2. Session-Start Protocol (Do This First)
1. Read [`wiki/index.md`](wiki/index.md), [`wiki/graph/knowledge_graph.yaml`](wiki/graph/knowledge_graph.yaml), and the tail of [`wiki/log.md`](wiki/log.md).
2. Read [`wiki/research/hypothesis_ledger.yaml`](wiki/research/hypothesis_ledger.yaml) to inspect tested vs. open frontiers.
3. Never assume prior claims are uncontested — check `verdict` and `status` fields first.

## 3. Repository Map & Write Boundaries
| Path | Purpose | Mutability Rule |
| :--- | :--- | :--- |
| `raw/` | Append-only primary literature manifest | **APPEND-ONLY.** Never edit or remove existing source entries. |
| `src/hodge_lab/` | Exact Python/NumPy mathematical oracles | **Guarded.** Must preserve exact algebraic invariants & pass all tests. |
| `tests/` | Automated `pytest` oracle & campaign regression suite | **Additive.** Never weaken or delete existing assertions. |
| `scripts/` | Campaign runners, deterministic wiki linter & gatekeeper | Reproducible, deterministic, zero fabricated outputs. |
| `data/` | Machine-generated campaign JSON outputs | Regenerate via `scripts/run_campaign1_hodge.py`; never hand-edit metrics. |
| `lean/` | Constructive Lean 4.14.0 proofs (`lean/HodgeLab/`) | **Zero `sorry`, `admit`, `native_decide`, custom `axiom`, or `Classical.choice`.** |
| `wiki/` | 3-Layer LLM Wiki + Knowledge Graph + Hypothesis Ledger | Must pass `scripts/wiki_lint.py` with `errors=0` and append to `wiki/log.md`. |

## 4. Essential Commands
```bash
# Run Campaign 1 (30 deterministic experiments: HC-001..HC-030)
.venv/bin/python scripts/run_campaign1_hodge.py

# Run full pytest suite
.venv/bin/pytest -v

# Run deterministic LLM Wiki linter
.venv/bin/python scripts/wiki_lint.py

# MANDATORY PRE-HANDOFF GATE (must exit 0 before finishing any task)
PATH="$HOME/.elan/bin:$PATH" .venv/bin/python scripts/agent_gate.py
```

## 5. Seven Non-Negotiable Invariants
1. **Exact Oracle Truth Check:** Every Hodge diamond, SNF torsion group, Shioda character sum, and Riemann bilinear relation must be computed exactly (no approximations masquerading as proofs).
2. **Cross-Oracle Parity:** Griffiths Jacobian ring counts and Shioda character counts must agree 100% on all tested Fermat hypersurfaces; discrete Laplacian kernels must equal rational Betti numbers.
3. **Immutable Raw Layer:** Agents never rewrite or delete entries in `raw/sources_manifest.yaml`.
4. **Zero Broken Wiki Links / Orphans:** `scripts/wiki_lint.py` must pass with `errors=0`.
5. **Strict Constructive Lean 4 TCB Hygiene:** Zero `sorry`, `admit`, `native_decide`, custom `axiom`, `unsafe`, `@[implemented_by]`, `@[extern]`, or `Classical.choice` in `lean/HodgeLab/`, with `autoImplicit := false`.
6. **Honest Metrics Only:** Never fabricate numbers or force `confirmed` when a naive conjecture fails (`refuted` and `surprising_twist` are first-class scientific outcomes).
7. **Gatekeeper Pass Required:** Run `scripts/agent_gate.py` at the end of every session and achieve 4/4 PASS before handoff or push.
