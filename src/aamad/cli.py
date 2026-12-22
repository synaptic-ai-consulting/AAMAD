from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .installer import ArtifactInstaller, extract_artifacts, get_bundle_path
from .onboarding import (
    DEFERRED_RUNTIME_MESSAGE,
    IDE_CHOICES,
    MODE_CHOICES,
    RUNTIME_CHOICES,
    OnboardingCancelled,
    OnboardingNotInteractive,
    resolve_ide,
    resolve_mode,
    resolve_runtime,
)
from .code_trace import (
    attach_code,
    code_gaps,
    coverage,
    format_code_summary,
    format_coverage,
    format_refs,
    refs_for,
)
from .trace import (
    DEFAULT_GRAPH_PATH,
    build_graph,
    find_gaps,
    format_gaps,
    format_impact,
    format_summary,
    format_trace,
    impact,
    trace,
    write_graph,
)
from .tutorial import LESSONS, run_tutorial
from .validator import format_report, validate_project

PHASE_CHOICES = ["auto", "review", "define", "build", "deliver"]

_NEXT_STEPS_INVOKE = {
    "brownfield": {
        "cursor": "In Cursor, open @system.arch (or .cursor/prompts/prompt-phase-0-review).",
        "claude-code": "In Claude Code, run /phase-0-review or ask the System Architect agent.",
        "vscode": "In VS Code, run the phase-0-review prompt with the System Architect agent.",
        "kiro": "In Kiro, open the System Architect agent (or /phase-0-review).",
    },
    "greenfield": {
        "cursor": "In Cursor, open @product-mgr (or .cursor/prompts/prompt-phase-1).",
        "claude-code": "In Claude Code, run /phase-1-define or ask the Product Manager agent.",
        "vscode": "In VS Code, run the phase-1-define prompt with the Product Manager agent.",
        "kiro": "In Kiro, open the Product Manager agent (or /phase-1-define).",
    },
}


def format_runtime_note(runtime: str) -> str:
    """Return the post-init message for a resolved runtime choice."""
    if runtime == "later":
        return DEFERRED_RUNTIME_MESSAGE
    return f"AAMAD_TARGET_RUNTIME set to {runtime}."


