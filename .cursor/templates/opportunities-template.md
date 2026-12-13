# AAMAD Opportunities and Assumption Tests Template

## Context & Instructions
Work down a tree: outcome → opportunity → target opportunity → solutions → assumption tests. Owned by `@service.designer` (`*discover-opportunities`, `*design-assumption-test`); results by `@user.researcher` (`*record-test-results`). Method: `.cursor/skills/assumption-testing/SKILL.md`.
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. An opportunity is an unmet need, pain point, or desire, not a solution. The target opportunity is chosen by `@product-mgr` with the operator. Set each pass/fail threshold before the test runs. A person runs every test with real participants.
Start a rough tree after three or four sessions and revisit it every three or four more. Expect the first version to be messy; the top level settles, and refinement happens lower down.

## Input Requirements

**Charter**: `project-context/0.discover/discovery-charter.md` (OUT-, AS-, business goals)  
**Findings**: `project-context/0.discover/findings.md` (UN-, PP-, counts)  
**Journey map**: `project-context/0.discover/journey-map.md` (stages are the top level of the tree)  
**Blueprint** (optional): `service-blueprint.md` (CON-)

## Opportunities — Generate All Sections Below

### 1. Opportunity Tree

Top level: the journey stages. Each opportunity sits under the stage where it happened. A child opportunity is a smaller part of its parent; siblings are distinct but similar. Break a large opportunity into children until each is small enough to solve.

Phrase each as the user or organisation would say it ("I can't tell what's still missing"). Test: is there more than one way to address it? If not, it is a solution in disguise; write the opportunity underneath it.

| ID | Opportunity | Stage | Parent (OP-) | Affects (OUT-) | Evidence (UN- / PP-) | Source | Constraints (CON-) |
|----|-------------|-------|--------------|----------------|----------------------|--------|--------------------|
| OP-001 | … | 2. … | — | OUT-001 | UN-001 | sessions | CON-001 |
| OP-002 | … | 2. … | OP-001 | OUT-001 | PP-002 | sessions | — |
| OP-003 | … | 3. … | — | OUT-001 | — | existing sources only | — |

**Source**: `sessions` when heard in research sessions; `existing sources only` when it rests only on SRC- (analytics, support data, reports). Opportunities from existing sources only are prompts for the next research round, not candidates for the target.

### 2. Target Opportunity

Compare siblings, not the whole tree: assess the top-level branches, pick one, then compare only its children, and repeat until you reach one small opportunity. No scores or formulas; the factors will disagree, and a short written judgement is more honest than a number. Leave effort out; there is no solution yet.

| Level | Siblings compared (OP-) | Size (how many, how often; n of N) | Customer (importance; satisfaction with today's workaround) | Organisation (fit with charter goals) | Market (position) | Chosen and why |
|-------|-------------------------|-------------------------------------|------------------------------------------------------------|---------------------------------------|-------------------|----------------|
| Top | OP-001, OP-003 | … | … | … | … | OP-001: … |
| OP-001 | OP-002, OP-004 | … | … | … | … | OP-002: … |

- **Target opportunity**: OP-NNN
- **Confirmed by** (`@product-mgr` with the operator; role) and **date**: (person)
- This is a reversible choice. If tests show it was wrong, go back up the tree and choose again.

### 3. Candidate Solutions (target opportunity only)

At least three, including "no change" and one that is not software (policy, process, content, training). Compare them side by side rather than judging one in isolation.

| ID | Solution | Opportunity (OP-) | Should move (OUT-) | Relies on (AS-) | Possible unintended effects | Who is affected |
|----|----------|-------------------|--------------------|-----------------|------------------------------|-----------------|
| SOL-001 | No change | OP-002 | — | — | … | — |
| SOL-002 | … | OP-002 | OUT-001 | AS-004, AS-005 | more work for frontline staff | UG-002 |
| SOL-003 | … (not software) | OP-002 | OUT-001 | AS-006 | … | … |

Number solutions SOL-001, SOL-002, … and never reuse an ID. Stories and requirements after a `go` cite the chosen SOL-.

Assumption types, all four needed for a solution to be worth pursuing: **desirable** (meets user needs, is acceptable to stakeholders such as leadership, partners, regulators, or the public, and carries acceptable security, privacy, and harm risks), **feasible** (legal, practically possible for the people and processes that would run it, and technically possible), **viable** (affordable to build and run, and cuts costs or earns more than it costs), **effective** (delivers the target outcomes, OUT-, and moves their measures, M-). Phrase each as something that must be true, specific to people's behaviour ("operators will check the status before calling").

Unintended effects to check: extra burden on staff or users, gaming, exclusion of some users, problems moving elsewhere, loss of trust.

### 4. Riskiest Assumptions

Riskiest = critical to the solution working, with little evidence. Test only these. The ranking is a judgement, not a probability.

| AS- | Solution (SOL-) | Type | How critical | Evidence so far | Test next? |
|-----|-----------------|------|--------------|-----------------|------------|
| AS-004 | SOL-002 | desirable | high | none | yes |

### 5. Assumption Tests

One block per TS-. Fill **Result** and **Concept Reactions** only after a person has run the test.
Method follows the assumption type: concept test and stakeholder or security review (desirable); check with the constraint's owner, a walkthrough with the people who would run it, or a spike reviewed by `@system.arch` (feasible); desk check (viable); behavioural test against a leading measure (effective).
A concept test checks whether a solution meets the need and is worth pursuing. It is not a usability test; usability testing comes after Define.

#### TS-001: tests AS-004

- **Method**: [for example, concept test of two paper sketches with six participants from UG-001]
- **Concepts**: C1, C2 in `project-context/0.discover/prototypes/TS-001/` (nonproduction)
- **Pass if** (set before the test): [for example, at least 4 of 6 explain, unprompted, how C1 would fit what they do today]
- **Fail if**: …

**Concept Reactions** (one row per participant per concept, from session notes)

| Participant (P-) | Concept | Meets the need? (yes / partly / no) | Main objection | Evidence (EV-) |
|------------------|---------|-------------------------------------|----------------|----------------|
| P-001 | C1 | partly | … | EV-020 |

Summary per concept: C1 n of N yes; C2 n of N yes.

- **Result**: passed | failed | inconclusive, against the threshold above

For a spike, check, review, or desk check, replace Concept Reactions with **Findings**: the question asked, the timebox, what was tried, and the answer, each with EV-.
- **Assumption status**: (proposed by `*record-test-results`)

## Sources

- Charter, findings, journey, and blueprint IDs used

## Assumptions

- Opportunity framings and solutions not yet tested

## Open Questions

- Tests that could not be run, and why

## Audit

- Timestamp, persona id (`service-designer` | `user-researcher`), action (`discover-opportunities` | `design-assumption-test` | `record-test-results`)
