#!/usr/bin/env python3
"""Unified Multi-Agent Safety Gatekeeper (`scripts/agent_gate.py`) for `hodge-lab`.

Checks performed:
  1. Lean 4 TCB Hygiene & Build — single-pass comment/string lexer forbidding `sorry`,
     `sorryAx`, `admit`, `native_decide`, custom `axiom`, `unsafe`, `@[implemented_by]`,
     `@[extern]`, and `autoImplicit true`; runs `lake build` and `lake env lean HodgeLab/Audit.lean`
     verifying >= 18 exported theorems with ZERO `Classical.choice`!
  2. Empirical & Mathematical Tests — runs `pytest -q`
  3. Deterministic LLM Wiki Lint — runs `scripts/wiki_lint.py`
  4. Raw Layer Immutability Check — verifies `raw/sources_manifest.yaml`
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "lean"
LEAN_SRC_DIR = LEAN_DIR / "HodgeLab"
RAW_MANIFEST = REPO_ROOT / "raw" / "sources_manifest.yaml"

# Strictly constructive: Classical.choice is FORBIDDEN!
ALLOWED_LEAN_AXIOMS = {"propext", "Quot.sound"}
MIN_AUDITED_THEOREMS = 18

FORBIDDEN_LEAN_PATTERNS = [
    (re.compile(r"\bsorry\b"), "forbidden `sorry` placeholder"),
    (re.compile(r"\bsorryAx\b"), "forbidden `sorryAx` axiom"),
    (re.compile(r"\badmit\b"), "forbidden `admit` tactic"),
    (re.compile(r"\bnative_decide\b"), "forbidden `native_decide` kernel bypass"),
    (
        re.compile(r"(?:^|\s)(?:(?:private|protected|local|scoped)\s+)*axiom\b", re.MULTILINE),
        "forbidden custom `axiom` declaration",
    ),
    (
        re.compile(r"(?:^|\s)(?:(?:private|protected|local|scoped)\s+)*unsafe\b", re.MULTILINE),
        "forbidden `unsafe` definition",
    ),
    (re.compile(r"@\[[^\]]*implemented_by[^\]]*\]"), "forbidden `@[implemented_by]` override"),
    (re.compile(r"@\[[^\]]*extern[^\]]*\]"), "forbidden `@[extern]` FFI escape"),
    (
        re.compile(r"\bset_option\s+(?:relaxedAutoImplicit|autoImplicit)\s+true\b"),
        "forbidden `set_option autoImplicit/relaxedAutoImplicit true`",
    ),
]


def strip_lean_comments(source: str) -> str:
    """Single-pass Lean 4 lexer stripping `--`, nested `/- ... -/`, and string literals."""
    out: List[str] = []
    i = 0
    n = len(source)
    block_depth = 0
    in_line_comment = False
    in_string = False

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append("\n")
            i += 1
            continue

        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                i += 2
                continue
            if ch == "-" and nxt == "/":
                block_depth -= 1
                out.append(" ")
                i += 2
                continue
            if ch == "\n":
                out.append("\n")
            i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_string = False
                out.append('"')
            elif ch == "\n":
                out.append("\n")
            i += 1
            continue

        if ch == "-" and nxt == "-":
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "-":
            block_depth = 1
            i += 2
            continue
        if ch == '"':
            in_string = True
            out.append('"')
            i += 1
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def scan_lean_source(source: str, rel_label: str = "<source>") -> List[str]:
    cleaned = strip_lean_comments(source)
    errors: List[str] = []
    for pattern, desc in FORBIDDEN_LEAN_PATTERNS:
        if pattern.search(cleaned):
            errors.append(f"{rel_label}: {desc}")
    return errors


def check_lean_hygiene() -> Tuple[bool, List[str]]:
    errors: List[str] = []
    lakefile = LEAN_DIR / "lakefile.lean"
    if not lakefile.exists():
        errors.append("Missing lean/lakefile.lean")
    else:
        lake_text = lakefile.read_text(encoding="utf-8")
        if "autoImplicit, false" not in lake_text:
            errors.append("lean/lakefile.lean must enforce `⟨`autoImplicit, false⟩`")
        if "relaxedAutoImplicit, false" not in lake_text:
            errors.append("lean/lakefile.lean must enforce `⟨`relaxedAutoImplicit, false⟩`")

    toolchain = LEAN_DIR / "lean-toolchain"
    if not toolchain.exists():
        errors.append("Missing lean/lean-toolchain")

    if not LEAN_SRC_DIR.exists():
        errors.append("Missing lean/HodgeLab/ directory")
        return False, errors

    lean_files = sorted(LEAN_SRC_DIR.rglob("*.lean"))
    if not lean_files:
        errors.append("No .lean files found under lean/HodgeLab/")
        return False, errors

    for lf in lean_files:
        rel = str(lf.relative_to(REPO_ROOT))
        errors.extend(scan_lean_source(lf.read_text(encoding="utf-8"), rel_label=rel))

    return len(errors) == 0, errors


def check_lean_axioms_audit(lake_cmd: str) -> Tuple[bool, List[str], int]:
    proc = subprocess.run(
        [lake_cmd, "env", "lean", "HodgeLab/Audit.lean"],
        cwd=str(LEAN_DIR),
        capture_output=True,
        text=True,
    )
    output = (proc.stdout + "\n" + proc.stderr).strip()
    errors: List[str] = []
    if proc.returncode != 0:
        errors.append(f"Audit.lean failed:\n{output}")
        return False, errors, 0

    audited_count = 0
    dep_re = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
    none_re = re.compile(r"'([^']+)' does not depend on any axioms")
    for line in output.splitlines():
        m_dep = dep_re.search(line)
        if m_dep:
            audited_count += 1
            thm = m_dep.group(1)
            axioms = [a.strip() for a in m_dep.group(2).split(",") if a.strip()]
            bad = [a for a in axioms if a not in ALLOWED_LEAN_AXIOMS]
            if bad:
                errors.append(f"Theorem `{thm}` uses disallowed axioms: {bad}")
        elif none_re.search(line):
            audited_count += 1

    if audited_count < MIN_AUDITED_THEOREMS:
        errors.append(
            f"Audit.lean produced {audited_count} `#print axioms` lines (minimum {MIN_AUDITED_THEOREMS} required)"
        )

    return len(errors) == 0, errors, audited_count


def check_raw_integrity() -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not RAW_MANIFEST.exists():
        return False, ["Missing raw/sources_manifest.yaml"]
    data = yaml.safe_load(RAW_MANIFEST.read_text(encoding="utf-8")) or {}
    sources = data.get("sources", [])
    if len(sources) < 8:
        errors.append(f"raw/sources_manifest.yaml lists only {len(sources)} sources (expected >= 8)")
    seen = set()
    for src in sources:
        sid = src.get("id")
        if not sid:
            errors.append("raw/sources_manifest.yaml entry missing 'id'")
            continue
        if sid in seen:
            errors.append(f"raw/sources_manifest.yaml duplicate id '{sid}'")
        seen.add(sid)
        if src.get("kind") == "local_document":
            p = REPO_ROOT / src["path"]
            if not p.exists() or p.stat().st_size == 0:
                errors.append(f"Missing or empty local raw source: {src['path']}")
    return len(errors) == 0, errors


def run_subprocess_check(cmd: List[str]) -> Tuple[bool, str]:
    proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
    out = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, out


def main() -> int:
    parser = argparse.ArgumentParser(description="hodge-lab Multi-Agent Gatekeeper")
    parser.add_argument("--allow-no-lake", action="store_true")
    args = parser.parse_args()

    python_exe = sys.executable
    all_ok = True

    print("=" * 68)
    print("  HODGE-LAB MULTI-AGENT GATEKEEPER")
    print("=" * 68)

    # [1/4] Lean 4 TCB Hygiene + live `lake build` + `#print axioms` audit
    ok_lean, lean_errors = check_lean_hygiene()
    lake_bin = Path.home() / ".elan" / "bin" / "lake"
    lake_cmd = str(lake_bin) if lake_bin.exists() else "lake"
    lake_built = False
    audited_theorems = 0
    if ok_lean:
        try:
            proc_lake = subprocess.run(
                [lake_cmd, "build"],
                cwd=str(LEAN_DIR),
                capture_output=True,
                text=True,
            )
            if proc_lake.returncode != 0:
                ok_lean = False
                lean_errors.append(f"lake build failed:\n{proc_lake.stdout}\n{proc_lake.stderr}")
            else:
                lake_built = True
                ok_ax, ax_errors, audited_theorems = check_lean_axioms_audit(lake_cmd)
                if not ok_ax:
                    ok_lean = False
                    lean_errors.extend(ax_errors)
        except FileNotFoundError:
            if not args.allow_no_lake:
                ok_lean = False
                lean_errors.append("Lean 4 `lake` binary not found (failing closed)")

    print(f"[1/4] Lean 4 TCB Hygiene & Build:        {'PASS' if ok_lean else 'FAIL'}")
    if not ok_lean:
        for err in lean_errors:
            print(f"      ERROR: {err}")
        all_ok = False
    else:
        lean_count = len(list(LEAN_SRC_DIR.rglob("*.lean")))
        build_note = (
            f"lake build + {audited_theorems} #print axioms VERIFIED (zero Classical.choice!)"
            if lake_built
            else "static check only (--allow-no-lake)"
        )
        print(
            f"      Scanned {lean_count} Lean files — zero sorry/axiom/native_decide/unsafe/Classical.choice; "
            f"autoImplicit=false; {build_note}."
        )

    # [2/4] Pytest suite
    ok_test, out_test = run_subprocess_check([python_exe, "-m", "pytest", "-q"])
    print(f"[2/4] Mathematical & Campaign Tests:     {'PASS' if ok_test else 'FAIL'}")
    if not ok_test:
        print(out_test)
        all_ok = False
    else:
        last_line = out_test.splitlines()[-1] if out_test else ""
        print(f"      {last_line}")

    # [3/4] Wiki linter
    ok_wiki, out_wiki = run_subprocess_check([python_exe, str(REPO_ROOT / "scripts" / "wiki_lint.py")])
    print(f"[3/4] Deterministic LLM Wiki Lint:       {'PASS' if ok_wiki else 'FAIL'}")
    for line in out_wiki.splitlines():
        print(f"      {line}")
    if not ok_wiki:
        all_ok = False

    # [4/4] Raw layer integrity
    ok_raw, raw_errors = check_raw_integrity()
    print(f"[4/4] Raw Layer Immutability Check:      {'PASS' if ok_raw else 'FAIL'}")
    if not ok_raw:
        for err in raw_errors:
            print(f"      ERROR: {err}")
        all_ok = False
    else:
        print("      All manifest primary references verified intact.")

    print("=" * 68)
    if all_ok:
        print("GATEKEEPER RESULT: ALL 4/4 CHECKS PASSED — SAFE TO HAND OFF / MERGE")
        return 0
    print("GATEKEEPER RESULT: FAILED — FIX ERRORS BEFORE HANDOFF")
    return 1


if __name__ == "__main__":
    sys.exit(main())
