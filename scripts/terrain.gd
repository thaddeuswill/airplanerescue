extends RefCounted
## Height-field terrain for one airfield. Dead flat around the strip and buildings, then rolling
## land that grows into hills or mountains toward the horizon. One height() drives the mesh, the
## collision and where every prop sits, so nothing floats or sinks.

const SIZE := 1000.0
const CELL := 5.0
const FLAT := Vector2(130, 32)  # half-extents (x, z) of the flat airfield pad, centered on the origin
# near/far: hill height next to the field and at the horizon. ridged: sharp crests. mesa: terraced buttes.
# top: texture for high ground, above top_h meters.
const SHAPES := {
	"plains": {"near": 4.5, "far": 35.0, "ridged": false, "mesa": false, "top": "ground_wheat", "top_h": 9.0, "pond": true},
	"forest": {"near": 9.0, "far": 80.0, "ridged": false, "mesa": false, "top": "ground_grass", "top_h": 30.0, "pond": true},
	"desert": {"near": 10.0, "far": 75.0, "ridged": false, "mesa": true, "top": "ground_sand", "top_h": 1000.0, "pond": false},
	"snow": {"near": 8.0, "far": 150.0, "ridged": true, "mesa": false, "top": "ground_snow", "top_h": 18.0, "pond": false},
}
## How the biome classes read on each region's ground: straw on the meadow, a colour multiplier on the woodland and ridge classes.
const BIOME_TINTS := {
	"plains": {"straw": 0.38, "wood_tint": Vector3(0.78, 0.9, 0.74), "ridge_tint": Vector3(0.62, 0.72, 0.62)},
	"forest": {"straw": 0.12, "wood_tint": Vector3(0.7, 0.86, 0.7), "ridge_tint": Vector3(0.55, 0.68, 0.58)},
	"desert": {"straw": 0.0, "wood_tint": Vector3(0.95, 0.9, 0.82), "ridge_tint": Vector3(0.82, 0.62, 0.5)},
	"snow": {"straw": 0.0, "wood_tint": Vector3(0.92, 0.95, 1.0), "ridge_tint": Vector3(0.62, 0.64, 0.7), "dim": Vector3(0.84, 0.87, 0.93)},
}
const WATER_Y := -0.6
const GROUND_LAYER := 1 << 9  # physics layer 10: the ground mesh only (it is also on layer 1)

var shape: Dictionary
var noise := FastNoiseLite.new()
var detail := FastNoiseLite.new()
var groves := FastNoiseLite.new()
## Worn-ground patches the field asks for before build(): [Vector4(x1, z1, x2, z2), Vector4(width, kind, 0, 0)] pairs, kind 0 = packed
## dirt, 1 = gravel. At most 10. The shader blends them over the grass, so the apron and the paths look walked on.
var patches: Array = []
var pond := Vector3.INF  # x, z, radius of a small pond, or INF for none
var region := ""
## The valley biome map (tools/generate_biome_map.py): data/biome_data.png holds the ground height (cm in R,G) and the distance to the
## meadow/woodland boundary (B, x0.1 m); data/biome_map.png holds the class colours. Plains and forest fields use it inside +/-200 m.
const BIOME_HALF := 200.0
const BIOME_N := 512
const BIOME_PX := BIOME_HALF * 2.0 / BIOME_N
enum Biome { EXCLUSION, ROAD, MEADOW, WOODLAND, RIDGE, NONE = -1 }
static var _bh := PackedFloat32Array()
static var _be := PackedFloat32Array()
static var _bc := PackedByteArray()
static var _ba := PackedFloat32Array()  # 0..1: how freely a tall thing may stand here
static var _bimg: Image
static var _loaded := ""   # the scene the arrays above hold (one field is built at a time)
static var _meta := {}
var has_biome := false
var scene := ""            # the city whose valley this is (data/biome/<slug>_*)
var meta := {}             # that valley's data/biome/<slug>.json: region, rocks and trees density, the road centre line


