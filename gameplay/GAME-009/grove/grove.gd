extends RefCounted
## The clearing of the old tree, south of the camp. build(parent) puts the whole place under `parent` in world metres
## (x = tile x * 0.8, z = tile y * 0.8), with its own lights. Plants, grass and ground are those of GAME-008.
## Needs res://look.gd (GAME-009 has it), res://grove/ and the files of files.txt in res://assets/.

const Air := preload("res://look.gd")
const TREES := ["oak", "oak_low", "birch", "pine_back", "pine_left"]
const CELL := 4.0                   # the grass is cut into squares, so that only what is in the window is drawn


## Returns env (for the WorldEnvironment), bloom (the flowers of the friend, hidden), and grass (its materials: `lit_count` and `lit` press blades down in rings, as in GAME-008).
static func build(parent: Node3D) -> Dictionary:
	var g: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://grove/grove.json"))
	var p := {"shadow_far": 30.0}
	var clear := {"shadow_far": 30.0, "shadow": 0.95, "blur": 1.3}      # stronger than in GAME-008: Simm and the tree must stand firmly in the pattern of the grass
	for l in [Air.sun(clear), Air.tree_sun(p), Air.fill(p), Air.face(p), Air.trunk(p), Air.bounce(p)]: parent.add_child(l)
	var turf := _ground(parent, g)
	var meshes := {}
	for it in g["items"]: _plant(parent, g, it, meshes)
	for s in g["shade"]: _shade(parent, s, meshes)
	_stones(parent, g)
	var grass := _grass(parent, g, turf)
	var bloom := Node3D.new()
	bloom.name = "bloom"
	bloom.visible = false
	parent.add_child(bloom)
	for f in g["bloom"]: _flower(bloom, f[0], f[1], f[2], f[3], f[4], 1.0, meshes)
	return {"env": Air.environment(p), "bloom": bloom, "grass": grass}


static func _ground(parent: Node3D, g: Dictionary) -> ShaderMaterial:
	var mi := MeshInstance3D.new()
	mi.name = "ground"
	var q := PlaneMesh.new()
	q.size = Vector2(70, 70)
	mi.mesh = q
	mi.position = Vector3(g.mask.center[0], 0, g.mask.center[1])
	var m := ShaderMaterial.new()
	m.shader = load("res://grove/ground.gdshader")
	for k in [["soil", "res://assets/gs001_basecolor.png"], ["turf", "res://assets/turf_basecolor.png"], ["turf_n", "res://assets/turf_normal.png"], ["mask", "res://grove/ground_mask.png"], ["sand", "res://grove/sand_tone.png"], ["turf_hue", "res://grove/turf_hue.png"]]:
		m.set_shader_parameter(k[0], load(k[1]))
	m.set_shader_parameter("mask_center", Vector2(g.mask.center[0], g.mask.center[1]))
	m.set_shader_parameter("mask_span", g.mask.span)
	m.set_shader_parameter("soil_tint", Vector3(0.945, 0.685, 0.68))
	m.set_shader_parameter("turf_tint", Vector3(0.665, 0.60, 0.81))
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return m


## All meshes of a model: name -> [mesh, place inside the model]
static func _parts(asset: String, meshes: Dictionary) -> Dictionary:
	if not meshes.has(asset):
		var n: Node3D = (load("res://assets/%s.glb" % asset) as PackedScene).instantiate()
		var d := {}
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			var t := m.transform
			var up := m.get_parent()
			while up is Node3D and up != n:
				t = (up as Node3D).transform * t
				up = up.get_parent()
			d[String(m.name)] = [m.mesh, t]
		n.free()
		meshes[asset] = d
	return meshes[asset]


static func _plant(parent: Node3D, g: Dictionary, it: Array, meshes: Dictionary) -> void:
	if String(it[0]).begins_with("f:"):
		_flower(parent, String(it[0]).substr(2), it[1], it[2], it[3], it[4], it[5], meshes)
		return
	var q: Dictionary = g.presets[it[0]]
	var lean := Basis(Vector3.RIGHT, -deg_to_rad(it[6] if it.size() > 6 else q.lean))
	var s: Array = q.get("squash", [1.0, 1.0, 1.0])
	var place := Transform3D(lean * Basis.from_scale(Vector3(s[0], s[1], s[2])) * Basis(Vector3.UP, deg_to_rad(it[3])) * Basis.from_scale(Vector3.ONE * float(it[4])), Vector3(it[1], 0, it[2]))
	var parts := _parts(q.asset, meshes)
	for k in parts:
		var mi := MeshInstance3D.new()
		mi.mesh = parts[k][0]
		mi.transform = place * parts[k][1]
		if q.asset in TREES: mi.layers = Air.TREES
		if String(k).ends_with("_wood"): mi.layers |= Air.WOOD
		for i in mi.mesh.get_surface_count():
			var own := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if own: mi.set_surface_override_material(i, _lit(own, q, it))
		parent.add_child(mi)


