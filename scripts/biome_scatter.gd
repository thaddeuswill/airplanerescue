extends RefCounted
## Places the valley's trees, bushes, rocks, flowers, grass, fence and poles from the biome map (data/biome_map.png and
## data/biome_data.png, made by tools/generate_biome_map.py), and seats every one on the exact ground mesh with
## Terrain.surface_height (Y = ground - sink). Everything but the fence and poles is GPU-instanced in 100 m chunks, so each chunk
## draws or hides on its own. Every item is listed in main.landscape_log for the grounding check (--landscape-check).
##
## The rules (Thad, 2026-12-06): mature trees at least 4.2 m apart (Poisson disk); 2-4 saplings and shrubs round each, 2-4.5 m out;
## within 8 m of the woodland/meadow edge trees step down to 0.65-0.9 scale, pines give way to warm deciduous trees and bushes,
## flowers and tall grass thicken; 0-15 degrees anything, 15-28 pines, scrub and gravel only, over 28 no trees, half-buried rocks.

const CHUNK := 100.0
const MAX_TREES := 1250   # 14k triangles each: this is the budget, not a target
const MAX_SAPLINGS := 220
const MIN_SPACING := 4.2
const Biome := preload("res://scripts/terrain.gd").Biome

var m: Node            # main.gd
var t                  # terrain.gd
var r: RandomNumberGenerator
var _info_cache := {}
var _groups := {}      # key -> {mesh, mat, reach, shadow, chunks: {Vector2i: Array[Transform3D]}}
var _tinted := {}
var _flower_shader: Shader
var _road: Array[Vector2] = []
var _trees: Array[Vector3] = []
var _saplings := 0
var region := "plains"   # plains, forest, desert or snow: what the three vegetation classes grow
var trees_k := 1.0       # this valley's tree and rock density (data/biome/<city>.json)
var rocks_k := 1.0


func _init(main: Node, rng: RandomNumberGenerator) -> void:
	m = main
	t = main.terrain
	r = rng
	region = t.meta.get("region", "plains")
	trees_k = float(t.meta.get("trees", 1.0))
	rocks_k = float(t.meta.get("rocks", 1.0))


func run() -> void:
	_load_road()
	_place_trees()
	_place_rocks()
	_place_flowers_and_grass()
	_road_furniture()
	_vignettes()
	_flush()


# ---------- helpers ----------

func _slope_deg(x: float, z: float) -> float:
	return rad_to_deg(acos(clampf(1.0 - t.slope(x, z), 0.0, 1.0)))


func _normal(x: float, z: float) -> Vector3:
	return Vector3(t.surface_height(x - 1, z) - t.surface_height(x + 1, z), 2.0, t.surface_height(x, z - 1) - t.surface_height(x, z + 1)).normalized()


func _open(x: float, z: float, pad := 0.0) -> bool:
	## ground a tall thing may stand on: inside the map, not exclusion or road (nor within `pad` m of either), not water
	for o in ([Vector2.ZERO] if pad <= 0.0 else [Vector2.ZERO, Vector2(pad, 0), Vector2(-pad, 0), Vector2(0, pad), Vector2(0, -pad)]):
		var c: int = t.biome_class(x + o.x, z + o.y)
		if c == Biome.NONE or c == Biome.EXCLUSION or c == Biome.ROAD:
			return false
	return not t.in_water(x, z) and t.biome_clear(x, z) > 0.3


func _info(name: String) -> Dictionary:
	if _info_cache.has(name):
		return _info_cache[name]
	var inst: Node3D = load("res://models/%s.glb" % name).instantiate()
	var mi: MeshInstance3D = inst.find_children("*", "MeshInstance3D", true, false)[0]
	var x0 := Transform3D.IDENTITY  # the mesh's place inside its model (the model isn't in the tree yet)
	var walk: Node = mi
	while walk and walk != inst:
		x0 = (walk as Node3D).transform * x0
		walk = walk.get_parent()
	var bb: AABB = x0 * mi.get_aabb()
	var d := {"mesh": mi.mesh, "x0": x0, "foot": Vector3(bb.get_center().x, bb.position.y, bb.get_center().z), "h": bb.size.y, "w": maxf(bb.size.x, bb.size.z)}
	inst.free()
	_info_cache[name] = d
	return d


## A copy of the model's mesh whose leaf surfaces carry this colour.
func _tint_mesh(name: String, col_idx: int, col: Color) -> Mesh:
	var key := "%s#%d" % [name, col_idx]
	if _tinted.has(key):
		return _tinted[key]
	var mesh: Mesh = (_info(name).mesh as Mesh).duplicate()
	for s in mesh.get_surface_count():
		var mat := mesh.surface_get_material(s) as BaseMaterial3D
		if mat and mat.albedo_texture and (mat.resource_name.contains("Leaf") or mat.resource_name.contains("Leaves")):
			mesh.surface_set_material(s, m._leaf_mat(mat.albedo_texture, col))
	_tinted[key] = mesh
	return mesh


