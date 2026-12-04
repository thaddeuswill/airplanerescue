class_name Supplies3D
## W7: the shop supplies as things in the world. A steel rack on the hangar's back wall holds one group
## per consumable in `main.SUPPLIES` (oil quarts, brake fluid, dope, penetrant, safety wire, cotter pins,
## gaskets); a jerry can stands by the fuel truck for the fresh avgas the truck sells. How many of a group
## you can see is your real stock (`main.inventory`, capped at CAP), so buying restocks the rack and using
## supplies thins it. Aim at a group: the prompt names it and its count; E opens that item's page in the
## catalog and buys through `main._buy_supply`, the one stock the shops and toolbox use. No price,
## quote, quantity or sign-off rule lives here. Shapes are greybox primitives (docs/world/README.md);
## their sizes are unsourced, see docs/world/specs/supplies.json.

const CAP := 6  # most objects drawn per group: the rack never looks fuller than a shelf can hold
const SLOT_W := 0.74  # one group's width on a shelf, metres
const TIER_Y := [0.32, 0.82, 1.32, 1.82]  # shelf top heights, metres (greybox)
const RACK_X := 5.9  # floor offset in the hangar, scaled by main._kx like the other fittings
const RACK_Z := -6.55
const FUEL_CAN := "Fresh avgas"  # not in SUPPLIES: the truck sells it (main._buy_can)

## key, shape (cyl or box), size (cyl: radius, height; box: x, y, z), colour (hex), slot (tier, column).
const GROUPS := [
	{"key": "Aviation oil", "shape": "cyl", "size": [0.045, 0.17, 0.0], "color": "#d8c04a", "slot": [0, 0]},
	{"key": "Brake fluid", "shape": "cyl", "size": [0.04, 0.13, 0.0], "color": "#b83a2e", "slot": [0, 1]},
	{"key": "Penetrant", "shape": "cyl", "size": [0.033, 0.16, 0.0], "color": "#3f6fa8", "slot": [1, 0]},
	{"key": "Dope", "shape": "cyl", "size": [0.09, 0.2, 0.0], "color": "#8a8f94", "slot": [1, 1]},
	{"key": "Safety wire", "shape": "cyl", "size": [0.06, 0.07, 0.0], "color": "#c9ccd0", "slot": [2, 0]},
	{"key": "Cotter pin", "shape": "box", "size": [0.09, 0.05, 0.06], "color": "#b08a52", "slot": [2, 1]},
	{"key": "Gasket", "shape": "box", "size": [0.2, 0.025, 0.15], "color": "#e3d8bc", "slot": [3, 0]},
]


## Builds the rack and the can into g.world. `at` is the hangar's centre, `k` its scale (data/fields.json).
static func build(g: Node, at: Vector3, k: float) -> void:
	g.supply_view = {}
	var steel := Color(0.36, 0.38, 0.4)
	var base: Vector3 = at + g._kx(k, Vector3(RACK_X, 0, RACK_Z))
	for sx in [-1, 1]:  # two uprights and four shelf boards, 1.5 m wide and 0.4 m deep
		g.box(g.world, Vector3(0.05, 2.0, 0.4), base + Vector3(sx * 0.75, 1.0, 0), steel)
	for y in TIER_Y:
		g.box(g.world, Vector3(1.5, 0.04, 0.4), base + Vector3(0, y - 0.02, 0), steel)
	for gr in GROUPS:
		var slot: Array = gr.slot
		var origin: Vector3 = base + Vector3((slot[1] - 0.5) * SLOT_W, TIER_Y[slot[0]], 0.0)
		_add_group(g, gr, origin, 0.16)
	_add_can(g)
	sync(g)


## One group: a MultiMesh of up to CAP copies (one draw call) and a box to aim at.
static func _add_group(g: Node, gr: Dictionary, origin: Vector3, depth_z: float) -> void:
	var s: Array = gr.size
	var mesh: Mesh
	var half_h: float
	var pitch: float
	var depth: float
	if gr.shape == "cyl":
		var cm := CylinderMesh.new()
		cm.top_radius = s[0]
		cm.bottom_radius = s[0]
		cm.height = s[1]
		cm.radial_segments = 8
		cm.rings = 1
		mesh = cm
		half_h = s[1] / 2.0
		pitch = s[0] * 2.0 + 0.02
		depth = pitch
	else:
		var bm := BoxMesh.new()
		bm.size = Vector3(s[0], s[1], s[2])
		mesh = bm
		half_h = s[1] / 2.0
		pitch = s[0] + 0.02
		depth = s[2] + 0.02
	mesh.material = g.mat(Color(gr.color))
	var cols := maxi(1, int((SLOT_W - 0.04) / pitch))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = CAP
	for i in CAP:  # the grid: along the shelf first, then a second row behind
		var c := i % cols
		var rw := i / cols
		var x := (c - (mini(cols, CAP) - 1) / 2.0) * pitch
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(x, half_h, depth_z - rw * depth)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.position = origin
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.world.add_child(mmi)
	mm.visible_instance_count = 0
	var key: String = gr.key
	var hit: StaticBody3D = g.interactable(g.world, origin + Vector3(0, 0.1, 0.0), Vector3(SLOT_W - 0.02, 0.2 + s[1], 0.4), "supply")
	hit.set_meta("supply", key)
	g.supply_view[key] = mm


## The jerry can by the fuel truck: aim at it to open the truck's menu, where the can is sold.
static func _add_can(g: Node) -> void:
	var bm := BoxMesh.new()
	bm.size = Vector3(0.34, 0.44, 0.16)
	bm.material = g.mat(Color("#a8352b"))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = bm
	mm.instance_count = CAP
	for i in CAP:  # a row of cans along the truck's flank, two high once past three
		var c := i % 3
		var up := i / 3
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(c * 0.38, 0.22 + up * 0.44, 0)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.position = CAN_AT
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.world.add_child(mmi)
	mm.visible_instance_count = 0
	var hit: StaticBody3D = g.interactable(g.world, CAN_AT + Vector3(0.38, 0.45, 0), Vector3(1.2, 0.9, 0.4), "supply")
	hit.set_meta("supply", FUEL_CAN)
	g.supply_view[FUEL_CAN] = mm


## Beside the truck's cab-side flank, on the grass; the truck spot never moves across fields, so neither does this.
const CAN_AT := Vector3(-5.4, 0, -2.6)


## How many objects a stock of `n` shows.
static func shown(n: int) -> int:
	return clampi(n, 0, CAP)


## Makes every group show min(stock, CAP) objects. Cheap: eight dictionary reads and a compare a frame,
## so every way the stock can change (buy, use, load a save, a sign-off) shows without a hook of its own.
static func sync(g: Node) -> void:
	for key in g.supply_view:
		var mm: MultiMesh = g.supply_view[key]
		if not is_instance_valid(mm):
			continue
		var n := shown(int(g.inventory.get(key, 0)))
		if mm.visible_instance_count != n:
			mm.visible_instance_count = n


## The name and count the prompt shows when you aim at a group.
static func label(g: Node, key: String) -> String:
	var n := int(g.inventory.get(key, 0))
	var name: String = "Jerry can of fresh avgas" if key == FUEL_CAN else g.SUPPLIES[key].name
	return "%s: %s" % [name, ("%d on hand" % n) if n > 0 else "none left"]
