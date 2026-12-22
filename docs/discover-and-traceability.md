# Discover Phase and Traceability

Status: Discover is built on branch `explore/discover-phase` (not yet merged or released). Traceability Phases A and B are done; Phases C and D are not started.

This note records what the Discover phase does, the decisions behind it, and the plan to trace every output back to the outcome it serves.

---

## Part 1: The Discover phase so far

### Purpose

Discover is an optional Phase 0 before Define. It answers one question: **are we solving the right problem?** It finds out about users, the service, and its constraints, chooses one opportunity to pursue, and tests the riskiest assumptions with throwaway prototypes before any requirements are written.

Agents draft and synthesise. People recruit participants, run sessions, sign off consent, judge the synthesis, and make every decision.

### Workflow

All artifacts are saved under `project-context/0.discover/`. Each step ends at a checkpoint where a person reviews or decides.

| Step | Persona | Actions | Output | Checkpoint |
|------|---------|---------|--------|------------|
| 1. Frame | `@product-mgr` | `*frame-discovery`, `*define-outcomes` | `discovery-charter.md` | Operator reviews problem, assumptions, outcomes |
| 2. Plan | `@user.researcher` | `*plan-research`, `*draft-screener`, `*draft-consent`, `*draft-guide` | `research-plan.md`, `discussion-guide.md` | Operator approves plan and consent, then runs sessions |
| 3. Understand | `@user.researcher` | `*cluster-findings`, `*synthesise` | `findings.md` | Operator corrects themes, then judges synthesis |
| 3. Understand | `@service.designer` | `*map-journey`, `*blueprint-service`, `*map-constraints` | `journey-map.md`, `service-blueprint.md` | — |
| 4. Test | `@service.designer` | `*discover-opportunities` | `opportunities.md` (tree and target comparison) | Operator and `@product-mgr` choose the target opportunity |
| 4. Test | `@service.designer` | `*design-assumption-test`, `*build-prototype` | `opportunities.md`, `prototypes/TS-NNN/` | Operator runs the tests |
| 4. Test | `@user.researcher` | `*record-test-results` | `opportunities.md`, `findings.md` | — |
| 5. Decide | `@product-mgr` | `*prepare-discovery-decision` | `discovery-decision.md` | Operator records go, repeat, pivot, or stop |

**1. Frame.** The charter records:
- the problem (naming no solution) and the goal
- user groups (UG-), including people who run or support the service
- risky assumptions (AS-), rated high, medium, or low
- outcomes (OUT-), layered by control:
  - stage and service outcomes, which the team owns
  - organisation outcomes (business, policy, or mission), which it influences
  - optional wider impact, which it contributes to
- measures (M-) for each outcome

**2. Plan and research.**
- Each research objective names the assumptions it targets.
- The sample names people who are easy to miss.
- Consent has separate opt-ins for taking part, recording, AI transcription, and AI-assisted analysis.
- People run sessions and write anonymised notes in `sessions/S-NNN.md`. Recordings, consent forms, and the participant key stay outside the repository.

**3. Understand.**
- The researcher records their own hypotheses and observations (the researcher brief) before any agent synthesis.
- Synthesis turns session notes into:
  - evidence (EV-)
  - themes (TH-)
  - needs (UN-), solution-free and in the user's words
  - pain points (PP-)
- Themes are checked against the researcher brief.
- The service designer maps the journey: four to eight verb-led stages, each scored from -2 to +2 with cited evidence.
- When the cause sits behind the interface, the designer writes a service blueprint and records constraints (CON-).

**4. Opportunities and tests.**
- Needs and pain points become an opportunity tree (OP-), with journey stages at the top level.
- Opportunities are problems, not solutions. If a problem has only one possible answer, it is a solution in disguise.
- Siblings are compared on size, customer importance, organisational fit, and market position, as written judgements with no scores or effort.
- The operator and `@product-mgr` choose one target opportunity.
- The target gets at least three solutions (SOL-), including "no change" and one option that is not software. Each cites the target opportunity and the outcome it should move.
- Each solution is broken into assumptions of four types, and only the riskiest are tested:

| Type | Means | Tested by |
|------|-------|-----------|
| Desirable | Meets user needs; acceptable to stakeholders; acceptable security, privacy, and harm risks | Concept test with users; stakeholder review; security or privacy review |
| Feasible | Legal; practically possible for the people and processes that would run it; technically possible | Check with the constraint's owner; walkthrough or concierge run; timeboxed spike reviewed by `@system.arch` |
| Viable | Affordable to build and run; cuts costs or earns more than it costs | Desk check with the operator |
| Effective | Delivers the target outcomes and moves their measures | Behavioural test against a leading measure, compared with the baseline |