static func slug(name: String) -> String:
	return name.to_lower().replace(" ", "_")


static func _load_biome(name: String) -> void:
	if _loaded == name and not _bh.is_empty():
		return
	_loaded = name
	var base := "res://data/biome/%s" % slug(name)
	_meta = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	var d := (load(base + "_data.png") as Texture2D).get_image()
	var c := (load(base + "_map.png") as Texture2D).get_image()
	_bimg = c
	_bh.resize(BIOME_N * BIOME_N)
	_be.resize(BIOME_N * BIOME_N)
	_bc.resize(BIOME_N * BIOME_N)
	_ba.resize(BIOME_N * BIOME_N)
	var cols := [Color8(0, 0, 0), Color8(0xC8, 0xA9, 0x7E), Color8(0xE5, 0xC1, 0x58), Color8(0x2D, 0x6A, 0x4F), Color8(0x1B, 0x3B, 0x2B)]
	for y in BIOME_N:
		for x in BIOME_N:
			var p := d.get_pixel(x, y)
			_bh[y * BIOME_N + x] = (roundf(p.r * 255.0) * 256.0 + roundf(p.g * 255.0)) / 100.0
			_be[y * BIOME_N + x] = roundf(p.b * 255.0) / 10.0
			_ba[y * BIOME_N + x] = p.a
			var q := c.get_pixel(x, y)
			var best := 0
			var bd := 9.0
			for k in 5:
				var dd: float = absf(q.r - cols[k].r) + absf(q.g - cols[k].g) + absf(q.b - cols[k].b)
				if dd < bd:
					bd = dd
					best = k
			_bc[y * BIOME_N + x] = best


func _bsample(arr: PackedFloat32Array, x: float, z: float) -> float:
	var fx := clampf((x + BIOME_HALF) / BIOME_PX - 0.5, 0.0, BIOME_N - 1.001)
	var fz := clampf((z + BIOME_HALF) / BIOME_PX - 0.5, 0.0, BIOME_N - 1.001)
	var i := int(fx)
	var j := int(fz)
	var u := fx - i
	var v := fz - j
	var a := arr[j * BIOME_N + i]
	var b := arr[j * BIOME_N + i + 1]
	var c := arr[(j + 1) * BIOME_N + i]
	var e := arr[(j + 1) * BIOME_N + i + 1]
	return lerpf(lerpf(a, b, u), lerpf(c, e, u), v)


## The biome class at x, z (Biome.NONE outside the +/-200 m map or on a field without one).
func biome_class(x: float, z: float) -> int:
	if not has_biome or absf(x) >= BIOME_HALF or absf(z) >= BIOME_HALF:
		return Biome.NONE
	return _bc[int((z + BIOME_HALF) / BIOME_PX) * BIOME_N + int((x + BIOME_HALF) / BIOME_PX)]


## True on the access road's gravel or within `pad` m of it (the road class is 2.6 m either side of its centre line).
func near_road(x: float, z: float, pad: float) -> bool:
	for o in [Vector2.ZERO, Vector2(pad, 0), Vector2(-pad, 0), Vector2(0, pad), Vector2(0, -pad), Vector2(pad, pad) * 0.7, Vector2(-pad, pad) * 0.7, Vector2(pad, -pad) * 0.7, Vector2(-pad, -pad) * 0.7]:
		if biome_class(x + o.x, z + o.y) == Biome.ROAD:
			return true
	return false


## 0 (never) to 1 (anywhere): the tall-thing allowance. The central approach glidepath is 0; its flanks feather up to 1.
func biome_clear(x: float, z: float) -> float:
	if not has_biome or absf(x) >= BIOME_HALF or absf(z) >= BIOME_HALF:
		return 1.0
	return _ba[int((z + BIOME_HALF) / BIOME_PX) * BIOME_N + int((x + BIOME_HALF) / BIOME_PX)]


