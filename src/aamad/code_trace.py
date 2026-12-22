"""Code-vs-spec check: link code and tests to the records they implement.

Code cites records with a marker, so plain mentions of an ID never count:

* a comment or docstring line ``aamad: AC-001, AC-002`` (any comment syntax:
  ``# aamad: …``, ``// aamad: …``, ``/* aamad: … */``, or a docstring line);
* an OpenAPI operation key ``x-aamad-trace: [US-004]``.

Files under tests (``tests/``, ``test_*.py``, ``*.test.ts``, ``*.spec.js`` …)
are tests; everything else is code. ``project-context/``, the framework's IDE
folders, markdown, and dependency or build folders are not scanned.

Gaps (each runs only when its citations exist, so a project that has not
started citing code sees none):

* code or a test cites an ID that is not defined in ``project-context/``, or
  one whose status is retired (spec drift);
* once any test cites a record, an acceptance criterion that no test cites;
* once any code or test cites a record, a requirement that nothing cites,
  directly or through the stories and criteria below it.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .trace import ID_RE, CodeRef, Issue, TraceGraph, _sort_key, prefix_of, reachable

MARKER_RE = re.compile(r"(?:\bx-aamad-trace|(?<![\w-])aamad)\s*:\s*(.*)$")

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", "__pycache__",
    "dist", "build", "target", ".next", ".nuxt", "coverage", ".tox", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", "vendor",
    # framework and spec folders: these describe the work, they do not implement it
    "project-context", ".cursor", ".claude", ".kiro", "reference",
}
SKIP_SUFFIXES = {".md", ".mdc", ".markdown", ".lock", ".map", ".min.js", ".svg", ".png", ".jpg",
                 ".jpeg", ".gif", ".pdf", ".zip", ".gz", ".ico", ".woff", ".woff2", ".ttf"}
MAX_BYTES = 1_000_000

_TEST_RE = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs)/|(^|/)test_[^/]+$|_test\.[^/]+$|\.(test|spec)\.[^/]+$"
)


def is_test_path(rel_path: str) -> bool:
    return bool(_TEST_RE.search(rel_path))


def _candidate_files(root: Path) -> list[str]:
    """Tracked and untracked-but-not-ignored files when root is a git work tree; else a walk."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
            capture_output=True, check=True, timeout=30,
        ).stdout.decode("utf-8", "replace")
        # ls-files lists paths relative to root, limited to root's subtree.
        return sorted(f for f in out.split("\0") if f)
    except (OSError, subprocess.SubprocessError):
        pass
    files = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]) or not path.is_file():
            continue
        files.append(rel.as_posix())
    return sorted(files)


def _skip(rel_path: str) -> bool:
    parts = rel_path.split("/")
    if any(p in SKIP_DIRS for p in parts[:-1]):
        return True
    if parts[:2] == [".github", "agents"] or parts[:2] == [".github", "prompts"]:
        return True
    name = parts[-1].lower()
    return any(name.endswith(s) for s in SKIP_SUFFIXES)


def scan_code(root: Path) -> list[CodeRef]:
    """Every marker line under root, outside the spec and framework folders."""
    refs: list[CodeRef] = []
    for rel_path in _candidate_files(root):
        if _skip(rel_path):
            continue
        path = root / rel_path
        try:
            if path.stat().st_size > MAX_BYTES:
                continue
            data = path.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:4096]:
            continue
        text = data.decode("utf-8", "replace")
        kind = "test" if is_test_path(rel_path) else "code"
        for line_no, line in enumerate(text.splitlines(), start=1):
            match = MARKER_RE.search(line)
            if not match:
                continue
            ids = list(dict.fromkeys(ID_RE.findall(match.group(1))))
            if ids:
                refs.append(CodeRef(rel_path, line_no, ids, kind))
    return refs


def attach_code(graph: TraceGraph, root: Path) -> TraceGraph:
    graph.code_refs = scan_code(root)
    return graph


# --------------------------------------------------------------------------- queries


def refs_for(graph: TraceGraph, node_id: str) -> list[dict]:
    """Code and tests that cite node_id or anything that cites it (downstream)."""
    scope = {node_id} | reachable(graph, node_id, "down")
    out = []
    for ref in graph.code_refs:
        hit = sorted((i for i in ref.ids if i in scope), key=_sort_key)
        if hit:
            out.append({"file": ref.file, "line": ref.line, "kind": ref.kind, "cites": hit})
    return out