Pass and fail thresholds are written before each test. Prototypes are rough, labelled NONPRODUCTION, and never used as application code. Usability testing of a real design comes after Define.

**5. Decide.** The decision document holds:
- research coverage, including who was not reached
- a confidence table, rating each riskiest assumption high, medium, or low with a reason
- the solution options (SOL-) for the target opportunity
- a readiness checklist
- a recommendation

The operator records one of:

| Status | Meaning |
|--------|---------|
| `go` | The decision becomes the PRD's required input; every user-facing story cites a user need |
| `repeat` | Same problem, not enough evidence yet; record what the next round will do and what result would be enough |
| `pivot` | Evidence pointed elsewhere; revise the charter or go back up the opportunity tree |
| `stop` | Record why, and what would reopen it |

### What was added or changed

**New files**
- Personas: `.cursor/agents/user-researcher.md`, `.cursor/agents/service-designer.md`.
- Rule: `.cursor/rules/discover-workflow.mdc`. It is the single source for Discover rules. Discover's IDs are in the shared ID dictionary in the core rule `.cursor/rules/traceability.mdc` (see [Traceability core](#traceability-core)).
- Skills: `research-synthesis`, `service-mapping`, `assumption-testing`.
- Templates:
  - `discovery-charter`
  - `research-plan`
  - `discussion-guide`
  - `session-notes`
  - `findings`
  - `journey-map`
  - `service-blueprint`
  - `opportunities`
  - `discovery-decision`
- Prompt: `.cursor/prompts/prompt-phase-0-discover` (`/phase-0-discover` in Claude Code).

**Changed files**
- `@product-mgr` gains `*frame-discovery`, `*define-outcomes`, and `*prepare-discovery-decision`.
- After a `go`, the decision is the PRD's required input, scoped to the target opportunity and chosen solution.
- Golden thread through Define: requirements (FR-) cite the chosen SOL- and UN-; user stories gain **Serves needs** (UN-), **Delivers solution** (SOL-), **Implements requirements** (FR-), and **Justification** (for work with no user); acceptance criteria (AC-) cite FR- and, once it exists, the story.
- `@ux.designer` may read findings and the journey map; `@system.arch` may read the service blueprint and constraints.
- `aamad validate --phase discover` gives warnings only:
  - missing artifact sections
  - a missing or unknown decision status
  - prototypes not marked NONPRODUCTION
  - after a `go`, stories that cite no need or justification, cite a need missing from `findings.md`, or (when user-facing) cite no SOL- or one missing from `opportunities.md`
- New commands `aamad graph`, `aamad trace <ID>`, `aamad trace --gaps [--strict]`, and `aamad impact <ID>` (Part 2). `project-context/.gitignore` keeps the generated `trace.json` out of git.
- Converters for Claude Code, VS Code Copilot, and Kiro include the new files; the bundles are rebuilt.
- Fix: the Kiro install test now resolves the temporary directory, so it passes on macOS.

**Commits on the branch**

| Commit | Summary |
|--------|---------|
| `43f9934` | Add an optional Discover phase before Define |
| `d954317` | Ignore local reference material |
| `1d923ea` | Concept testing, research practice, and opportunity tree |
| `8d9db04` | Sector-neutral outcomes, repeat status, and confidence before Define |
| `8727878` | Fix Kiro install test on macOS |
| `0860685` | Name organisation outcomes as business, policy, or mission outcomes by sector |
| `463c897` | Type assumptions as desirable, feasible, viable, or effective |
| `d37fa72` | Golden thread phase A: solution IDs and parent links through Define |
| `38fea7d` | Track `docs/` and add this write-up |
| `ae5c87a` | Golden thread phase B: `aamad graph`, `trace`, and `impact` |
| `3a46ddf` | Keep the generated trace graph out of git; add a strict gap check |

Tests: 192 pass.

### Key decisions and why

