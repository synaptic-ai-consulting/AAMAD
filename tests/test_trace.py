"""Tests for the golden-thread trace graph (aamad graph, trace, impact)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from aamad.cli import main
from aamad.trace import PREFIXES, build_graph, find_gaps, impact, trace

REPO = Path(__file__).resolve().parents[1]
DISCOVER = "project-context/0.discover"
DEFINE = "project-context/1.define"

FILES = {
    f"{DISCOVER}/discovery-charter.md": """# Charter

| ID | Outcome | Level | Type | Contributes to (OUT-) | Linked needs (UN-) | Evidence or assumption |
|----|---------|-------|------|-----------------------|--------------------|------------------------|
| OUT-001 | Applicants submit complete applications | service | user | OUT-002 | UN-001 | AS-001 |
| OUT-002 | Lower cost to serve | organisation | organisation | — | — | assumed |

| ID | Measures (OUT-) | Leading or lagging | Baseline | Target | Data source |
|----|-----------------|--------------------|----------|--------|-------------|
| M-001 | OUT-001 | lagging | 60% | 85% | case system |
""",
    f"{DISCOVER}/findings.md": """# Findings

| ID | Evidence | Origin (S- / SRC- / TS-) | Participant (P-) | Type |
|----|----------|--------------------------|------------------|------|
| EV-001 | "I never know what's missing" | S-001 | P-001 | said |
| EV-002 | Rejected for missing proof | SRC-001 | — | data |

| ID | Need | User group (UG-) | Stage | Evidence (EV-) | Themes (TH-) | Status |
|----|------|------------------|-------|----------------|--------------|--------|
| UN-001 | I need to know what's missing so that I submit once | UG-001 | 2 | EV-001, EV-002 | — | validated |
| UN-002 | I need updates so that I can plan | UG-001 | 3 | EV-001 | — | validated |

| ID | Where a need is not met today | Need (UN-) | Stage | Evidence (EV-) | Severity |
|----|-------------------------------|------------|-------|----------------|----------|
| PP-001 | Finds out about gaps only after rejection | UN-001 | 2 | EV-002 | high |

| AS- | Proposed status | Evidence (EV-) | Reasoning |
|-----|-----------------|----------------|-----------|
| AS-001 | confirmed | EV-001 | matches |
""",
    f"{DISCOVER}/opportunities.md": """# Opportunities

| ID | Opportunity | Stage | Parent (OP-) | Affects (OUT-) | Evidence (UN- / PP-) | Source | Constraints (CON-) |
|----|-------------|-------|--------------|----------------|----------------------|--------|--------------------|
| OP-001 | I can't tell what's still missing | 2 | — | OUT-001 | UN-001, PP-001 | sessions | — |
| OP-002 | I don't know what proof counts | 2 | OP-001 | — | PP-001 | sessions | — |

| Level | Siblings compared (OP-) | Chosen and why |
|-------|-------------------------|----------------|
| OP-001 | OP-002, OP-009 | OP-002 |

| ID | Solution | Opportunity (OP-) | Should move (OUT-) | Relies on (AS-) |
|----|----------|-------------------|--------------------|-----------------|
| SOL-001 | No change | OP-002 | — | — |
| SOL-002 | Checklist before submission | OP-002 | OUT-001 | AS-001 |
""",
    f"{DEFINE}/system-description.md": """# System description

| ID | Description | Priority | Source bucket ID | Delivers (SOL-) | Serves (UN-) |
|----|-------------|----------|------------------|-----------------|--------------|
| FR-001 | Show a checklist of required proof | Must | MD-001 | SOL-002 | UN-001 |
| FR-002 | Send status updates | Should | MD-002 | — | UN-002 |

| ID | Criterion | Verifies (FR-) | Story (US-) |
|----|-----------|----------------|-------------|
| AC-001 | Given a draft, when I open it, then missing proof is listed | FR-001 | US-001 |
""",
    f"{DEFINE}/user-stories/US-001.md": """# US-001 See what proof is missing