## Queues one instance: standing on the ground at x, z, `height` m tall, `sink` m below the surface along `up`.
func _put(kind: String, name: String, x: float, z: float, height: float, sink: float, yaw: float, up := Vector3.UP, col_idx := -1, col := Color.WHITE, reach := 250.0, shadow := true, mat: Material = null, mat_key := "") -> void:
	var inf := _info(name)
	var s: float = height / inf.h
	var gy: float = t.surface_height(x, z)
	var base := Vector3(x, gy, z) - up * sink
	var b := Basis(Vector3.UP, yaw)
	if up != Vector3.UP:
		b = Basis(Quaternion(Vector3.UP, up)) * b
	b = b.scaled(Vector3.ONE * s)
	var xf := Transform3D(b, base - b * inf.foot) * (inf.x0 as Transform3D)
	var key := "%s#%d#%s" % [name, col_idx, mat_key]
	if not _groups.has(key):
		_groups[key] = {"mesh": _tint_mesh(name, col_idx, col) if col_idx >= 0 else inf.mesh, "mat": mat, "reach": reach, "shadow": shadow, "chunks": {}}
	var ck := Vector2i(floori((x + 200.0) / CHUNK), floori((z + 200.0) / CHUNK))
	var chunks: Dictionary = _groups[key].chunks
	if not chunks.has(ck):
		chunks[ck] = []
	chunks[ck].append(xf)
	m._log_land(kind, base, inf.w * s * 0.5, height)


func _flush() -> void:
	for key in _groups:
		var g: Dictionary = _groups[key]
		for ck: Vector2i in g.chunks:
			var xfs: Array = g.chunks[ck]
			var centre := Vector3(-200.0 + (ck.x + 0.5) * CHUNK, 0.0, -200.0 + (ck.y + 0.5) * CHUNK)
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = g.mesh
			mm.instance_count = xfs.size()
			for i in xfs.size():
				var xf: Transform3D = xfs[i]
				xf.origin -= centre
				mm.set_instance_transform(i, xf)
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			mmi.position = centre
			mmi.material_override = g.mat
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if g.shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mmi.visibility_range_end = g.reach
			mmi.visibility_range_end_margin = g.reach * 0.1
			mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			mmi.set_meta("kit", true)
			m.world.add_child(mmi)
	_groups.clear()


# ---------- trees ----------

func _place_trees() -> void:
	var cell := {}
	var tries := 0
	if region == "desert" or region == "snow":
		_place_dry_or_snow(cell)
		return
	while _trees.size() < int(MAX_TREES * clampf(trees_k, 0.5, 1.0)) and tries < 90000:
		tries += 1
		var p := Vector3(r.randf_range(-196.0, 196.0), 0, r.randf_range(-196.0, 196.0))
		var cls: int = t.biome_class(p.x, p.z)
		if cls != Biome.WOODLAND and cls != Biome.RIDGE:
			continue
		if not _open(p.x, p.z, 5.0) or _road_d(p.x, p.z) < ROAD_CLEAR:
			continue
		var deg := _slope_deg(p.x, p.z)
		if deg > 28.0:
			continue
		var prob: float = ((0.4 if region == "forest" else 0.7) if cls == Biome.RIDGE else 0.22 + 0.6 * t.grove(p.x, p.z)) * t.biome_clear(p.x, p.z) * minf(trees_k, 1.0)
		if r.randf() > prob:
			continue
		if not _spaced(cell, p):
			continue
		_add_tree(p, cls, deg, cell)
	# open meadow: solitary hero pines and oaks, one or two per 50 m of ground
	var heroes: Array[Vector3] = []
	var want := 38
	tries = 0
	while heroes.size() < want and tries < 20000:
		tries += 1
		var p := Vector3(r.randf_range(-196.0, 196.0), 0, r.randf_range(-196.0, 196.0))
		if t.biome_class(p.x, p.z) != Biome.MEADOW or not _open(p.x, p.z, 6.0) or _road_d(p.x, p.z) < ROAD_CLEAR or _slope_deg(p.x, p.z) > 15.0 or Vector2(p.x, p.z - m.PARK_Z).length() < 22.0:
			continue
		var near := false
		for h in heroes:
			if Vector2(h.x - p.x, h.z - p.z).length() < 25.0:
				near = true
				break
		if near or not _spaced(cell, p):
			continue
		heroes.append(p)
		_add_tree(p, Biome.MEADOW, 0.0, cell)


func _spaced(cell: Dictionary, p: Vector3) -> bool:
	var ci := Vector2i(floori(p.x / MIN_SPACING), floori(p.z / MIN_SPACING))
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for o: Vector3 in cell.get(Vector2i(ci.x + dx, ci.y + dz), []):
				if Vector2(o.x - p.x, o.z - p.z).length() < MIN_SPACING:
					return false
	return true


