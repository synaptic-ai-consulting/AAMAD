---
name: service-mapping
description: >-
  Method for mapping a service from evidence: journey maps (stages,
  touchpoints, channels, needs and pain points by stage) and service
  blueprints (frontstage, backstage, support processes, data, handoffs,
  ecosystem, hard and soft constraints). Use when @service.designer runs
  *map-journey, *blueprint-service, or *map-constraints, or when
  @ux.designer or @system.arch reads those maps.
---

# Service Mapping

Show how the service works today, end to end and front to back, with evidence for every cell. Owned by `@service.designer`. Outputs: `journey-map.md` and `service-blueprint.md` under `project-context/0.discover/`. Rules and IDs: `.cursor/rules/discover-workflow.mdc`.

## Step 1: Pick the scenario

Read `findings.md`. Choose one user group (UG-) and one scenario with a clear trigger and result. If scenarios compete, ask the operator which matters most. If `findings.md` is missing, halt, or proceed only if the operator agrees every cell is labelled assumed.

## Step 2: Journey (*map-journey)

- Stages in the user's words, not the organisation's departments; usually four to seven, from trigger to result or the point the user gives up.
- Per stage: goal, actions, touchpoints and channels, thinking and feeling, UN-, PP-, EV-.
- Mark a cell `assumed` when nothing supports it. Do not fill gaps with what users probably feel.
- Name the moments that matter.

## Step 3: Blueprint (*blueprint-service)

Write one when pain points come from handoffs, operations, data, policy, or partners. Use the journey's stages as columns and these lanes: evidence, user actions, frontstage, line of visibility, backstage, support processes and systems, data. Label backstage cells observed, said, data, or assumed. Link each failure or wait point to the PP- it causes. Add the ecosystem table.

## Step 4: Constraints (*map-constraints)

Record CON- for legislation, contracts, legacy systems, and existing processes: hard or soft, source, and owner role. Existing practice is evidence of how things work, not proof that a step must stay. A hard constraint is changed only by the authority that owns it.

## Step 5: Draw it

Draw figures with `.cursor/skills/draw-diagram/SKILL.md` under `project-context/diagrams/service-designer/`. The markdown tables stay the source of truth; a figure adds no claim the table lacks.

## Self-check

- Every stage cites evidence or is marked assumed; no new user groups, needs, quotes, or counts.
- A future-state map is labelled as a hypothesis.
- The artifact ends with Sources, Assumptions, Open Questions, and Audit.

## Reading these maps downstream

- `@ux.designer`: needs, pain points, and moments that matter when shaping `ux.md`; cite UN- and PP-.
- `@system.arch`: backstage lanes, handoffs, data, and CON- for Work Ownership and integrations. Anything from an `assumed` cell is an assumption in the SAD.
