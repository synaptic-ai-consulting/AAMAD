"""Golden-thread trace graph built from project-context markdown.

Markdown stays the source of truth. Each record cites its direct parent; this
module reads those citations into a graph and derives the rest of the thread.

Parsing rules
-------------
* A table whose first header cell is ``ID`` defines one record per row: the
  ID in the first cell. Every other known ID in the row is an edge from that
  record, labelled with the column header it sits under.
* A table whose first header cell is a bare prefix (``FR-``) annotates a
  record defined elsewhere: its rows add edges but do not define the record.
* A file named after an ID (``user-stories/US-004.md``) defines that record;
  each known ID in the file is an edge, labelled with the text before the
  colon on its line.
* Only prefixes in :data:`PREFIXES` count, so tokens such as ``UTF-8`` or
  ``SHA-256`` are never read as records.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

CONTEXT_DIR = "project-context"
DEFAULT_GRAPH_PATH = f"{CONTEXT_DIR}/trace.json"

# Mirrors the ID dictionary in .cursor/rules/traceability.mdc (a test keeps the
# two in step). Order is the thread order used when grouping output.
PREFIXES: dict[str, str] = {
    "OUT": "outcome",
    "M": "measure",
    "UG": "user group",
    "AS": "assumption",
    "RP": "research plan",
    "P": "participant",
    "S": "session",
    "SRC": "existing source",
    "EV": "evidence",
    "TH": "theme",
    "UN": "user need",
    "PP": "pain point",
    "CON": "constraint",
    "OP": "opportunity",
    "SOL": "solution",
    "TS": "assumption test",
    "MD": "must-do item",
    "MN": "must-not-do item",
    "MC": "must-cost item",
    "MP": "must-prove item",
    "FR": "requirement",
    "NFR": "non-functional requirement",
    "US": "user story",
    "AC": "acceptance criterion",
}

_PREFIX_ALT = "|".join(sorted(PREFIXES, key=len, reverse=True))
ID_RE = re.compile(rf"\b(?:{_PREFIX_ALT})-\d+\b")
_FULL_ID_RE = re.compile(rf"^(?:{_PREFIX_ALT})-\d+$")
_LEADING_ID_RE = re.compile(rf"^\s*\**((?:{_PREFIX_ALT})-\d+)\b")
_ANNOTATION_HEADER_RE = re.compile(rf"^(?:{_PREFIX_ALT})-$")
_SEPARATOR_RE = re.compile(r"^\|?\s*:?-{3,}")
_HEADING_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)
_LABEL_MAX = 80


@dataclass
class Node:
    id: str
    type: str
    file: str
    line: int
    label: str = ""
    status: str = ""


@dataclass
class Edge:
    source: str
    target: str
    rel: str
    file: str
    line: int


@dataclass
class Issue:
    level: str
    id: str
    message: str


@dataclass
class TraceGraph:
    nodes: dict[str, Node] = field(default_factory=dict)
    edges: list[Edge] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)

    def parents(self, node_id: str) -> list[Edge]:
        """Edges from node_id to the records it cites."""
        return [e for e in self.edges if e.source == node_id]

    def children(self, node_id: str) -> list[Edge]:
        """Edges from records that cite node_id."""
        return [e for e in self.edges if e.target == node_id]

    def to_dict(self) -> dict:
        return {
            "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "nodes": [asdict(n) for n in sorted(self.nodes.values(), key=_sort_key_node)],
            "edges": [
                {"from": e.source, "to": e.target, "rel": e.rel, "file": e.file, "line": e.line}
                for e in self.edges
            ],
            "issues": [asdict(i) for i in self.issues],
        }


def prefix_of(node_id: str) -> str:
    return node_id.split("-", 1)[0]


def type_of(node_id: str) -> str:
    return PREFIXES.get(prefix_of(node_id), "record")


def _sort_key(node_id: str) -> tuple[int, int]:
    order = list(PREFIXES)
    prefix, _, number = node_id.partition("-")
    rank = order.index(prefix) if prefix in order else len(order)
    return rank, int(number) if number.isdigit() else 0


def _sort_key_node(node: Node) -> tuple[int, int]:
    return _sort_key(node.id)


def _cells(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def _rel(header: str) -> str:
    """Column header without its ID hint: 'Verifies (FR-)' -> 'verifies'."""
    text = re.sub(r"\(.*?\)", "", header).strip().lower()
    return text or "cites"


def _label(text: str) -> str:
    text = re.sub(r"[*`_]", "", text).strip()
    return text if len(text) <= _LABEL_MAX else text[: _LABEL_MAX - 1] + "…"


class _Builder:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.graph = TraceGraph()
        self.definitions: dict[str, list[tuple[str, int]]] = defaultdict(list)

    def define(self, node: Node) -> None:
        self.definitions[node.id].append((node.file, node.line))
        self.graph.nodes.setdefault(node.id, node)

    def edge(self, source: str, target: str, rel: str, file: str, line: int) -> None:
        if source == target:
            return
        self.graph.edges.append(Edge(source, target, rel, file, line))

    def scan_tables(self, rel_path: str, lines: list[str]) -> None:
        i = 0
        while i < len(lines):
            if (
                lines[i].lstrip().startswith("|")
                and i + 1 < len(lines)
                and _SEPARATOR_RE.match(lines[i + 1].strip())
            ):
                headers = _cells(lines[i])
                first = headers[0] if headers else ""
                defines = first.upper() == "ID"
                annotates = bool(_ANNOTATION_HEADER_RE.match(first))
                j = i + 2
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    if defines or annotates:
                        self.scan_row(rel_path, j + 1, headers, _cells(lines[j]), defines)
                    j += 1
                i = j
                continue
            i += 1

    def scan_row(
        self, rel_path: str, line_no: int, headers: list[str], cells: list[str], defines: bool
    ) -> None:
        if not cells:
            return
        match = _LEADING_ID_RE.match(cells[0])
        if not match or not _FULL_ID_RE.match(match.group(1)):
            return
        subject = match.group(1)
        if defines:
            status = ""
            for header, cell in zip(headers, cells):
                if header.strip().lower() == "status":
                    status = cell.strip()
            label = _label(cells[1]) if len(cells) > 1 else ""
            self.define(Node(subject, type_of(subject), rel_path, line_no, label, status))
        for col, cell in enumerate(cells[1:], start=1):
            header = headers[col] if col < len(headers) else ""
            for target in ID_RE.findall(cell):
                self.edge(subject, target, _rel(header), rel_path, line_no)

    def scan_record_file(self, rel_path: str, subject: str, text: str) -> None:
        heading = _HEADING_RE.search(text)
        status_match = re.search(r"(?im)^\s*-?\s*\**status\**\s*:\s*\**\s*([\w-]+)", text)
        self.define(
            Node(
                subject,
                type_of(subject),
                rel_path,
                1,
                _label(re.sub(rf"^{re.escape(subject)}[\s:.-]*", "", heading.group(1))) if heading else "",
                status_match.group(1) if status_match else "",
            )
        )
        for line_no, line in enumerate(text.splitlines(), start=1):
            ids = ID_RE.findall(line)
            if not ids:
                continue
            before = line.split(":", 1)[0] if ":" in line else ""
            rel = _rel(re.sub(r"[-*#`]", "", before)) if before and not ID_RE.search(before) else "cites"
            for target in ids:
                self.edge(subject, target, rel, rel_path, line_no)

    def finish(self) -> TraceGraph:
        for node_id, places in self.definitions.items():
            unique = sorted(set(places))
            if len(unique) > 1:
                where = ", ".join(f"{f}:{n}" for f, n in unique)
                self.graph.issues.append(
                    Issue("warning", node_id, f"defined more than once ({where})")
                )
        seen: set[tuple[str, str, str]] = set()
        deduped: list[Edge] = []
        for e in self.graph.edges:
            key = (e.source, e.target, e.rel)
            if key not in seen:
                seen.add(key)
                deduped.append(e)
        self.graph.edges = deduped
        return self.graph


def build_graph(root: Path) -> TraceGraph:
    """Read every markdown file under project-context/ into a trace graph."""
    builder = _Builder(root)
    context = root / CONTEXT_DIR
    if not context.is_dir():
        return builder.finish()
    for path in sorted(context.rglob("*.md")):
        rel_path = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        if _FULL_ID_RE.match(path.stem):
            builder.scan_record_file(rel_path, path.stem, text)
        else:
            builder.scan_tables(rel_path, text.splitlines())
    return builder.finish()


def write_graph(graph: TraceGraph, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(graph.to_dict(), indent=2) + "\n", encoding="utf-8")
    return path


# --------------------------------------------------------------------------- queries


def walk(graph: TraceGraph, start: str, direction: str) -> list[tuple[int, Edge]]:
    """Depth-first walk up (records cited) or down (records citing), each node once."""
    step = graph.parents if direction == "up" else graph.children
    visited = {start}
    out: list[tuple[int, Edge]] = []

    def visit(node_id: str, depth: int) -> None:
        for e in sorted(step(node_id), key=lambda e: _sort_key(e.target if direction == "up" else e.source)):
            nxt = e.target if direction == "up" else e.source
            if nxt in visited:
                continue
            visited.add(nxt)
            out.append((depth, e))
            visit(nxt, depth + 1)

    visit(start, 0)
    return out


def reachable(graph: TraceGraph, start: str, direction: str) -> set[str]:
    return {
        (e.target if direction == "up" else e.source) for _, e in walk(graph, start, direction)
    }


def trace(graph: TraceGraph, node_id: str) -> dict:
    up = walk(graph, node_id, "up")
    down = walk(graph, node_id, "down")
    return {
        "node": _node_dict(graph, node_id),
        "up": [
            {"depth": d, "id": e.target, "rel": e.rel, **_brief(graph, e.target)} for d, e in up
        ],
        "down": [
            {"depth": d, "id": e.source, "rel": e.rel, **_brief(graph, e.source)} for d, e in down
        ],
    }


# Upstream records listed as "at stake" by impact.
IMPACT_SERVES = ("OUT", "M", "UN", "PP", "OP", "SOL", "MD", "MN", "MC", "MP", "FR", "NFR")

# A story must cite at least one record with one of these prefixes.
STORY_PARENTS = ("UN", "SOL", "FR", "OUT", "CON")


def impact(graph: TraceGraph, node_id: str) -> dict:
    """What may need to change (downstream) and what is at stake (upstream)."""
    affected = sorted(reachable(graph, node_id, "down"), key=_sort_key)
    serves = sorted(
        (i for i in reachable(graph, node_id, "up") if prefix_of(i) in IMPACT_SERVES),
        key=_sort_key,
    )
    grouped: dict[str, list[dict]] = defaultdict(list)
    for i in affected:
        grouped[type_of(i)].append({"id": i, **_brief(graph, i)})
    return {
        "node": _node_dict(graph, node_id),
        "may_need_to_change": dict(grouped),
        "serves": [{"id": i, **_brief(graph, i)} for i in serves],
    }


def _node_dict(graph: TraceGraph, node_id: str) -> dict:
    node = graph.nodes.get(node_id)
    if node is None:
        return {"id": node_id, "type": type_of(node_id), "defined": False}
    return {**asdict(node), "defined": True}


def _brief(graph: TraceGraph, node_id: str) -> dict:
    node = graph.nodes.get(node_id)
    if node is None:
        return {"type": type_of(node_id), "label": "", "status": "", "defined": False}
    return {"type": node.type, "label": node.label, "status": node.status, "defined": True}


# --------------------------------------------------------------------------- gaps


def find_gaps(graph: TraceGraph) -> list[Issue]:
    """Orphans and breaks in the thread. Each rule runs only when its records exist."""
    issues = list(graph.issues)
    ids = set(graph.nodes)
    by_prefix: dict[str, list[str]] = defaultdict(list)
    for i in ids:
        by_prefix[prefix_of(i)].append(i)

    def cited_by(node_id: str, prefix: str) -> bool:
        return any(prefix_of(e.source) == prefix for e in graph.children(node_id))

    def cites(node_id: str, prefixes: tuple[str, ...]) -> bool:
        return any(prefix_of(e.target) in prefixes for e in graph.parents(node_id))

    missing: dict[str, set[str]] = defaultdict(set)
    for e in graph.edges:
        if e.target not in ids:
            missing[e.target].add(e.source)
    for target in sorted(missing, key=_sort_key):
        sources = ", ".join(sorted(missing[target], key=_sort_key))
        issues.append(Issue("warning", target, f"cited by {sources} but never defined"))

    if by_prefix["OP"]:
        for un in sorted(by_prefix["UN"], key=_sort_key):
            if graph.nodes[un].status.lower() == "validated" and not cited_by(un, "OP"):
                issues.append(Issue("warning", un, "validated need that no opportunity (OP-) addresses"))
    for op in sorted(by_prefix["OP"], key=_sort_key):
        if not any(prefix_of(i) == "OUT" for i in reachable(graph, op, "up")):
            issues.append(Issue("warning", op, "opportunity reaches no outcome (OUT-)"))
    for sol in sorted(by_prefix["SOL"], key=_sort_key):
        if not any(prefix_of(i) == "OUT" for i in reachable(graph, sol, "up")):
            issues.append(Issue("warning", sol, "solution reaches no outcome (OUT-)"))
    if by_prefix["M"] or by_prefix["OUT"]:
        for out in sorted(by_prefix["OUT"], key=_sort_key):
            if not cited_by(out, "M"):
                issues.append(Issue("warning", out, "outcome has no measure (M-)"))
    for us in sorted(by_prefix["US"], key=_sort_key):
        if not cites(us, STORY_PARENTS):
            issues.append(
                Issue("warning", us, "story cites no requirement, need, solution, or justification")
            )
    if by_prefix["AC"]:
        for fr in sorted(by_prefix["FR"], key=_sort_key):
            if not cited_by(fr, "AC"):
                issues.append(Issue("warning", fr, "requirement has no acceptance criterion (AC-)"))

    for op in sorted(by_prefix["OP"], key=_sort_key):
        seen = {op}
        current = op
        while True:
            parent = next(
                (e.target for e in graph.parents(current) if e.rel == "parent" and prefix_of(e.target) == "OP"),
                None,
            )
            if parent is None:
                break
            if parent in seen:
                issues.append(Issue("warning", op, "opportunity tree has a parent loop"))
                break
            seen.add(parent)
            current = parent
    return issues


# --------------------------------------------------------------------------- text output


def _line(node_id: str, info: dict, rel: str = "") -> str:
    parts = [node_id]
    if info.get("label"):
        parts.append(info["label"])
    tags = [info.get("type", "")]
    if info.get("status"):
        tags.append(info["status"])
    if not info.get("defined", True):
        tags.append("not defined")
    text = "  ".join(parts) + f"  ({', '.join(t for t in tags if t)})"
    return f"[{rel}] {text}" if rel else text


def format_trace(result: dict) -> str:
    node = result["node"]
    lines = [_line(node["id"], node)]
    if node.get("defined"):
        lines.append(f"  defined in {node['file']}:{node['line']}")
    lines.append("")
    for title, key in (
        ("Up (what it cites, towards its sources, evidence, and outcomes):", "up"),
        ("Down (what cites it, towards delivery):", "down"),
    ):
        lines.append(title)
        rows = result[key]
        if not rows:
            lines.append("  (nothing)")
        for row in rows:
            lines.append(f"{'  ' * (row['depth'] + 1)}{_line(row['id'], row, row['rel'])}")
        lines.append("")
    return "\n".join(lines).rstrip()


def format_impact(result: dict) -> str:
    node = result["node"]
    lines = [f"Changing {_line(node['id'], node)}", ""]
    lines.append("May need to change (everything that cites it, directly or indirectly):")
    if result["may_need_to_change"]:
        for kind, rows in result["may_need_to_change"].items():
            lines.append(f"  {kind}:")
            lines.extend(f"    {_line(r['id'], r)}" for r in rows)
    else:
        lines.append("  (nothing)")
    lines.append("")
    lines.append("At stake (the outcomes, needs, opportunities, solutions, and requirements it serves):")
    if result["serves"]:
        lines.extend(f"  {_line(r['id'], r)}" for r in result["serves"])
    else:
        lines.append("  (nothing)")
    return "\n".join(lines)


def format_gaps(issues: list[Issue]) -> str:
    if not issues:
        return "No gaps found in the thread."
    lines = [f"{len(issues)} gap(s) in the thread:"]
    lines.extend(f"  [{i.level}] {i.id}: {i.message}" for i in issues)
    return "\n".join(lines)


def format_summary(graph: TraceGraph, path: Path | None) -> str:
    counts: dict[str, int] = defaultdict(int)
    for node in graph.nodes.values():
        counts[node.type] += 1
    lines = [f"{len(graph.nodes)} records, {len(graph.edges)} links"]
    for prefix, kind in PREFIXES.items():
        if counts.get(kind):
            lines.append(f"  {prefix}-  {kind}: {counts[kind]}")
    if graph.issues:
        lines.append(f"{len(graph.issues)} issue(s); run `aamad trace --gaps` for details")
    if path is not None:
        lines.append(f"Wrote {path}")
    return "\n".join(lines)