func _add_tree(p: Vector3, cls: int, deg: float, cell: Dictionary) -> void:
	var ci := Vector2i(floori(p.x / MIN_SPACING), floori(p.z / MIN_SPACING))
	if not cell.has(ci):
		cell[ci] = []
	cell[ci].append(p)
	_trees.append(p)
	var edge: float = t.biome_edge(p.x, p.z)
	var near_edge := edge < 8.0 and cls != Biome.RIDGE
	var feather := lerpf(r.randf_range(0.65, 0.9), 1.0, clampf(edge / 8.0, 0.0, 1.0)) if near_edge else 1.0
	var pine_share := 1.0 if cls == Biome.RIDGE else (0.1 if near_edge else (0.35 if cls == Biome.WOODLAND else 0.5))
	if region == "forest":
		pine_share = minf(1.0, pine_share + 0.35)  # the northwest and the woods: mostly conifers
	var pine := deg > 15.0 or r.randf() < pine_share
	var h: float
	var col_idx: int
	var colors: Array = m.PINE_COLORS if pine else m.LEAF_COLORS
	col_idx = r.randi() % colors.size()
	if region == "forest" and not pine:
		col_idx = [0, 4, 4, 1, 4][r.randi() % 5]  # greener broadleaf than the prairie's autumn palette
	var name: String
	if pine:
		name = ["tree_pine_a", "tree_pine_b"][r.randi() % 2]
		h = r.randf_range(10.0, 15.0) * feather
	else:
		name = ["tree_broadleaf_a", "tree_broadleaf_b", "tree_broadleaf_c"][r.randi() % 3]
		h = r.randf_range(7.0, 12.0) * feather
	if t.scene != "Billings":  # every other valley mixes young and old trees (Billings stays as signed off)
		h *= r.randf_range(0.6, 1.2) * (0.85 + 0.3 * t.grove(p.x, p.z))
	var yaw := r.randf() * TAU
	_put("tree", name, p.x, p.z, h, 0.15, yaw, Vector3.UP, col_idx, colors[col_idx], 300.0)
	if p.length() < 150.0:
		m._trunk(Vector3(p.x, t.surface_height(p.x, p.z), p.z))
	# saplings and shrubs round the parent: a full, grounded silhouette
	for k in r.randi_range(2, 4):
		var a := r.randf() * TAU
		var d := r.randf_range(2.0, 4.5)
		var q := p + Vector3(cos(a) * d, 0, sin(a) * d)
		if not _open(q.x, q.z) or _slope_deg(q.x, q.z) > 28.0:
			continue
		if r.randf() < 0.16 and _saplings < MAX_SAPLINGS:
			_saplings += 1
			_put("sapling", name, q.x, q.z, h * r.randf_range(0.45, 0.75), 0.1, r.randf() * TAU, Vector3.UP, col_idx, colors[col_idx], 200.0)
		else:
			var bc := [m.LEAF_COLORS[0], m.LEAF_COLORS[1], m.LEAF_COLORS[4], m.PINE_COLORS[1]]
			var bi := r.randi() % bc.size()
			_put("bush", ["nat_bush_a", "nat_bush_b"][r.randi() % 2], q.x, q.z, 4.5 * r.randf_range(0.45, 0.75), 0.05, r.randf() * TAU, Vector3.UP, bi, bc[bi], 170.0, false)
	if near_edge:  # the edge thickens with scrub
		for k in 2:
			var a := r.randf() * TAU
			var q := p + Vector3(cos(a), 0, sin(a)) * r.randf_range(1.5, 3.5)
			if _open(q.x, q.z) and _slope_deg(q.x, q.z) <= 28.0:
				var bi := r.randi() % 3
				_put("bush", "nat_bush_a", q.x, q.z, 4.5 * r.randf_range(0.45, 0.7), 0.05, r.randf() * TAU, Vector3.UP, bi, [m.LEAF_COLORS[0], m.LEAF_COLORS[1], m.LEAF_COLORS[4]][bi], 170.0, false)


## Desert: saguaros and barrel cactus with sage scrub in the scrub belt and thinly on the flats; snow: snow pines in groves.
## Same rules as the woods: Poisson spacing, off the road and the airfield, nothing over 22 degrees, feathered at the belt's edge.
func _place_dry_or_snow(cell: Dictionary) -> void:
	var cap := int((420 if region == "desert" else 900) * clampf(trees_k, 0.4, 1.3))
	var tries := 0
	var placed := 0
	while placed < cap and tries < 90000:
		tries += 1
		var p := Vector3(r.randf_range(-196.0, 196.0), 0, r.randf_range(-196.0, 196.0))
		var cls: int = t.biome_class(p.x, p.z)
		if cls == Biome.NONE or cls == Biome.EXCLUSION or cls == Biome.ROAD or not _open(p.x, p.z, 5.0) or _road_d(p.x, p.z) < ROAD_CLEAR:
			continue
		var deg := _slope_deg(p.x, p.z)
		if deg > 22.0:
			continue
		var prob: float
		if region == "desert":
			prob = (0.16 + 0.4 * t.grove(p.x, p.z)) if cls == Biome.WOODLAND else (0.02 if cls == Biome.MEADOW else 0.05)
		else:
			prob = (0.15 + 0.6 * t.grove(p.x, p.z)) if cls == Biome.WOODLAND else (0.01 if cls == Biome.MEADOW else 0.45)
		if r.randf() > prob * t.biome_clear(p.x, p.z) or not _spaced(cell, p):
			continue
		var ci := Vector2i(floori(p.x / MIN_SPACING), floori(p.z / MIN_SPACING))
		if not cell.has(ci):
			cell[ci] = []
		cell[ci].append(p)
		_trees.append(p)
		placed += 1
		var edge: float = t.biome_edge(p.x, p.z)
		var feather := lerpf(r.randf_range(0.7, 0.9), 1.0, clampf(edge / 8.0, 0.0, 1.0))
		if region == "snow":
			var h := r.randf_range(4.5, 12.5) * feather
			_put("tree", "tree_pine_snow_a", p.x, p.z, h, 0.15, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 300.0)
			if p.length() < 150.0:
				m._trunk(Vector3(p.x, t.surface_height(p.x, p.z), p.z))
			for k in r.randi_range(0, 2):  # a young pine or two beside it
				var a := r.randf() * TAU
				var q := p + Vector3(cos(a), 0, sin(a)) * r.randf_range(2.0, 4.5)
				if _open(q.x, q.z) and _slope_deg(q.x, q.z) <= 28.0 and _saplings < MAX_SAPLINGS:
					_saplings += 1
					_put("sapling", "tree_pine_snow_a", q.x, q.z, h * r.randf_range(0.4, 0.65), 0.1, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 200.0)
			continue
		var roll := r.randf()
		if roll < 0.62:  # tall saguaros, one or two arms
			_put("tree", "cactus_a" if roll < 0.34 else "cactus_b", p.x, p.z, r.randf_range(3.0, 6.0) * feather, 0.1, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 300.0)
			if p.length() < 150.0:
				m._trunk(Vector3(p.x, t.surface_height(p.x, p.z), p.z))
		else:  # low barrel-cactus clump
			_put("nat", "cactus_c", p.x, p.z, r.randf_range(1.0, 1.8), 0.05, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 200.0)
		for k in r.randi_range(1, 3):  # sage scrub round it
			var a := r.randf() * TAU
			var q := p + Vector3(cos(a), 0, sin(a)) * r.randf_range(1.5, 4.0)
			if not _open(q.x, q.z) or _slope_deg(q.x, q.z) > 28.0:
				continue
			var sage := [Color(0.55, 0.6, 0.42), Color(0.62, 0.62, 0.45), Color(0.48, 0.55, 0.4)]
			var si := r.randi() % sage.size()
			_put("bush", ["nat_bush_a", "nat_bush_b"][r.randi() % 2], q.x, q.z, 4.5 * r.randf_range(0.3, 0.55), 0.05, r.randf() * TAU, Vector3.UP, si, sage[si], 170.0, false)


