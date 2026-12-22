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
            if ac not in tested:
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