- **Serves needs**: UN-001
- **Delivers solution**: SOL-002
- **Implements requirements**: FR-001
""",
}


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path.resolve()
    for rel, body in FILES.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return root


def _edges(graph) -> set[tuple[str, str, str]]:
    return {(e.source, e.target, e.rel) for e in graph.edges}


def test_prefixes_match_id_dictionary():
    rule = (REPO / ".cursor/rules/discover-workflow.mdc").read_text(encoding="utf-8")
    section = rule.split("## ID Dictionary", 1)[1].split("\n## ", 1)[0]
    in_rule = set(re.findall(r"^\| ([A-Z]+)- \|", section, re.MULTILINE))
    assert in_rule == set(PREFIXES)


def test_tables_define_records_and_edges(project: Path):
    graph = build_graph(project)
    assert {"OUT-001", "M-001", "EV-001", "UN-001", "PP-001", "OP-001", "SOL-002",
            "FR-001", "AC-001", "US-001"} <= set(graph.nodes)
    un = graph.nodes["UN-001"]
    assert un.status == "validated"
    assert un.file == f"{DISCOVER}/findings.md"
    edges = _edges(graph)
    assert ("OP-002", "OP-001", "parent") in edges
    assert ("SOL-002", "OP-002", "opportunity") in edges
    assert ("FR-001", "SOL-002", "delivers") in edges
    assert ("US-001", "FR-001", "implements requirements") in edges
    assert ("AC-001", "FR-001", "verifies") in edges


def test_annotation_tables_add_edges_without_defining(project: Path):
    graph = build_graph(project)
    assert "AS-001" not in graph.nodes  # only annotated in findings.md, never defined
    assert ("AS-001", "EV-001", "evidence") in _edges(graph)


def test_comparison_tables_are_ignored(project: Path):
    graph = build_graph(project)
    assert not any(e.source == "OP-001" and e.target == "OP-009" for e in graph.edges)


def test_unknown_prefixes_are_not_records(project: Path):
    graph = build_graph(project)
    assert not any(e.target.startswith("MD-") for e in graph.edges)


def test_trace_walks_up_to_evidence_and_outcomes_and_down_to_delivery(project: Path):
    graph = build_graph(project)
    result = trace(graph, "SOL-002")
    up = {row["id"] for row in result["up"]}
    down = {row["id"] for row in result["down"]}
    assert {"OP-002", "OP-001", "OUT-001", "OUT-002", "UN-001", "EV-001"} <= up
    assert {"FR-001", "US-001", "AC-001"} <= down


def test_impact_lists_dependents_and_what_is_at_stake(project: Path):
    graph = build_graph(project)
    result = impact(graph, "UN-001")
    changed = {r["id"] for rows in result["may_need_to_change"].values() for r in rows}
    assert {"OP-001", "OP-002", "SOL-002", "FR-001", "US-001", "AC-001", "OUT-001"} <= changed
    served = impact(graph, "FR-001")["serves"]
    assert {r["id"] for r in served} >= {"SOL-002", "OP-002", "UN-001", "OUT-001"}


def test_gaps_report_breaks_in_the_thread(project: Path):
    opportunities = project / f"{DISCOVER}/opportunities.md"
    opportunities.write_text(
        opportunities.read_text(encoding="utf-8")
        + "\n| ID | Solution | Opportunity (OP-) |\n|----|---|---|\n| SOL-003 | Orphan | — |\n",
        encoding="utf-8",
    )
    messages = {(i.id, i.message) for i in find_gaps(build_graph(project))}
    assert ("UN-002", "validated need that no opportunity (OP-) addresses") in messages
    assert ("SOL-003", "solution reaches no outcome (OUT-)") in messages
    assert ("SOL-001", "solution reaches no outcome (OUT-)") not in messages  # via OP-002 → OP-001
    assert ("OUT-002", "outcome has no measure (M-)") in messages
    assert ("FR-002", "requirement has no acceptance criterion (AC-)") in messages
    assert any(i == "AS-001" and "never defined" in m for i, m in messages)
    assert not any(i == "SOL-002" for i, _ in messages)


def test_gaps_report_duplicates_and_parent_loops(project: Path):
    (project / f"{DISCOVER}/opportunities.md").write_text(
        FILES[f"{DISCOVER}/opportunities.md"]
        + "\n| ID | Opportunity | Stage | Parent (OP-) |\n|----|---|---|---|\n"
        "| OP-001 | duplicate | 2 | OP-002 |\n",
        encoding="utf-8",
    )
    messages = [(i.id, i.message) for i in find_gaps(build_graph(project))]
    assert any(i == "OP-001" and "defined more than once" in m for i, m in messages)
    assert any("parent loop" in m for _, m in messages)


def test_empty_project_has_no_records(tmp_path: Path):
    graph = build_graph(tmp_path)
    assert graph.nodes == {} and graph.edges == []
    assert find_gaps(graph) == []


def test_cli_graph_writes_json(project: Path, capsys):
    assert main(["graph", "--dest", str(project)]) == 0
    data = json.loads((project / "project-context/trace.json").read_text(encoding="utf-8"))
    assert {"generated", "nodes", "edges", "issues"} <= set(data)
    assert any(n["id"] == "SOL-002" for n in data["nodes"])
    assert "records" in capsys.readouterr().out


def test_cli_trace_and_impact(project: Path, capsys):
    assert main(["trace", "sol-002", "--dest", str(project)]) == 0
    out = capsys.readouterr().out
    assert "SOL-002" in out and "Up (" in out and "FR-001" in out
    assert main(["impact", "UN-001", "--dest", str(project), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["node"]["id"] == "UN-001"
    assert main(["trace", "--gaps", "--dest", str(project)]) == 0
    assert "gap(s)" in capsys.readouterr().out
    assert main(["trace", "--gaps", "--strict", "--dest", str(project)]) == 1


def test_cli_strict_passes_when_thread_is_complete(tmp_path: Path, capsys):
    assert main(["trace", "--gaps", "--strict", "--dest", str(tmp_path)]) == 0
    assert "No gaps" in capsys.readouterr().out


def test_bundle_ignores_generated_graph():
    ignore = (REPO / "project-context/.gitignore").read_text(encoding="utf-8")
    assert "trace.json" in ignore.splitlines()


def test_cli_unknown_id_and_missing_argument(project: Path, capsys):
    assert main(["trace", "SOL-404", "--dest", str(project)]) == 1
    assert "not in project-context" in capsys.readouterr().err
    assert main(["trace", "--dest", str(project)]) == 2