# ---------- rocks ----------

func _place_rocks() -> void:
	var names := ["nat_rock_a", "nat_rock_b", "nat_rock_c"]
	var placed := 0
	var bases: Array[Vector3] = []
	# cliff outcrops wherever the ground is steeper than 28 degrees: half buried, leaning with the slope, ringed with grass
	for gz in range(-196, 197, 7):
		for gx in range(-196, 197, 7):
			if placed >= int(420 * rocks_k):
				break
			var x: float = gx + r.randf_range(-3.0, 3.0)
			var z: float = gz + r.randf_range(-3.0, 3.0)
			var c: int = t.biome_class(x, z)
			if c == Biome.NONE or c == Biome.EXCLUSION or c == Biome.ROAD or t.in_water(x, z):
				continue
			if _slope_deg(x, z) <= (22.0 if (region == "forest" and t.scene != "Billings") else 28.0) or r.randf() > minf(0.5 * rocks_k, 0.95):
				continue
			_rock_cluster(x, z, r.randf_range(1.6, 3.6), names, true)
			bases.append(Vector3(x, 0, z))
			placed += 1
	# a few boulders in the meadow and at the foot of the hills
	var tries := 0
	var boulders := 0
	while boulders < int(26 * rocks_k * (2.0 if region == "desert" else 1.0)) and tries < 6000:
		tries += 1
		var x := r.randf_range(-190.0, 190.0)
		var z := r.randf_range(-190.0, 190.0)
		var c: int = t.biome_class(x, z)
		if (c != Biome.MEADOW and c != Biome.WOODLAND) or not _open(x, z, 4.0) or Vector2(x, z - m.PARK_Z).length() < 18.0:
			continue
		_rock_cluster(x, z, r.randf_range(0.8, 1.8), names, false)
		bases.append(Vector3(x, 0, z))
		boulders += 1
	_drift_centres = bases


var _drift_centres: Array[Vector3] = []
var _tufts_short: Array = []
var _tufts_tall: Array = []


func _rock_cluster(x: float, z: float, size: float, names: Array, cliff: bool) -> void:
	var up := _normal(x, z).slerp(Vector3.UP, 0.3).normalized()
	_put("nat", names[r.randi() % 3], x, z, size, r.randf_range(0.25, 0.4) * size, r.randf() * TAU, up, -1, Color.WHITE, 260.0)
	for k in r.randi_range(2, 4):
		var a := r.randf() * TAU
		var q := Vector2(x, z) + Vector2(cos(a), sin(a)) * r.randf_range(1.0, size * 0.9 + 1.0)
		if t.biome_class(q.x, q.y) == Biome.EXCLUSION or t.biome_class(q.x, q.y) == Biome.ROAD:
			continue
		var up2 := _normal(q.x, q.y).slerp(Vector3.UP, 0.3).normalized()
		_put("nat", ["nat_pebble_a", "nat_pebble_b", "nat_rock_a"][r.randi() % 3], q.x, q.y, r.randf_range(0.2, 0.5), r.randf_range(0.25, 0.4) * 0.35, r.randf() * TAU, up2, -1, Color.WHITE, 160.0)
	for k in 9:  # grass tufts ringing the base
		var a := r.randf() * TAU
		var q := Vector2(x, z) + Vector2(cos(a), sin(a)) * (size * 0.5 + r.randf_range(0.3, 1.1))
		_tuft(q, r.randf() < 0.55)


## True on the gravel: within `half` m of the road's centre line or of the turnaround disc. The fences stand
## 3.9 m out, so grass and flowers start past `GRAVEL_HALF` and grow along the fence line and ditches instead.
const GRAVEL_HALF := 3.7

func _on_gravel(q: Vector2, half := GRAVEL_HALF) -> bool:
	if q.distance_to(Vector2(-33.0, -15.5)) < 6.0 + (half - 3.0):
		return true
	for i in range(1, _road.size()):
		var a := _road[i - 1]
		var ab := _road[i] - a
		var u := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
		if q.distance_to(a + ab * u) < half:
			return true
	return false


func _tuft(q: Vector2, short: bool) -> void:
	if region == "snow" or (region == "desert" and r.randf() < 0.93):
		return  # snow has no grass; the desert has a few dry tufts
	var c: int = t.biome_class(q.x, q.y)
	if c == Biome.NONE or c == Biome.EXCLUSION or c == Biome.ROAD or t.in_water(q.x, q.y) or _on_gravel(q):
		return
	(_tufts_short if short else _tufts_tall).append(q)


# ---------- flowers and grass ----------

