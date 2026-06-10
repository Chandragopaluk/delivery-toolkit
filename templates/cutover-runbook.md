# Cutover Runbook: [Programme / Release name]

> One page per cutover. If it doesn't fit on this template, the cutover isn't ready.

## Summary

| | |
|---|---|
| **Cutover window** | [Start date/time] to [End date/time], [timezone] |
| **Go/no-go decision** | [Date/time], chaired by [name] |
| **Cutover lead** | [Name, phone] |
| **Rollback decision owner** | [Name] — one person, named, reachable |
| **Point of no return** | Step [N]: after this, rollback becomes recovery |

## Go/no-go criteria

Every criterion is binary, pre-agreed, and owned. "Mostly done" is a no.

| # | Criterion | Evidence required | Owner | Status |
|---|---|---|---|---|
| 1 | UAT signed off | Signed exit report | | ☐ |
| 2 | Rollback tested in rehearsal | Rehearsal log, timings | | ☐ |
| 3 | Support model staffed for hypercare | Rota published | | ☐ |
| 4 | Comms issued to affected users | Sent confirmation | | ☐ |
| 5 | [Add as needed] | | | ☐ |

## Cutover steps

| # | Time | Step | Owner | Duration | Verification | Rollback action |
|---|---|---|---|---|---|---|
| 1 | | | | | How we know it worked | How we undo this step |
| 2 | | | | | | |

**Rules:** every step has a named owner (not a team), a verification, and a rollback action. Steps without a rollback action must appear after the point of no return, and the go/no-go pack must say so.

## Rollback plan

- **Trigger criteria:** rollback is invoked when [specific, measurable conditions], decided by the rollback owner. Not by committee, not by mood.
- **Rollback duration:** [tested time from rehearsal, not an estimate]
- **Data implications:** [what happens to transactions processed during the window]

## Communications

| Audience | What | When | Channel | Owner |
|---|---|---|---|---|
| End users | Outage notice | T-5 days, T-1 day | | |
| Exec stakeholders | Go/no-go outcome | Within 30 min of decision | | |
| Service desk | Known issues + scripts | T-1 day | | |
| All | Cutover complete / rolled back | At completion | | |

## Hypercare

- **Duration:** [N days/weeks], exit criteria: [measurable, e.g. incident rate at BAU level for 5 consecutive days]
- **Rota:** [link]
- **Escalation path:** [P1 route, names, response times]
