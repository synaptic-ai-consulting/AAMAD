# AAMAD Journey Map Template

## Context & Instructions
Map how one user group moves through one scenario, across channels and touchpoints. Owned by `@service.designer` (`*map-journey`). Method: `.cursor/skills/service-mapping/SKILL.md`.
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Map the current state unless the operator asks for a future state. Every cell about what users do, think, or feel cites EV-, UN-, or PP- from `findings.md`; unsupported cells are `assumed`.
Draw the figure with `.cursor/skills/draw-diagram/SKILL.md` under `project-context/diagrams/service-designer/`. The table stays the source of truth.

## Input Requirements

**User group**: UG- from `discovery-charter.md`  
**Scenario**: [what the user is trying to get done]  
**Start / end**: [trigger] → [result]  
**State**: [current | future (hypothesis)]

## Journey Map — Generate All Sections Below

### 1. Scope

- User group, scenario, start and end
- Channels and touchpoints in scope, and what is not covered

### 2. Stages

Stages are verb-led and in time order, usually four to eight. Keep each cell short enough to scan.

| Stage | User goal | Actions | Touchpoints / channels | Thinking and feeling | Needs (UN-) | Pain points (PP-) | Evidence (EV-) |
|-------|-----------|---------|------------------------|----------------------|-------------|-------------------|----------------|
| 1. … | … | … | … | … | UN-001 | PP-001 | EV-003 |

### 3. Experience Curve

One row per stage. The score must follow from the evidence, not from storytelling.

| Stage | Score (-2 to +2) | Label (1–3 words) | Why (one sentence, cites EV- or PP-) |
|-------|------------------|-------------------|--------------------------------------|
| 1. … | -1 | Uncertain | … (EV-003) |

### 4. Moments That Matter

- Stages where the experience is won or lost, and why (PP-, UN-)

### 5. Opportunities Spotted

Draft notes only, phrased as problems worth solving, not features. Every major pain point gets at least one. `*discover-opportunities` turns them into OP- in `opportunities.md`.

| Pain point (PP-) | Opportunity spotted |
|------------------|---------------------|
| PP-001 | … |

### 6. Future State (only if asked)

A hypothesis, not a requirement. One row per actor or system, so each owner's changes and handoffs stay visible. Leave a cell empty when that actor has no part in a stage.

| Actor or system | Stage 1 | Stage 2 | … |
|-----------------|---------|---------|---|
| Primary user | … | | |
| Frontline staff | | … | |
| Backstage system | | … | |

## Sources

- Findings IDs and session notes used

## Assumptions

- Cells marked `assumed`, with the reason

## Open Questions

- Stages or channels with no evidence

## Audit

- Timestamp, persona id (`service-designer`), action (`map-journey`)