func _place_flowers_and_grass() -> void:
	if region == "snow":
		return  # nothing blooms under the snow
	var tries := 0
	var centres := _drift_centres.duplicate()
	if region == "desert":
		centres = centres.slice(0, 5)  # a few desert marigold patches among the rocks
	var meadow_drifts := 0
	while meadow_drifts < (6 if region == "desert" else 40) and tries < 5000:
		tries += 1
		var p := Vector3(r.randf_range(-190.0, 190.0), 0, r.randf_range(-190.0, 190.0))
		var c: int = t.biome_class(p.x, p.z)
		if c != Biome.MEADOW or not _open(p.x, p.z, 3.0) or Vector2(p.x, p.z - m.PARK_Z).length() < 17.0 or _slope_deg(p.x, p.z) > 20.0:
			continue
		if t.biome_edge(p.x, p.z) < 8.0 or r.randf() < 0.4:  # the meadow's edge and sunny slopes bloom most
			centres.append(p)
			meadow_drifts += 1
	for c: Vector3 in centres:
		var mode := r.randi() % 3  # golden yellow, white daisy, lavender
		var rad := r.randf_range(1.5, 4.0)
		for k in r.randi_range(25, 60):
			var a := r.randf() * TAU
			var q := Vector2(c.x, c.z) + Vector2(cos(a), sin(a)) * sqrt(r.randf()) * rad
			if not _open(q.x, q.y) or _slope_deg(q.x, q.y) > 28.0 or _on_gravel(q, GRAVEL_HALF + 0.6):
				continue
			_put("tuft", "nat_flower_yellow", q.x, q.y, r.randf_range(0.35, 0.75), 0.02, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 110.0, false, _flower_mat(mode), "f%d" % mode)
	# ditch grass and wheat along the road, thick grass on the meadow edge, a fringe at the buildings
	for i in _road.size():
		var a := _road[i]
		var b := _road[mini(i + 1, _road.size() - 1)]
		var dir := (b - a).normalized() if a != b else Vector2.RIGHT
		var nrm := Vector2(-dir.y, dir.x)
		for side in [-1.0, 1.0]:
			for k in 3:
				var q: Vector2 = a + nrm * side * r.randf_range(4.1, 6.4) + dir * r.randf_range(0.0, 2.0)
				_tuft(q, r.randf() < 0.4)
	# pasture grass grows in drifts and clumps, not evenly: about 36 drifts (half hugging the meadow's
	# edge) of 8-14 m, dense at the heart and thinning outward, with a few lone tufts between them
	tries = 0
	var drifts := 0
	while drifts < 36 and tries < 20000:
		tries += 1
		var c := Vector2(r.randf_range(-190.0, 190.0), r.randf_range(-190.0, 190.0))
		if t.biome_class(c.x, c.y) != Biome.MEADOW or _slope_deg(c.x, c.y) > 22.0 or Vector2(c.x, c.y - m.PARK_Z).length() < 18.0:
			continue
		if drifts % 2 == 0 and t.biome_edge(c.x, c.y) > 8.0:
			continue
		drifts += 1
		var rad := r.randf_range(8.0, 14.0)
		var stretch := Vector2(r.randf_range(0.6, 1.0), r.randf_range(1.0, 1.6)).rotated(r.randf() * TAU)  # drifts are oval
		for k in r.randi_range(14, 34):
			var q := c + Vector2(r.randfn(0.0, rad * 0.45) * absf(stretch.x), r.randfn(0.0, rad * 0.45) * absf(stretch.y))
			if _slope_deg(q.x, q.y) > 28.0 or t.biome_clear(q.x, q.y) < 0.3:
				continue
			_tuft(q, r.randf() < 0.35)
			if r.randf() < 0.45:  # a clump: a tuft or two beside it
				_tuft(q + Vector2(r.randf_range(-0.9, 0.9), r.randf_range(-0.9, 0.9)), r.randf() < 0.5)
	tries = 0
	var lone := 0
	while lone < 60 and tries < 6000:
		tries += 1
		var q := Vector2(r.randf_range(-190.0, 190.0), r.randf_range(-190.0, 190.0))
		if t.biome_class(q.x, q.y) != Biome.MEADOW or _slope_deg(q.x, q.y) > 28.0 or t.biome_clear(q.x, q.y) < 0.3:
			continue
		_tuft(q, r.randf() < 0.3)
		lone += 1
	for rect: Rect2 in [Rect2(-22.3, -22.3, 12.6, 16.6), Rect2(11.0, -9.6, 6.0, 3.2)]:
		for k in int((rect.size.x + rect.size.y) * 4.0):
			var s := r.randf() * (rect.size.x + rect.size.y) * 2.0
			var q: Vector2
			if s < rect.size.x:
				q = rect.position + Vector2(s, 0)
			elif s < rect.size.x + rect.size.y:
				q = rect.position + Vector2(rect.size.x, s - rect.size.x)
			elif s < rect.size.x * 2 + rect.size.y:
				q = rect.position + Vector2(rect.size.x - (s - rect.size.x - rect.size.y), rect.size.y)
			else:
				q = rect.position + Vector2(0, rect.size.y - (s - rect.size.x * 2 - rect.size.y))
			if rect.position.x < 0 and q.y > rect.position.y + rect.size.y - 1.0:
				continue  # the hangar's open front faces the apron
			q += Vector2(r.randf_range(-0.5, 0.5), r.randf_range(-0.5, 0.5))
			(_tufts_short if r.randf() < 0.6 else _tufts_tall).append(q)
	for q: Vector2 in _tufts_short:
		_put("tuft", "nat_grass_short", q.x, q.y, r.randf_range(0.2, 0.3), 0.03, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 90.0, false)
	for q: Vector2 in _tufts_tall:
		_put("tuft", "nat_grass_tall", q.x, q.y, r.randf_range(0.3, 0.45), 0.03, r.randf() * TAU, Vector3.UP, -1, Color.WHITE, 90.0, false)


