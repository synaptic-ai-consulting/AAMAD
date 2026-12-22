"""Tests for the code-vs-spec check (aamad: citations in code and tests)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from aamad.cli import main
from aamad.code_trace import attach_code, code_gaps, is_test_path, refs_for, scan_code
from aamad.trace import build_graph

DEFINE = "project-context/1.define"

SPEC = {
    f"{DEFINE}/system-description.md": """# System description

| ID | Item | Kind | Testable constraint |
|----|------|------|---------------------|
| MD-001 | List missing proof | requirement | every missing item shown |

| ID | Description | Priority | Source bucket ID |
|----|-------------|----------|------------------|
| FR-001 | Show a checklist of required proof | Must | MD-001 |
| FR-002 | Send status updates | Should | MD-001 |
| FR-003 | Export a summary | Could | MD-001 |

| ID | Criterion | Verifies (FR-) | Story (US-) | Status |
|----|-----------|----------------|-------------|--------|
| AC-001 | Missing proof is listed | FR-001 | US-001 | active |
| AC-002 | Proof can be uploaded | FR-001 | US-001 | active |
| AC-003 | Old flow | FR-003 | — | retired |
""",
    f"{DEFINE}/user-stories/US-001.md": "# US-001 See what proof is missing\n\n- **Implements requirements**: FR-001\n",
}

CODE = {
    "src/checklist.py": '''def missing(draft):
    """Return proof still owed.

    aamad: US-001, FR-001
    """
    return [p for p in draft.required if p not in draft.uploaded]  # mentions AC-002 without a marker
''',
    "src/api/openapi.yaml": "paths:\n  /drafts/{id}/missing:\n    get:\n      x-aamad-trace: [US-001]\n",
    "web/src/Upload.tsx": "// aamad: AC-002, FR-404\nexport function Upload() { return null }\n",
    "tests/test_checklist.py": "def test_lists_missing_proof():\n    # aamad: AC-001\n    assert True\n",
    "web/src/Upload.test.tsx": "/* aamad: AC-003 */\n",
    "node_modules/lib/index.js": "// aamad: FR-002\n",
    "docs/notes.md": "aamad: FR-002\n",
}


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path.resolve()
    for rel, body in {**SPEC, **CODE}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return root


def _graph(root: Path):
    return attach_code(build_graph(root), root)


def test_markers_are_read_and_plain_mentions_ignored(project: Path):
    refs = {(r.file, r.line): (r.ids, r.kind) for r in scan_code(project)}
    assert refs[("src/checklist.py", 4)] == (["US-001", "FR-001"], "code")
    assert refs[("src/api/openapi.yaml", 4)] == (["US-001"], "code")
    assert refs[("web/src/Upload.tsx", 1)] == (["AC-002", "FR-404"], "code")
    assert refs[("tests/test_checklist.py", 2)] == (["AC-001"], "test")
    assert refs[("web/src/Upload.test.tsx", 1)] == (["AC-003"], "test")
    assert ("src/checklist.py", 6) not in refs  # AC-002 without a marker


def test_spec_dependency_and_markdown_folders_are_skipped(project: Path):
    files = {r.file for r in scan_code(project)}
    assert not any(f.startswith(("node_modules/", "project-context/", "docs/")) for f in files)


@pytest.mark.parametrize(
    "path, expected",
    [
        ("tests/test_app.py", True),
        ("src/app_test.go", True),
        ("web/src/Upload.test.tsx", True),
        ("web/src/__tests__/upload.js", True),
        ("spec/models/user_spec.rb", True),
        ("src/app.py", False),
        ("src/testing_utils.py", False),
    ],
)
def test_test_paths(path: str, expected: bool):
    assert is_test_path(path) is expected


def test_code_gaps_report_drift_and_missing_coverage(project: Path):
    messages = {(i.id, i.message.split(" at ")[0]) for i in code_gaps(_graph(project))}
    assert ("FR-404", "cited in code") in messages
    assert ("AC-003", "retired but still cited in code") in messages
    assert ("AC-002", "acceptance criterion has no test citing it") in messages  # code, not a test
    assert ("FR-002", "requirement has no code or test citing it, its stories, or its criteria") in messages
    assert not any(i in {"FR-001", "AC-001", "US-001"} for i, _ in messages)
    assert not any(i == "FR-003" and "requirement" in m for i, m in messages)  # AC-003 is cited


def test_no_citations_means_no_code_gaps(tmp_path: Path):
    for rel, body in SPEC.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/app.py").write_text("print('no markers here: AC-001')\n", encoding="utf-8")
    assert code_gaps(_graph(tmp_path)) == []


def test_refs_for_includes_code_citing_anything_below(project: Path):
    rows = refs_for(_graph(project), "FR-001")
    files = {r["file"] for r in rows}
    assert {"src/checklist.py", "src/api/openapi.yaml", "web/src/Upload.tsx", "tests/test_checklist.py"} <= files
    assert all(r["cites"] for r in rows)


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_git_ignored_files_are_skipped(project: Path):
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    (project / ".gitignore").write_text("generated/\n", encoding="utf-8")
    (project / "generated").mkdir()
    (project / "generated/out.py").write_text("# aamad: FR-002\n", encoding="utf-8")
    files = {r.file for r in scan_code(project)}
    assert "generated/out.py" not in files and "src/checklist.py" in files


def test_cli_trace_impact_and_gaps_include_code(project: Path, capsys):
    assert main(["trace", "FR-001", "--dest", str(project)]) == 0
    out = capsys.readouterr().out
    assert "Code and tests" in out and "tests/test_checklist.py:2" in out
    assert main(["impact", "US-001", "--dest", str(project), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert any(r["file"] == "src/checklist.py" for r in data["code"])
    assert main(["trace", "--gaps", "--strict", "--dest", str(project)]) == 1
    assert "FR-404" in capsys.readouterr().out
    assert main(["trace", "--gaps", "--no-code", "--dest", str(project)]) == 0
    assert "FR-404" not in capsys.readouterr().out


def test_cli_graph_writes_code_citations(project: Path, capsys):
    assert main(["graph", "--dest", str(project)]) == 0
    assert "code citations" in capsys.readouterr().out
    data = json.loads((project / "project-context/trace.json").read_text(encoding="utf-8"))
    assert any(r["file"] == "tests/test_checklist.py" and r["kind"] == "test" for r in data["code"])


def test_id_cited_only_in_code_can_be_traced(project: Path, capsys):
    assert main(["trace", "FR-404", "--dest", str(project)]) == 0
    assert "web/src/Upload.tsx:1" in capsys.readouterr().out
