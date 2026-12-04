class_name Nature
extends RefCounted
## W4: ground cover and landmarks that differ by region, all greybox shapes in the warm palette.
## Plains: crop strips, wildflowers, a creek. Forest (hills): oaks, rock outcrops, tall grass.
## Snow: boulders and drifts. Desert: scrub, rocks, a dry wash.
## Everything is a few MultiMeshes with no collision, so nothing can block a route or a job. Water
## is a flat tinted patch, visual only. It uses its own random stream (the field's `r` is left
## alone, so existing layouts do not move) and keeps clear of buildings, the strip and the arrival
## spot through main's `_kept_clear`.

const REACH := 380.0  # beyond this the fog hides it, so it is not drawn
const NEAR_CLEAR := 42.0  # no cover this close to the origin (hangar, plane, arrival, truck)
const STRIP_BAND := 16.0  # half-width of the keep-free band around the strip (z = 20)

var _m: Node
var _t  # Terrain
var _r := RandomNumberGenerator.new()
var _mats := {}
var count := 0  # instances placed, for the one-line summary


static func build(m: Node, region_name: String, seed_value: int) -> int:
	var n := Nature.new()
	n._m = m
	n._t = m.terrain
	n._r.seed = seed_value + 7919
	if m.location in m.THICK_WOODS:
		return 0  # the 80,000-tree woods cover everything past the cleared field, so ground cover would be drawn for nothing
	match region_name:
		"plains":
			n._plains()
		"forest":
			n._hills()
		"snow":
			n._snow()
		"desert":
			n._desert()
	return n.count


# ---- placement ----

func _ok(x: float, z: float, max_slope := 0.35) -> bool:
	var p := Vector3(x, 0, z)
	if p.length() < NEAR_CLEAR or absf(z - 20.0) < STRIP_BAND or m_clear(p):
		return false
	return not _t.in_water(x, z) and _t.slope(x, z) <= max_slope


func m_clear(p: Vector3) -> bool:
	return _m._kept_clear(p) or Vector2(p.x - 9.0, p.z + 3.0).length() < 14.0  # arrival spot (ARRIVE_POS)


func _pick(area: float, max_slope := 0.35, grove := -1.0) -> Variant:
	for i in 12:
		var x := _r.randf_range(-area, area)
		var z := _r.randf_range(-area, area)
		if _ok(x, z, max_slope) and (grove < 0.0 or _t.grove(x, z) > grove):
			return Vector3(x, _t.height(x, z), z)
	return null


func _material() -> StandardMaterial3D:
	if not _mats.has("v"):
		var sm := StandardMaterial3D.new()
		sm.vertex_color_use_as_albedo = true
		sm.roughness = 0.95
		_mats["v"] = sm
	return _mats["v"]