| Decision | Why |
|----------|-----|
| Discover is optional and the gate is advisory | Teams adopt it gradually; a status in markdown records a decision but cannot prove who made it |
| One rule holds all Discover rules and IDs | Personas, skills, and templates point to it instead of repeating it, so there is one place to change |
| People decide; agents never record approvals | Research ethics and accountability. Agents can invent plausible content, so every claim must cite an ID |
| Synthetic data is rehearsal only | Generated users can rehearse a guide but never validate a need |
| Consent for AI analysis is separate | Participants may agree to take part but not to AI processing of their words |
| Researcher brief before synthesis | Agent synthesis is checked against human judgement instead of replacing it |
| Concept tests, not usability tests | Discover tests whether an idea meets a need; testing whether a design is usable needs a design, which comes after Define |
| Choose one target opportunity by comparing siblings | Keeps focus; written judgements are more honest than scores; effort is unknown before there is a solution |
| Four assumption types, each with its own test method | Desirability can be tested with users. Feasibility, viability, and effectiveness cannot be confirmed by what people say |
| Outcome levels defined by control, not sector | Works for both public and private organisations; the top level is optional for small products |
| `repeat` separate from `pivot` | Thin evidence and a change of direction are different situations and need different records |
| Each record cites only its direct parent | The full thread is derived, so there is one link to maintain per record and no conflicting copies |
| The trace graph is generated, not committed | Markdown is the source of truth; a committed graph would drift and cause merge conflicts |

### Known limits

- The gate is unverified, and the validator only warns.
- Effectiveness rarely reaches more than medium confidence in Discover. The rest is carried into the PRD's Must prove.
- **Traceability stops at acceptance criteria.** Requirements, stories, and acceptance criteria link back to solutions, needs, and outcomes (Part 2, Phases A and B), but tests, code, and results after launch do not yet link in (Phase C).
- `aamad trace --gaps` reports research records (participants, sessions) as never defined when a project has no research plan. This is accurate but noisy for teams that skip those documents.
- `aamad validate` uses its own simpler checks rather than the trace graph.

---

## Part 2: Traceability plan

### Goal

Organisations should judge work by outcomes, not outputs. Every output should be traceable to the outcome it contributes to, and every outcome should show what is working towards it. The thread should answer, in both directions:

- **Down:** outcome → opportunity → solution → requirement → story and acceptance criterion → test (and, later, code).
- **Up:** why does this story, requirement, or test exist, and what evidence supports it?
- **Change:** if this record changes, what else is affected?

### Principles

1. **Markdown is the source of truth.** People and agents edit the artifacts. The trace graph is generated from them and never edited by hand, so it cannot drift.
2. **Each record cites only its direct parent.** The full thread is derived from these links, which keeps upkeep low and avoids conflicting copies.
3. **Each ID is defined once.** A record is defined in the file listed for it in the ID dictionary; other mentions are citations.
4. **Links are claims.** The graph shows each record's status (assumed or validated) and confidence, so weak links look weak.
5. **Contribution, not causation.** The graph shows how work contributes to an outcome, together with measures. It never says a feature caused an outcome.

### Current state of links

| Link | Status |
|------|--------|
| EV- → S- / SRC- / TS- | Defined in `findings.md` |
| TH- → EV- | Defined |
| UN- → EV-, TH-, UG- | Defined |
| PP- → UN- | Defined |
| OP- → UN- / PP-, OUT-, parent OP-, CON- | Defined |
| OUT- → UN-, higher OUT- | Defined |
| M- → OUT- | Defined |
| TS- → AS-; EV- → TS- | Defined |
| SOL- → OP-, OUT- | Done in Phase A |
| AS- → SOL- | Done in Phase A |
| US- → UN- | Defined and validated after `go` |
| US- → solution | Done in Phase A |
| FR- → SOL-, UN-; US- → FR-; AC- → FR- (and US-) | Done in Phase A |
| Test → AC- | **Missing** (Phase C) |
| Result after launch → M- | **Missing** (Phase C) |

---

### Phase A: Complete the links in the documents (done)

Define writes the system description (FR-, AC-) before stories, so links follow that order: requirements cite the solution and need, stories cite the requirements, and acceptance criteria cite requirements (plus the story once it exists).

Goal: every record from evidence to acceptance criterion cites its parent, so the thread is complete in markdown.

**Changes**

1. **New ID `SOL-` (solution).**
   - Add a row to the ID dictionary (now in `traceability.mdc`). Key fields: description, the OP- it addresses (the target), the OUT- it should move, and whether it is "no change" or not software. It lives in `opportunities.md`.
   - In `opportunities-template.md`, give Candidate Solutions an ID column (`SOL-001` …) and an `Opportunity (OP-)` column. Riskiest Assumptions and the assumption columns cite `SOL-` instead of free text.
   - In `discovery-decision-template.md`, Options cite `SOL-`. The Discovery Decision records the target `OP-` and the chosen `SOL-`.
   - The `assumption-testing` skill, the `@service.designer` persona, and `@product-mgr`'s `*prepare-discovery-decision` use `SOL-`.