func _flower_mat(mode: int) -> ShaderMaterial:
	if not _flower_shader:
		_flower_shader = Shader.new()
		_flower_shader.code = """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform int mode = 0;  // 0 golden yellow as made, 1 white daisy, 2 lavender
void fragment() {
	vec4 t = texture(tex, UV);
	if (t.a < 0.5) discard;
	vec3 c = t.rgb;
	float petal = step(c.g * 0.9, c.r);   // petals are warm; stems and leaves are green
	if (mode == 1) c = mix(c, vec3(0.96, 0.95, 0.9) * (0.78 + 0.3 * dot(c, vec3(0.33))), petal);
	if (mode == 2) c = mix(c, vec3(0.6, 0.45, 0.9) * (0.55 + 0.7 * c.r), petal);
	ALBEDO = c;
	ROUGHNESS = 0.8;
}"""
	var mt := ShaderMaterial.new()
	mt.shader = _flower_shader
	var src := (_info("nat_flower_yellow").mesh as Mesh).surface_get_material(0) as BaseMaterial3D
	mt.set_shader_parameter("tex", src.albedo_texture)
	mt.set_shader_parameter("mode", mode)
	return mt


# ---------- the access road: fence posts, rails and utility poles ----------

const ROAD_CLEAR := 12.0   # no tree or cactus within this many metres of the road's centre line: the road, its fence and poles stay in view
const RD_N := 80           # the distance grid: 5 m cells over the +/-200 m map
var _rd := PackedFloat32Array()


func _load_road() -> void:
	for p in t.meta.get("road", []):
		_road.append(Vector2(p[0], p[1]))
	_rd.resize(RD_N * RD_N)
	for j in RD_N:
		for i in RD_N:
			var c := Vector2(-200.0 + (i + 0.5) * 5.0, -200.0 + (j + 0.5) * 5.0)
			var d := 1e9
			for q in _road:
				d = minf(d, c.distance_squared_to(q))
			_rd[j * RD_N + i] = sqrt(d) if not _road.is_empty() else 1e9


## Metres from x, z to the road centre line (a little under: the nearest 5 m cell's value less its half diagonal).
func _road_d(x: float, z: float) -> float:
	if _rd.is_empty() or absf(x) >= 200.0 or absf(z) >= 200.0:
		return 1e9
	return _rd[int((z + 200.0) / 5.0) * RD_N + int((x + 200.0) / 5.0)] - 3.6


func _road_furniture() -> void:
	if _road.size() < 3:
		return
	var wood: Material = m.tmat("wood_planks", Color(0.62, 0.55, 0.47), 1.5)
	var pole_mat: Material = m.tmat("bark", Color(0.42, 0.34, 0.26))
	for side in [-1.0, 1.0]:
		var prev := Vector3.INF
		var dist := 0.0
		for i in _road.size():
			var a := _road[i]
			var dir := (_road[mini(i + 1, _road.size() - 1)] - _road[maxi(i - 1, 0)]).normalized()
			var q: Vector2 = a + Vector2(-dir.y, dir.x) * side * 3.9
			if i > 0:
				dist += _road[i].distance_to(_road[i - 1])
			if t.biome_class(q.x, q.y) == Biome.EXCLUSION or t.biome_class(q.x, q.y) == Biome.NONE or q.length() > 195.0:
				prev = Vector3.INF
				continue
			if i % 2 != 0:
				continue
			var gy: float = t.surface_height(q.x, q.y)
			var post: MeshInstance3D = m.box(m.world, Vector3(0.12, 1.15 + 0.12, 0.12), Vector3(q.x, gy - 0.12 + (1.15 + 0.12) / 2.0, q.y), wood)
			post.rotation.y = r.randf_range(-0.2, 0.2)
			m._log_land("post", Vector3(q.x, gy - 0.12, q.y), 0.1, 1.15)
			var top := Vector3(q.x, gy + 1.15, q.y)
			if prev != Vector3.INF and prev.distance_to(top) < 9.0:
				for rh in [0.5, 0.95]:
					var p0 := Vector3(prev.x, prev.y - 1.15 + rh, prev.z)
					var p1 := Vector3(top.x, top.y - 1.15 + rh, top.z)
					var rail: MeshInstance3D = m.box(m.world, Vector3(0.05, 0.1, p0.distance_to(p1)), (p0 + p1) / 2.0, wood)
					rail.basis = Basis.looking_at((p1 - p0).normalized(), Vector3.UP)
			prev = top
	# wooden utility poles every ~45 m on the uphill side, a crossarm and three wires
	var last := Vector3.INF
	var acc := 0.0
	for i in range(1, _road.size()):
		acc += _road[i].distance_to(_road[i - 1])
		if acc < 45.0:
			continue
		acc = 0.0
		var dir := (_road[mini(i + 1, _road.size() - 1)] - _road[i - 1]).normalized()
		var q: Vector2 = _road[i] + Vector2(-dir.y, dir.x) * 5.6
		if t.biome_class(q.x, q.y) == Biome.EXCLUSION or t.biome_class(q.x, q.y) == Biome.NONE or q.length() > 195.0:
			continue
		var gy: float = t.surface_height(q.x, q.y)
		var cm := CylinderMesh.new()
		cm.top_radius = 0.1
		cm.bottom_radius = 0.14
		cm.height = 8.4
		cm.radial_segments = 8
		cm.material = pole_mat
		var pole := MeshInstance3D.new()
		pole.mesh = cm
		pole.position = Vector3(q.x, gy - 0.4 + cm.height / 2.0, q.y)
		m.world.add_child(pole)
		m._log_land("post", Vector3(q.x, gy - 0.4, q.y), 0.14, 8.0)
		var arm: MeshInstance3D = m.box(m.world, Vector3(1.7, 0.1, 0.1), Vector3(q.x, gy + 7.5, q.y), pole_mat)
		arm.rotation.y = atan2(-dir.y, dir.x) + PI / 2.0
		var tip := Vector3(q.x, gy + 7.5, q.y)
		if last != Vector3.INF:
			for off in [-0.75, 0.0, 0.75]:
				var o: Vector3 = Vector3(-dir.y, 0, dir.x) * off
				var p0: Vector3 = last + o
				var p1: Vector3 = tip + o
				var wire: MeshInstance3D = m.box(m.world, Vector3(0.02, 0.02, p0.distance_to(p1)), (p0 + p1) / 2.0 - Vector3(0, 0.3, 0), Color(0.12, 0.12, 0.12))
				wire.basis = Basis.looking_at((p1 - p0).normalized(), Vector3.UP)
		last = tip


