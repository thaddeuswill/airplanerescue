class_name Fields
## Each airfield's own layout (W6), read from data/fields.json: the hangar's size, the strip's length and
## surface, where the sign stands, and extra buildings (flight office, row of T-hangars, tie-downs, a fuel
## farm, a water tower, a beacon, a fence). The plane, truck, shed and arrival spots never move, so a
## layout can't block the work. Extras are greybox shapes for now (docs/world/README.md).

const DATA := "res://data/fields.json"
static var _data: Dictionary = {}


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _data


## The layout of a city's field: always the same one for the same city.
static func layout(city: String) -> Dictionary:
	var d := data()
	return d.layouts[d.cities.get(city, "municipal")]


## Builds the extras of a layout into g.world.
static func build_extras(g: Node, lay: Dictionary) -> void:
	for e in lay.extras:
		var p: Vector2 = Vector2(e.get("pos", [0, 0])[0], e.get("pos", [0, 0])[1])
		match e.kind:
			"tie_downs":  # a row of concrete blocks with a ring, along x
				for i in int(e.n):
					var at := Vector3(p.x + i * 5.0, 0, p.y)
					g.box(g.world, Vector3(0.6, 0.12, 0.6), at + Vector3(0, 0.06, 0), g.tmat("concrete", Color.WHITE, 1.0))
					g.cyl(g.world, 0.12, 0.12, 0.04, at + Vector3(0, 0.14, 0), Color(0.3, 0.3, 0.32), 10)
			"fence":  # posts every 4 m with two rails
				var a := Vector3(e.from[0], 0, e.from[1])
				var b := Vector3(e.to[0], 0, e.to[1])
				var n := int(a.distance_to(b) / 4.0)
				for i in n + 1:
					g.box(g.world, Vector3(0.1, 1.3, 0.1), a.lerp(b, float(i) / n) + Vector3(0, 0.65, 0), g.tmat("wood_planks"))
				for h in [0.5, 1.05]:
					var mid := (a + b) / 2.0 + Vector3(0, h, 0)
					var rail: MeshInstance3D = g.box(g.world, Vector3(a.distance_to(b), 0.06, 0.05), mid, g.tmat("wood_planks"))
					rail.look_at_from_position(mid, mid + (b - a), Vector3.UP)
					rail.rotate_y(PI / 2)
			"office":  # a small flat-roofed flight office, door toward the apron
				var at := Vector3(p.x, 0, p.y)
				g.box(g.world, Vector3(9, 3.2, 5), at + Vector3(0, 1.6, 0), g.tmat("wood_planks", Color(0.95, 0.93, 0.88), 1.0), true)
				g.box(g.world, Vector3(9.6, 0.2, 5.6), at + Vector3(0, 3.3, 0), Color(0.3, 0.28, 0.26))
				g.box(g.world, Vector3(3.0, 1.4, 0.05), at + Vector3(-1.5, 1.8, 2.52), Color(0.55, 0.7, 0.8))  # the big front window
				g.box(g.world, Vector3(1.0, 2.0, 0.05), at + Vector3(2.5, 1.0, 2.52), Color(0.35, 0.2, 0.12))  # the door
			"t_hangars":  # a row of small closed hangars: the same hangar model, smaller, no interior
				for i in int(e.n):
					g.prop("hangar", Vector3(p.x + i * 11.0, 0, p.y), 8.5, null, 0.0, "box")
			"fuel_farm":  # two storage tanks inside a low wall, a hose post
				var at := Vector3(p.x, 0, p.y)
				for x in [-2.2, 2.2]:
					g.cyl(g.world, 1.5, 1.5, 3.0, at + Vector3(x, 1.5, 0), Color(0.82, 0.82, 0.8), 16, true)
				for s in [-1, 1]:
					g.box(g.world, Vector3(8.4, 0.5, 0.2), at + Vector3(0, 0.25, s * 3.2), Color(0.6, 0.6, 0.58))
					g.box(g.world, Vector3(0.2, 0.5, 6.4), at + Vector3(s * 4.2, 0.25, 0), Color(0.6, 0.6, 0.58))
			"water_tower":  # legs, a tank and a conical roof
				var at := Vector3(p.x, 0, p.y)
				for sx in [-1, 1]:
					for sz in [-1, 1]:
						g.box(g.world, Vector3(0.3, 9.0, 0.3), at + Vector3(sx * 1.8, 4.5, sz * 1.8), Color(0.4, 0.4, 0.42))
				g.cyl(g.world, 3.0, 3.0, 4.0, at + Vector3(0, 11.0, 0), Color(0.62, 0.42, 0.3), 16, true)
				g.cyl(g.world, 0.2, 3.2, 1.6, at + Vector3(0, 13.8, 0), Color(0.35, 0.3, 0.28), 16)
			"beacon":  # the mast also shows by day; its lamp is lit from dusk (g._build_field_lights)
				var at := Vector3(p.x, 0, p.y)
				g.cyl(g.world, 0.08, 0.1, 7.0, at + Vector3(0, 3.5, 0), Color(0.3, 0.3, 0.32), 8)
				g.ball(g.world, 0.22, at + Vector3(0, 7.2, 0), Color(0.55, 0.85, 0.6))