2. **Stories cite the solution.**
   - `user-story-template.md`: add **Delivers solution**: `SOL-` (required after a `go` for user-facing stories, alongside **Serves needs**: `UN-`).
   - `@product-mgr`: stories after a `go` cite the chosen `SOL-` and at least one `UN-`.

3. **Requirements and acceptance criteria cite stories.**
   - `system-description-template.md`: the FR- and AC- tables gain a `Story (US-)` column.
   - `sfs-template.md`: the Traceability section lists the `US-` and `FR-` covered.

4. **Rule text.**
   - Add the linking principle to `discover-workflow.mdc` (it now lives in `traceability.mdc` too): "each record cites its direct parent; the thread is derived".
   - Extend the chain: evidence → needs → opportunity → solution → stories → requirements and acceptance criteria → tests → outcomes and measures.

5. **Validator.**
   - After a `go`, warn when a user-facing story cites no `SOL-`, or cites a `SOL-` missing from `opportunities.md`.
   - This extends the existing `_check_story_needs`.

6. **Docs and packaging.** Update README, CHECKLIST, and CHANGELOG, rebuild the bundles, and update the converter tests if template lists change.

**Done when**
- Templates and rules define `SOL-`, and every link in the "Current state" table except Phase C items exists.
- The validator warns on missing or unknown `SOL-` in stories after a `go`.
- Tests cover the new checks, and the full suite passes.

---

### Phase B: Trace graph and queries (done)

Goal: generate the graph from the markdown and answer trace, gap, and impact questions from the command line. Built as `src/aamad/trace.py`, with commands in `src/aamad/cli.py` and tests in `tests/test_trace.py`.

**Data model** (`project-context/trace.json`, generated and ignored by git):

```json
{
  "generated": "2026-12-12T10:00:00Z",
  "nodes": [
    {"id": "UN-001", "type": "user need", "file": "project-context/0.discover/findings.md",
     "line": 14, "label": "I need to know what's missing so that I submit once", "status": "validated"}
  ],
  "edges": [
    {"from": "OP-001", "to": "UN-001", "rel": "evidence",
     "file": "project-context/0.discover/opportunities.md", "line": 5}
  ],
  "issues": [
    {"level": "warning", "id": "OP-001", "message": "defined more than once (…)"}
  ]
}
```

- An edge points from child to parent: from the record that cites to the record it cites.
- `rel` is the column header the citation sits under, without its ID hint: "Parent (OP-)" gives `parent`, "Affects (OUT-)" gives `affects`. In a record file it is the text before the colon on the line ("Delivers solution: SOL-002" gives `delivers solution`).

**Parsing rules (as built)**

1. Scan `project-context/**/*.md`.
2. **Defining records in a table:** a table whose first header cell is `ID` defines one record per row, the ID in its first cell. This replaced the planned per-prefix file list, so there is no second lookup table to maintain.
3. **Annotating records in a table:** a table whose first header cell is a bare prefix (such as `AS-`) adds edges from the record in its first cell without defining it.
4. **Other tables are ignored**, such as the target-opportunity comparison, so they do not create false links.
5. **Defining a record in a file:** a file named after an ID, such as `user-stories/US-004.md`, defines that ID; its first heading is the label.
6. **Prefixes** come from one table in code that mirrors the ID dictionary. A test checks that the two agree, and only those prefixes count, so tokens like `UTF-8` are never read as records.

**Commands**

| Command | Output |
|---------|--------|
| `aamad graph` | Writes `project-context/trace.json`, and reports counts per record type and the number of issues |
| `aamad trace <ID>` | The thread for one record: up (what it cites, towards evidence and outcomes) and down (what cites it, towards delivery) |
| `aamad trace --gaps [--strict]` | Orphans and breaks (below); `--strict` exits 1 on any gap, for CI |
| `aamad impact <ID>` | What may need to change (everything that cites it, directly or indirectly), grouped by type, and what is at stake (the needs, opportunities, solutions, and outcomes it serves) |
| Options | `--dest` for the project root, and `--json` on every command so agents can use the output |

