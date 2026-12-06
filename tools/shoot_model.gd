extends SceneTree
## Renders a glb from several angles with sun and sky, for checking a model by eye.
##   xvfb-run -a -s "-screen 0 1280x800x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 --script tools/shoot_model.gd -- model.glb /tmp/out_prefix [rotate_y_deg]
## Views: three-quarter front, side, three-quarter rear, front, top, cockpit close-up.

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var path: String = args[0]
	var prefix: String = args[1]
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var err := doc.append_from_file(path, st)
	if err != OK:
		push_error("load failed %d" % err)
		quit(1)
		return
	var model: Node3D = doc.generate_scene(st)
	root.add_child(model)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.62, 0.74, 0.88)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.8, 0.9)
	env.ambient_light_energy = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = env
	root.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.light_energy = 0.95
	sun.shadow_enabled = true
	root.add_child(sun)
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60)
	ground.mesh = pm
	ground.position = Vector3(2, -1.857, 0)
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.38, 0.45, 0.3)
	ground.material_override = gm
	root.add_child(ground)
	var cam := Camera3D.new()
	cam.fov = 40
	root.add_child(cam)
	var c := Vector3(2.0, -0.6, 0)
	var views := {
		"front34": [Vector3(-7.5, 1.2, -6.5), c],
		"side": [Vector3(2.0, -0.4, -11.5), c],
		"rear34": [Vector3(10.5, 1.0, 6.5), c],
		"front": [Vector3(-12.0, -0.4, 0.01), c],
		"top": [Vector3(2.0, 12.5, 0.01), Vector3(2.0, 0, 0)],
		"cockpit": [Vector3(-2.2, 0.6, -2.4), Vector3(0.4, -0.7, -0.2)],
		# close-ups: door sill, bolt (both sides), rudder hinge, cylinders, nose eyebrow, wingtip
		"c_sill": [Vector3(0.5, -0.8, -2.0), Vector3(0.5, -0.9, -0.35)],
		"c_bolt_r": [Vector3(2.4, -0.3, -3.4), Vector3(2.4, -0.45, -0.3)],
		"c_bolt_l": [Vector3(2.4, -0.3, 3.4), Vector3(2.4, -0.45, 0.3)],
		"c_rudder": [Vector3(6.3, 0.2, -2.0), Vector3(4.95, 0.1, 0.0)],
		"c_cyl": [Vector3(-1.6, -0.35, -1.7), Vector3(-0.85, -0.7, -0.4)],
		"c_cyl_top": [Vector3(-0.85, 1.8, -0.9), Vector3(-0.85, -0.6, -0.3)],
		"c_nose": [Vector3(-2.9, 0.3, -1.0), Vector3(-1.25, -0.55, 0.0)],
		"c_gear": [Vector3(0.2, -1.4, -2.2), Vector3(0.3, -1.5, -0.45)],
		"c_tip": [Vector3(0.6, 1.3, -7.4), Vector3(0.5, 0.15, -5.2)],
	}
	for k in views:
		cam.look_at_from_position(views[k][0], views[k][1], Vector3.UP)
		if k == "cockpit":
			cam.fov = 55
		else:
			cam.fov = 40
		await process_frame
		await process_frame
		await process_frame
		var img := root.get_viewport().get_texture().get_image()
		img.save_png("%s_%s.png" % [prefix, k])
	quit(0)
