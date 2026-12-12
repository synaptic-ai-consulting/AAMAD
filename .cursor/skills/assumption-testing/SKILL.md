---
name: assumption-testing
description: >-
  Method for turning needs and pain points into opportunities (OP-) linked to
  outcomes, ranking the riskiest assumptions (AS-), planning tests (TS-) with
  thresholds set in advance, and building throwaway nonproduction prototypes.
  Use when @service.designer runs *discover-opportunities,
  *design-assumption-test, or *build-prototype.
---

# Assumption Testing

Find out cheaply whether an opportunity is worth building. Owned by `@service.designer`; `@user.researcher` records results. Output: `project-context/0.discover/opportunities.md` from `.cursor/templates/opportunities-template.md`, and prototypes under `project-context/0.discover/prototypes/`. Rules and IDs: `.cursor/rules/discover-workflow.mdc`.

## Step 1: Opportunities (*discover-opportunities)

- Start from UN- and PP- in `findings.md` and OUT- in the charter. Each OP- contributes to at least one OUT-.
- Include "no change" and at least one non-technical option (policy, process, content). Do not assume software or AI is the answer.
- List the CON- each option must respect and the AS- it relies on. Add new AS- to the Open Questions for `@product-mgr` to register in the charter.

## Step 2: Rank the riskiest assumptions

Rank by how much the decision depends on the assumption and how little evidence exists. Test the top one or two first. Label the ranking a judgement, not a probability.

## Step 3: Plan the test (*design-assumption-test)

One TS- per assumption: method, participants (UG-), prototype or stimulus, and **pass and fail thresholds written before the test**. Prefer the cheapest test that could change the decision: a paper sketch, a fake door, a concierge run, a clickable mock-up.

## Step 4: Build the prototype (*build-prototype)

- Smallest thing that tests the one assumption. Throwaway by design.
- Put it under `project-context/0.discover/prototypes/TS-NNN/` with a `README.md` stating: NONPRODUCTION, the AS- and TS- it tests, and that all data is fake.
- Never place prototype code in application source paths, and never hand it to `@frontend.eng` as an implementation. What Define may reuse is what was learned, not the code.

## Step 5: Hand over

A person runs the test with real participants. `@user.researcher` runs `*record-test-results`. If a test fails because the underlying rules or service are unclear, recommend fixing those rather than polishing the interface.

## Self-check

- Every OP- links to an OUT-; "no change" is listed.
- Every TS- has thresholds set before results; no result is written before the test runs.
- Every prototype README says NONPRODUCTION.
- The artifact ends with Sources, Assumptions, Open Questions, and Audit.
