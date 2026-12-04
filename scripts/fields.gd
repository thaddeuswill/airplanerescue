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
