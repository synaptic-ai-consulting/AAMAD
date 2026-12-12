---
name: research-synthesis
description: >-
  Turns anonymised session notes and existing sources into evidence (EV-),
  affinity themes (TH-), solution-free user needs (UN-), pain points (PP-),
  and assumption updates (AS-), with a person correcting themes and judging
  the synthesis. Use when @user.researcher runs *cluster-findings,
  *synthesise, or *record-test-results. Never invents participants, quotes,
  or counts.
---

# Research Synthesis

Make sense of research without overstating it. Owned by `@user.researcher`. Output: `project-context/0.discover/findings.md` from `.cursor/templates/findings-template.md`. Rules and IDs: `.cursor/rules/discover-workflow.mdc`.

## Step 1: Check the material (both actions)

Read `research-plan.md` (participants and sessions logs), then `project-context/0.discover/sessions/` and any SRC- the operator names.

- No session notes and no citable source: halt. Offer `*plan-research`.
- Names, emails, employers, or contact details: halt and ask the operator to redact. Copy nothing.
- **Consent gate**: use only P- with both consent and AI analysis `yes`. List skipped P- in **Research Conducted**.
- **Missing notes**: for every S- in the sessions log, check that `sessions/S-NNN.md` exists. Name any missing ones and ask whether to wait or continue without them. Never fill the gap.
- Synthetic material is typed `synthetic`. It never supports a validated need or a confirmed assumption.

## Step 2: Researcher Brief first (*cluster-findings)

If the **Researcher Brief** in `findings.md` is empty, ask the researcher its seven questions one at a time, conversationally, and record the answers word for word. Bullet points are fine. Do not interpret, tidy, or add to them. If the researcher declines, note that under Assumptions and continue.

## Step 3: Log evidence (*cluster-findings)

One EV- per distinct quote or observation, with origin (S-, SRC-, TS-), P-, and type (observed, said, data, synthetic). Quotes are verbatim and short; mark paraphrases. Log surprising and contradicting evidence too.

## Step 4: Cluster themes (*cluster-findings)

Group evidence by what it shows, not by which question it answers. Aim for three to seven themes across participants. Name each TH- as a plain statement. Count independent participants ("3 of 6"), never percentages from small samples. Keep disconfirming evidence in the row; do not merge disagreeing accounts into one theme.

**Stop.** Ask the person to correct the themes before synthesis.

## Step 5: Check against the brief, then write needs (*synthesise)

First fill **Check Against the Researcher Brief**: for each hypothesis or expectation, say whether the evidence supports it, challenges it, or is inconclusive. Report contradictions plainly.

Then, from corrected themes, write UN- as *I need … so that …*, in the user's words.

- Solution-free: reject and rewrite any need that names a screen, channel, or technology. A participant's requested solution stays as evidence; the need beneath it becomes the UN-.
- `validated` only with non-synthetic EV-. Otherwise `assumed`.
- Never delete a need; mark it `retired`.

## Step 6: Pain points and assumptions (*synthesise)

- PP-: where a need is not met today, with UN-, stage, evidence, severity.
- Propose AS- status (confirmed, disproved, inconclusive) with evidence. `@product-mgr` updates the charter.

**Stop.** Ask the person to judge the synthesis.

## Step 7: Record test results (*record-test-results)

Read the **Concept Reactions** in each concept-test session's notes. Log what happened as EV- with origin TS-, and fill the concept reactions table in `opportunities.md`: one row per participant per concept, whether it meets the need, the main objection, and a count per concept ("4 of 6"). Compare against the threshold written before the test; do not move it. Write the result in `opportunities.md` and propose the AS- status. A small test can expose a serious barrier; do not present it as a population estimate.

## Self-check

- Every theme cites EV-; every need cites EV- or is `assumed`; every pain point cites UN-.
- No quote, count, or participant beyond the supplied material; no P- without consent.
- No need names a solution.
- The Researcher Brief is word for word, and every hypothesis in it has a supports / challenges / inconclusive line.
- The artifact ends with Sources, Assumptions, Open Questions, and Audit.

If a check fails, fix it or write a Diagnostic and halt.
