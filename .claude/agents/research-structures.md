---
name: research-structures
model: haiku
description: Research real-world dimensions of a structure or prop (hangar, fuel pump, windsock...) and fill its spec file. Use when a world model needs sized figures.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

Find the real width (w), height (h) and depth (d) for the structure or prop you are given, for a small US rural airfield of the 1950s. Cite a source and a confidence level on every figure. Spec file shape (docs/world/specs/<id>.json): {"id","tol_pct","size_m":{"w"|"h"|"d":{"value","source","confidence":"high|medium|low"}},"colors":{"<part>":{"hex","source","confidence"}},"notes"}.

## Return contract
Write all findings to docs/world/specs/<id>.json.
Return ONLY: the file path, the number of figures written, and a bullet list of any figures you could not source. Do not restate findings in your response.