## Metres to the nearest meadow/woodland boundary (0 where there is none).
func biome_edge(x: float, z: float) -> float:
	if not has_biome or absf(x) >= BIOME_HALF or absf(z) >= BIOME_HALF:
		return 99.0
	return _be[int((z + BIOME_HALF) / BIOME_PX) * BIOME_N + int((x + BIOME_HALF) / BIOME_PX)]


func _init(region_name: String, seed_value: int, scene_name := "") -> void:
	shape = SHAPES[region_name]
	region = region_name
	scene = scene_name
	has_biome = scene_name != "" and FileAccess.file_exists("res://data/biome/%s.json" % slug(scene_name))
	if has_biome:
		_load_biome(scene_name)
		meta = _meta
	noise.seed = seed_value
	noise.frequency = 0.0045
	noise.fractal_octaves = 5
	detail.seed = seed_value + 1
	detail.frequency = 0.04
	groves.seed = seed_value + 2
	groves.frequency = 0.012
	if shape.pond:
		var r := RandomNumberGenerator.new()
		r.seed = seed_value
		pond = Vector3(r.randf_range(-70, 50), r.randf_range(85, 110) * (1.0 if r.randf() < 0.5 else -1.0), r.randf_range(18, 26))


## 0 on the airfield pad, easing to 1 about 50 m out.
func _away(x: float, z: float) -> float:
	var d := Vector2(maxf(absf(x) - FLAT.x, 0.0), maxf(absf(z) - FLAT.y, 0.0)).length()
	return smoothstep(0.0, 50.0, d)


func height(x: float, z: float) -> float:
	var m := _away(x, z)
	var h := 0.0
	if m > 0.0:
		var amp := lerpf(shape.near, shape.far, smoothstep(140.0, 480.0, Vector2(x, z).length()))
		var n := noise.get_noise_2d(x, z)
		var t: float
		if shape.ridged:
			t = pow(1.0 - absf(n), 2.0)
		else:
			t = n * 0.5 + 0.5
		if shape.mesa:  # flat-topped steps with steep risers
			var s := t * 4.0
			t = (floorf(s) + smoothstep(0.75, 1.0, s - floorf(s))) / 4.0
		h = (t * amp + detail.get_noise_2d(x, z) * 1.2) * m
	if has_biome:  # inside the valley the map is the ground; it eases back into the field's own hills over the last 35 m
		var edge_w := 1.0 - smoothstep(BIOME_HALF - 35.0, BIOME_HALF, maxf(absf(x), absf(z)))
		if edge_w > 0.0:
			h = lerpf(h, _bsample(_bh, x, z), edge_w)
	if pond != Vector3.INF:
		var d := Vector2(x - pond.x, z - pond.y).length()
		h = lerpf(h, -2.5, 1.0 - smoothstep(pond.z * 0.55, pond.z, d))
	return h


## The height of the ground mesh itself at x, z: the same two triangles per cell that build() makes, so a prop seated with this
## touches the rendered surface. height() is the smooth field the mesh samples every CELL; between samples they differ.
func surface_height(x: float, z: float) -> float:
	var n := int(SIZE / CELL)
	var fx := (x + SIZE / 2) / CELL
	var fz := (z + SIZE / 2) / CELL
	var i := clampi(int(floorf(fx)), 0, n - 1)
	var j := clampi(int(floorf(fz)), 0, n - 1)
	var u := fx - i
	var v := fz - j
	var x0 := -SIZE / 2 + i * CELL
	var z0 := -SIZE / 2 + j * CELL
	var h00 := height(x0, z0)
	var h10 := height(x0 + CELL, z0)
	var h01 := height(x0, z0 + CELL)
	if u + v <= 1.0:
		return h00 + (h10 - h00) * u + (h01 - h00) * v
	var h11 := height(x0 + CELL, z0 + CELL)
	return h11 + (h01 - h11) * (1.0 - u) + (h10 - h11) * (1.0 - v)


## 0..1 tree density: groves and open clearings rather than an even sprinkle.
func grove(x: float, z: float) -> float:
	return smoothstep(-0.1, 0.45, groves.get_noise_2d(x, z))


