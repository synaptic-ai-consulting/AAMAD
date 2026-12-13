# AAMAD Research Plan Template

## Context & Instructions
Plan research a person will run. Owned by `@user.researcher` (`*plan-research`, `*draft-screener`, `*draft-consent`). A person approves the plan and signs off consent and data handling.
Rules and IDs: `.cursor/rules/discover-workflow.mdc`. Every objective targets AS- from `discovery-charter.md`, riskiest first.
The Participants and Sessions logs are filled by the person who recruits and runs sessions, with pseudonyms only. Never write names or contact details here.

## Input Requirements

**Charter**: `project-context/0.discover/discovery-charter.md`  
**Constraints**: [time, budget, access to users, ethics or legal requirements]

## Research Plan — Generate All Sections Below

### 1. Objectives

| ID | Objective | Targets (AS-) | Decision it informs |
|----|-----------|---------------|---------------------|
| RP-001 | … | AS-001, AS-003 | … |

### 2. Method and Sample

- Methods (interview, contextual observation, diary study, concept test, analytics) and why each fits
- Who, how many per UG-, and who we will not reach (and what that means for confidence)
- People easy to miss: access needs, low digital confidence, limited access to the main channel, and people who run or support the service. How each is included, or why not
- Existing sources to review first (SRC-)

### 3. Screener

Draft by `*draft-screener`. A person approves before recruitment.

- Criteria per UG-
- Quotas and exclusions
- Questions that check criteria without leading

### 4. Consent and Data Handling

Draft by `*draft-consent`. **A person decides and signs off**; this draft is not legal clearance.

- **Participant information sheet** (sent before the session): what the session involves and how long it takes, what we are studying and why, how it is recorded, who can see recordings, that names never appear in reports, that taking part is voluntary and they can withdraw before, during, or after, and how to contact the team
- **Consent choices**, each opt-in: taking part; audio or video recording; AI transcription; AI-assisted analysis of their anonymised data. A participant may say yes to taking part and no to AI analysis.
- **AI tool settings**: which tools may process anonymised data, with model training and data sharing turned off; data that is too sensitive for any AI tool
- **Storage**: where recordings, consent forms, and the P-ID key are kept (outside `project-context/`), who has access, and that consent is kept with the data it covers
- **Retention**: a deletion review date for raw data; deletion from collection devices and third-party tools once transferred
- **Sensitive topics** (if any): a debrief sheet with relevant support services, given after the session
- **Incentive**: what is offered and when
- **Signed off by** (role) and **date**: (person)

### 5. Participants Log

Pseudonyms only. Synthesis uses a P- only when both **Consent** and **AI analysis** are `yes`.

| ID | User group (UG-) | Consent (yes/no) | Recording (audio/video/none) | AI analysis (yes/no) | Notes |
|----|------------------|------------------|------------------------------|----------------------|-------|
| P-001 | UG-001 | yes | audio | yes | … |

### 6. Sessions Log

| ID | Participant (P-) | Date | Method | Notes file |
|----|------------------|------|--------|------------|
| S-001 | P-001 | YYYY-MM-DD | interview | `sessions/S-001.md` |

## Sources

- Charter, existing research, and SRC- used

## Assumptions

- Planning choices not confirmed by the operator

## Open Questions

- Access, recruitment, or ethics questions

## Audit

- Timestamp, persona id (`user-researcher`), action (`plan-research` | `draft-screener` | `draft-consent`)
