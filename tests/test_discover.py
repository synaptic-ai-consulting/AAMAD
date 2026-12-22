"""Tests for the optional Discover phase (artifacts, validation, IDE installs)."""

from __future__ import annotations

from pathlib import Path

import pytest

from aamad.cli import format_next_steps, main
from aamad.installer import extract_artifacts
from aamad.validator import validate_project

TERMINAL = """
## Sources
- sessions/S-001.md

## Assumptions
- none

## Open Questions
- none

## Audit
- persona: user-researcher
"""

DISCOVER_DIR = "project-context/0.discover"
STORIES_DIR = "project-context/1.define/user-stories"


def _write(root: Path, rel: str, body: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def _decision(status: str) -> str:
    return (
        "# Discovery Decision\n\n### Discovery Decision\n\n"
        f"- **Status**: {status}\n- **Target opportunity and chosen solution** (go): OP-001, SOL-002\n"
        "\nAllowed status values: `pending` | `go` | `repeat` | `pivot` | `stop`\n" + TERMINAL
    )


def _levels(result) -> set[str]:
    return {issue.level for issue in result.issues}


def _messages(result) -> list[str]:
    return [issue.message for issue in result.issues]


def test_no_discover_artifacts_is_silent_outside_discover_phase(tmp_path: Path):
    result = validate_project(tmp_path, phase="auto")
    assert not any("0.discover" in issue.path for issue in result.issues)


def test_discover_phase_with_no_artifacts_warns(tmp_path: Path):
    result = validate_project(tmp_path, phase="discover")
    assert result.ok
    assert any("*frame-discovery" in m for m in _messages(result))


def test_auto_detects_discover_phase(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-charter.md", "# Charter\n" + TERMINAL)
    result = validate_project(tmp_path, phase="auto")
    assert result.ok
    # Define checks did not run: no "prd.md missing" error.
    assert not any("prd.md" in i.path for i in result.issues)
    assert any("discovery-decision.md not found" in m for m in _messages(result))


def test_discover_missing_terminal_headings_only_warns(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/findings.md", "# Findings\n")
    result = validate_project(tmp_path, phase="discover")
    assert result.ok
    assert _levels(result) == {"warning"}
    assert any("Missing required heading: ## Audit" in m for m in _messages(result))


def test_decision_missing_status_warns(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-decision.md", "# Decision\n" + TERMINAL)
    result = validate_project(tmp_path, phase="discover")
    assert result.ok
    assert any("missing a status (pending | go | repeat | pivot | stop)" in m for m in _messages(result))


def test_go_decision_is_clean(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-decision.md", _decision("go"))
    result = validate_project(tmp_path, phase="discover")
    assert result.issues == []


@pytest.mark.parametrize("status", ["pending", "repeat", "pivot", "stop"])
def test_non_go_decision_warns_once_define_starts(tmp_path: Path, status: str):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-decision.md", _decision(status))
    assert validate_project(tmp_path, phase="discover").issues == []
    _write(tmp_path, "project-context/1.define/prd.md", "# PRD\n" + TERMINAL)
    result = validate_project(tmp_path, phase="auto")
    discover_issues = [i for i in result.issues if "0.discover" in i.path]
    assert [i.level for i in discover_issues] == ["warning"]
    assert f"status is {status}" in discover_issues[0].message


def test_go_requires_stories_to_cite_known_needs(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-decision.md", _decision("go"))
    _write(tmp_path, f"{DISCOVER_DIR}/findings.md", "| UN-001 | I need … |\n" + TERMINAL)
    _write(tmp_path, f"{STORIES_DIR}/US-001.md", "Serves needs: UN-001\nDelivers solution: SOL-002\n")
    _write(tmp_path, f"{STORIES_DIR}/US-002.md", "Serves needs: UN-009\nDelivers solution: SOL-002\n")
    _write(tmp_path, f"{STORIES_DIR}/US-003.md", "No traceability here\n")
    _write(tmp_path, f"{STORIES_DIR}/US-004.md", "Justification: CON-002 (data retention law)\n")
    result = validate_project(tmp_path, phase="discover")
    by_path = {i.path.rsplit("/", 1)[-1]: i.message for i in result.issues if STORIES_DIR in i.path}
    assert set(by_path) == {"US-002.md", "US-003.md"}
    assert "UN-009" in by_path["US-002.md"]
    assert "cites no user need" in by_path["US-003.md"]


def test_go_requires_user_stories_to_cite_known_solution(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-decision.md", _decision("go"))
    _write(tmp_path, f"{DISCOVER_DIR}/findings.md", "| UN-001 | I need … |\n" + TERMINAL)
    _write(tmp_path, f"{DISCOVER_DIR}/opportunities.md", "| SOL-002 | Checklist | OP-001 |\n" + TERMINAL)
    _write(tmp_path, f"{STORIES_DIR}/US-001.md", "Serves needs: UN-001\nDelivers solution: SOL-002\n")
    _write(tmp_path, f"{STORIES_DIR}/US-002.md", "Serves needs: UN-001\n")
    _write(tmp_path, f"{STORIES_DIR}/US-003.md", "Serves needs: UN-001\nDelivers solution: SOL-009\n")
    _write(tmp_path, f"{STORIES_DIR}/US-004.md", "Justification: CON-002 (data retention law)\n")
    result = validate_project(tmp_path, phase="discover")
    by_path = {i.path.rsplit("/", 1)[-1]: i.message for i in result.issues if STORIES_DIR in i.path}
    assert set(by_path) == {"US-002.md", "US-003.md"}
    assert "cites no solution (SOL-)" in by_path["US-002.md"]
    assert "SOL-009" in by_path["US-003.md"]


def test_story_need_check_only_after_go(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/discovery-decision.md", _decision("pending"))
    _write(tmp_path, f"{STORIES_DIR}/US-001.md", "No traceability here\n")
    result = validate_project(tmp_path, phase="discover")
    assert not any(STORIES_DIR in i.path for i in result.issues)


def test_prototype_must_be_marked_nonproduction(tmp_path: Path):
    _write(tmp_path, f"{DISCOVER_DIR}/opportunities.md", "# Opps\n" + TERMINAL)
    _write(tmp_path, f"{DISCOVER_DIR}/prototypes/TS-001/README.md", "NONPRODUCTION. Tests AS-004.\n")
    _write(tmp_path, f"{DISCOVER_DIR}/prototypes/TS-002/index.html", "<p>hi</p>\n")
    result = validate_project(tmp_path, phase="discover")
    proto = [i.path for i in result.issues if "prototypes" in i.path]
    assert proto == [f"{DISCOVER_DIR}/prototypes/TS-002/README.md"]


def test_cli_validate_discover_exit_zero_on_warnings(tmp_path: Path, capsys):
    _write(tmp_path, f"{DISCOVER_DIR}/research-plan.md", "# Plan\n")
    code = main(["validate", "--dest", str(tmp_path), "--phase", "discover"])
    assert code == 0
    assert "[WARNING]" in capsys.readouterr().out


def test_greenfield_next_steps_mention_discover():
    text = format_next_steps("cursor", "greenfield")
    assert "*frame-discovery" in text
    assert "@user.researcher" in text


@pytest.mark.parametrize(
    "ide, expected",
    [
        (
            "cursor",
            [
                ".cursor/agents/user-researcher.md",
                ".cursor/agents/service-designer.md",
                ".cursor/rules/discover-workflow.mdc",
                ".cursor/prompts/prompt-phase-0-discover",
                ".cursor/skills/research-synthesis/SKILL.md",
                ".cursor/skills/service-mapping/SKILL.md",
                ".cursor/skills/assumption-testing/SKILL.md",
                ".cursor/templates/discovery-charter-template.md",
                ".cursor/templates/discovery-decision-template.md",
            ],
        ),
        (
            "claude-code",
            [
                ".claude/agents/user-researcher.md",
                ".claude/agents/service-designer.md",
                ".claude/rules/discover-workflow.md",
                ".claude/commands/phase-0-discover.md",
                ".claude/skills/assumption-testing/SKILL.md",
                ".claude/templates/findings-template.md",
                ".claude/templates/session-notes-template.md",
            ],
        ),
        (
            "vscode",
            [
                ".github/agents/user-researcher.agent.md",
                ".github/agents/service-designer.agent.md",
                ".github/instructions/discover-workflow.instructions.md",
                ".github/prompts/phase-0-discover.prompt.md",
                ".github/prompts/research-synthesis.prompt.md",
                ".github/prompts/assumption-testing.prompt.md",
                ".github/templates/opportunities-template.md",
                ".github/templates/session-notes-template.md",
            ],
        ),
        (
            "kiro",
            [
                ".kiro/agents/user-researcher.md",
                ".kiro/agents/service-designer.md",
                ".kiro/steering/discover-workflow.md",
                ".kiro/steering/phase-0-discover.md",
                ".kiro/skills/assumption-testing/SKILL.md",
                ".kiro/templates/discussion-guide-template.md",
                ".kiro/templates/session-notes-template.md",
            ],
        ),
    ],
)
def test_init_installs_discover_files(tmp_path: Path, ide: str, expected: list[str]):
    extract_artifacts(tmp_path, ide=ide, mode="greenfield", runtime="later")
    for rel in expected:
        assert (tmp_path / rel).is_file(), rel
    assert (tmp_path / DISCOVER_DIR / ".gitkeep").is_file()
    agents_md = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "@user.researcher" in agents_md and "@service.designer" in agents_md


def test_installed_paths_are_rewritten_for_ide(tmp_path: Path):
    extract_artifacts(tmp_path, ide="kiro", mode="greenfield", runtime="later")
    agent = (tmp_path / ".kiro/agents/user-researcher.md").read_text(encoding="utf-8")
    assert ".kiro/templates/research-plan-template.md" in agent
    assert ".cursor/templates/" not in agent
    assert "- web" in agent  # desk research needs web access


def test_vscode_handoffs_link_discover_to_define(tmp_path: Path):
    extract_artifacts(tmp_path, ide="vscode", mode="greenfield", runtime="later")
    researcher = (tmp_path / ".github/agents/user-researcher.agent.md").read_text(
        encoding="utf-8"
    )
    assert "product-mgr" in researcher
    assert "service-designer" in researcher
    pm = (tmp_path / ".github/agents/product-mgr.agent.md").read_text(encoding="utf-8")
    assert "user-researcher" in pm


def test_no_stale_discover_names_in_sources():
    """Guard against the superseded persona and artifact names creeping back."""
    root = Path(__file__).resolve().parents[1]
    stale = ("ux.researcher", "ux-researcher", "discovery-brief", "research-synthesis.md")
    sources = [*root.joinpath(".cursor").rglob("*"), *root.joinpath("src/aamad").glob("*.py")]
    for path in sources:
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            for name in stale:
                assert name not in text, f"{name} in {path.relative_to(root)}"
