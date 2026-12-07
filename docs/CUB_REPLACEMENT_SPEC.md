# Cub replacement spec (backlog R2)

**Status 2026-12-06: a procedural replacement is built and waiting for Thad's OK to swap.** Generator
`tools/build_cub.py` (+ `tools/cub_geo.py`, numpy and Pillow only), candidate `models_raw/cub_procedural/plane_cub.glb`
(8,188 triangles, 65 named nodes, 481 KB, span baked to 10.65 m, bounds -1.303..5.385 / -1.843..0.899 / +-5.325, center
(2.041, -0.472, 0), `asset.extras.generator = tools/build_cub.py`). It passes `tools/verify_assets.py` (`check_cub`) and
three self-test runs (plain-fault, `--all-faults`, `--faults=tire,control_cables,avionics`) when swapped in.
To swap: copy it over `models/plane_cub.glb`, change the rudder pivot in `main.gd` `_part_visual` from `Vector3(4.47, 0, 0)`
to `Vector3(4.789, 0, 0)` (the real hinge line; the old model's pivot was a rough point), run `godot --headless --import`,
then the regress set and `tools/visual_regress.py --update`. The antenna base already sits at the existing pivot
(0.44, 0.17, 0.38). Render it for a look: `tools/shoot_model.gd`.

Purpose: a commercially cleared J-3 Cub replaces `models/plane_cub.glb` (FlightGear J3Cub, GPLv3) without
touching `main.gd`. Everything below was read from the current glb and the code on 2026-12-06. Source of truth if
this drifts: `scripts/main.gd` `_build_plane`, `_hinge`, `_part_visual`, `model`, `ZONES`, and the glb itself.

There is **no plane `.tscn`**. The plane is built in code: `plane` (a `Node3D`) holds the instanced glb as `cub`,
plus a collision hull, zone triggers and fault visuals. Replacing the model means replacing one file and keeping
the contract below.

## 1. Load path and placement (the contract)

```gdscript
cub = model(plane, "plane_cub", Vector3(-0.005, 1.37, 2.025), 10.65, Vector3(0, -PI / 2, 0))
```
`model()` (`main.gd`, "mesh helpers") does this, in order:
1. `load("res://models/plane_cub.glb").instantiate()`, added under `plane`. The file name must stay
   `plane_cub.glb` (or change that one string).
2. Merges the AABB of **every** `MeshInstance3D` under the instance (in the glb root's space).
3. Rotation = (0, -90 deg, 0).
4. **Uniform scale = 10.65 / longest axis of that AABB.** So the **longest axis of the whole model must be the
   wingspan**, in any units. A longer fuselage, a spinner or a prop tip beyond the span would silently shrink
   the plane. Real J-3: span 35 ft 2 in (10.72 m), length 22 ft 4 in (6.80 m).
5. Position = `(-0.005, 1.37, 2.025) - basis * AABB_center`, so the **AABB center** of the model lands at
   plane space (-0.005, 1.37, 2.025). The glb's own origin and pivots do not matter; only its bounds do.
   Nothing else may add stray geometry (lights, empty helper meshes, a ground shadow plane) because it moves
   the AABB center and the scale.
6. Stores `set_meta("bounds", AABB)`.

### Current model, glb space (Y up, nose toward -X, wings along Z, right wing = -Z)
| Item | Value |
|---|---|
| Exporter | Khronos glTF Blender I/O v5.2.41 (via `tools/ac3d_to_glb.py`) |
| Bounds min / max | (-1.307, -1.857, -5.319) / (5.422, 0.878, 5.328) |
| Size | 6.730 (length, X) x 2.735 (height, Y) x 10.647 (span, Z) m |
| AABB center | (2.057, -0.490, 0.004) |
| Triangles / nodes / meshes / materials | 48,142 / 220 / 220 / 16 (budget `tools/verify_assets.py`: 50,000 tris) |
| Animations, skins, cameras, lights | none |
| Origin | the model's own datum (main-gear axle line is near X=0); unused by the game, only the AABB matters |

### Resulting plane space (what the rest of the game sees)
`plane` is at the ground between the main tires; the model faces **-Z** (nose), tail toward +Z, and the
plane's left wing is at **-X** (`ZONES.wing_l` x=-2.4); the glb's left wing (+Z, `aileron_l`) maps there. Conversion from glb to plane space: `x' = -z`, `z' = x - 2.057 + 2.025`, `y' = y + 0.49 + 1.37`.

| Landmark | Plane space (m) | Used by |
|---|---|---|
| Tyre bottoms (main gear contact) | y = 0.00, x = +-0.90, z = 0 | `MAIN_Z = 0`, SIT_PITCH pivot, chocks, gear zones |
| Nose / spinner tip (cowl front) | z = -1.33 | prop model at z -1.42 |
| Cowl | z -1.16 .. -0.69, y 0.4 .. 1.0 | engine zone, prop |
| Windshield | y 1.37 .. 1.96, z -0.53 .. 0.09 | windshield decal |
| Wing (top plane) | y about 1.95, x +-5.32 | wing zone |
| Rudder hinge | z = 4.44 (glb x=4.47, hinge line) | `_hinge("rudder", ...)` |
| Tailwheel contact | z = 5.2, y = 1.04 up (plane sits pitched 11.3 deg, `SIT_PITCH = 0.197`) | stance |
| Tail tip | z about 5.39 | tail zone |
| Fuselage, tail end | model x=4.87 | |

The plane is then pitched by `SIT_PITCH` (0.197 rad, nose up, three-point attitude) about the main-tire line
(`MAIN_Z = 0`) and yawed PI/2 on the apron or PI in the hangar. **Model the replacement level**, with the
tailwheel bottom 1.04 m above the main-tire bottoms at z = 5.2; the game does the pitch.

## 2. Node names the code looks up (must exist; names are matched with `find_child(name, true, false)`)

| Node name (glb) | Code | Behavior | What the game does |
|---|---|---|---|
| `tyre_l` | `_part_visual("tire")`, `main.gd:7189` | Left main tire mesh | `.visible = ok`; when the tire fault is live it is hidden and a separate flat-tire model is placed at plane (-0.9, 0.2, 0) |
| `rudder` | `_hinge("rudder", Vector3(4.47,0,0), Vector3.UP, ...)`, `main.gd:7217` | Rudder surface | Swung 0.6 rad about **model-space** pivot (4.47, 0, 0), axis +Y, when `control_cables` is broken. The pivot is in the **glb's own space**, so a replacement must either put its rudder hinge at x = 4.47, y = 0, z = 0 in the glb, or the pivot argument must change |
| `antenna_elt` | `_hinge("antenna_elt", Vector3(0.44, 0.17, 0.38), Vector3.RIGHT, ...)`, `main.gd:7219` | Antenna mast | Folded 1.4 rad about the pivot (0.44, 0.17, 0.38) glb space, axis +X, when `avionics` is broken |

`_hinge` sets `p.transform = Basis(axis, angle) at pivot * inverse(pivot)`, so the node's own local transform
must be **identity** (the current glb has every node at identity with vertices baked in). A replacement whose
nodes carry their own translation/rotation breaks the hinge math. Bake transforms before export.
A missing name makes `find_child` return null and the next line errors, so keep all three, or add `if p:` guards
in `_hinge` and the tire line in the same change.

Every other node in the current model is cosmetic. The other 217 names (`aileron_l/r`, `elevator`, `tailplane`,
`wing_l/r`, `strut_*`, `cowl_top`, `cowl_under`, `nose`, `door`, `door_*`, `window_*`, `seat_front/rear`, `stick_*`,
`rudderpedal_*`, `throttle_*`, `panel`, `fuel_tank`, `fuel_gauge`, `engine_*`, `ex_pipe_*`, `exhaust_*`, `tail_wheel*`,
`suspension_*`, `brake_*`, ...) are not referenced by code. Nothing hides, swaps or animates them.

## 3. Materials and rendering hooks

- 16 glTF materials, all StandardMaterial3D after import: image-based (`texture`, `placards`, `cowlgrill`, 3
  images, 12 textures) plus flat colors; two see-through glass materials (`window_flat`, `clear_glass_glass-alpha`,
  RGBA (0.55, 0.62, 0.62, 0.30)). The game **does not override** any plane material.
- **Grime overlay** (`main.gd:1248`): when a plane sat for years, every `MeshInstance3D` under `cub` gets
  `material_overlay` = the lichen material (alpha 0.62). Needs real `MeshInstance3D` nodes (not merged into one
  skinned mesh); one overlay slot per instance, so the replacement may use any number of materials per mesh.
- Glass must be a separate material (alpha) so the grime and fog do not wash through it; the windshield-fault
  decals sit just in front of the glass at plane (0, 1.68, -0.24) and (0, 1.685, -0.245).
- Import settings today (`models/plane_cub.glb.import`): `meshes/ensure_tangents=true`, `meshes/generate_lods=true`,
  default root settings (`nodes/apply_root_scale=true`, `root_scale=1.0`). Keep them. `generate_lods` handles
  distance. The cockpit view is inside: **interior meshes must exist** (`fuselage_interior`, `seat_*`, `panel`,
  `stick_*`, `door_interior`, ...).
- Budgets (`tools/verify_assets.py`): `plane_cub` 50,000 tris, textures <= 2048 px, no duplicates.
  `verify_assets.py` fails on `GPL_FILES = ["models/plane_cub.glb"]` as a warning; **remove that entry when the
  replacement lands** (and the R2 line in `docs/PROVENANCE.md`, `CREDITS.md`, `README.md`, `docs/STORE_DISCLOSURE.md`).

## 4. Collision, zones and sockets

- **The model has no collision.** The player is kept out by one hand-placed box on `plane`:
  `BoxShape3D` size (0.9, 1.7, 6.6), position (0, 1.55, 2.0), in a `StaticBody3D` (`hull`). It does not follow
  the mesh, so a replacement with a different footprint still works as long as it sits inside roughly
  x +-0.45, z -1.3 .. 5.3. Wings and tail are walk-through by design.
- **Zones** (`ZONES`, plane space, `interactable(plane, pos, size, "zone")`, one trigger box each). The
  replacement's parts must be near these, or the labels and the walk-around markers point at nothing:

| Zone | pos | size | Part it must contain |
|---|---|---|---|
| `prop` | (0, 1.2, -1.45) | (1.9, 1.9, 0.3) | propeller disc |
| `engine` | (0, 1.15, -0.9) | (1.0, 0.9, 0.8) | cowled engine |
| `cabin` | (0, 1.6, 0.4) | (0.9, 0.9, 1.6) | cabin and windshield |
| `gear_l` / `gear_r` | (-+0.85, 0.3, 0) | (0.6, 0.7, 0.7) | main gear, tire, brake |
| `wing_l` | (-2.4, 1.95, 0.8) | (2.4, 0.6, 1.8) | left wing root, tank |
| `battery` | (0.45, 1.45, 1.7) | (0.3, 0.6, 0.8) | battery bay behind the seats |
| `tail` | (0, 2.0, 4.7) | (1.6, 1.6, 1.4) | tail, rudder, control cables |

- **Sockets / attachment points** (no named Marker nodes exist; the game adds its own at fixed plane-space
  coordinates, so the replacement must leave these places free for them):
  - Propeller: `propeller_ok` / `propeller_broken` models at (0, 1.2, -1.42), size 1.85 m. The replacement
    **must not include a propeller** (the current glb has none), and its cowl front
    must be open at z about -1.4.
  - Magneto (fault visual) at (0.4, 1.3, -0.72); brake discs at (0.77, 0.25, 0); flat tire at (-0.9, 0.2, 0).
  - Decals: soot at (0.35, 1.1, -0.92); nest at (0, 1.6, -0.95); oil puddle at the ground at z -1.2; fuel stain
    on the ground at (-1.4, 0.02, 0.6).
  - Chocks: four, on the ground at x +-0.9, z +-0.3.
  - Walk-around views (`scripts/bay.gd`) are built from paintings (`CLAUDE.md`), not read from this model; not re-verified for this spec.
- Not verified for this spec: where the first-person cockpit camera sits relative to the model (`main.gd` /
  `ferry.gd`). Check the interior view after the swap.

## 5. Animation tracks

None. The current glb has zero animations and zero skins; control surfaces do not move in the game (the only
motion is the `_hinge` pose on `rudder` and `antenna_elt`, set once). If the replacement ships animations they
are ignored. If it ships an `AnimationPlayer`, remove it or it will sit unused in the scene tree.

## 6. Hand-off checklist for the replacement

1. Export glTF 2.0 binary, Y up, **level**, nose toward **-X**, wings along Z, tailwheel bottom 1.04 m above
   the main-tire bottoms; size so the span is the longest axis (about 10.65 m, real J-3 10.72 m).
2. Separate named nodes: `tyre_l`, `rudder`, `antenna_elt` with identity local transforms; rudder hinge line at
   glb (4.47, 0, 0) or tell us the new pivot; antenna base at (0.44, 0.17, 0.38) or tell us.
3. No propeller, no lights, no helper empties, no ground plane in the file.
4. Separate glass material (alpha); interior meshes present; <= 50,000 triangles; textures <= 2048 px.
5. Commercial license that allows shipping in a paid game and records its author, in `docs/PROVENANCE.md`.
6. After dropping the file in: `godot --headless --path . -- --self-test` x3 and `python3 tools/regress.py`,
   `python3 tools/verify_assets.py`, then `--scene-shots` and `--world-shots` to eyeball it, then
   `python3 tools/visual_regress.py --update` (the 13 baseline frames show the Cub).
7. Remove the GPL file, `models_raw/j3cub_fg/`, the GPL warning entry, and the GPL lines in `CREDITS.md`,
   `README.md`, `docs/PROVENANCE.md` and `docs/STORE_DISCLOSURE.md`.
8. **Wheel grounding and pivots** (found 2026-12-07 diagnosing the `--landscape-check` wheel lines):
   - The game places the whole model by its AABB centre (`main.model`), then pitches the plane by `SIT_PITCH` (0.197 rad) about the
     main-tyre line `MAIN_Z = 0`. So the tyre bottoms must be the lowest points of the whole model (anything below them lifts the
     plane), and **each main axle centre must sit at plane z = 0 (+-1 cm)**. The pitch moves a tyre's lowest point by
     (distance aft of z = 0) x sin(0.197); the current procedural Cub has its axles 0.049 m aft, which sinks the tyres 15.8 mm
     into the ground (the check allows 5 mm above to 20 mm below, so this passes, but with no margin).
   - `tyre_l` must be **one mesh holding the whole wheel, tyre and hub together**, with its vertices already in plane space
     (`_sag_tyre` shrinks it to 90% about its ground contact; the fallback path hides it). In the current Cub `wheel_hub_l` is a
     separate node: with the tire fault on and no purchased Cub the game hides `tyre_l`, the hub stays, and the check
     measures the hub 107.7 mm above the ground (backlog LC1).
   - The two main wheels must mirror each other: equal lowest y and equal distance from z = 0.
   - Proof: `python3 tools/check_landscape.py` prints `left wheel gap`, `right wheel gap` and `tailwheel gap` for every city
     (the check runs with the tire fault on): each must be between -0.020 and +0.005 m. Tailwheel is +0.002 m today.
9. **Proportions** (spec `docs/world/specs/plane_cub.json`, the pipeline's "specs before geometry"): length 6.8199 m and span
   10.7315 m, each from the J3C-65 owner's manual, checked within 5% by `python3 tools/verify_world.py plane_cub`. The tool reads
   `models/plane_cub.glb` with w = x (length) and d = z (span); copy a Blender export there to check it before swapping it in. The
   manual's 6 ft 8 in height is the wing top in level attitude, so it is a hand check, not part of the tool: the wing top should sit
   about 2.03 m above the tyre bottoms (the procedural Cub: 2.088 m).

## Sockets (added 2026-12-06)

The candidate glb also carries empty nodes named `socket_*` (translation only, with `extras.kind`/`parent`). The game ignores them (no mesh, no AABB). They exist so `tools/check_cub_fit.py` can prove every part sits on its parent. They are the only nodes allowed a transform; the game nodes `tyre_l`, `rudder` and `antenna_elt` must stay identity with baked vertices.