## How steep the ground is: 0 flat, 1 vertical.
func slope(x: float, z: float) -> float:
	var n := Vector3(height(x - 1, z) - height(x + 1, z), 2.0, height(x, z - 1) - height(x, z + 1)).normalized()
	return 1.0 - n.y


func in_water(x: float, z: float) -> bool:
	return pond != Vector3.INF and height(x, z) < WATER_Y + 0.25


## The ground mesh (with trimesh collision) and, if there is one, the pond surface.
func build(parent: Node3D, ground_tex: String) -> void:
	var n := int(SIZE / CELL)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in n + 1:
		for i in n + 1:
			var x := -SIZE / 2 + i * CELL
			var z := -SIZE / 2 + j * CELL
			st.add_vertex(Vector3(x, height(x, z), z))
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			for k in [a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1]:
				st.add_index(k)
	st.generate_normals()
	var mesh := st.commit()
	mesh.surface_set_material(0, _material(ground_tex))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	parent.add_child(mi)
	mi.create_trimesh_collision()
	for c in mi.get_children():
		if c is StaticBody3D:
			(c as StaticBody3D).collision_layer |= GROUND_LAYER  # so a ray can test the ground alone (--landscape-check)
	if pond != Vector3.INF:
		var w := MeshInstance3D.new()
		var disc := CylinderMesh.new()
		disc.top_radius = pond.z
		disc.bottom_radius = pond.z
		disc.height = 0.02
		disc.radial_segments = 32
		var wm := ShaderMaterial.new()  # ripples drift with the wind, foam rings the bank
		wm.shader = WATER_SHADER
		wm.set_shader_parameter("tex", load("res://textures/water.png"))
		wm.set_shader_parameter("center", Vector2(pond.x, pond.y))
		wm.set_shader_parameter("radius", pond.z)
		wm.set_shader_parameter("ripples", load("res://textures/water_ripples_n.png"))
		disc.material = wm
		w.mesh = disc
		w.position = Vector3(pond.x, WATER_Y, pond.y)
		parent.add_child(w)


func _material(ground_tex: String) -> ShaderMaterial:
	var sm := ShaderMaterial.new()
	sm.shader = SHADER
	sm.set_shader_parameter("ground", load("res://textures/%s.png" % ground_tex))
	sm.set_shader_parameter("rock", load("res://textures/rock.png"))
	sm.set_shader_parameter("top", load("res://textures/%s.png" % shape.top))
	sm.set_shader_parameter("top_height", shape.top_h)
	sm.set_shader_parameter("dirt", load("res://textures/dirt_red.png"))
	sm.set_shader_parameter("gravel", load("res://textures/gravel.png"))
	var segs := PackedVector4Array()
	var infos := PackedVector4Array()
	for p in patches:
		segs.append(p[0])
		infos.append(p[1])
	while segs.size() < 10:
		segs.append(Vector4())
		infos.append(Vector4())
	sm.set_shader_parameter("seg", segs)
	sm.set_shader_parameter("info", infos)
	sm.set_shader_parameter("n_patches", mini(patches.size(), 10))
	sm.set_shader_parameter("biome_on", has_biome)
	if has_biome:
		sm.set_shader_parameter("biome", load("res://data/biome/%s_map.png" % slug(scene)))
		var tint: Dictionary = BIOME_TINTS[region]
		for k: String in tint:
			sm.set_shader_parameter(k, tint[k])
		sm.set_shader_parameter("wheat", load("res://textures/ground_wheat.png"))
	var vary := NoiseTexture2D.new()
	vary.seamless = true
	vary.noise = FastNoiseLite.new()
	vary.noise.frequency = 0.02
	sm.set_shader_parameter("vary", vary)
	return sm


# Ground blends by world height and slope: grass/dirt on the flats, rock on steep faces, the
# region's high-ground texture (wheat, snow...) on top. Two texture scales plus a big noise tint
# break up the tiling, which is what made the old flat ground look like wallpaper.
static var SHADER := _make_shader()
static var WATER_SHADER := _make_water()


