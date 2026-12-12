# AAMAD Opportunities and Assumption Tests Template

## Context & Instructions
Turn needs and pain points into options, then test the riskiest assumption behind each. Owned by `@service.designer` (`*discover-opportunities`, `*design-assumption-test`); results by `@user.researcher` (`*record-test-results`). Method: `.cursor/skills/assumption-testing/SKILL.md`.
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Include "no change" and non-technical options. Set each pass/fail threshold before the test runs. A person runs every test with real participants.

## Input Requirements

**Charter**: `project-context/0.discover/discovery-charter.md` (OUT-, AS-)  
**Findings**: `project-context/0.discover/findings.md` (UN-, PP-)  
**Blueprint** (optional): `project-context/0.discover/service-blueprint.md` (CON-)

## Opportunities — Generate All Sections Below

### 1. Opportunities

| ID | Opportunity | Contributes to (OUT-) | Addresses (UN- / PP-) | Constraints (CON-) | Relies on (AS-) |
|----|-------------|-----------------------|-----------------------|--------------------|-----------------|
| OP-001 | … | OUT-001 | UN-001, PP-002 | CON-001 | AS-004 |
| OP-002 | No change | — | — | — | — |

### 2. Riskiest Assumptions

Ranked by how much the decision depends on them and how little evidence there is.

| AS- | Opportunity (OP-) | Risk | Evidence so far | Test next? |
|-----|-------------------|------|-----------------|------------|
| AS-004 | OP-001 | high | none | yes |

### 3. Assumption Tests

One block per TS-. Fill **Result** only after a person has run the test.

#### TS-001: tests AS-004

- **Method**: [for example, moderated test of a clickable prototype with 5 participants from UG-001]
- **Prototype**: `project-context/0.discover/prototypes/TS-001/` (nonproduction)
- **Pass if** (set before the test): …
- **Fail if**: …
- **Result**: (after the test) passed | failed | inconclusive, with evidence EV- (origin TS-001)
- **Assumption status**: (proposed by `*record-test-results`)

## Sources

- Charter, findings, blueprint IDs used

## Assumptions

- Opportunity framings not yet tested

## Open Questions

- Tests that could not be run, and why

## Audit

- Timestamp, persona id (`service-designer` | `user-researcher`), action (`discover-opportunities` | `design-assumption-test` | `record-test-results`)
