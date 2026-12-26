#!/usr/bin/env python3
"""Deterministic LLM Wiki Linter for `hodge-lab` (Layer 3 Hygiene Gate).

Validates deterministically in Python:
  1. YAML frontmatter on all content pages in `wiki/`
  2. Zero broken relative markdown links & zero orphan pages
  3. Full catalog coverage in `wiki/index.md`
  4. Valid dated headers in `wiki/log.md`
  5. Integrity of `wiki/graph/knowledge_graph.yaml` (nodes, edges, paths, '?' questions)
  6. Integrity of `wiki/research/hypothesis_ledger.yaml` & `raw/sources_manifest.yaml`

Exit code 0 = PASS, 1 = FAIL.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
WIKI_DIR = REPO_ROOT / "wiki"
RAW_MANIFEST = REPO_ROOT / "raw" / "sources_manifest.yaml"

META_FILES = {"index.md", "log.md", "SCHEMA.md"}
REQUIRED_FRONTMATTER = {"id", "title", "category", "area", "status", "created", "updated", "sources"}
VALID_CATEGORIES = {"overview", "case-study", "research", "decision"}
VALID_STATUSES = {"active", "draft", "superseded", "disputed"}
VALID_VERDICTS = {"confirmed", "surprising_twist", "refuted"}

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
LOG_HEADER_RE = re.compile(r"^## \[\d{4}-\d{2}-\d{2}\] (ingest|query|lint|benchmark|decision) \| .+$")


def parse_frontmatter(text: str) -> Tuple[Dict | None, str]:
    if not text.startswith("---\n"):
        return None, text
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return None, text
    try:
        data = yaml.safe_load(parts[0][4:])
    except yaml.YAMLError:
        return None, text
    if not isinstance(data, dict):
        return None, text
    return data, parts[1]


def load_known_sources() -> Set[str]:
    if not RAW_MANIFEST.exists():
        return set()
    data = yaml.safe_load(RAW_MANIFEST.read_text(encoding="utf-8")) or {}
    return {item["id"] for item in data.get("sources", []) if isinstance(item, dict) and "id" in item}


def lint_wiki() -> Tuple[bool, List[str], Dict[str, int]]:
    errors: List[str] = []
    known_sources = load_known_sources()
    if not known_sources:
        errors.append("raw/sources_manifest.yaml is missing or lists zero sources")

    if not WIKI_DIR.exists():
        return False, ["wiki/ directory does not exist"], {}

    md_files = sorted(WIKI_DIR.rglob("*.md"))
    content_pages = [p for p in md_files if p.name not in META_FILES]

    index_path = WIKI_DIR / "index.md"
    log_path = WIKI_DIR / "log.md"
    if not index_path.exists():
        errors.append("Missing required navigation file: wiki/index.md")
    if not log_path.exists():
        errors.append("Missing required episodic log: wiki/log.md")

    seen_ids: Dict[str, Path] = {}
    inbound_counts: Dict[Path, int] = {p.resolve(): 0 for p in content_pages}
    total_links = 0

    for md in md_files:
        text = md.read_text(encoding="utf-8")
        rel = md.relative_to(REPO_ROOT)

        if md.name not in META_FILES:
            fm, body = parse_frontmatter(text)
            if fm is None:
                errors.append(f"{rel}: missing or invalid YAML frontmatter")
                body = text
            else:
                missing = REQUIRED_FRONTMATTER - set(fm.keys())
                if missing:
                    errors.append(f"{rel}: missing frontmatter keys: {sorted(missing)}")
                page_id = fm.get("id")
                if page_id:
                    if page_id in seen_ids:
                        errors.append(f"{rel}: duplicate page id '{page_id}'")
                    seen_ids[page_id] = rel
                cat = fm.get("category")
                if cat and cat not in VALID_CATEGORIES:
                    errors.append(f"{rel}: invalid category '{cat}'")
                status = fm.get("status")
                if status and status not in VALID_STATUSES:
                    errors.append(f"{rel}: invalid status '{status}'")
                sources = fm.get("sources") or []
                if not isinstance(sources, list) or len(sources) == 0:
                    errors.append(f"{rel}: 'sources' must be a non-empty list")
                else:
                    for src in sources:
                        if known_sources and src not in known_sources:
                            errors.append(f"{rel}: unknown source id '{src}' not in raw/sources_manifest.yaml")
        else:
            body = text

        body_no_code = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
        body_no_code = re.sub(r"`[^`]+`", "", body_no_code)
        for match in LINK_RE.finditer(body_no_code):
            raw_target = match.group(1).strip()
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_no_anchor = raw_target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            resolved = (md.parent / target_no_anchor).resolve()
            total_links += 1
            if not resolved.exists():
                errors.append(f"{rel}: broken relative link -> '{raw_target}'")
            elif resolved in inbound_counts and resolved != md.resolve():
                inbound_counts[resolved] += 1

    if index_path.exists():
        index_text = index_path.read_text(encoding="utf-8")
        index_targets: Set[Path] = set()
        for match in LINK_RE.finditer(index_text):
            t = match.group(1).strip().split("#", 1)[0]
            if t and not t.startswith(("http://", "https://", "mailto:")):
                index_targets.add((index_path.parent / t).resolve())
        for page in content_pages:
            if page.resolve() not in index_targets:
                errors.append(f"wiki/index.md: missing catalog entry for {page.relative_to(WIKI_DIR)}")

    for page, count in inbound_counts.items():
        if count == 0:
            errors.append(f"{page.relative_to(REPO_ROOT)}: orphan page (0 inbound links)")

    log_entries = 0
    if log_path.exists():
        for lineno, line in enumerate(log_path.read_text(encoding="utf-8").splitlines(), start=1):
            if line.startswith("## "):
                log_entries += 1
                if not LOG_HEADER_RE.match(line):
                    errors.append(f"wiki/log.md:{lineno}: invalid log header: {line}")
        if log_entries == 0:
            errors.append("wiki/log.md: contains zero log entries")

    # Knowledge graph check
    graph_path = WIKI_DIR / "graph" / "knowledge_graph.yaml"
    graph_nodes_count = 0
    graph_edges_count = 0
    if graph_path.exists():
        gdata = yaml.safe_load(graph_path.read_text(encoding="utf-8")) or {}
        gnodes = gdata.get("nodes", [])
        gedges = gdata.get("edges", [])
        graph_nodes_count = len(gnodes)
        graph_edges_count = len(gedges)
        node_ids: Set[str] = set()
        connected_nodes: Set[str] = set()
        valid_edge_statuses = {"answered", "partial", "open"}

        for n in gnodes:
            nid = n.get("id")
            if not nid:
                errors.append("knowledge_graph.yaml: node missing 'id'")
                continue
            if nid in node_ids:
                errors.append(f"knowledge_graph.yaml: duplicate node id '{nid}'")
            node_ids.add(nid)
            for path_key in ("wiki_page", "code_ref"):
                pval = n.get(path_key)
                if pval and not (REPO_ROOT / pval).exists():
                    errors.append(f"knowledge_graph.yaml: node '{nid}' references missing {path_key} '{pval}'")

        edge_ids: Set[str] = set()
        for e in gedges:
            eid = e.get("id", "<unnamed>")
            if eid in edge_ids:
                errors.append(f"knowledge_graph.yaml: duplicate edge id '{eid}'")
            edge_ids.add(eid)
            src_id, dst_id = e.get("from"), e.get("to")
            if src_id not in node_ids:
                errors.append(f"knowledge_graph.yaml: edge '{eid}' unknown 'from' '{src_id}'")
            if dst_id not in node_ids:
                errors.append(f"knowledge_graph.yaml: edge '{eid}' unknown 'to' '{dst_id}'")
            if src_id in node_ids and dst_id in node_ids:
                connected_nodes.add(src_id)
                connected_nodes.add(dst_id)
            q = (e.get("question") or "").strip()
            if not q or not q.endswith("?"):
                errors.append(f"knowledge_graph.yaml: edge '{eid}' question must end with '?'")
            if e.get("status") not in valid_edge_statuses:
                errors.append(f"knowledge_graph.yaml: edge '{eid}' invalid status '{e.get('status')}'")

        for nid in sorted(node_ids - connected_nodes):
            errors.append(f"knowledge_graph.yaml: isolated node '{nid}' has no question edges")
    else:
        errors.append("Missing wiki/graph/knowledge_graph.yaml")

    # Hypothesis ledger check
    ledger_path = WIKI_DIR / "research" / "hypothesis_ledger.yaml"
    ledger_count = 0
    if ledger_path.exists():
        ldata = yaml.safe_load(ledger_path.read_text(encoding="utf-8")) or {}
        hyps = ldata.get("hypotheses", [])
        ledger_count = len(hyps)
        seen_h: Set[str] = set()
        for h in hyps:
            hid = h.get("id")
            if not hid:
                errors.append("hypothesis_ledger.yaml: entry missing 'id'")
                continue
            if hid in seen_h:
                errors.append(f"hypothesis_ledger.yaml: duplicate id '{hid}'")
            seen_h.add(hid)
            if h.get("verdict") not in VALID_VERDICTS:
                errors.append(f"hypothesis_ledger.yaml: invalid verdict for {hid}: {h.get('verdict')}")
            for s in h.get("sources", []):
                if known_sources and s not in known_sources:
                    errors.append(f"hypothesis_ledger.yaml: {hid} cites unknown source '{s}'")
            dref = h.get("data_ref")
            if dref and not (REPO_ROOT / dref).exists():
                errors.append(f"hypothesis_ledger.yaml: {hid} references missing data_ref '{dref}'")
    else:
        errors.append("Missing wiki/research/hypothesis_ledger.yaml")

    stats = {
        "content_pages": len(content_pages),
        "total_links_checked": total_links,
        "known_sources": len(known_sources),
        "log_entries": log_entries,
        "graph_nodes": graph_nodes_count,
        "graph_edges": graph_edges_count,
        "ledger_hypotheses": ledger_count,
        "errors": len(errors),
    }
    return len(errors) == 0, errors, stats


def main() -> int:
    ok, errors, stats = lint_wiki()
    print(
        f"[wiki_lint] pages={stats.get('content_pages', 0)} "
        f"links={stats.get('total_links_checked', 0)} "
        f"graph={stats.get('graph_nodes', 0)}n/{stats.get('graph_edges', 0)}q "
        f"ledger={stats.get('ledger_hypotheses', 0)} "
        f"sources={stats.get('known_sources', 0)} "
        f"log_entries={stats.get('log_entries', 0)} "
        f"errors={stats.get('errors', 0)}"
    )
    if not ok:
        for err in errors:
            print(f"  ERROR: {err}")
        return 1
    print("[wiki_lint] PASS — Wiki, frontmatter, links, knowledge graph, ledger, and log are healthy.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