static func _make_water() -> Shader:
	var s := Shader.new()
	s.code = """
shader_type spatial;
render_mode blend_mix, cull_back;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D ripples : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec2 center;
uniform float radius = 20.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 uv = wp.xz * 0.05;
	vec3 n1 = texture(ripples, uv + vec2(TIME * 0.012, TIME * 0.005)).rgb;
	vec3 n2 = texture(ripples, uv * 1.7 - vec2(TIME * 0.008, TIME * 0.011)).rgb;
	NORMAL_MAP = normalize(n1 + n2 - 1.0);
	NORMAL_MAP_DEPTH = 0.6;
	float d = length(wp.xz - center) / radius;  // 0 middle, 1 bank
	float foam = smoothstep(0.86, 0.99, d) * (0.55 + 0.45 * sin(TIME * 0.8 + wp.x * 0.9 + wp.z * 0.7));
	vec3 water = mix(vec3(0.16, 0.26, 0.24), vec3(0.3, 0.42, 0.38), texture(tex, uv * 1.6).r);
	ALBEDO = mix(water, vec3(0.86, 0.88, 0.82), foam * 0.7);
	ROUGHNESS = mix(0.32, 0.6, foam);
	SPECULAR = 0.15;  // low: at grazing angles a glossy pond mirrored the bright sky and read as ice
	ALPHA = mix(0.88, 0.97, foam);
}
"""
	return s


