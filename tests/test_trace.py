"""Tests for the golden-thread trace graph (aamad graph, trace, impact)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from aamad.cli import main
from aamad.trace import PREFIXES, build_graph, find_gaps, impact, trace

REPO = Path(__file__).resolve().parents[1]
DEFINE = "project-context/1.define"

FILES = {
    f"{DEFINE}/system-description.md": """# System description

#### Must do

| ID | Item | Kind (requirement / assumption) | Testable constraint |
|----|------|---------------------------------|---------------------|
| MD-001 | List the proof an applicant still owes | requirement | every missing item is shown before submission |
| MD-002 | Tell applicants when status changes | requirement | update within one working day |

#### Must cost

| ID | Item | Kind (requirement / assumption) | Testable constraint |
|----|------|---------------------------------|---------------------|
| MC-001 | Checklist loads quickly | assumption | under 2 s at the 95th percentile |

| ID | Description | Priority (Must/Should/Could) | Source bucket ID |
|----|-------------|------------------------------|------------------|
| FR-001 | Show a checklist of required proof | Must | MD-001 |
| FR-002 | Send status updates | Should | MD-002 |

| ID | Quality attribute | Traces to |
|----|-------------------|-----------|
| NFR-001 | Checklist p95 under 2 s, UTF-8 throughout | MC-001 |

| FR- | Reviewed with | Notes |
|-----|---------------|-------|
| FR-002 | MD-001 | shares the applicant record |

| ID | Criterion | Verifies (FR-) | Story (US-) |
|----|-----------|----------------|-------------|
| AC-001 | Given a draft, when I open it, then missing proof is listed | FR-001 | US-001 |
""",
    f"{DEFINE}/user-stories/US-001.md": """# US-001 See what proof is missing

- **Implements requirements**: FR-001
- **PRD Anchors**: section 4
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
    rule = (REPO / ".cursor/rules/traceability.mdc").read_text(encoding="utf-8")
    section = rule.split("## ID Dictionary", 1)[1].split("\n## ", 1)[0]
    in_rule = set(re.findall(r"^\| ([A-Z]+)- \|", section, re.MULTILINE))
    assert in_rule == set(PREFIXES)


def test_tables_define_records_and_edges(project: Path):
    graph = build_graph(project)
    assert {"MD-001", "MC-001", "FR-001", "FR-002", "NFR-001", "AC-001", "US-001"} <= set(graph.nodes)
    fr = graph.nodes["FR-001"]
    assert fr.file == f"{DEFINE}/system-description.md"
    assert fr.label == "Show a checklist of required proof"
    edges = _edges(graph)
    assert ("FR-001", "MD-001", "source bucket id") in edges
    assert ("NFR-001", "MC-001", "traces to") in edges
    assert ("US-001", "FR-001", "implements requirements") in edges
    assert ("AC-001", "FR-001", "verifies") in edges
    assert ("AC-001", "US-001", "story") in edges


def test_record_files_take_label_from_heading(project: Path):
    node = build_graph(project).nodes["US-001"]
    assert node.file == f"{DEFINE}/user-stories/US-001.md"
    assert node.label == "See what proof is missing"


def test_annotation_tables_add_edges_without_defining(project: Path):
    graph = build_graph(project)
    assert ("FR-002", "MD-001", "reviewed with") in _edges(graph)
    assert not any(i.id == "FR-002" for i in graph.issues)  # annotating is not a second definition


def test_unknown_prefixes_are_not_records(project: Path):
    graph = build_graph(project)
    assert not any(e.target.startswith(("UTF-", "PRD-")) for e in graph.edges)
    assert all(e.target.split("-", 1)[0] in PREFIXES for e in graph.edges)


def test_nfr_is_not_read_as_fr(project: Path):
    graph = build_graph(project)
    assert "FR-001" not in {e.target for e in graph.edges if e.source == "NFR-001"}


def test_trace_walks_up_to_sources_and_down_to_delivery(project: Path):
    graph = build_graph(project)
    result = trace(graph, "FR-001")
    assert {row["id"] for row in result["up"]} == {"MD-001"}
    assert {row["id"] for row in result["down"]} >= {"US-001", "AC-001"}
    story = trace(graph, "AC-001")
    assert {row["id"] for row in story["up"]} >= {"FR-001", "US-001", "MD-001"}


def test_impact_lists_dependents_and_what_is_at_stake(project: Path):
    graph = build_graph(project)
    result = impact(graph, "MD-001")
    changed = {r["id"] for rows in result["may_need_to_change"].values() for r in rows}
    assert {"FR-001", "US-001", "AC-001"} <= changed
    served = {r["id"] for r in impact(graph, "AC-001")["serves"]}
    assert served == {"FR-001", "MD-001"}


def test_gaps_report_breaks_in_the_thread(project: Path):
    _write(project, f"{DEFINE}/user-stories/US-002.md", "# US-002 Orphan\n\n- **PRD Anchors**: section 5\n")
    _write(project, f"{DEFINE}/user-stories/US-003.md", "# US-003 Ghost\n\n- **Implements requirements**: FR-009\n")
    messages = {(i.id, i.message) for i in find_gaps(build_graph(project))}
    assert ("FR-002", "requirement has no acceptance criterion (AC-)") in messages
    assert ("US-002", "story cites no requirement, need, solution, or justification") in messages
    assert ("FR-009", "cited by US-003 but never defined") in messages
    assert not any(i in {"FR-001", "US-001", "AC-001"} for i, _ in messages)


def test_gaps_report_duplicates(project: Path):
    path = project / f"{DEFINE}/system-description.md"
    path.write_text(
        path.read_text(encoding="utf-8")
        + "\n| ID | Description | Priority | Source bucket ID |\n|----|---|---|---|\n"
        "| FR-001 | duplicate | Must | MD-001 |\n",
        encoding="utf-8",
    )
    messages = [(i.id, i.message) for i in find_gaps(build_graph(project))]
    assert any(i == "FR-001" and "defined more than once" in m for i, m in messages)


def test_empty_project_has_no_records(tmp_path: Path):
    graph = build_graph(tmp_path)
    assert graph.nodes == {} and graph.edges == []
    assert find_gaps(graph) == []


def test_cli_graph_writes_json(project: Path, capsys):
    assert main(["graph", "--dest", str(project)]) == 0
    data = json.loads((project / "project-context/trace.json").read_text(encoding="utf-8"))
    assert {"generated", "nodes", "edges", "issues"} <= set(data)
    assert any(n["id"] == "FR-001" for n in data["nodes"])
    assert "records" in capsys.readouterr().out


def test_cli_trace_and_impact(project: Path, capsys):
    assert main(["trace", "fr-001", "--dest", str(project)]) == 0
    out = capsys.readouterr().out
    assert "FR-001" in out and "Up (" in out and "AC-001" in out
    assert main(["impact", "MD-001", "--dest", str(project), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["node"]["id"] == "MD-001"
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
    assert main(["trace", "FR-404", "--dest", str(project)]) == 1
    assert "not in project-context" in capsys.readouterr().err
    assert main(["trace", "--dest", str(project)]) == 2


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
