# AAMAD Discovery Decision Template

## Context & Instructions
Close Discover with a decision for a person to make. Owned by `@product-mgr` (`*prepare-discovery-decision`).
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Summarise and cite; add no new evidence. This file is the PRD's required input after a `go`.
Leave **Discovery Decision** at `pending`. The operator records go, pivot, or stop. This gate is advisory and unverified: the status records a decision; it does not prove who made it.

## Input Requirements

**Charter**: `project-context/0.discover/discovery-charter.md`  
**Findings**: `project-context/0.discover/findings.md`  
**Opportunities and tests**: `project-context/0.discover/opportunities.md`  
**Maps** (optional): `journey-map.md`, `service-blueprint.md`

## Discovery Decision — Generate All Sections Below

### 1. Problem and Evidence

- Problem statement (from the charter), revised if research changed it
- Research coverage: sessions, sources, user groups reached and not reached
- Needs that matter most (UN-, status) and top pain points (PP-)

### 2. Assumptions

| AS- | Status | Evidence or test (EV- / TS-) |
|-----|--------|------------------------------|
| AS-001 | confirmed | TS-001 |

### 3. Options

Options are the solutions considered for the target opportunity (from `opportunities.md`).

| Option (solution) | Opportunity (OP-) | Outcomes (OUT-) | What we know (TS-, EV-) | What remains uncertain |
|-------------------|-------------------|-----------------|-------------------------|------------------------|
| A: … | OP-001 | OUT-001 | … | … |
| No change | OP-001 | — | … | … |

### 4. Recommendation

- Recommended option and why, with conditions on proceeding
- Unintended effects to watch for, and who they would affect
- Constraints Define must respect (CON-)
- Outcomes and measures Define carries into Must prove (OUT-, M-)
- Assumptions still untested, and when to test them

### Discovery Decision

The operator records the decision after reading this document.

- **Status**: pending
- **Target opportunity and chosen solution** (go): OP- ID and solution
- **Conditions**: (operator)
- **Decided by** (role) and **date**: (operator)
- **Reason** (pivot or stop): what would reopen this

Allowed status values: `pending` | `go` | `pivot` | `stop`

## Sources

- Discover artifacts and IDs cited

## Assumptions

- Framing choices not directly supported by evidence

## Open Questions

- Questions the operator must answer before Define

## Audit

- Timestamp, persona id (`product-mgr`), action (`prepare-discovery-decision`)
