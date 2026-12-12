# AAMAD Discovery Charter Template

## Context & Instructions
Frame Discover before any research. Owned by `@product-mgr` (`*frame-discovery`, `*define-outcomes`).
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. This charter states the problem and what success means; it names no solution.
Write what the operator told you. Anything you infer goes under Assumptions. Revise the charter when Discover pivots; keep retired IDs listed as retired.

## Input Requirements

**Operator brief**: [what the operator wants to learn or decide]  
**Existing context** (optional): [`project-context/0.review/current-state.md`, prior research, analytics]

## Discovery Charter — Generate All Sections Below

### 1. Problem Statement

One paragraph: who has the problem, what it is, when it happens, and what it costs them today. No solution.

### 2. Discovery Goal

- The decision this Discover phase informs (for example, whether to build, and for whom)
- What we need to learn to make it
- Time box and budget

### 3. Business Goals

- Organisational goals this work supports (direction, not outcomes)

### 4. Scope

- **In scope**: user groups, journeys, channels, geography
- **Out of scope**: and why
- **Accountable people**: sponsor, product owner, researcher, service owner (roles, not personal details)

### 5. User Groups

| ID | User group | Why they matter | Includes staff who run or support the service? |
|----|------------|-----------------|-----------------------------------------------|
| UG-001 | … | … | no |

### 6. Assumptions

Risky beliefs the team holds today. Riskiest first. Research and tests update **Status**.

| ID | We believe… | Why it matters if wrong | Risk (high/medium/low) | Status | Evidence |
|----|-------------|-------------------------|------------------------|--------|----------|
| AS-001 | … | … | high | untested | — |

Status: `untested` | `confirmed` | `disproved` | `inconclusive`

### 7. Outcomes

End results, not outputs, goals, or measures. An outcome that names a solution is an output; "increase completion rate" is a measure. Link user outcomes to needs once `findings.md` exists.

Outcomes layer by how much control the team has. The team owns **stage** and **service** outcomes, influences **organisation** outcomes (also called business outcomes in the private sector, or policy or mission outcomes in the public and non-profit sectors; use the term your organisation uses), and contributes to **wider impact** (market, community, society, environment). Wider impact is optional; record it only when it explains why the work matters. Show how each outcome contributes to the next rather than claiming direct cause. Type is **user** (a met need) or **organisation** (the organisation running well: cost, efficiency, compliance, revenue, retention, mission).

| ID | Outcome | Level (stage/service/organisation/wider impact) | Type (user/organisation) | Contributes to (OUT-) | Linked needs (UN-) | Evidence or assumption |
|----|---------|-------------------------------------------------|--------------------------|-----------------------|--------------------|------------------------|
| OUT-001 | Customers finish setup in one sitting | stage | user | OUT-002 | — | AS-002 |
| OUT-002 | Teams plan their week in the product | service | user | OUT-003 | — | assumed |
| OUT-003 | Fewer customers cancel in the first quarter | organisation | organisation | — | — | assumed |
| OUT-004 | Applicants get the right support first time | service | user | OUT-005 | — | assumed |
| OUT-005 | Lower cost to serve per application | organisation | organisation | — | — | assumed |

The examples show one product and one public service; keep only rows for this project.

### 8. Measures

| ID | Measures (OUT-) | Leading or lagging | Baseline | Target | Data source |
|----|-----------------|--------------------|----------|--------|-------------|
| M-001 | OUT-001 | lagging | unknown | … | … |

An outcome with no measure gets an Open Question saying how it will be measured.

## Sources

- Operator inputs and existing material used

## Assumptions

- Framing choices not confirmed by the operator

## Open Questions

- Questions for the operator before research starts

## Audit

- Timestamp, persona id (`product-mgr`), action (`frame-discovery` | `define-outcomes`)