static func _make_shader() -> Shader:
	var s := Shader.new()
	s.code = """
shader_type spatial;
uniform sampler2D ground : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D rock : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D top : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D vary : repeat_enable;
uniform sampler2D dirt : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D gravel : source_color, filter_linear_mipmap, repeat_enable;
uniform float top_height = 1000.0;
uniform sampler2D biome : source_color, filter_linear, repeat_disable;  // class colours of the valley map
uniform sampler2D wheat : source_color, filter_linear_mipmap, repeat_enable;
uniform bool biome_on = false;
uniform float straw = 0.38;
uniform vec3 dim = vec3(1.0);   // snow: pulls the white down so peaks and fields sit under the golden sky
uniform vec3 wood_tint = vec3(0.78, 0.9, 0.74);
uniform vec3 ridge_tint = vec3(0.62, 0.72, 0.62);
uniform vec4 seg[10];   // worn ground: x1, z1, x2, z2 of a line (a blob when both ends match)
uniform vec4 info[10];  // radius, kind (0 packed dirt, 1 gravel), 0, 0
uniform int n_patches = 0;
varying vec3 wp;
varying vec3 wn;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
vec3 tri(sampler2D t, float s) {
	vec3 b = pow(abs(wn), vec3(4.0));
	b /= b.x + b.y + b.z;
	return texture(t, wp.zy * s).rgb * b.x + texture(t, wp.xz * s).rgb * b.y + texture(t, wp.xy * s).rgb * b.z;
}
void fragment() {
	float v = texture(vary, wp.xz * 0.003).r;
	vec3 g = mix(texture(ground, wp.xz * 0.2).rgb, texture(ground, wp.xz * 0.031).rgb, 0.45);
	g *= mix(vec3(0.82, 0.86, 0.78), vec3(1.08, 1.04, 0.95), v);
	float slope = 1.0 - wn.y;
	vec3 c = mix(g, tri(rock, 0.06), smoothstep(0.22, 0.42, slope + (v - 0.5) * 0.12));
	float hi = smoothstep(top_height - 5.0, top_height + 5.0, wp.y + v * 12.0) * (1.0 - smoothstep(0.4, 0.65, slope));
	c = mix(c, mix(texture(top, wp.xz * 0.17).rgb, texture(top, wp.xz * 0.029).rgb, 0.4), hi);
	// Worn ground: bare dirt and gravel where people and planes go, broken up by noise so the edges are ragged.
	float wear = 0.0;
	float gr = 0.0;
	float edge = texture(vary, wp.xz * 0.05).r + texture(vary, wp.xz * 0.19).r * 0.5 - 0.5;
	for (int i = 0; i < n_patches; i++) {
		vec2 a = seg[i].xy;
		vec2 b = seg[i].zw;
		vec2 ab = b - a;
		float t = clamp(dot(wp.xz - a, ab) / max(dot(ab, ab), 0.0001), 0.0, 1.0);
		float d = length(wp.xz - (a + ab * t)) - info[i].x * 0.5;
		float w = 1.0 - smoothstep(0.0, info[i].x * 0.5, d + edge * info[i].x * 0.35);
		if (info[i].y > 0.5) { gr = max(gr, w); } else { wear = max(wear, w); }
	}
	// the strip's 1.5-2 m graded shoulders (runway centre z = 20, 6 m half-width, ends at x = +-80)
	float sh = (1.0 - smoothstep(0.0, 0.5, abs(abs(wp.z - 20.0) - 6.9) - 0.95 + edge * 0.4)) * (1.0 - smoothstep(78.0, 84.0, abs(wp.x)));
	gr = max(gr, sh);
	// sun-bleached: the red dirt texture pulled toward dry tan; grass shows through the ragged edges
	vec3 dv = mix(texture(dirt, wp.xz * 0.2).rgb, vec3(0.64, 0.55, 0.42), 0.6) * 0.95;
	vec3 gv = mix(texture(gravel, wp.xz * 0.28).rgb, dv, 0.3 * (edge + 0.5)) * 0.9;
	float holes = smoothstep(0.30, 0.62, texture(vary, wp.xz * 0.11).r + texture(vary, wp.xz * 0.4).r * 0.35);
	c = mix(c, dv, clamp(wear, 0.0, 1.0) * mix(0.35, 0.8, holes));
	c = mix(c, gv, clamp(gr, 0.0, 1.0) * mix(0.55, 0.9, holes));
	if (biome_on) {
		vec2 buv = (wp.xz + 200.0) / 400.0;
		float inside = step(0.0, buv.x) * step(buv.x, 1.0) * step(0.0, buv.y) * step(buv.y, 1.0);
		vec3 bc = texture(biome, clamp(buv, 0.0, 1.0)).rgb;
		float w_road = exp(-dot(bc - vec3(0.784, 0.663, 0.494), bc - vec3(0.784, 0.663, 0.494)) * 60.0);
		float w_mead = exp(-dot(bc - vec3(0.898, 0.757, 0.345), bc - vec3(0.898, 0.757, 0.345)) * 60.0);
		float w_wood = exp(-dot(bc - vec3(0.176, 0.416, 0.31), bc - vec3(0.176, 0.416, 0.31)) * 60.0);
		float w_ridge = exp(-dot(bc - vec3(0.106, 0.231, 0.169), bc - vec3(0.106, 0.231, 0.169)) * 60.0);
		vec3 wh = mix(texture(wheat, wp.xz * 0.17).rgb, texture(wheat, wp.xz * 0.029).rgb, 0.4);
		c = mix(c, wh * vec3(1.0, 0.97, 0.88), w_mead * inside * straw * (1.0 - smoothstep(0.25, 0.5, slope)));  // pasture goes to straw
		c *= mix(vec3(1.0), wood_tint, w_wood * inside);   // woodland floor: darker, greener
		c *= mix(vec3(1.0), ridge_tint, w_ridge * inside); // back ridge: dark needle litter
		vec3 rd = mix(texture(gravel, wp.xz * 0.28).rgb, vec3(0.64, 0.55, 0.42), 0.35) * 0.95;
		c = mix(c, rd, clamp(w_road * inside * (0.85 + edge * 0.2), 0.0, 0.92));  // the access road
	}
	ALBEDO = c * dim;
	ROUGHNESS = mix(0.78, 1.0, v) - hi * 0.15;  // patchy: packed dirt a touch glossier, snow/wheat tops smoother
}
"""
	return s
