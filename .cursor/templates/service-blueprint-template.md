# AAMAD Service Blueprint Template

## Context & Instructions
Show what happens behind each journey stage, and what constrains it. Owned by `@service.designer` (`*blueprint-service`, `*map-constraints`). Method: `.cursor/skills/service-mapping/SKILL.md`.
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Use the journey's stages as columns. Label each backstage cell observed, said, data, or assumed. Do not invent owners or processes.
Draw the figure with `.cursor/skills/draw-diagram/SKILL.md` under `project-context/diagrams/service-designer/`.

## Input Requirements

**Journey map**: `project-context/0.discover/journey-map.md`  
**Findings**: `project-context/0.discover/findings.md`  
**Existing system context** (optional): `project-context/0.review/current-state.md`

## Service Blueprint — Generate All Sections Below

### 1. Blueprint

| Lane | Stage 1 | Stage 2 | … |
|------|---------|---------|---|
| Physical and digital evidence | … | … | |
| User actions | … | … | |
| Frontstage (people and interfaces the user sees) | … | … | |
| — line of visibility — | | | |
| Backstage (people and actions the user does not see) | … (observed) | … (assumed) | |
| Support processes and systems | … | … | |
| Data created or used | … | … | |

### 2. Handoffs and Failure Points

| Where | What breaks or waits | Causes (PP-) | Evidence (EV-) | Label |
|-------|----------------------|--------------|----------------|-------|
| Stage 2, backstage → support | … | PP-002 | EV-011 | said |

### 3. Ecosystem

| Actor | Gives | Gets | Relationship to the user |
|-------|-------|------|--------------------------|
| … | … | … | … |

### 4. Constraints

Filled by `*map-constraints`. Hard constraints cannot be designed around without the authority that owns them.

| ID | Constraint | Hard or soft | Source (law, contract, legacy system, process) | Owner (role) | Evidence |
|----|------------|--------------|-----------------------------------------------|--------------|----------|
| CON-001 | … | hard | … | … | SRC-002 |

## Sources

- Journey, findings, and system context used

## Assumptions

- Backstage cells and constraints marked `assumed`

## Open Questions

- Owners or processes to confirm with the service owner

## Audit

- Timestamp, persona id (`service-designer`), action (`blueprint-service` | `map-constraints`)
