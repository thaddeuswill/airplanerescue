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
const WATER_Y := -0.6

var shape: Dictionary
var noise := FastNoiseLite.new()
var detail := FastNoiseLite.new()
var groves := FastNoiseLite.new()
## Worn-ground patches the field asks for before build(): [Vector4(x1, z1, x2, z2), Vector4(width, kind, 0, 0)] pairs, kind 0 = packed
## dirt, 1 = gravel. At most 10. The shader blends them over the grass, so the apron and the paths look walked on.
var patches: Array = []
var pond := Vector3.INF  # x, z, radius of a small pond, or INF for none


func _init(region: String, seed_value: int) -> void:
	shape = SHAPES[region]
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
	ALBEDO = c;
	ROUGHNESS = mix(0.78, 1.0, v) - hi * 0.15;  // patchy: packed dirt a touch glossier, snow/wheat tops smoother
}
"""
	return s