# ---------- charm (W10): each field's own landmark, line and local discount, from data/charms.json ----------

const CHARMS := "res://data/charms.json"
static var _charms: Dictionary = {}


static func charms() -> Dictionary:
	if _charms.is_empty():
		_charms = JSON.parse_string(FileAccess.get_file_as_string(CHARMS))
	return _charms


static func charm(city: String) -> Dictionary:
	return charms().fields.get(city, {})


## True once the player has landed at a field enough times that the shed treats them as a regular.
static func regular(city: String, visits: int) -> bool:
	return visits >= int(charms().regular_visits)


## The landmark of a field, in greybox shapes (models come with W3).
static func build_charm(g: Node, city: String) -> void:
	var c := charm(city)
	if c.is_empty():
		return
	var at := Vector3(c.pos[0], 0, c.pos[1])
	match c.kind:
		"lone_tree":  # a trunk and a broad crown, bigger than the field's own trees
			g.cyl(g.world, 0.35, 0.55, 6.0, at + Vector3(0, 3.0, 0), Color(0.36, 0.26, 0.18), 8, true)
			g.ball(g.world, 4.2, at + Vector3(0, 8.0, 0), Color(0.3, 0.45, 0.22))
		"grain_elevator":  # a tall concrete tower with a bin beside it and a peaked cap
			g.box(g.world, Vector3(5, 18, 5), at + Vector3(0, 9, 0), Color(0.62, 0.6, 0.54), true)
			g.box(g.world, Vector3(3, 6, 3), at + Vector3(4.5, 3, 1), Color(0.55, 0.53, 0.48), true)
			g.cyl(g.world, 0.2, 3.4, 2.4, at + Vector3(0, 19.2, 0), Color(0.45, 0.2, 0.15), 4)
		"diner":  # a low roadside diner with a tall pole sign
			g.box(g.world, Vector3(10, 3.2, 5), at + Vector3(0, 1.6, 0), Color(0.6, 0.6, 0.57), true)
			g.box(g.world, Vector3(10.6, 0.3, 5.6), at + Vector3(0, 3.3, 0), Color(0.55, 0.15, 0.12))
			g.box(g.world, Vector3(0.2, 7.0, 0.2), at + Vector3(6.5, 3.5, 0), Color(0.3, 0.3, 0.32))
			var sign: MeshInstance3D = g.box(g.world, Vector3(2.6, 1.6, 0.2), at + Vector3(6.5, 7.2, 0), Color(0.9, 0.78, 0.3))
			sign.mesh.material.emission_enabled = g.tod != "day"  # lit from dusk
			sign.add_to_group("night_emit")
			sign.mesh.material.emission = Color(1.0, 0.8, 0.3)
			sign.mesh.material.emission_energy_multiplier = 2.0
		"derelict":  # a retired fuselage on blocks with a bent prop: yard art and a salvage source
			g.box(g.world, Vector3(6.5, 1.1, 1.0), at + Vector3(0, 1.1, 0), Color(0.55, 0.5, 0.42), true)
			g.box(g.world, Vector3(0.2, 1.6, 0.9), at + Vector3(3.2, 1.9, 0), Color(0.5, 0.45, 0.38))
			g.box(g.world, Vector3(0.1, 1.4, 0.15), at + Vector3(-3.3, 1.1, 0.3), Color(0.35, 0.32, 0.3))
			for x in [-2.0, 2.0]:
				g.box(g.world, Vector3(0.6, 0.5, 0.6), at + Vector3(x, 0.25, 0), Color(0.4, 0.3, 0.2))