## The light over leaves and wood that was measured for the painting (clearing.gd of GAME-008), carried to another place and size.
static func _lit(own: BaseMaterial3D, q: Dictionary, it: Array) -> Material:
	var wood := own.resource_name.ends_with("_paint")
	var t: Array = q.get("tone", [1.0, 1.0, 1.0])
	var w: Array = q.get("bark", [1.0, 1.0, 1.0]) if wood else [1.0, 1.0, 1.0]
	var tone := [t[0] * w[0], t[1] * w[1], t[2] * w[2]]
	if wood and q.has("wood"): tone = q.wood.tone
	var dim: float = it[5]
	var c := Color(tone[0], tone[1], tone[2]).srgb_to_linear() * Color(dim * dim, dim, dim)      # further back in the wood the light is cooler and weaker
	var s := ShaderMaterial.new()
	s.shader = load("res://grove/plant.gdshader")
	s.resource_name = own.resource_name
	s.set_shader_parameter("albedo_tex", own.albedo_texture)
	s.set_shader_parameter("base", own.albedo_color)
	s.set_shader_parameter("rough", own.roughness)
	s.set_shader_parameter("tone", Vector3(c.r, c.g, c.b))
	var l: Variant = q.get("light") if own.resource_name.ends_with("_leaves") else (q.get("wood") if wood else null)
	if l != null:
		var k: float = float(it[4]) / float(q.scale)
		for v in ["right", "up", "wide", "high", "cross_"]: s.set_shader_parameter(v, Vector3(l[v][0], l[v][1], l[v][2]))
		s.set_shader_parameter("middle", Vector3(it[1], l.height * k, it[2]))
		s.set_shader_parameter("unit", l.unit * k)
		s.set_shader_parameter("span", Vector4(l.span[0], l.span[1], l.span[2], l.span[3]))
	return s


static func _flower(parent: Node3D, part: String, x: float, z: float, yaw: float, size: float, dim: float, meshes: Dictionary) -> void:
	var d: Array = _parts("posies", meshes)[part]
	var mi := MeshInstance3D.new()
	mi.mesh = d[0]
	mi.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)) * Basis.from_scale(Vector3.ONE * size), Vector3(x, 0, z)) * Transform3D(d[1].basis, Vector3.ZERO)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)


## The shade of an oak that nobody sees: [x, z, size]
static func _shade(parent: Node3D, s: Array, meshes: Dictionary) -> void:
	var parts := _parts("oak", meshes)
	for k in parts:
		var mi := MeshInstance3D.new()
		mi.mesh = parts[k][0]
		mi.transform = Transform3D(Basis(Vector3.UP, s[0] * 1.3) * Basis.from_scale(Vector3.ONE * float(s[2])), Vector3(s[0], 0, s[1])) * parts[k][1]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		parent.add_child(mi)


static func _stones(parent: Node3D, g: Dictionary) -> void:
	var n: Node3D = (load("res://grove/stones.glb") as PackedScene).instantiate()
	parent.add_child(n)
	for s in g["stones"]:
		var m := n.find_child(s[0], true, false) as Node3D
		m.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(s[5])) * Basis.from_scale(Vector3.ONE * float(s[4])), Vector3(s[1], s[2], s[3]))


static func _grass(parent: Node3D, g: Dictionary, turf: ShaderMaterial) -> Array:
	var img: Image = (load("res://grove/ground_mask.png") as Texture2D).get_image()
	if img.is_compressed(): img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	var raw := img.get_data()
	var side := img.get_width()
	var x0: float = g.mask.center[0] - g.mask.span * 0.5
	var z0: float = g.mask.center[1] - g.mask.span * 0.5
	var per: float = side / float(g.mask.span)
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var mats := []
	for spec in [["grass_tuft", 44000], ["grass_tall", 7000]]:
		var parts := _parts(spec[0], {})
		var mesh: Mesh = parts[parts.keys()[0]][0]
		var tall: bool = spec[0] == "grass_tall"
		var mat := ShaderMaterial.new()
		mat.shader = load("res://grove/grass.gdshader")
		for k in ["mask", "mask_center", "mask_span", "turf_tint", "turf_hue"]: mat.set_shader_parameter(k, turf.get_shader_parameter(k))
		mat.set_shader_parameter("flat_room", Vector4(g.room[0], g.room[1], g.room[2], g.room[3]))
		mats.append(mat)
		var cells := {}
		for i in spec[1]:
			var x := rng.randf_range(15.0, 43.5)
			var z := rng.randf_range(23.5, 48.0)
			var a := 4 * (int((z - z0) * per) * side + int((x - x0) * per))
			var earth := raw[a] / 255.0
			var near := 1.0 - absf(raw[a + 1] / 255.0 - 0.30) / 0.30
			if earth > (rng.randf_range(0.20, 1.0) if tall else rng.randf_range(0.25, 0.92)): continue
			if tall and rng.randf() > 0.25 + 0.9 * maxf(near, 0.0): continue
			var s := rng.randf_range(0.75, 1.25)
			var v := 1.0 + rng.randf_range(-0.07, 0.07)
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s * 0.90, s * rng.randf_range(0.8, 1.25) * 0.80, s * 0.90))
			var c := Vector2i(int(x / CELL), int(z / CELL))
			if not cells.has(c): cells[c] = [[], []]
			cells[c][0].append(Transform3D(b, Vector3(x, 0, z)))
			cells[c][1].append(Color(v if v < 1.0 else 1.0 + (v - 1.0) * 1.25, v, v if v < 1.0 else 1.0 + (v - 1.0) * 1.5))
		if tall:                                             # short tufts between the slabs and along the hedge
			for t in g["tufts"]:
				var c := Vector2i(int(t[0] / CELL), int(t[1] / CELL))
				if not cells.has(c): cells[c] = [[], []]
				cells[c][0].append(Transform3D(Basis(Vector3.UP, deg_to_rad(t[2])).scaled(Vector3(t[3], t[3] * 0.85, t[3])), Vector3(t[0], 0, t[1])))
				cells[c][1].append(Color(t[4] * 0.97, t[4], t[4] * 0.94))
		for c in cells:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = mesh
			mm.instance_count = cells[c][0].size()
			for i in mm.instance_count:
				mm.set_instance_transform(i, cells[c][0][i])
				mm.set_instance_color(i, cells[c][1][i])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			parent.add_child(mi)
	return mats
