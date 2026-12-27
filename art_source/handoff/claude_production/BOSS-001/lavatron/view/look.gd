class_name Look
# Light, air and colour shared by the key art scene and the asset viewer.

static func sky() -> Sky:
	var m := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = """
shader_type sky;
uniform vec3 top : source_color = vec3(0.80, 0.86, 0.80);
uniform vec3 side : source_color = vec3(0.40, 0.50, 0.42);
uniform vec3 low : source_color = vec3(0.36, 0.29, 0.16);
void sky() {
	float y = EYEDIR.y;
	vec3 c = y > 0.0 ? mix(side, top, smoothstep(0.0, 0.8, y)) : mix(side, low, smoothstep(0.0, 0.7, -y));
	COLOR = c;
}
"""
	m.shader = sh
	var s := Sky.new()
	s.sky_material = m
	s.radiance_size = Sky.RADIANCE_SIZE_64
	return s

static func environment(p := {}) -> Environment:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(p.get("back", "20301c"))
	e.sky = sky()
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = p.get("ambient", 0.34)
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 4.0
	e.tonemap_exposure = p.get("exposure", 1.0)
	e.ssao_enabled = true
	e.ssao_radius = 0.45
	e.ssao_intensity = 2.0
	e.ssao_power = 1.4
	e.ssao_light_affect = 0.15
	e.ssil_enabled = p.get("ssil", false)
	e.glow_enabled = true
	e.glow_intensity = p.get("glow", 0.55)
	e.glow_strength = 1.0
	e.glow_bloom = 0.06
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	e.glow_hdr_threshold = 0.9
	if p.get("fog", 0.0) > 0.0:                    # the forest behind the clearing sinks into dark green air
		e.fog_enabled = true
		e.fog_mode = Environment.FOG_MODE_DEPTH
		e.fog_light_color = Color(p.get("fog_color", "1d3322"))
		e.fog_light_energy = 1.0
		e.fog_density = p.get("fog", 0.0)
		e.fog_depth_begin = p.get("fog_from", 20.6)
		e.fog_depth_end = p.get("fog_to", 27.0)
		e.fog_depth_curve = 0.8
		e.fog_sky_affect = 0.0
	e.adjustment_enabled = true
	e.adjustment_brightness = p.get("brightness", 1.0)
	e.adjustment_contrast = p.get("contrast", 1.06)
	e.adjustment_saturation = p.get("saturation", 1.06)
	return e

const TREES := 8      # render layer of the trees
const CRAFTED := 16   # render layer of built things that get the soft light of the people from the front left
const WOOD := 32      # render layer of the pale trunks of the birch
const ALL := 0xFFFFF

# The trees have a sun of their own, the same in every way: they shade themselves and each other, but not the clearing.
# How light the ground below them is comes from the table of the ground (tools/tone.json), because the painting has soft pools of shade there and no outlines of crowns.
static func tree_sun(p := {}) -> DirectionalLight3D:
	var s := sun(p)
	s.name = "tree_sun"
	s.shadow_opacity = p.get("tree_shadow", 0.92)
	s.light_cull_mask = TREES
	s.shadow_caster_mask = TREES
	return s

static func tree(n: Node) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): m.layers = TREES

static func sun(p := {}) -> DirectionalLight3D:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-p.get("elev", 47.0), p.get("yaw", -122.0), 0)
	s.light_color = Color(p.get("sun", "ffdfae"))
	s.light_energy = p.get("sun_energy", 2.7)
	s.light_specular = p.get("spec", 0.12)     # a full sheen greys every dark green
	s.light_angular_distance = p.get("soft", 0.0)
	s.shadow_enabled = true
	s.shadow_blur = p.get("blur", 2.2)
	s.shadow_bias = p.get("bias", 0.03)
	s.shadow_normal_bias = p.get("nbias", 0.7)      # more than this and stones and branches lose their shade
	s.shadow_opacity = p.get("shadow", 0.68)
	s.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	s.directional_shadow_max_distance = p.get("shadow_far", 25.5)      # the upper edge of the picture is 24.5 m away
	s.directional_shadow_fade_start = 1.0
	s.light_cull_mask = ALL & ~TREES
	s.shadow_caster_mask = ALL & ~TREES
	return s

static func face(p := {}) -> DirectionalLight3D:
	# A soft light from the front that only people receive (render layer 2), so faces read while the ground keeps its shade.
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-p.get("face_elev", 36.0), p.get("face_yaw", -60.0), 0)
	s.light_color = Color(p.get("face", "fff0cc"))
	s.light_energy = p.get("face_energy", 1.8)
	s.name = "face"
	s.light_specular = 0.0
	s.light_cull_mask = 2 | CRAFTED
	s.shadow_enabled = false
	return s

# The painting lights the left sides of the workbench as strongly as the people. The right sides stay in the shade.
static func crafted(n: Node) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): m.layers = 1 | CRAFTED

# The painted birch trunks are bright on the left edge and grey brown on the right, although their crown is above them.
static func trunk(p := {}) -> DirectionalLight3D:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-17.0, p.get("trunk_yaw", -96.0), 0)
	s.light_color = Color(p.get("trunk", "ffdfa4"))
	s.light_energy = p.get("trunk_energy", 1.25)
	s.name = "trunk"
	s.light_specular = 0.0
	s.light_cull_mask = WOOD
	s.shadow_enabled = false
	return s

static func fill(p := {}) -> DirectionalLight3D:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-30, p.get("fill_yaw", -18.0), 0)
	s.light_color = Color(p.get("fill", "fff0d8"))
	s.light_energy = p.get("fill_energy", 0.06)
	s.light_specular = 0.0
	s.shadow_enabled = false
	return s

static func bounce(p := {}) -> DirectionalLight3D:
	# Warm light from the ground on the shaded side of people only: the shade on skin and cloth turns orange instead of grey.
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(p.get("bounce_elev", 10.0), p.get("bounce_yaw", 40.0), 0)
	s.light_color = Color(p.get("bounce", "ffd9c4"))
	s.light_energy = p.get("bounce_energy", 0.62)
	s.name = "bounce"
	s.light_specular = 0.0
	s.light_cull_mask = 2
	s.shadow_enabled = false
	return s

static func people(root: Node, p := {}, light: Texture2D = null) -> void:
	# Painted light for skin, hair, cloth and what the people carry. Eyes and things that glow keep the materials of the file.
	# So does Simm: that file has its own pictures for metal and roughness, and the lids must look like the skin round them.
	# light: the light of the key picture as a layer of its own (assets/<name>_key.png), only for the stance of that picture
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		m.layers = 3
		for i in m.mesh.get_surface_count():
			var b := m.mesh.surface_get_material(i) as BaseMaterial3D
			if b == null or b.albedo_texture == null or b.metallic > 0.3 or b.emission_enabled or b.resource_name == "simm_lids" or "eye" in b.resource_name.to_lower(): continue
			var s := ShaderMaterial.new()
			s.shader = load("res://people.gdshader")
			s.set_shader_parameter("paint", b.albedo_texture)
			for k in ["wrap", "edge", "ambient", "gloss"]:
				if p.has("p_" + k): s.set_shader_parameter(k, p["p_" + k])
			if p.has("p_warm"): s.set_shader_parameter("warm", Color(p.p_warm))
			if light:
				s.set_shader_parameter("lit", light)
				s.set_shader_parameter("light_on", float(p.get("key", 1.0)))
			m.set_surface_override_material(i, s)