## One MultiMesh, per-instance colour, no shadows, culled past REACH.
func _draw(mesh: Mesh, xforms: Array, colors: Array) -> void:
	if xforms.is_empty():
		return
	if mesh is ArrayMesh:
		for sidx in mesh.get_surface_count():
			mesh.surface_set_material(sidx, _material())
	else:
		(mesh as PrimitiveMesh).set("material", _material())
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for i in xforms.size():
		mm.set_instance_transform(i, xforms[i])
		mm.set_instance_color(i, colors[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.visibility_range_end = REACH
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_m.world.add_child(mmi)
	count += xforms.size()


func _tone(c: Color, spread := 0.18) -> Color:
	return c.darkened(_r.randf() * spread).lightened(_r.randf() * spread * 0.4)


# ---- meshes (unit size; each instance scales them) ----

func _flat() -> Mesh:
	var p := PlaneMesh.new()
	p.size = Vector2.ONE
	return p


## A blob: faceted ball, flat-shaded so it reads hand-cut rather than smooth.
func _blob(segs := 6, rings := 3) -> Mesh:
	var s := SphereMesh.new()
	s.radius = 0.5
	s.height = 1.0
	s.radial_segments = segs
	s.rings = rings
	var st := SurfaceTool.new()
	st.append_from(s, 0, Transform3D.IDENTITY)
	st.deindex()
	st.generate_normals()
	return st.commit()


func _tree_mesh() -> Mesh:
	var st := SurfaceTool.new()
	var stem := CylinderMesh.new()
	stem.top_radius = 0.05
	stem.bottom_radius = 0.09
	stem.height = 0.55
	stem.radial_segments = 5
	stem.rings = 1
	st.append_from(stem, 0, Transform3D(Basis(), Vector3(0, 0.27, 0)))
	var mesh: ArrayMesh = st.commit()
	var crown := SurfaceTool.new()
	for lobe in [[0.3, Vector3(-0.16, 0.7, 0.05)], [0.28, Vector3(0.18, 0.74, -0.1)], [0.26, Vector3(0.0, 0.95, 0.1)]]:
		var b := SphereMesh.new()
		b.radius = lobe[0]
		b.height = lobe[0] * 1.7
		b.radial_segments = 6
		b.rings = 3
		crown.append_from(b, 0, Transform3D(Basis(), lobe[1]))
	crown.commit(mesh)
	# the trunk surface is brown through its vertex colour; the instance colour tints the crown
	var arr := mesh.surface_get_arrays(0)
	var cols := PackedColorArray()
	cols.resize((arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())
	cols.fill(Color(0.55, 0.4, 0.3))
	arr[Mesh.ARRAY_COLOR] = cols
	var arr2 := mesh.surface_get_arrays(1)
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr2)
	return out


func _flower_mesh() -> Mesh:
	var st := SurfaceTool.new()
	var stem := CylinderMesh.new()
	stem.top_radius = 0.008
	stem.bottom_radius = 0.012
	stem.height = 0.4
	stem.radial_segments = 3
	stem.rings = 1
	st.append_from(stem, 0, Transform3D(Basis(), Vector3(0, 0.2, 0)))
	var head := SphereMesh.new()
	head.radius = 0.07
	head.height = 0.08
	head.radial_segments = 5
	head.rings = 2
	st.append_from(head, 0, Transform3D(Basis(), Vector3(0, 0.42, 0)))
	return st.commit()


# ---- drawing helpers ----

func _patches(tiles: Array, mesh_y := 0.08) -> void:
	# tiles: [x, z, sx, sz, yaw, Color]; flat quads laid on the ground
	var xf: Array = []
	var cl: Array = []
	for t in tiles:
		xf.append(Transform3D(Basis(Vector3.UP, t[4]).scaled(Vector3(t[2], 1, t[3])), Vector3(t[0], _t.height(t[0], t[1]) + mesh_y, t[1])))
		cl.append(t[5])
	_draw(_flat(), xf, cl)


## A strip of ground-hugging mesh along a wandering line z = z0 + amp * sin(x * k + phase), width `w`,
## for creeks and washes. Its corners follow the terrain, so it never floats or buries on a slope.
## Spans that would cross a building, the strip, a steep bank or the pond are left out.
func _ribbon(z0: float, amp: float, w: float, col: Color, spread: float, y: float, phase := -1.0) -> float:
	var ph := _r.randf() * TAU if phase < 0.0 else phase
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pond: Vector3 = _t.pond
	var prev := []
	var step := 4.0
	var x := -REACH
	var any := false
	while x <= REACH:
		var z := z0 + amp * sin(x * 0.011 + ph)
		var dz := amp * 0.011 * cos(x * 0.011 + ph)
		var nrm := Vector2(-dz, 1.0).normalized()
		var l := Vector2(x, z) + nrm * (w * 0.5)
		var rr := Vector2(x, z) - nrm * (w * 0.5)
		var near_pond: bool = pond != Vector3.INF and Vector2(x - pond.x, z - pond.y).length() < pond.z + w
		if _ok(x, z, 0.14) and _ok(l.x, l.y, 0.25) and _ok(rr.x, rr.y, 0.25) and not near_pond:
			var cur := [Vector3(l.x, _t.height(l.x, l.y) + y, l.y), Vector3(rr.x, _t.height(rr.x, rr.y) + y, rr.y)]
			if not prev.is_empty():
				var c := _tone(col, spread)
				st.set_color(c)
				for v in [prev[0], prev[1], cur[0], prev[1], cur[1], cur[0]]:
					st.set_normal(Vector3.UP)
					st.add_vertex(v)
				any = true
			prev = cur
		else:
			prev = []
		x += step
	if any:
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = _material()
		mi.visibility_range_end = REACH
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_m.world.add_child(mi)
		count += 1
	return ph


# ---- regions ----

func _plains() -> void:
	# crop strips: bands of gold, green and fallow, laid out like section-line farms
	var tiles: Array = []
	var bands := [Color(0.82, 0.68, 0.28), Color(0.5, 0.64, 0.26), Color(0.62, 0.5, 0.3), Color(0.7, 0.62, 0.3)]
	for field: Rect2 in [Rect2(140, -330, 190, 220), Rect2(-330, -330, 190, 150), Rect2(-330, 70, 160, 250)]:
		var x := field.position.x
		var bi := _r.randi() % bands.size()
		while x < field.end.x:
			var col: Color = bands[bi % bands.size()]
			var z := field.position.y
			while z < field.end.y:
				if _ok(x + 5, z + 5, 0.05) and _ok(x + 1, z + 1, 0.05) and _ok(x + 9, z + 9, 0.05):
					tiles.append([x + 5.0, z + 5.0, 10.0, 10.0, 0.0, _tone(col, 0.08)])
				z += 10.0
			x += 10.0
			if int(x / 10.0) % 2 == 0:  # strips two tiles wide
				bi += 1
	_patches(tiles, 0.15)
	# a creek on the side away from the pond
	var side := -1.0 if (_t.pond != Vector3.INF and _t.pond.y > 0.0) else 1.0
	_ribbon(side * 150.0, 22.0, 5.0, Color(0.42, 0.6, 0.68), 0.06, 0.1)
	# wildflower drifts
	var xf: Array = []
	var cl: Array = []
	var palette := [Color(0.95, 0.8, 0.22), Color(0.96, 0.95, 0.88), Color(0.7, 0.45, 0.8), Color(0.88, 0.32, 0.3)]
	for k in 26:
		var c: Variant = _pick(210.0, 0.25)
		if c == null:
			continue
		var col: Color = palette[_r.randi() % palette.size()]
		for i in 26:
			var a := _r.randf() * TAU
			var d := _r.randf() * 7.0
			var x: float = c.x + cos(a) * d
			var z: float = c.z + sin(a) * d
			if not _ok(x, z, 0.3):
				continue
			xf.append(Transform3D(Basis(Vector3.UP, _r.randf() * TAU).scaled(Vector3.ONE * _r.randf_range(0.8, 1.5)), Vector3(x, _t.height(x, z) - 0.02, z)))
			cl.append(col.lightened(_r.randf() * 0.15))
	_draw(_flower_mesh(), xf, cl)


func _hills() -> void:
	# oaks mixed in among the pines: round crowns, a different shape in the skyline
	var xf: Array = []
	var cl: Array = []
	for i in 140:
		var p: Variant = _pick(260.0, 0.3, 0.2)
		if p == null:
			continue
		var s := _r.randf_range(6.0, 10.0)
		xf.append(Transform3D(Basis(Vector3.UP, _r.randf() * TAU).scaled(Vector3(s, s * _r.randf_range(0.85, 1.1), s)), p - Vector3(0, 0.1, 0)))
		cl.append(_tone(Color(0.34, 0.5, 0.22), 0.22))
	_draw(_tree_mesh(), xf, cl)
	_rocks(14, 220.0, Color(0.62, 0.58, 0.54), 1.6, 4.0, 0.25)
	# tall grass on the open slopes
	_m._cards("grass_card", 2200, 1.6, Rect2(-300, -300, 600, 600), _r, Color(0.85, 0.82, 0.5))
	count += 2200


## Outcrops: tight groups of faceted lumps, set into the ground. `min_slope` keeps boulders on hillsides.
func _rocks(groups: int, area: float, base: Color, smin: float, smax: float, min_slope: float, flat := false) -> void:
	var xf: Array = []
	var cl: Array = []
	for g in groups:
		var c: Variant = _pick(area, 0.6)
		if c == null or _t.slope(c.x, c.z) < min_slope:
			continue
		for i in _r.randi_range(3, 5):
			var x: float = c.x + _r.randf_range(-3.5, 3.5)
			var z: float = c.z + _r.randf_range(-3.5, 3.5)
			if not _ok(x, z, 0.8):
				continue
			var s := _r.randf_range(smin, smax)
			var b := Basis(Vector3.UP, _r.randf() * TAU).scaled(Vector3(s * _r.randf_range(1.0, 1.5), s * (0.45 if flat else _r.randf_range(0.6, 0.95)), s * _r.randf_range(0.9, 1.3)))
			xf.append(Transform3D(b, Vector3(x, _t.height(x, z) - s * 0.15, z)))
			cl.append(_tone(base, 0.2))
	_draw(_blob(), xf, cl)


func _snow() -> void:
	_rocks(20, 280.0, Color(0.5, 0.5, 0.55), 1.0, 3.2, 0.0)
	# drifts: low, long, wind-shaped mounds, all leaning the same way (one wind)
	var xf: Array = []
	var cl: Array = []
	for i in 160:
		var p: Variant = _pick(300.0, 0.3)
		if p == null:
			continue
		var w := _r.randf_range(3.0, 8.0)
		xf.append(Transform3D(Basis(Vector3.UP, 0.4 + _r.randf_range(-0.2, 0.2)).scaled(Vector3(w, w * 0.16, w * 0.4)), p - Vector3(0, 0.05, 0)))
		cl.append(Color(0.86, 0.91, 0.99).darkened(_r.randf() * 0.06))
	_draw(_blob(7, 3), xf, cl)


func _desert() -> void:
	# a dry wash: pale sand bed with a darker, wetter-looking edge
	var ph := _ribbon(-120.0, 26.0, 11.0, Color(0.7, 0.55, 0.36), 0.05, 0.12)
	_ribbon(-120.0, 26.0, 7.0, Color(0.9, 0.8, 0.6), 0.04, 0.2, ph)  # same line, so the bed sits inside its edge
	# low scrub: sage and dry olive blobs, many of them, one draw call
	var xf: Array = []
	var cl: Array = []
	var sage := [Color(0.5, 0.55, 0.36), Color(0.62, 0.58, 0.34), Color(0.42, 0.5, 0.34)]
	for i in 650:
		var p: Variant = _pick(330.0, 0.35)
		if p == null:
			continue
		var s := _r.randf_range(0.7, 1.7)
		xf.append(Transform3D(Basis(Vector3.UP, _r.randf() * TAU).scaled(Vector3(s * 1.2, s * 0.6, s)), p + Vector3(0, s * 0.1, 0)))
		cl.append(_tone(sage[_r.randi() % sage.size()], 0.15))
	_draw(_blob(), xf, cl)
	_rocks(16, 300.0, Color(0.74, 0.5, 0.38), 1.0, 3.0, 0.0, true)
