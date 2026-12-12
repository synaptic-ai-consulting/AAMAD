# AAMAD Findings Template

## Context & Instructions
Turn anonymised session notes and existing sources into evidence, themes, needs, and pain points. Owned by `@user.researcher` (`*cluster-findings`, `*synthesise`, `*record-test-results`). Method: `.cursor/skills/research-synthesis/SKILL.md`.
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Skip any P- without both consent and AI analysis `yes`. Never invent quotes, participants, or counts.
**Researcher Brief** comes first: the researcher's own view, recorded word for word before any agent analysis. `*cluster-findings` fills sections 1–3 and stops for a person to correct the themes. `*synthesise` fills sections 4–7 and stops for a person to judge.

## Input Requirements

**Research plan**: `project-context/0.discover/research-plan.md` (participants and sessions logs)  
**Session notes**: `project-context/0.discover/sessions/`  
**Existing sources**: [analytics, support data, past reports]

## Findings — Generate All Sections Below

### Researcher Brief

Recorded before analysis, in the researcher's words. Bullet points are fine. Add nothing.

- **Research questions**:
- **Going-in hypotheses**:
- **Observer and notetaker highlights**:
- **Standout moments**:
- **Themes you expect**:
- **Things that surprised you**:
- **What would change your mind**:

### 1. Research Conducted

- Sessions and sources used, by method and UG-
- P- skipped and why (no consent, no AI-analysis consent, not anonymised)
- S- in the sessions log with no notes file (listed, not guessed)
- Who we did not reach. If no primary research was done, say so.

### 2. Evidence

One row per quote or observation. Quotes are verbatim; mark paraphrases.

| ID | Evidence | Origin (S- / SRC- / TS-) | Participant (P-) | Type (observed/said/data/synthetic) |
|----|----------|--------------------------|------------------|-------------------------------------|
| EV-001 | … | S-001 | P-001 | said |

### 3. Themes

Affinity clusters. Keep disagreeing evidence visible; do not average it away.

| ID | Theme | Evidence (EV-) | Count (n of N participants) | Disconfirming evidence |
|----|-------|----------------|-----------------------------|------------------------|
| TH-001 | … | EV-001, EV-004 | 3 of 6 | EV-009 |

**Corrected by** (person) and **date**: (person)

### 4. Check Against the Researcher Brief

| Hypothesis or expectation | Supports / challenges / inconclusive | Evidence (EV-, TH-) |
|---------------------------|---------------------------------------|---------------------|
| … | challenges | TH-002 |

State contradictions plainly; do not smooth them over.

### 5. User Needs

Solution-free and in the user's words. No non-synthetic evidence → `assumed`.

| ID | Need | User group (UG-) | Stage | Evidence (EV-) | Themes (TH-) | Status |
|----|------|------------------|-------|----------------|--------------|--------|
| UN-001 | I need … so that … | UG-001 | … | EV-001, EV-004 | TH-001 | validated |

Status: `assumed` | `validated` | `retired` (keep retired rows)

### 6. Pain Points

| ID | Where a need is not met today | Need (UN-) | Stage | Evidence (EV-) | Severity |
|----|-------------------------------|------------|-------|----------------|----------|
| PP-001 | … | UN-001 | … | EV-004 | high |

### 7. Assumption Updates

| AS- | Proposed status | Evidence (EV-) | Reasoning |
|-----|-----------------|----------------|-----------|
| AS-001 | confirmed | EV-001, EV-004 | … |

`@product-mgr` copies accepted status changes into the charter.

**Judged by** (person) and **date**: (person)

## Sources

- Sessions, SRC-, and TS- used

## Assumptions

- Interpretation choices a person should check

## Open Questions

- Gaps worth another research round

## Audit

- Timestamp, persona id (`user-researcher`), action (`cluster-findings` | `synthesise` | `record-test-results`)