# ---------- props (W3): clutter that makes a field read as lived in, from the layout's "props" list ----------

## Greybox kinds, built in code like supplies3d.gd. Every size here is a PLACEHOLDER for blocking only: no real
## dimension is sourced (see docs/world/specs/prop_<kind>.json, all `greybox: true`, sizes missing).
## A part is [shape ("b" box, "c" cylinder), size [x, y, z], centre offset [x, y, z], colour, optional tilt [rx, ry, rz] degrees].
## A colour starting "@" picks from PROP_PALETTES by the prop's position, so a row of cars is not one colour.
## At yaw 0 a prop faces +z. There is no collision: a prop can never block a route or soft-lock a job.
const PROP_KINDS := {
	"drum": [["c", [0.57, 0.88, 0.57], [0, 0.44, 0], "@drum"], ["c", [0.59, 0.04, 0.59], [0, 0.9, 0], "#3a3a3c"]],
	"tire_stack": [["c", [0.62, 0.2, 0.62], [0, 0.1, 0], "#26262a"], ["c", [0.62, 0.2, 0.62], [0, 0.3, 0], "#2c2c30"],
		["c", [0.62, 0.2, 0.62], [0, 0.5, 0], "#26262a"]],
	"crate": [["b", [0.9, 0.7, 0.9], [0, 0.35, 0], "#a98a5a"], ["b", [0.7, 0.5, 0.7], [0.1, 0.95, 0], "#98794c"]],
	"ladder": [["b", [0.05, 2.4, 0.05], [-0.2, 1.18, 0.21], "#c9a24a", [10, 0, 0]], ["b", [0.05, 2.4, 0.05], [0.2, 1.18, 0.21], "#c9a24a", [10, 0, 0]],
		["b", [0.4, 0.03, 0.03], [0, 0.39, 0.07], "#b8903e"], ["b", [0.4, 0.03, 0.03], [0, 0.79, 0.14], "#b8903e"],
		["b", [0.4, 0.03, 0.03], [0, 1.18, 0.21], "#b8903e"], ["b", [0.4, 0.03, 0.03], [0, 1.58, 0.28], "#b8903e"],
		["b", [0.4, 0.03, 0.03], [0, 1.97, 0.35], "#b8903e"]],
	"bench": [["b", [1.6, 0.06, 0.4], [0, 0.45, 0], "#8a6a45"], ["b", [1.6, 0.4, 0.05], [0, 0.72, -0.19], "#8a6a45"],
		["b", [0.06, 0.45, 0.4], [-0.7, 0.225, 0], "#4a4a4e"], ["b", [0.06, 0.45, 0.4], [0.7, 0.225, 0], "#4a4a4e"]],
	"post_sign": [["b", [0.1, 1.8, 0.1], [0, 0.9, 0], "#5a4630"], ["b", [0.9, 0.5, 0.05], [0, 1.6, 0.04], "@sign"]],
	"car": [["b", [1.8, 0.7, 4.4], [0, 0.55, 0], "@body"], ["b", [1.6, 0.55, 2.2], [0, 1.17, -0.1], "#3a4a55"],
		["b", [1.62, 0.06, 2.0], [0, 1.47, -0.1], "@body"],
		["c", [0.64, 0.2, 0.64], [-0.9, 0.32, -1.4], "#1c1c1e", [0, 0, 90]],
		["c", [0.64, 0.2, 0.64], [-0.9, 0.32, 1.4], "#1c1c1e", [0, 0, 90]],
		["c", [0.64, 0.2, 0.64], [0.9, 0.32, -1.4], "#1c1c1e", [0, 0, 90]],
		["c", [0.64, 0.2, 0.64], [0.9, 0.32, 1.4], "#1c1c1e", [0, 0, 90]]],
	"pickup": [["b", [1.9, 0.5, 4.9], [0, 0.55, 0], "@body"], ["b", [1.8, 0.8, 1.5], [0, 1.2, -0.7], "#3a4a55"],
		["b", [1.85, 0.06, 1.4], [0, 1.62, -0.7], "@body"], ["b", [1.8, 0.35, 1.8], [0, 0.97, 1.3], "#7a6a58"],
		["c", [0.68, 0.22, 0.68], [-0.92, 0.34, -1.5], "#1c1c1e", [0, 0, 90]],
		["c", [0.68, 0.22, 0.68], [-0.92, 0.34, 1.5], "#1c1c1e", [0, 0, 90]],
		["c", [0.68, 0.22, 0.68], [0.92, 0.34, -1.5], "#1c1c1e", [0, 0, 90]],
		["c", [0.68, 0.22, 0.68], [0.92, 0.34, 1.5], "#1c1c1e", [0, 0, 90]]],
	"tool_cart": [["b", [0.9, 0.05, 0.5], [0, 0.85, 0], "#7c7f84"], ["b", [0.85, 0.5, 0.45], [0, 0.57, 0], "#b3261e"],
		["b", [0.8, 0.06, 0.42], [0, 0.3, 0], "#4a4a4e"],
		["c", [0.12, 0.04, 0.12], [-0.4, 0.06, -0.18], "#1c1c1e", [0, 0, 90]],
		["c", [0.12, 0.04, 0.12], [-0.4, 0.06, 0.18], "#1c1c1e", [0, 0, 90]],
		["c", [0.12, 0.04, 0.12], [0.4, 0.06, -0.18], "#1c1c1e", [0, 0, 90]],
		["c", [0.12, 0.04, 0.12], [0.4, 0.06, 0.18], "#1c1c1e", [0, 0, 90]]],
	"chock": [["b", [0.2, 0.12, 0.16], [0, 0.06, 0], "#d9a61f"]],
	"tarp": [["b", [2.4, 0.5, 1.6], [0, 0.25, 0], "#3f5f7a"], ["b", [1.6, 0.35, 1.2], [0.2, 0.65, 0], "#476a88"],
		["c", [0.06, 0.2, 0.06], [-1.3, 0.1, -0.85], "#2a2a2c"], ["c", [0.06, 0.2, 0.06], [1.3, 0.1, -0.85], "#2a2a2c"],
		["c", [0.06, 0.2, 0.06], [-1.3, 0.1, 0.85], "#2a2a2c"], ["c", [0.06, 0.2, 0.06], [1.3, 0.1, 0.85], "#2a2a2c"]],
	"bale_stack": [["c", [1.2, 1.5, 1.2], [-0.65, 0.6, 0], "#c8a85a", [0, 0, 90]], ["c", [1.2, 1.5, 1.2], [0.65, 0.6, 0], "#bf9f52", [0, 0, 90]],
		["c", [1.2, 1.5, 1.2], [0, 1.65, 0], "#c8a85a", [0, 0, 90]]],
	"tote": [["b", [1.2, 0.14, 1.0], [0, 0.07, 0], "#8a7048"], ["b", [1.0, 1.0, 0.9], [0, 0.64, 0], "#d8dcd8"], ["b", [1.05, 0.05, 0.95], [0, 1.16, 0], "#4a4a4e"]],
}
const PROP_PALETTES := {
	"@body": ["#8c2f2b", "#2f4a6b", "#d9d4c3", "#3d5a3a", "#6b6b6b", "#b58a2e"],
	"@drum": ["#3f6fa8", "#b83a2e", "#5a7a48", "#8a8f94"],
	"@sign": ["#c9a227", "#a83228", "#2f6a4a"],
}


