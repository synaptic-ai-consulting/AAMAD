# AAMAD Discovery Decision Template

## Context & Instructions
Close Discover with a decision for a person to make. Owned by `@product-mgr` (`*prepare-discovery-decision`).
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Summarise and cite; add no new evidence. This file is the PRD's required input after a `go`.
Leave **Discovery Decision** at `pending`. The operator records go, repeat, pivot, or stop. This gate is advisory and unverified: the status records a decision; it does not prove who made it.

## Input Requirements

**Charter**: `project-context/0.discover/discovery-charter.md`  
**Findings**: `project-context/0.discover/findings.md`  
**Opportunities and tests**: `project-context/0.discover/opportunities.md`  
**Maps** (optional): `journey-map.md`, `service-blueprint.md`

## Discovery Decision — Generate All Sections Below

### 1. Problem and Evidence

- Problem statement (from the charter), revised if research changed it
- Research coverage: sessions, sources, user groups reached and not reached, including people easy to miss (access needs, low digital confidence, limited access to the main channel)
- Needs that matter most (UN-, status) and top pain points (PP-)

### 2. Confidence

One row per riskiest assumption behind the chosen solution, covering all four types: desirable, feasible, viable, effective. Confidence is a judgement from the evidence: **high** (tested with real participants or a working spike, clear result), **medium** (tested but mixed, or strong existing evidence), **low** (untested or inconclusive).

| AS- | Type | Status | Test (TS-) and evidence (EV-) | Confidence | Why |
|-----|------|--------|-------------------------------|------------|-----|
| AS-001 | desirable | confirmed | TS-001, EV-020 | high | 5 of 6 met the threshold |

### 3. Options

Options are the solutions considered for the target opportunity (from `opportunities.md`).

| Solution (SOL-) | Opportunity (OP-) | Outcomes (OUT-) | What we know (TS-, EV-) | What remains uncertain |
|-----------------|-------------------|-----------------|-------------------------|------------------------|
| SOL-002: … | OP-002 | OUT-001 | … | … |
| SOL-001: No change | OP-002 | — | … | … |

### 4. Readiness for Define

Mark each yes, no, or partly, with IDs. `@product-mgr` drafts; the operator confirms the last two.

- [ ] Target opportunity and chosen solution confirmed (OP-, SOL-)
- [ ] Critical desirable, feasible, viable, and effective assumptions confirmed, or accepted with conditions (AS-)
- [ ] Hard constraints known, with owners (CON-)
- [ ] Every outcome has a measure, with a baseline or a plan to get one (OUT-, M-)
- [ ] People not reached are named, with what that means for confidence
- [ ] Worth the cost to the organisation (operator)
- [ ] The team has the people, time, and budget for Define and Build, including more research (operator)

Anything not yes is either a condition on `go` or a reason to `repeat`.

### 5. Recommendation

- Recommended option and why, with conditions on proceeding
- Unintended effects to watch for, and who they would affect
- Constraints Define must respect (CON-)
- Outcomes and measures Define carries into Must prove (OUT-, M-)
- Assumptions still untested, and when to test them

### Discovery Decision

The operator records the decision after reading this document.

- **Status**: pending
- **Target opportunity and chosen solution** (go): OP- and SOL-
- **Conditions**: (operator)
- **Decided by** (role) and **date**: (operator)
- **Next round** (repeat): unresolved AS-, what the round will do, and what result would be enough to decide
- **Reason** (pivot or stop): what changed, or what would reopen this

Allowed status values: `pending` | `go` | `repeat` | `pivot` | `stop`

## Sources

- Discover artifacts and IDs cited

## Assumptions

- Framing choices not directly supported by evidence

## Open Questions

- Questions the operator must answer before Define

## Audit

- Timestamp, persona id (`product-mgr`), action (`prepare-discovery-decision`)