# ---------- vignettes (data/vignettes.json): small stories at the field, one template per location ----------
# Own RNG (seeded from the city), so the main generator's sequence and every tree, rock and tuft keep their places.

var _vrng := RandomNumberGenerator.new()
var _vmats := {}
var vignettes_placed := 0
var vignettes_skipped := []


func _vignettes() -> void:
	var f := FileAccess.open("res://data/vignettes.json", FileAccess.READ)
	if f == null:
		return
	var cfg: Dictionary = JSON.parse_string(f.get_as_text())
	var city: String = t.meta.get("scene", "")
	var kind: String = cfg.cities.get(city, "")
	if kind == "":
		return
	_vrng.seed = hash(city) + 77
	for set_name in ["shared", kind]:
		for p: Dictionary in cfg.sets.get(set_name, []):
			_vprop(p)
	if not vignettes_skipped.is_empty():
		print("VIGNETTES %s (%s): placed %d, no clear spot for %s" % [city, kind, vignettes_placed, ", ".join(vignettes_skipped)])


## Finds a clear spot at or near the anchor, then builds the prop's parts there. A "pin" prop goes at exactly its x, z (set by
## hand from the map): only the hard rules can refuse it (map edge, Cub circle, strip, water), the soft ones (hangar, buildings,
## trees, slope, road corridor) are for tools/vignette_map.py to flag.
func _vprop(p: Dictionary) -> void:
	var rad: float = p.get("r", 1.0)
	var base := Vector2.ZERO
	var yaw := deg_to_rad(float(p.get("yaw", 0.0)))
	if p.has("road"):
		if _road.size() < 3:
			return
		var i := clampi(int(float(p.road) * (_road.size() - 1)), 1, _road.size() - 2)
		var dir := (_road[i + 1] - _road[i - 1]).normalized()
		base = _road[i] + Vector2(-dir.y, dir.x) * float(p.get("side", 0.0))
		if p.get("align", false):
			yaw = atan2(-dir.y, dir.x)
	else:
		base = Vector2(p.at[0], p.at[1])
	var tall := 0.0  # a prop under 1.2 m can't block the road's sightline: it only keeps off the gravel (5 m), taller ones keep the 12 m corridor
	for part: Dictionary in p.parts:
		tall = maxf(tall, float(part.get("dy", 0.0)) + (float(part.sz[0]) if part.s == "glb" else float(part.sz[1]) if part.s in ["box", "cyl", "cone"] else 0.0))
	var road_clear := ROAD_CLEAR if tall >= 1.2 else 5.0
	var pinned: bool = p.get("pin", false)
	for k in (1 if pinned else 28):
		var q := base if k == 0 else base + Vector2.from_angle(_vrng.randf() * TAU) * (1.5 + k * 1.1)
		var why := _vok(q, rad, p.get("flat", false), p.get("in", false), road_clear, pinned)
		if why == "":
			var y := yaw
			if p.get("face", "") == "cub":  # "face": "cub" turns the prop's +z side to the Cub, where players arrive
				y = atan2(-q.x, m.PARK_Z - q.y)
			elif p.get("align_road", false) and _road.size() > 2:  # bars across the nearest stretch of road
				var near := 0
				for j in _road.size():
					if _road[j].distance_squared_to(q) < _road[near].distance_squared_to(q):
						near = j
				var rd := (_road[mini(near + 1, _road.size() - 1)] - _road[maxi(near - 1, 0)]).normalized()
				y = atan2(-rd.y, rd.x)
			_vbuild(p, q, y)
			vignettes_placed += 1
			if OS.get_cmdline_user_args().has("--vignette-map"):  # tools/vignette_map.py reads these
				print("VIGMAP|%s|%s|%.2f|%.2f|%.1f" % [t.meta.get("scene", ""), p.name, q.x, q.y, rad_to_deg(y)])
			return
		if pinned:
			vignettes_skipped.append("%s (pinned spot: %s)" % [p.name, why])
			return
	vignettes_skipped.append(p.name)


