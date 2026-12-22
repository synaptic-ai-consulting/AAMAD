---
name: assumption-testing
description: >-
  Method for building an opportunity tree (OP-, unmet needs and pain points
  grouped under journey stages), comparing sibling opportunities to choose a
  target, generating candidate solutions with their unintended effects and
  typed assumptions (AS-), planning concept tests (TS-) with thresholds set
  in advance, and building throwaway nonproduction prototypes.
  Use when @service.designer runs *discover-opportunities,
  *design-assumption-test, or *build-prototype.
---

# Assumption Testing

Find out cheaply whether an opportunity is worth building. Owned by `@service.designer`; `@user.researcher` records results. Output: `project-context/0.discover/opportunities.md` from `.cursor/templates/opportunities-template.md`, and prototypes under `project-context/0.discover/prototypes/`. Rules and IDs: `.cursor/rules/discover-workflow.mdc`.

## Step 1: Build the opportunity tree (*discover-opportunities)

Work down a tree: outcome → opportunity → target opportunity → solutions → assumption tests.

- An opportunity is an unmet need, pain point, or desire, phrased as the user or organisation would say it. Start from UN- and PP- in `findings.md`; each OP- affects at least one OUT-.
- Solution-in-disguise test: is there more than one way to address it? If not, it is a solution; write the opportunity underneath it. "I want a dashboard" hides "I can't tell what's wrong until it's too late".
- Use the journey stages as the top level. Place each opportunity under the stage where it happened, then build parent and child links within each stage. A child is a smaller part of its parent; siblings are distinct but similar. Break large opportunities down until each is small enough to solve.
- Opportunities come from research sessions. Ones that rest only on existing sources (SRC-) are marked `existing sources only`: prompts for the next research round, not candidates for the target.
- Keep measures out: "increase completion rate" is a measure, not an opportunity. List the CON- each opportunity must respect.
- Start a rough tree after three or four sessions; revisit it every three or four more. Expect the first version to be messy.

## Step 2: Prepare the target choice

Draft the sibling comparison for `@product-mgr` and the operator to decide; do not choose alone.

- Compare siblings, top down: the top-level branches first, then only the children of the chosen branch, until one small opportunity remains.
- Four factors, written as short judgements, not scores: **size** (how many, how often, from n of N counts), **customer** (how important; how satisfied with today's workaround), **organisation** (fit with the charter's business goals), **market** (effect on position).
- Leave effort out; there is no solution yet. Do not rule out an opportunity just because it looks hard.
- The choice is reversible. If tests disprove it, go back up the tree.

## Step 3: Solutions, effects, and assumptions (target only)

- At least three candidate solutions for the target opportunity only, including "no change" and one that is not software (policy, process, content, training). Do not assume software or AI is the answer. Compare them side by side. Give each an ID (SOL-) and the OUT- it should move; assumptions cite the SOL- they belong to.
- For each solution, ask "what else could this change?": extra burden on staff or users, gaming, exclusion, problems moving elsewhere, loss of trust. Name who would be affected.
- Break each solution into assumptions across four types; a solution must be all four:
  - **Desirable**: meets user needs; acceptable to stakeholders (leadership, partners, regulators, or the public); acceptable security, privacy, and harm risks.
  - **Feasible**: legal; practically possible for the people and processes that would run it; technically possible.
  - **Viable**: affordable to build and run; cuts costs or earns more than it costs.
  - **Effective**: delivers the target outcomes (OUT-) and moves their measures (M-).
- Phrase each as something that must be true, specific to behaviour. Add new AS- to Open Questions for `@product-mgr` to register in the charter.
- Riskiest = critical to the solution working, with little evidence. Test only those, one or two at a time.

## Step 4: Plan the test (*design-assumption-test)

One TS- per assumption. Choose the method by assumption type:

| Type | Method | Who runs it |
|------|--------|-------------|
| desirable | concept test with users (needs); review with stakeholders (acceptability); security and privacy review (risk) | a person, with `@user.researcher` |
| feasible | legal: check with the owner of the constraint (CON-); practical: walkthrough or concierge run with the people who would run it; technical: timeboxed spike, throwaway code or a call against a sandbox, to answer one question | the operator; a developer for spikes, with `@system.arch` reviewing the conclusion |
| viable | desk check: build and running costs, savings or revenue, capacity, funding, contract terms | the operator with `@product-mgr` |
| effective | behavioural test against a leading measure (M-): fake door, concierge or stand-in run, or small pilot with fake data, compared with the baseline | a person; `@user.researcher` records |

Effectiveness is the hardest to show before anything is built. Record what the test suggests, keep confidence honest (rarely above medium), and carry the rest into the PRD's Must prove.

For a concept test: method, participants (UG-), the concepts (C1, C2, …) that `*draft-guide` turns into concept-test blocks, and **pass and fail thresholds written before the test**. Prefer the cheapest test that could change the decision: a paper sketch, a storyboard, a fake door, a concierge run, a rough clickable mock-up. Show two or more concepts side by side where you can; people react more honestly when comparing.

Discover tests ideas, not interfaces. A concept test asks whether a solution meets the need and is worth pursuing. Usability testing (can people complete tasks with a design?) comes after Define, once there is a design to test.

## Step 5: Build the prototype (*build-prototype)

- Smallest, roughest thing that tests the one assumption. A spike answers one feasibility question within a set timebox and stops; its output is the answer, not the code. Throwaway by design; low fidelity keeps attention on the idea, not the visual polish.
- Put it under `project-context/0.discover/prototypes/TS-NNN/` with a `README.md` stating: NONPRODUCTION, the AS- and TS- it tests, and that all data is fake.
- Never place prototype code in application source paths, and never hand it to `@frontend.eng` as an implementation. What Define may reuse is what was learned, not the code.

## Step 6: Hand over

A person runs the test with real participants. `@user.researcher` runs `*record-test-results`. If a test fails because the underlying rules or service are unclear, recommend fixing those rather than polishing the interface.

## Self-check

- Every OP- sits under a journey stage, links to an OUT-, and passes the solution-in-disguise test.
- The target opportunity came from a sibling comparison and is confirmed by `@product-mgr` with the operator; it is not an `existing sources only` opportunity.
- Every solution has a SOL- ID that cites the target OP- and the OUT- it should move.
- The target has at least three solutions, including "no change"; every solution has its unintended effects and typed assumptions.
- Every TS- uses a method that fits its assumption type; feasibility and effectiveness are not judged from what people say in a concept test.
- Every TS- has thresholds set before results; no result is written before the test runs.
- Every prototype README says NONPRODUCTION.
- The artifact ends with Sources, Assumptions, Open Questions, and Audit.
