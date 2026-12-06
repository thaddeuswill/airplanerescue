## Turns the purchased CGTrader "piper cub" FBX (kept in the private assets repo) into the game's exterior Cub:
## models/plane_cub_commercial.glb, gitignored. Run from a scratch Godot project that holds the FBX and its textures:
##   godot --headless --path <scratch> --script convert_commercial_cub.gd -- res://src/model.fbx res://src/model.fbm res://cub.glb
## What it does: levels the model about the main-wheel contact (the game pitches the plane to the three-point stance itself),
## puts that contact at the plane origin, scales the span to exactly 10.65 m, cuts the baked propeller away (the game mounts its
## own, ok or broken), splits out tyre_l, tyre_r and rudder as named nodes the game animates, and adds an empty antenna_elt.
## Prints the plane-space centre of the model bounds (CUB_COMMERCIAL_POS in main.gd) and the rudder hinge.
extends SceneTree

const PITCH := 0.197      # main.gd SIT_PITCH: the model is drawn in the three-point stance, the game re-applies it
const MAIN_Z := 1.85      # main wheels sit this far ahead of the model's centre line (measured from the FBX)
const GROUND_SHIFT := -0.005  # mains rest 5 mm above the ground, tail 5 mm in: within the grounding tolerance
const SPAN := 10.65
const RUDDER_HINGE_Z := 3.05  # model z of the vertical hinge line: fin ahead of it, rudder behind (visual choice, not a manual value)


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var fbm := args[1] if args.size() > 1 else "res://src/model.fbm"
	var out := args[2] if args.size() > 2 else "res://cub.glb"
	var src: Node3D = load(args[0] if args.size() > 0 else "res://src/model.fbx").instantiate()
	var mesh := (src.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh as ArrayMesh
	var lo := 1e9
	var xmin := 1e9
	var xmax := -1e9
	for s in mesh.get_surface_count():
		for v: Vector3 in mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
			lo = minf(lo, v.y)
			xmin = minf(xmin, v.x)
			xmax = maxf(xmax, v.x)
	var k := SPAN / (xmax - xmin)
	var a := -PITCH
	var tex := {"Body_shader": "textura", "lambert2": "textura", "Engine": "motor", "Panel": "cockpit", "Seats": "cockpit"}
	var names := ["body", "tyre_l", "tyre_r", "rudder", "prop_cut"]
	var parts := {}
	for n in names:
		parts[n] = ArrayMesh.new()
	var lo_c := Vector3(1e9, 1e9, 1e9)
	var hi_c := Vector3(-1e9, -1e9, -1e9)
	for s in mesh.get_surface_count():
		var arr := mesh.surface_get_arrays(s)
		var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
		var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		if idx.is_empty():
			for i in vs.size():
				idx.append(i)
		var mname: String = mesh.surface_get_material(s).resource_name
		var mat := StandardMaterial3D.new()
		mat.resource_name = mname
		mat.roughness = 0.7
		if tex.has(mname):
			mat.albedo_texture = load("%s/%s.jpg" % [fbm, tex[mname]])
		elif mname == "glass":
			mat.albedo_color = Color(0.7, 0.85, 0.9, 0.3)
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.roughness = 0.1
		elif mname == "R_light":
			mat.albedo_color = Color(0.8, 0.1, 0.1)
		else:
			mat.albedo_color = Color(0.1, 0.7, 0.2)
		var bucket := {}
		for n in names:
			bucket[n] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "u": PackedVector2Array()}
		for t in range(0, idx.size(), 3):
			var o: Array[Vector3] = []
			for j in 3:
				var p := vs[idx[t + j]]
				o.append(Vector3(p.x, p.y - lo, p.z))  # model frame: y up from the lowest point, nose -z, span x
			var part := _classify(o)
			if part == "prop_cut":
				continue
			var b: Dictionary = bucket[part]
			for j in 3:
				var q := _to_game(o[j], k, a)
				b.v.append(q)
				b.n.append(_rot(ns[idx[t + j]], a))
				b.u.append(uv[idx[t + j]])
				lo_c = lo_c.min(q)
				hi_c = hi_c.max(q)
		for n in names:
			var b: Dictionary = bucket[n]
			if b.v.is_empty():
				continue
			var ar := []
			ar.resize(Mesh.ARRAY_MAX)
			ar[Mesh.ARRAY_VERTEX] = b.v
			ar[Mesh.ARRAY_NORMAL] = b.n
			ar[Mesh.ARRAY_TEX_UV] = b.u
			(parts[n] as ArrayMesh).add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
			(parts[n] as ArrayMesh).surface_set_material((parts[n] as ArrayMesh).get_surface_count() - 1, mat)
	var root := Node3D.new()
	root.name = "plane_cub"
	for n in ["body", "tyre_l", "tyre_r", "rudder"]:
		var mi := MeshInstance3D.new()
		mi.name = n
		mi.mesh = parts[n]
		root.add_child(mi)
		mi.owner = root
	var ant := Node3D.new()
	ant.name = "antenna_elt"
	root.add_child(ant)
	ant.owner = root
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_scene(root, st)
	print("write ", doc.write_to_filesystem(st, out))
	var c := (lo_c + hi_c) / 2.0
	var yaw := Basis(Vector3.UP, -PI / 2)
	print("MODEL bounds centre ", c, "  size ", hi_c - lo_c)
	print("CUB_COMMERCIAL_POS (plane space) = ", yaw * c)
	var h := _to_game(Vector3(0, 0, RUDDER_HINGE_Z), k, a)
	print("RUDDER hinge (model space) = ", Vector3(h.x, 0, h.z))
	quit()


## Which piece a triangle belongs to, in the FBX frame (y up from the lowest point, nose -z, +/-x the wings).
func _classify(o: Array[Vector3]) -> String:
	var c := (o[0] + o[1] + o[2]) / 3.0
	if _all(o, func(p: Vector3) -> bool: return absf(p.x) <= 0.085 and p.y >= 0.83 and p.y <= 2.5 and p.z <= -2.72):
		return "prop_cut"  # the baked propeller blades and hub nut
	for side in [-1.0, 1.0]:
		if _all(o, func(p: Vector3) -> bool: return p.x * side >= 0.57 and p.x * side <= 0.97 and p.y >= -0.02 and p.y <= 0.49 and p.z >= -2.10 and p.z <= -1.60):
			return "tyre_l" if side < 0.0 else "tyre_r"
	if absf(c.x) < 0.03 and c.z > RUDDER_HINGE_Z and c.z < 3.7 and c.y > 0.24 and c.y < 1.5 and _all(o, func(p: Vector3) -> bool: return absf(p.x) < 0.03):
		return "rudder"
	return "body"


func _all(o: Array[Vector3], f: Callable) -> bool:
	for p in o:
		if not f.call(p):
			return false
	return true


func _rot(n: Vector3, a: float) -> Vector3:
	var m := Vector3(n.x, n.y * cos(a) - n.z * sin(a), n.y * sin(a) + n.z * cos(a))
	return Vector3(m.z, m.y, -m.x)


## FBX frame -> game model frame: mains at the origin, levelled by `a`, scaled, turned so the nose is -x (the game yaws it back).
func _to_game(p: Vector3, k: float, a: float) -> Vector3:
	var q := Vector3(p.x, p.y + GROUND_SHIFT, p.z + MAIN_Z)
	q = Vector3(q.x, q.y * cos(a) - q.z * sin(a), q.y * sin(a) + q.z * cos(a)) * k
	return Vector3(q.z, q.y, -q.x)
