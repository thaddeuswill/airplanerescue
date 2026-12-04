# World pipeline

Every world model (hangar, windsock, fuel pump...) goes through the same stages. Each stage is an
agent in `.claude/agents/` that writes a file and returns only the path, a status and blockers.

| Stage | Agent | Model | Writes |
|---|---|---|---|
| 1. Sourced sizes | `research-structures` | haiku | `docs/world/specs/<id>.json` (`size_m`) |
| 1. Sourced places | `research-places` | haiku | `docs/world/places/<id>.json` |
| 2. Sourced colours | `research-palette` | haiku | `docs/world/specs/<id>.json` (`colors`) |
| 3. Tools | `script-builder` | sonnet | `tools/*.py` |
| 4. Blockout | `blockout-modeler` | sonnet | `models_raw/<id>.glb` |
| 5. Detail | `detail-modeler` | default | `models_raw/<id>.glb` |
| 6. Materials | `shading` | default | `models_raw/<id>.glb` |
| 7. Look and export | `lookdev` | default | `models/<id>.glb` and a preview |

**Check after every modeling stage:** `python3 tools/verify_world.py <id>`. It prints only the
deviations over tolerance and one summary line; the full table is in `logs/verify_world_<date>.txt`.

The game rescales every model so its longest side is a size chosen in code (`main.model`), so the
check compares proportions: each sourced side against the longest sourced side. A spec with fewer
than two sourced sizes is skipped (and the log says so).

**Spec file** (`docs/world/specs/<id>.json`): `id`, `tol_pct` (default 15), `size_m` (`w`, `h`, `d`: value in
metres, source, confidence), `colors` (part: hex, source, confidence), `notes`.
Confidence is `high` (a manual or measured), `medium` (a period photo or a secondary source) or `low`.
`hangar.json` is an example: only its width (14 m, Thad's brief in `MODELS.md`) is sourced, so it is skipped.
`"greybox": true` marks a spec for a thing built from primitives in code (no .glb yet); `verify_world.py` skips it.