## Roughly how far a prop reaches from its origin, metres on the ground (for keeping clear of things).
static func prop_radius(kind: String) -> float:
	var r := 0.3
	for part: Array in PROP_KINDS[kind]:
		var o: Array = part[2]
		var s: Array = part[1]
		r = maxf(r, Vector2(o[0], o[2]).length() + 0.5 * maxf(s[0], maxf(s[1], s[2])))
	return r


## One list entry's footprints, each copy as [x, z, radius]: `n` copies, `step` apart in the prop's own frame.
static func prop_circles(e: Dictionary) -> Array:
	var st := Vector2(e.get("step", [0, 0])[0], e.get("step", [0, 0])[1])
	var yaw := -deg_to_rad(float(e.get("yaw", 0)))
	var out := []
	for i in int(e.get("n", 1)):
		var c := Vector2(e.pos[0], e.pos[1]) + (st * i).rotated(yaw)
		out.append([c.x, c.y, prop_radius(e.kind)])
	return out


## Builds a layout's props as two MultiMeshes (one of boxes, one of cylinders: two draw calls a field),
## per-instance colour, into `parent`. Returns how many instances were placed.
static func build_props(parent: Node, lay: Dictionary) -> int:
	var boxes := {"x": [], "c": []}
	var cyls := {"x": [], "c": []}
	for e: Dictionary in lay.get("props", []):
		var yaw := deg_to_rad(float(e.get("yaw", 0)))
		var base := Basis(Vector3.UP, yaw)
		var o := Vector3(e.pos[0], 0, e.pos[1])
		var st := Vector3(e.get("step", [0, 0])[0], 0, e.get("step", [0, 0])[1])
		for i in int(e.get("n", 1)):
			var at := o + base * (st * i)
			for part: Array in PROP_KINDS[e.kind]:
				var s: Array = part[1]
				var off: Array = part[2]
				var rot: Array = part[4] if part.size() > 4 else [0, 0, 0]
				var b := base * Basis.from_euler(Vector3(deg_to_rad(rot[0]), deg_to_rad(rot[1]), deg_to_rad(rot[2])))
				b = b * Basis.from_scale(Vector3(s[0], s[1], s[2]))
				var col := str(part[3])
				if col.begins_with("@"):
					var pal: Array = PROP_PALETTES[col]
					col = pal[absi(int(e.pos[0] * 3.1 + e.pos[1] * 5.7) + i * 7) % pal.size()]
				var tone := Color(col).darkened(fposmod(e.pos[0] * 1.7 + e.pos[1] * 2.3 + i * 0.37, 0.12))
				var bucket: Dictionary = boxes if part[0] == "b" else cyls
				bucket.x.append(Transform3D(b, at + base * Vector3(off[0], off[1], off[2])))
				bucket.c.append(tone)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.9
	var total := 0
	for pair in [[boxes, BoxMesh.new()], [cyls, CylinderMesh.new()]]:
		var d: Dictionary = pair[0]
		var mesh: PrimitiveMesh = pair[1]
		if d.x.is_empty():
			continue
		if mesh is BoxMesh:
			mesh.size = Vector3.ONE
		else:
			mesh.top_radius = 0.5
			mesh.bottom_radius = 0.5
			mesh.height = 1.0
			mesh.radial_segments = 10
			mesh.rings = 1
		mesh.material = mat
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mesh
		mm.instance_count = d.x.size()
		for i in d.x.size():
			mm.set_instance_transform(i, d.x[i])
			mm.set_instance_color(i, d.c[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.name = "Props"
		mmi.visibility_range_end = 220.0
		parent.add_child(mmi)
		total += d.x.size()
	return total


## What a prop must stay out of, for this city's field: the arrival spot, the plane's apron and the hangar door,
## the truck and parts table, the shed, the strip, the sign, the windsock, the hangar's own barrels and crates,
## each extra and the landmark. Returns [circles as [x, z, r], rects as [x0, z0, x1, z1]]. Mirrors main.gd's fixed
## positions (ARRIVE_POS, the truck at (-8, -1), the plane at (0, 8), the shed at (14, -8), the hangar at (-16, -14)).
static func prop_reserved(city: String) -> Array:
	var lay := layout(city)
	var k := float(lay.hangar_scale)
	var circles := [[9.0, -3.0, 3.5], [float(lay.sign[0]), float(lay.sign[1]), 3.5], [32.0, 30.0, 3.0]]
	var rects := [[-16.0 - 7.5 * k, -14.0 - 8.0 * k, -16.0 + 7.5 * k, 8.0], [-11.0, -5.5, -3.5, 6.0], [-5.0, 0.0, 9.0, 16.0],
		[10.0, -11.5, 19.5, 0.5], [-300.0, 12.0, 300.0, 28.0]]
	for p in [Vector3(8.3, 0, -4), Vector3(9.0, 0, -3.2), Vector3(8.4, 0, -2.4), Vector3(-5.0, 0, 3), Vector3(-8.7, 0, 4), Vector3(-8.8, 0, 5.2)]:
		circles.append([-16.0 + p.x * k, -14.0 + p.z * k, 1.2])
	for e: Dictionary in lay.extras:
		match e.kind:
			"tie_downs":
				rects.append([e.pos[0] - 1.0, e.pos[1] - 1.2, e.pos[0] + (int(e.n) - 1) * 5.0 + 1.0, e.pos[1] + 1.2])
			"office":
				rects.append([e.pos[0] - 5.0, e.pos[1] - 3.2, e.pos[0] + 5.0, e.pos[1] + 3.2])
			"t_hangars":
				for i in int(e.n):
					circles.append([e.pos[0] + i * 11.0, e.pos[1], 6.5])
			"fuel_farm":
				circles.append([e.pos[0], e.pos[1], 6.5])
			"water_tower":
				circles.append([e.pos[0], e.pos[1], 4.0])
			"beacon":
				circles.append([e.pos[0], e.pos[1], 2.0])
			"fence":
				for i in 21:
					var t := i / 20.0
					circles.append([lerpf(e.from[0], e.to[0], t), lerpf(e.from[1], e.to[1], t), 1.2])
	var c := charm(city)
	if not c.is_empty():
		circles.append([float(c.pos[0]), float(c.pos[1]), {"lone_tree": 3.0, "derelict": 5.0, "grain_elevator": 7.0}.get(c.kind, 8.0)])
	return [circles, rects]


## Every way this city's props break the rules: an unknown kind, a spot inside something reserved, two props
## sharing ground (a 0.5 m margin). Empty means good. The self-test fails on any line.
static func prop_conflicts(city: String) -> Array:
	var bad := []
	var res := prop_reserved(city)
	var list: Array = layout(city).get("props", [])
	for i in list.size():
		var e: Dictionary = list[i]
		if not PROP_KINDS.has(e.kind):
			bad.append("%s: unknown prop kind %s" % [city, e.kind])
			continue
		for c: Array in prop_circles(e):
			var me := Vector2(c[0], c[1])
			for z: Array in res[0]:
				if me.distance_to(Vector2(z[0], z[1])) < c[2] + z[2] + 0.5:
					bad.append("%s: %s at %s touches reserved circle %s" % [city, e.kind, str(e.pos), str(z)])
			for z: Array in res[1]:
				if me.distance_to(Vector2(clampf(me.x, z[0], z[2]), clampf(me.y, z[1], z[3]))) < c[2] + 0.5:
					bad.append("%s: %s at %s touches reserved area %s" % [city, e.kind, str(e.pos), str(z)])
			for j in i:
				for d: Array in prop_circles(list[j]):
					if me.distance_to(Vector2(d[0], d[1])) < c[2] + d[2] + 0.5:
						bad.append("%s: %s at %s overlaps %s at %s" % [city, e.kind, str(e.pos), list[j].kind, str(list[j].pos)])
	return bad


## Places no tree or grass should grow: each extra's spot, points along a fence, the sign and the landmark,
## as [x, z, radius]. main.gd `_kept_clear` reads these so a building never stands in a thicket.
static func clear_spots(city: String) -> Array:
	var out := []
	var lay := layout(city)
	for e in lay.extras:
		if e.has("pos"):
			out.append([float(e.pos[0]), float(e.pos[1]), 12.0 if e.kind != "tie_downs" else 7.0])
			if e.kind == "t_hangars":  # the row runs along x
				for i in int(e.n):
					out.append([float(e.pos[0]) + i * 11.0, float(e.pos[1]), 8.0])
		elif e.has("from"):
			for i in 9:
				var t := float(i) / 8.0
				out.append([lerpf(e.from[0], e.to[0], t), lerpf(e.from[1], e.to[1], t), 3.0])
	out.append([float(lay.sign[0]), float(lay.sign[1]), 6.0])
	for e: Dictionary in lay.get("props", []):  # W3: no tree or grass grows through a prop
		for pc: Array in prop_circles(e):
			out.append([pc[0], pc[1], pc[2] + 1.0])
	var c := charm(city)
	if not c.is_empty():
		out.append([float(c.pos[0]), float(c.pos[1]), 14.0 if c.kind != "lone_tree" else 5.0])
	return out