Example, from the test fixture (abridged; records the fixture never defines, such as sessions and participants, are left out):

```
$ aamad trace SOL-002
SOL-002  Checklist before submission  (solution)
  defined in project-context/0.discover/opportunities.md:15

Up (what it cites, towards evidence and outcomes):
  [should move] OUT-001  Applicants submit complete applications  (outcome)
    [contributes to] OUT-002  Lower cost to serve  (outcome)
    [linked needs] UN-001  I need to know what's missing so that I submit once  (user need, validated)
      [evidence] EV-002  Rejected for missing proof  (evidence)
  [opportunity] OP-002  I don't know what proof counts  (opportunity)
    [evidence] PP-001  Finds out about gaps only after rejection  (pain point)
    [parent] OP-001  I can't tell what's still missing  (opportunity)

Down (what cites it, towards delivery):
  [delivers] FR-001  Show a checklist of required proof  (requirement)
    [implements requirements] US-001  See what proof is missing  (user story)
      [story] AC-001  Given a draft, when I open it, then missing proof is listed  (acceptance criterion)
```

Each record appears once. Because outcomes cite the needs they are linked to, tracing up from a solution also shows those needs and their evidence.

**Gap checks (as built)**
- A cited ID that is never defined, or an ID defined twice.
- A validated need that no opportunity addresses (once opportunities exist).
- An opportunity or solution that reaches no outcome, directly or through its parents.
- An outcome with no measure.
- A story that cites no need, solution, requirement, or justification.
- A requirement with no acceptance criterion (once acceptance criteria exist).
- A parent loop in the opportunity tree.

Planned but not built: a missing chosen solution after a `go` (the validator covers stories, not the decision itself), and a story with no acceptance criterion (story criteria are written inside the story file, not as AC- records).

**Integration**
- The Discover rule tells agents to run `aamad impact <ID>` before changing or retiring a record that others cite.
- `aamad validate` keeps its own checks for now; moving it onto the graph is left for later.

**Tests:** parser (definition tables, annotation tables, ignored tables, record files, unknown prefixes), each gap rule, `trace` and `impact` on a fixture project, the CLI including `--json`, `--strict`, unknown IDs, an empty project, and the prefix table against the ID dictionary.

---

### Traceability core

The graph, `trace`, `impact`, and the Define links ship on their own, without Discover, so later checks (such as code against spec) can build on them.

- **Core rule** `.cursor/rules/traceability.mdc` holds the shared ID dictionary, the citation rules, how records are read, and the commands. It defines Define's records: the source bucket items (MD-, MN-, MC-, MP-), FR-, NFR-, US-, and AC-. FR- cites its source bucket item, stories cite the FR- they implement, and AC- cites FR- and, once stories exist, US-.
- **Core gap rules:** undefined or duplicate IDs, requirements without acceptance criteria, and stories that cite no requirement.
- **Discover extends the core.** Its prefixes are added to the same dictionary and to the prefix table in `trace.py`, the story rule also accepts UN-, SOL-, OUT-, and CON-, and the Discover gap rules (needs no opportunity addresses, opportunities or solutions that reach no outcome, outcomes without measures, parent loops) are added. The core tests use Define-only fixtures; the Discover tests (`tests/test_trace_discover.py`) use the full thread.

---

### Later phases (not planned in detail)

- **Phase C: code and results.**
  - Tests cite AC- in their name or docstring.
  - API operations carry `x-aamad-trace: [US-004]` in the OpenAPI spec.
  - UI components carry a one-line `aamad: US-004` comment.
  - A results record (RES-) after launch cites M- with actual against target, and produces new EV-.
  - The graph then reaches code and closes the loop back to outcomes.
- **Phase D: dashboard.**
  - `aamad graph --html` writes a static page with no server. It has three views:
    - an outcome tree with coverage and evidence strength
    - which needs are met, and by what
    - an impact explorer
  - It is only as good as the links, which is why it comes last.

### Open questions

1. Should blueprint actors and systems get IDs (for example, ACT- and SYS-), so that the delivery level (systems, APIs, data) joins the same graph in Phase C?
2. ~~Should `trace.json` be committed?~~ Decided: no. It is generated on demand and ignored through `project-context/.gitignore`. Reviewers see link changes in the markdown diff, and `aamad trace --gaps --strict` fails CI on breaks. A snapshot for a release can be generated and attached to the release.
3. Should Define's FR- and AC- IDs be required to cite US- in every project, or only after a Discover `go`?