def format_refs(rows: list[dict], title: str) -> str:
    lines = [title]
    if not rows:
        lines.append("  (nothing)")
    for row in rows:
        lines.append(f"  [{row['kind']}] {row['file']}:{row['line']}  {', '.join(row['cites'])}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- gaps


def code_gaps(graph: TraceGraph) -> list[Issue]:
    """Breaks between the spec in project-context/ and the code and tests that cite it."""
    issues: list[Issue] = []
    refs = graph.code_refs
    if not refs:
        return issues

    where: dict[str, list[str]] = {}
    for ref in refs:
        for i in ref.ids:
            where.setdefault(i, []).append(f"{ref.file}:{ref.line}")
    for i in sorted(where, key=_sort_key):
        places = ", ".join(where[i][:3]) + (" …" if len(where[i]) > 3 else "")
        node = graph.nodes.get(i)
        if node is None:
            issues.append(Issue("warning", i, f"cited in code at {places} but not defined in project-context/"))
        elif node.status.lower() == "retired":
            issues.append(Issue("warning", i, f"retired but still cited in code at {places}"))

    tested = {i for ref in refs if ref.kind == "test" for i in ref.ids}
    if tested:
        for ac in sorted((i for i in graph.nodes if prefix_of(i) == "AC"), key=_sort_key):
            if ac not in tested and graph.nodes[ac].status.lower() != "retired":
                issues.append(Issue("warning", ac, "acceptance criterion has no test citing it"))

    cited = set(where)
    for fr in sorted((i for i in graph.nodes if prefix_of(i) == "FR"), key=_sort_key):
        below = {fr} | reachable(graph, fr, "down")
        if not below & cited:
            issues.append(
                Issue("warning", fr, "requirement has no code or test citing it, its stories, or its criteria")
            )
    return issues


def format_code_summary(graph: TraceGraph) -> str:
    refs = graph.code_refs
    if not refs:
        return "0 code citations (add `aamad: AC-001` comments to link code and tests)"
    tests = sum(1 for r in refs if r.kind == "test")
    files = len({r.file for r in refs})
    return f"{len(refs)} code citations in {files} file(s), {tests} in tests"


# --------------------------------------------------------------------------- coverage


def coverage(graph: TraceGraph) -> dict:
    """Per requirement: its stories, its criteria and how many are tested, and the code citing it.

    A criterion belongs to a requirement when it sits anywhere below it in the
    thread (it verifies the FR- directly, or it cites a story that implements
    it). A criterion is tested when a test cites it with an ``aamad:`` marker.
    Code counts when it cites the requirement or anything below it.
    """
    tested_ids = {i for ref in graph.code_refs if ref.kind == "test" for i in ref.ids}
    rows = []
    for fr in sorted((i for i in graph.nodes if prefix_of(i) == "FR"), key=_sort_key):
        below = reachable(graph, fr, "down")
        stories = sorted((i for i in below if prefix_of(i) == "US"), key=_sort_key)
        criteria = sorted((i for i in below if prefix_of(i) == "AC"), key=_sort_key)
        live = [i for i in criteria if graph.nodes.get(i) is None or graph.nodes[i].status.lower() != "retired"]
        tested = [i for i in live if i in tested_ids]
        refs = refs_for(graph, fr)
        code_files = sorted({r["file"] for r in refs if r["kind"] == "code"})
        test_files = sorted({r["file"] for r in refs if r["kind"] == "test"})
        if not live:
            status = "no criteria"
        elif len(tested) == len(live) and code_files:
            status = "covered"
        elif tested or code_files:
            status = "partial"
        else:
            status = "not started"
        node = graph.nodes[fr]
        rows.append({
            "id": fr,
            "label": node.label,
            "status": status,
            "stories": stories,
            "criteria": live,
            "tested": tested,
            "untested": [i for i in live if i not in tested_ids],
            "code_files": code_files,
            "test_files": test_files,
        })
    totals = {
        "requirements": len(rows),
        "covered": sum(1 for r in rows if r["status"] == "covered"),
        "with_code": sum(1 for r in rows if r["code_files"]),
        "criteria": sum(len(r["criteria"]) for r in rows),
        "criteria_tested": sum(len(r["tested"]) for r in rows),
    }
    return {"requirements": rows, "totals": totals}


def format_coverage(result: dict, verbose: bool = False) -> str:
    rows = result["requirements"]
    if not rows:
        return "No requirements (FR-) in project-context/."
    width = max(len(r["id"]) for r in rows)
    lines = []
    for r in rows:
        label = r["label"] if len(r["label"]) <= 40 else r["label"][:39] + "…"
        lines.append(
            f"{r['id']:<{width}}  {r['status']:<11}  "
            f"stories {len(r['stories'])}  "
            f"criteria tested {len(r['tested'])}/{len(r['criteria'])}  "
            f"code files {len(r['code_files'])}  test files {len(r['test_files'])}  {label}"
        )
        if verbose:
            if r["untested"]:
                lines.append(f"{'':<{width}}    untested: {', '.join(r['untested'])}")
            for f in r["code_files"]:
                lines.append(f"{'':<{width}}    code: {f}")
            for f in r["test_files"]:
                lines.append(f"{'':<{width}}    test: {f}")
    t = result["totals"]
    lines.append("")
    lines.append(
        f"{t['covered']}/{t['requirements']} requirements covered, {t['with_code']} with code, "
        f"{t['criteria_tested']}/{t['criteria']} criteria tested"
    )
    return "\n".join(lines)
