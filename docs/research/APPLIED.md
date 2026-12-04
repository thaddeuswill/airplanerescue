# What the generic research means for Airplane Rescue

Source: `game-dev-research-generic.md` (Thad, 2026-12-04). It was written for a survival or sandbox
science game and says its own game-mod facts are from memory and its learning-science points are
uncited, so treat it as prompts for ideas, not as sources. Our rule still holds: no invented numbers.

| Research point | Where we stand | Idea |
|---|---|---|
| Never hard-block the player | Settled: no soft-locks, `solve()` checks every scene, grounded faults call the owner | none |
| Label what is invented | `CLAUDE.md` "don't invent a number"; `JOBS_ATA.md` lists missing values; `c85_parts.json` marks 37 game-value prices | show the "game value" mark in the parts book |
| Predict, then compare | The what-the-pilot-means quiz and the verdict step ask first, but no page puts the prediction beside the result | **R1** a debrief line: your call vs what it was |
| Report after each milestone | The debrief card names the costliest mistake | extend it with R1 |
| Scaffolding and fading | Apprenticeship gives 3 lessons; hints are optional | check that hints fade after rank-up (not verified) |
| Reflection log | Logbook fills as you work | a short "what I'd do next time" note per job (optional) |
| Accessibility | Text size (BT3) and a colour-vision setting exist | check gauges use shape as well as colour (not verified) |
| Reading level | Job text is in manual style on purpose | keep; define terms at first use in the owner and radio text |
| Test that breaks a formula on purpose | `--hang-test` does it for the watchdog; none for pay | a `--economy-sim` check that a wrong pay constant fails |
| Save versioning | Done (`SAVE_VERSION`, `_migrate`) | none |
| World state with a trend | The world has no shown state | night (W1) is the first; weather would follow |
| Sound by surface and state | Foley is randomized; cranking is BT2 | BT2 |

Not applicable: recipe viewer, collaboration roles, mod licences (we bundle none of the named mods).