def format_next_steps(ide: str, mode: str) -> str:
    """Return suggested next actions after a successful init."""
    invoke = _NEXT_STEPS_INVOKE.get(mode, {}).get(
        ide,
        "Open the first persona for this project mode.",
    )
    if mode == "brownfield":
        return "\n".join(
            [
                "",
                "Next steps (brownfield):",
                f" 1. {invoke}",
                " 2. Run *review-codebase, then *create-sad.",
                " 3. Record the Operator Decision on project-context/1.define/sad.md.",
                " 4. When approved, invoke @product-mgr for a constrained PRD and stories.",
                " 5. If an approved enhancement adds a new surface, invoke @ux.designer for *design-ux.",
                " 6. Follow CHECKLIST.md Phase 0.",
            ]
        )
    return "\n".join(
        [
            "",
            "Next steps (greenfield):",
            f" 1. {invoke}",
            " 2. Run *elicit-requirements (recommended), then *create-prd and *create-stories.",
            " 3. Hand off to @system.arch for *create-sad.",
            " 4. When UI is in scope, invoke @ux.designer for *design-ux and approve ux.md.",
            " 5. Follow CHECKLIST.md Phase 1.",
        ]
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aamad",
        description=(
            "Install AAMAD framework artifacts, learn the crew workflow, "
            "and validate project-context gates."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    init_cmd = sub.add_parser("init", help="Copy artifacts into the destination folder.")
    init_cmd.add_argument(
        "--dest",
        type=Path,
        default=Path.cwd(),
        help="Output directory (defaults to current working directory).",
    )
    init_cmd.add_argument(
        "--ide",
        choices=IDE_CHOICES,
        default=None,
        help=(
            "Target IDE: cursor, claude-code, vscode, or kiro. "
            "Omit to choose interactively."
        ),
    )
    init_cmd.add_argument(
        "--mode",
        choices=MODE_CHOICES,
        default=None,
        help=(
            "Project mode: greenfield or brownfield. "
            "Omit to choose interactively; defaults to greenfield when not a TTY."
        ),
    )
    init_cmd.add_argument(
        "--runtime",
        choices=RUNTIME_CHOICES,
        default=None,
        help=(
            "Greenfield runtime adapter: crewai, claude-agent-sdk, cursor-sdk, "
            "or later. Omit to choose interactively on greenfield; skipped on "
            "brownfield. Non-TTY greenfield defaults to later (CrewAI until set)."
        ),
    )
    init_cmd.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow overwriting existing files.",
    )
    init_cmd.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview extracted files without writing.",
    )

    info_cmd = sub.add_parser(
        "bundle-info", help="Show the files bundled in the distribution."
    )
    info_cmd.add_argument(
        "--ide",
        choices=IDE_CHOICES,
        default="cursor",
        help="Which bundle to inspect: cursor (default), claude-code, vscode, or kiro (vscode and kiro use the cursor bundle).",
    )
    info_cmd.add_argument(
        "--verbose",
        action="store_true",
        help="Print one path per line instead of a summarized count.",
    )

    validate_cmd = sub.add_parser(
        "validate",
        help="Validate project-context artifacts against AAMAD quality gates.",
    )
    validate_cmd.add_argument(
        "--dest",
        type=Path,
        default=Path.cwd(),
        help="Project root containing project-context/ (default: cwd).",
    )
    validate_cmd.add_argument(
        "--phase",
        choices=PHASE_CHOICES,
        default="auto",
        help="Phase gate to enforce: auto (default), review, define, build, or deliver.",
    )

    graph_cmd = sub.add_parser(
        "graph",
        help="Build the golden-thread trace graph from project-context/ markdown.",
    )
    graph_cmd.add_argument(
        "--no-code", action="store_true",
        help="Read project-context/ only; skip scanning code and tests for aamad: citations.",
    )
    graph_cmd.add_argument(
        "--dest", type=Path, default=Path.cwd(),
        help="Project root containing project-context/ (default: cwd).",
    )
    graph_cmd.add_argument(
        "--out", type=Path, default=None,
        help=f"Where to write the graph (default: {DEFAULT_GRAPH_PATH} under --dest).",
    )
    graph_cmd.add_argument(
        "--json", action="store_true", help="Print the graph as JSON instead of a summary.",
    )

    trace_cmd = sub.add_parser(
        "trace",
        help="Show the thread for one record (ID), or list gaps with --gaps.",
    )
    trace_cmd.add_argument("id", nargs="?", default=None, help="Record ID, for example FR-002.")
    trace_cmd.add_argument(
        "--gaps", action="store_true",
        help="List orphans and breaks in the thread instead of tracing one record.",
    )
    trace_cmd.add_argument(
        "--strict", action="store_true",
        help="With --gaps, exit 1 when any gap is found (for CI).",
    )
    trace_cmd.add_argument(
        "--no-code", action="store_true",
        help="Read project-context/ only; skip scanning code and tests for aamad: citations.",
    )
    trace_cmd.add_argument(
        "--dest", type=Path, default=Path.cwd(),
        help="Project root containing project-context/ (default: cwd).",
    )
    trace_cmd.add_argument("--json", action="store_true", help="Print JSON.")

    impact_cmd = sub.add_parser(
        "impact",
        help="Show what may need to change if a record changes, and what it serves.",
    )
    impact_cmd.add_argument("id", help="Record ID, for example MD-001 or FR-007.")
    impact_cmd.add_argument(
        "--no-code", action="store_true",
        help="Read project-context/ only; skip scanning code and tests for aamad: citations.",
    )
    impact_cmd.add_argument(
        "--dest", type=Path, default=Path.cwd(),
        help="Project root containing project-context/ (default: cwd).",
    )
    impact_cmd.add_argument("--json", action="store_true", help="Print JSON.")

    coverage_cmd = sub.add_parser(
        "coverage",
        help="Per requirement: stories, criteria tested, and the code and tests citing it.",
    )
    coverage_cmd.add_argument(
        "--dest", type=Path, default=Path.cwd(),
        help="Project root containing project-context/ (default: cwd).",
    )
    coverage_cmd.add_argument(
        "--verbose", "-v", action="store_true",
        help="Also list untested criteria and the files citing each requirement.",
    )
    coverage_cmd.add_argument(
        "--strict", action="store_true",
        help="Exit 1 unless every requirement with criteria is covered (for CI).",
    )
    coverage_cmd.add_argument("--json", action="store_true", help="Print JSON.")

    tutorial_cmd = sub.add_parser(
        "tutorial",
        help="Learn the crew workflow from the terminal.",
    )
    tutorial_cmd.add_argument(
        "--dest",
        type=Path,
        default=Path.cwd(),
        help="Project folder to read when suggesting a next step (default: cwd).",
    )
    tutorial_cmd.add_argument(
        "--lesson",
        choices=[lesson.id for lesson in LESSONS],
        default=None,
        help="Walk one lesson instead of the full set.",
    )
    tutorial_cmd.add_argument(
        "--list",
        action="store_true",
        help="Print lesson ids and titles.",
    )
    tutorial_cmd.add_argument(
        "--print",
        dest="print_only",
        action="store_true",
        help="Print the study sheet without prompts.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        try:
            ide = resolve_ide(args.ide)
            mode = resolve_mode(args.mode)
            runtime = resolve_runtime(args.runtime, mode)
        except OnboardingNotInteractive as exc:
            print(exc, file=sys.stderr)
            return 2
        except OnboardingCancelled as exc:
            print(exc, file=sys.stderr)
            return 2
        paths = extract_artifacts(
            destination=args.dest,
            ide=ide,
            mode=mode,
            runtime=runtime,
            overwrite=args.overwrite,
            dry_run=args.dry_run,
        )
        if args.dry_run:
            print("Would create:")
        else:
            print("Created:")
        for path in paths:
            print(f" - {path}")
        if mode == "greenfield" or runtime != "later":
            print()
            print(format_runtime_note(runtime))
        print(format_next_steps(ide, mode))
        return 0

    if args.command == "bundle-info":
        installer = ArtifactInstaller(get_bundle_path(args.ide))
        files = installer.preview()
        if args.verbose:
            print("\n".join(files))
        else:
            print(f"{len(files)} files bundled ({args.ide})")
        return 0

    if args.command == "validate":
        result = validate_project(args.dest, phase=args.phase)
        print(format_report(result))
        return 0 if result.ok else 1

    if args.command == "graph":
        graph = _build(args)
        out = args.out if args.out is not None else args.dest / DEFAULT_GRAPH_PATH
        write_graph(graph, out)
        if args.json:
            print(json.dumps(graph.to_dict(), indent=2))
        else:
            print(format_summary(graph, out))
            if not args.no_code:
                print(format_code_summary(graph))
        return 0

    if args.command == "trace":
        graph = _build(args)
        if args.gaps:
            issues = find_gaps(graph) + code_gaps(graph)
            if args.json:
                print(json.dumps([asdict(i) for i in issues], indent=2))
            else:
                print(format_gaps(issues))
            return 1 if args.strict and issues else 0
        if not args.id:
            print("Give a record ID (for example FR-002) or --gaps.", file=sys.stderr)
            return 2
        return _print_query(graph, args.id.upper(), trace, format_trace, args.json,
                            "Code and tests (citing it or anything below it):")

    if args.command == "impact":
        graph = _build(args)
        return _print_query(graph, args.id.upper(), impact, format_impact, args.json,
                            "Code and tests that may need to change:")

    if args.command == "coverage":
        graph = attach_code(build_graph(args.dest), args.dest)
        result = coverage(graph)
        print(json.dumps(result, indent=2) if args.json else format_coverage(result, args.verbose))
        incomplete = any(r["status"] not in ("covered", "no criteria") for r in result["requirements"])
        return 1 if args.strict and incomplete else 0

    if args.command == "tutorial":
        interactive = (
            not args.print_only
            and not args.list
            and sys.stdin.isatty()
            and sys.stdout.isatty()
        )
        return run_tutorial(
            args.dest,
            lesson_id=args.lesson,
            list_only=args.list,
            interactive=interactive,
        )

    parser.error("Unknown command")
    return 2


def _build(args):
    graph = build_graph(args.dest)
    return graph if args.no_code else attach_code(graph, args.dest)


def _print_query(graph, node_id, query, formatter, as_json: bool, code_title: str) -> int:
    known = node_id in graph.nodes or any(
        node_id in (e.source, e.target) for e in graph.edges
    ) or any(node_id in r.ids for r in graph.code_refs)
    if not known:
        print(f"{node_id} is not in project-context/ (run `aamad graph` to list records).", file=sys.stderr)
        return 1
    result = query(graph, node_id)
    result["code"] = refs_for(graph, node_id)
    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print(formatter(result))
        print()
        print(format_refs(result["code"], code_title))
    return 0

if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