## "" where a vignette may stand, else why not: outside the Cub's 14 m circle, the strip, the hangar, shed, truck and sign;
## clear of trees and steep ground; and (unless flat on the track, like a cattle guard) 12 m off the road's centre line.
## A pinned prop is only held to the hard rules (map edge, Cub circle, strip, water).
func _vok(q: Vector2, rad: float, flat: bool, inside: bool, road_clear := ROAD_CLEAR, pinned := false) -> String:
	if absf(q.x) > 150.0 or absf(q.y) > 150.0:
		return "off the map"
	if q.distance_to(Vector2(0, m.PARK_Z)) < 14.0 + rad:
		return "inside the Cub's 14 m circle"
	if absf(q.y - 20.0) < 10.0 + rad:
		return "on the strip"
	if t.in_water(q.x, q.y):
		return "in water"
	if pinned:
		return ""
	var in_hangar := q.x > -22.0 and q.x < -10.0 and q.y > -22.0 and q.y < -6.5
	if inside != in_hangar:
		if inside or (q.x > -23.0 - rad and q.x < -9.0 + rad and q.y > -23.0 - rad and q.y < -5.0 + rad):
			return "on the hangar"
	for c: Vector3 in [Vector3(-8, -1, 5.0), Vector3(14, -8, 7.0), Vector3(9, 4, 2.5), Vector3(32, 30, 3.0)]:
		if q.distance_to(Vector2(c.x, c.y)) < c.z + rad:
			return "on a building or vehicle"
	if _slope_deg(q.x, q.y) > 12.0:
		return "too steep"
	if flat:
		var c: int = t.biome_class(q.x, q.y)
		return "" if c != Biome.NONE and c != Biome.EXCLUSION else "off the map's ground"
	if not inside:
		if not _open(q.x, q.y) or _road_d(q.x, q.y) < road_clear + rad:
			return "on the road or its corridor"
		for tr in _trees:
			if Vector2(tr.x, tr.z).distance_to(q) < rad + 2.0:
				return "among trees"
	return ""


func _vmat(hex: String, tex: String) -> Material:
	var key := hex + tex
	if not _vmats.has(key):
		var mt: StandardMaterial3D = m.tmat(tex, Color(hex), 1.5) if tex != "" else m.mat(Color(hex))
		if tex == "":
			mt.roughness = 0.85
		_vmats[key] = mt
	return _vmats[key]


## Builds the parts: each stands on the ground under its own centre (Terrain.surface_height) and sinks 2 cm in; the grounded
## ones (dy 0) go in the landscape log, so the 5 mm grounding check covers them like every tree and rock.
func _vbuild(p: Dictionary, q: Vector2, yaw: float) -> void:
	var ab := Basis(Vector3.UP, yaw)
	for part: Dictionary in p.parts:
		var o: Array = part.get("o", [0, 0])
		var w := ab * Vector3(o[0], 0, o[1])
		var x := q.x + w.x
		var z := q.y + w.z
		var gy: float = t.surface_height(x, z)
		var dy: float = part.get("dy", 0.0)
		var py := yaw + deg_to_rad(float(part.get("yaw", 0.0)))
		var sz: Array = part.get("sz", [1.0])
		var c: String = part.get("c", "")
		var tex: String = part.get("tex", "")
		var s: String = part.s
		if s == "glb":
			_put("vignette", part.name, x, z, sz[0], 0.02, py, Vector3.UP, -1, Color.WHITE, 140.0, true, _vmat(c, tex) if c != "" else null, c + tex)
			continue
		var tilt: Array = part.get("tilt", [0, 0])
		var eul := Vector3(deg_to_rad(float(tilt[0])), 0, deg_to_rad(float(tilt[1])))
		var mesh: Mesh
		var ext := 0.0
		match s:
			"box":
				var bm := BoxMesh.new()
				bm.size = Vector3(sz[0], sz[1], sz[2] if sz.size() > 2 else sz[0])
				mesh = bm
				ext = bm.size.y
			"cyl", "cone":
				var cm := CylinderMesh.new()
				cm.top_radius = 0.0 if s == "cone" else sz[0]
				cm.bottom_radius = sz[0]
				cm.height = sz[1]
				cm.radial_segments = 12
				mesh = cm
				ext = cm.height
				if part.has("hor"):
					eul += Vector3(PI / 2, 0, 0) if part.hor == "z" else Vector3(0, 0, PI / 2)
					ext = sz[0] * 2.0
			"torus":
				var tm := TorusMesh.new()
				tm.inner_radius = sz[0] - sz[1]
				tm.outer_radius = sz[0] + sz[1]
				tm.rings = 16
				tm.ring_segments = 8
				mesh = tm
				ext = sz[1] * 2.0
			"stain":
				var sd: MeshInstance3D = m.decal(m.world, Vector2(sz[0], sz[1]), Vector3(x, gy + 0.03, z), "oil_puddle", Vector3.UP)
				sd.mesh.material.albedo_color = Color(1, 1, 1, 0.55)
				sd.rotate_y(py)
				continue
			"label":
				var lb := Label3D.new()
				lb.text = part.text
				lb.pixel_size = 0.006
				lb.font_size = 96
				lb.modulate = Color(0.12, 0.12, 0.1)
				lb.position = Vector3(x, gy + dy, z) + ab * Vector3(0, 0, 0.05)
				lb.rotation.y = py
				m.world.add_child(lb)
				continue
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = _vmat(c if c != "" else "#8a8a8a", tex)
		mi.basis = Basis(Vector3.UP, py) * Basis.from_euler(eul)
		mi.position = Vector3(x, gy + dy + ext / 2.0 - (0.02 if dy <= 0.0 else 0.0), z)
		mi.visibility_range_end = 140.0
		m.world.add_child(mi)
		if dy == 0.0:
			m._log_land("vignette", Vector3(x, gy, z), 0.1, ext)
