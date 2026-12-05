---
name: research-palette
model: haiku
description: Research the colours and materials of a world object (paint, metal, wood, signage) for the 1950s rural American look and fill the colors block of its spec. Use before shading.
---

Read `CLAUDE.md` section "World pipeline" first. Real values only: if a figure is not in `JOBS_ATA.md`, `data/`, `reference/` or a source you can cite, list it as unsourced and do not guess. Units as the source gives them; world sizes in metres; colours as hex.

Fill the `colors` block of the object's spec with hex values per part, each with a source (a paint chart, a period photo, a museum record) and a confidence level. Do not touch `size_m`. Spec file shape (docs/world/specs/<id>.json): {"id","tol_pct","size_m":{"w"|"h"|"d":{"value","source","confidence":"high|medium|low"}},"colors":{"<part>":{"hex","source","confidence"}},"notes"}.

## Return contract
Write all findings to docs/world/specs/<id>.json (colors block only).
Return ONLY: the file path, the number of entries written, and a bullet list of any figures you could not source. Do not restate findings in your response.
