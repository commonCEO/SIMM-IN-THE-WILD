extends Node3D
# The painted clearing in the real renderer. Reads layout.json. User args: --shot=file --wait=frames --plain (no blur, no vignette)
# --crop=x0,y0,x1,y1 (painting pixels, 2048 x 1270): the same camera, but only this part of the picture fills the window
var frames := 0
var shot := ""
var wait := 8
var bones := ""
var plain := false
var L: Dictionary
var turf_mat: ShaderMaterial       # the ground; the blades take its colours
var grass_mats := []               # the low and the tall blades
var finish: ShaderMaterial         # the last touch over the drawn picture
var heads := []                    # the skeletons with a head, see _faces()
var maskimg: Image
var P := {}
var crop: PackedFloat64Array = []
const TREES := ["oak", "oak_smith", "oak_front", "oak_low", "pine", "pine_tall", "pine_front", "pine_right", "pine_leina", "pine_back", "pine_left", "birch"]
var way := "res://%s"              # game:1 shows the places of the playable scene, which tools/layout.py --game writes to game/
var apart := true                  # the trees have a sun of their own and throw no shade on the clearing. The playable scene switches this off, because a tree there can be felled

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): shot = a.substr(7)
		if a.begins_with("--wait="): wait = int(a.substr(7))
		if a == "--plain": plain = true
		if a.begins_with("--bones="): bones = a.substr(8)
		if a.begins_with("--crop="): crop = a.substr(7).split_floats(",")
		if a.begins_with("--set="):
			for kv in a.substr(6).split(","):
				var p := kv.split(":")
				P[p[0]] = float(p[1]) if p[1].is_valid_float() else p[1]
	if P.get("game", 0.0) > 0.0: way = "res://game/%s"
	apart = P.get("apart", 1.0) > 0.0
	L = JSON.parse_string(FileAccess.get_file_as_string(way % "layout.json"))
	_camera(L.camera)
	var we := WorldEnvironment.new()
	we.environment = Look.environment(P) if not P.has("ids") else Environment.new()
	add_child(we)
	var sun := Look.sun(P)
	add_child(sun)
	if apart: add_child(Look.tree_sun(P))
	add_child(Look.fill(P))
	add_child(Look.face(P))
	add_child(Look.trunk(P))
	add_child(Look.bounce(P))
	_ground(L.mask)
	for it in L["items"]:
		if P.get("only", it.asset) == it.asset and not (P.get("bare", 0.0) == 1.0 and it.asset in TREES): _place(it)      # bare:1 draws the clearing without its trees, bare:2 only with their shade, for tonefit.py
	for s in L["shade"]: _shade(s, sun)
	_grass()
	if not plain: _overlay()
	if P.get("hud", 1.0) > 0.0: _hud()

func _camera(c: Dictionary) -> void:
	var cam := Camera3D.new()
	cam.position = Vector3(c.pos[0], c.pos[1], c.pos[2])
	cam.rotation_degrees = Vector3(-c.pitch, 0, 0)
	cam.fov = c.fov
	cam.near = 8.0             # nothing stands nearer; the shadow map then covers less empty air
	cam.far = 60.0
	if crop.size() == 4:
		var h: float = 2.0 * cam.near * tan(deg_to_rad(c.fov) / 2.0)
		cam.projection = Camera3D.PROJECTION_FRUSTUM
		cam.size = h * (crop[3] - crop[1]) / 1270.0
		cam.frustum_offset = Vector2((crop[0] + crop[2]) / 2.0 - 1024.0, 635.0 - (crop[1] + crop[3]) / 2.0) * h / 1270.0
	if not plain:
		var a := CameraAttributesPractical.new()
		a.dof_blur_far_enabled = true
		a.dof_blur_far_distance = c.focus + P.get("far", 2.3)
		a.dof_blur_far_transition = P.get("far_t", 3.4)
		a.dof_blur_near_enabled = true
		a.dof_blur_near_distance = c.focus - P.get("near", 1.0)
		a.dof_blur_near_transition = P.get("near_t", 1.7)
		a.dof_blur_amount = P.get("dof", 0.075)
		cam.attributes = a
	add_child(cam)
	cam.current = true

func _ground(m: Dictionary) -> void:
	var mi := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(44, 44)
	mi.mesh = p
	var mat := ShaderMaterial.new()
	mat.shader = load("res://ground.gdshader")
	mat.set_shader_parameter("soil", load("res://assets/gs001_basecolor.png"))
	mat.set_shader_parameter("turf", load("res://assets/turf_basecolor.png"))
	mat.set_shader_parameter("turf_n", load("res://assets/turf_normal.png"))
	mat.set_shader_parameter("mask", load(way % "assets/ground_mask.png"))
	mat.set_shader_parameter("sand", load(way % "assets/sand_tone.png"))
	mat.set_shader_parameter("turf_hue", load(way % "assets/turf_hue.png"))
	if P.get("own_shade", 1.0) > 0.0 and ResourceLoader.exists(way % "assets/ground_shade.png"): mat.set_shader_parameter("ground_shade", load(way % "assets/ground_shade.png"))
	mat.set_shader_parameter("mask_center", Vector2(m.center[0], m.center[1]))
	mat.set_shader_parameter("mask_span", m.span)
	mat.set_shader_parameter("soil_tint", Vector3(P.get("sr", 0.945), P.get("sg", 0.685), P.get("sb", 0.68)))
	mat.set_shader_parameter("turf_tint", Vector3(P.get("tr", 0.665), P.get("tg", 0.60), P.get("tb", 0.81)))
	var sx := PackedVector4Array()
	var sz := PackedVector3Array()
	for q in m.seam_x: sx.append(Vector4(q[0], q[1], q[2], q[3]))
	for q in m.seam_z: sz.append(Vector3(q[0], q[1], q[2]))
	mat.set_shader_parameter("seam_x", sx)
	mat.set_shader_parameter("seam_z", sz)
	for k in ["tile_line", "tile_tone", "relief"]:
		if P.has(k): mat.set_shader_parameter(k, P[k])
	mi.material_override = mat
	turf_mat = mat
	add_child(mi)

func _place(it: Dictionary) -> void:
	var ps: PackedScene = load("res://assets/%s.glb" % it.asset)
	var n: Node3D = ps.instantiate()
	if it.part != null:
		var keep := n.find_child(it.part, true, false) as Node3D
		for c in keep.get_parent().get_children():
			if c != keep: c.queue_free()
		keep.position = Vector3.ZERO
	var lean := Basis(Vector3.RIGHT, -deg_to_rad(it.get("lean", 0.0))) * Basis(Vector3.BACK, deg_to_rad(it.get("tilt", 0.0)))      # tilt: the painter kept a trunk upright that perspective would lean outwards
	var q: Array = it.get("squash", [1.0, 1.0, 1.0])       # painted perspective of low props: flatter top, taller front, feet stay on the ground
	n.transform = Transform3D(lean * Basis.from_scale(Vector3(q[0], q[1], q[2])) * Basis(Vector3.UP, deg_to_rad(it.yaw)) * Basis.from_scale(Vector3.ONE * it.scale), Vector3(it.pos[0], it.pos[1], it.pos[2]))
	add_child(n)
	if P.has("mask"):                                      # a picture that shows where the ground is visible: everything that stands is plain magenta
		var flat := StandardMaterial3D.new()
		flat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		flat.albedo_color = Color.MAGENTA
		for m in n.find_children("*", "MeshInstance3D", true, false): m.material_override = flat
	if P.has("ids"):                                       # a picture that shows which model fills a pixel: red and green count the entry in the layout, blue parts wood from leaves
		var k: int = L["items"].find(it) + 1
		for m in n.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var code := StandardMaterial3D.new()
				code.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				code.cull_mode = BaseMaterial3D.CULL_DISABLED
				var own: Material = m.mesh.surface_get_material(i)
				code.albedo_color = Color8((k % 16) * 16 + 8, (k >> 4) * 16 + 8, 208 if own and own.resource_name.ends_with("_leaves") else 48)
				m.set_surface_override_material(i, code)
		return
	if it.has("blot"): _blot(n, it)
	if apart and it.asset in TREES: Look.tree(n)
	elif it.asset == "bench": Look.crafted(n)
	elif not it.get("dim", true):                       # a thing whose shade the painting does not have
		for m in n.find_children("*", "MeshInstance3D", true, false): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m: MeshInstance3D in n.find_children("*_wood", "MeshInstance3D", true, false): m.layers |= Look.WOOD      # the trunks of the birch
	if P.get("bare", 0.0) == 2.0 and it.asset in TREES:
		n.visible = it.get("dim", true)
		for m in n.find_children("*", "MeshInstance3D", true, false): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_tint(n, it)
	if it.has("anim"):
		var key := "res://assets/%s_key.png" % it.asset
		if P.get("people", 1.0) > 0.0: Look.people(n, P, load(key) if ResourceLoader.exists(key) else null)
		if it.asset in ["simm", "leina", "bronkings"] and P.get("key", 1.0) > 0.0 and not ResourceLoader.exists(key): push_warning("no light picture for %s, run prepare.sh" % it.asset)
		if it.asset == "simm" and P.get("key", 1.0) > 0.0 and ResourceLoader.exists(key):      # Simm keeps the material of the file, so the light layer lies over it
			var body := n.find_child("SIMM_G001_BODY", true, false) as MeshInstance3D
			var over := ShaderMaterial.new()
			over.shader = load("res://layer.gdshader")
			var lit: Image = (load(key) as Texture2D).get_image()
			lit.generate_mipmaps()
			over.set_shader_parameter("lit", ImageTexture.create_from_image(lit))
			over.set_shader_parameter("light_on", float(P.get("key", 1.0)))
			body.material_overlay = over
		var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap and ap.has_animation(it.anim):
			ap.play(it.anim)
			ap.seek(it.get("time", 0.4), true)
			ap.pause()
		var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
		if sk: _pose(sk, it)

func _tint(n: Node3D, it: Dictionary) -> void:
	# tone: a tree further back in the wood, darker as a whole. bark: only its wood, in the shade of the crown. light: the soft light over the leaves
	if not it.has("tone") and not it.has("bark"): return
	var one := [1.0, 1.0, 1.0]
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mt := m.mesh.surface_get_material(i) as BaseMaterial3D
			if mt == null: continue                        # the dark patch below a loose thing
			var t: Array = it.get("tone", one)
			var w: Array = it.get("bark", one) if mt.resource_name.ends_with("_paint") else one
			if it.has("light"):
				var own: Array = it.wood.tone if it.has("wood") and mt.resource_name.ends_with("_paint") else [t[0] * w[0], t[1] * w[1], t[2] * w[2]]
				m.set_surface_override_material(i, _lit(mt, it, Vector3(own[0], own[1], own[2])))
				continue
			mt = mt.duplicate()
			mt.albedo_color = mt.albedo_color * Color(t[0] * w[0], t[1] * w[1], t[2] * w[2])
			m.set_surface_override_material(i, mt)

func _lit(mt: BaseMaterial3D, it: Dictionary, tone: Vector3) -> ShaderMaterial:
	# light: the soft light over the leaves of this plant, wood: the one over its trunk, both measured by tools/lightfit.py
	var s := ShaderMaterial.new()
	s.shader = load("res://plant.gdshader")
	s.resource_name = mt.resource_name
	s.set_shader_parameter("albedo_tex", mt.albedo_texture)
	s.set_shader_parameter("base", mt.albedo_color)
	s.set_shader_parameter("rough", mt.roughness)
	var c := Color(tone.x, tone.y, tone.z).srgb_to_linear()
	s.set_shader_parameter("tone", Vector3(c.r, c.g, c.b))
	if mt.resource_name.ends_with("_leaves") or it.has("wood") and mt.resource_name.ends_with("_paint"):
		var g: Dictionary = it.light if mt.resource_name.ends_with("_leaves") else it.wood
		for k in ["right", "up", "wide", "high", "cross_"]: s.set_shader_parameter(k, Vector3(g[k][0], g[k][1], g[k][2]))
		s.set_shader_parameter("middle", Vector3(it.pos[0], it.pos[1] + g.height, it.pos[2]))
		s.set_shader_parameter("unit", g.unit)
		s.set_shader_parameter("span", Vector4(g.span[0], g.span[1], g.span[2], g.span[3]))
	return s

func _pose(sk: Skeleton3D, it: Dictionary) -> void:
	# Extra turns on top of the untouched action, in the character's own space: [bone, x, y, z] in degrees or [bone, x, y, z, w] as a quaternion, parents first
	for t in it.get("turn", []):
		var i := sk.find_bone(t[0])
		if i < 0: continue
		var g := sk.get_bone_global_pose(i)
		var r := Basis(Quaternion(t[1], t[2], t[3], t[4])) if t.size() > 4 else Basis.from_euler(Vector3(deg_to_rad(t[1]), deg_to_rad(t[2]), deg_to_rad(t[3])))
		var p := sk.get_bone_parent(i)
		var lp := (sk.get_bone_global_pose(p).affine_inverse() if p >= 0 else Transform3D()) * Transform3D(r * g.basis, g.origin)
		sk.set_bone_pose_rotation(i, lp.basis.get_rotation_quaternion())
	# A joint moved a little, in the character's own space: [bone, x, y, z] in metres
	for t in it.get("shift", []):
		var i := sk.find_bone(t[0])
		if i < 0: continue
		var p := sk.get_bone_parent(i)
		var b := sk.get_bone_global_pose(p).basis if p >= 0 else Basis()
		sk.set_bone_pose_position(i, sk.get_bone_pose_position(i) + b.inverse() * Vector3(t[1], t[2], t[3]))
	# Things in the hands hang straight: [bone, asset, offset in the rest pose that the bone carries along, turn, scale]. "with" in place of the turn: a thing built in the rest pose
	for h in it.get("hold", []):
		var i := sk.find_bone(h[0])
		var rest := sk.get_bone_global_rest(i)
		var pos := sk.get_bone_global_pose(i) * (rest.affine_inverse() * (rest.origin + Vector3(h[2][0], h[2][1], h[2][2])))
		var o: Node3D = (load("res://assets/%s.glb" % h[1]) as PackedScene).instantiate()
		if h[3] is String:                       # "with": built in the rest pose of the rig, it turns with the bone
			o.transform = sk.get_bone_global_pose(i) * rest.affine_inverse()
			Look.people(o, P)
			sk.add_child(o)
			continue
		o.position = pos
		o.rotation_degrees = Vector3(h[3][0], h[3][1], h[3][2])
		o.scale = Vector3.ONE * h[4]
		Look.people(o, P)
		sk.add_child(o)

func _shade(s: Array, sun: DirectionalLight3D) -> void:
	var d := sun.basis.z
	var n: Node3D = (load("res://assets/oak.glb") as PackedScene).instantiate()
	n.scale = Vector3.ONE * s[2]
	n.rotation_degrees = Vector3(0, s[0] * 71.0, 0)
	n.position = Vector3(s[0], s[3], s[1]) + d * ((7.0 if s[3] == 0.0 else 4.0) / d.y) - Vector3(0, 2.4 * s[2], 0)
	for m in n.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	if apart and s[3] > 0.0: Look.tree(n)
	add_child(n)

func _blot(n: Node3D, it: Dictionary) -> void:
	# contact shade of a loose thing or a person: it lies on the ground and goes away with the thing. "soles": darker patches right under the feet, in the world: [x, z, half width, half depth, turn, strength]
	var own := "res://assets/%s_shade.png" % it.asset
	if ResourceLoader.exists(own):                         # a fallen branch: its shade has the shape of the branch. The picture covers 96 by 72 centimetres
		_dark(n, 0.48 * it.scale, 0.36 * it.scale, P.get("wood_shade", 0.92), it.yaw, Vector3(it.pos[0], 0.010, it.pos[2]), [0.13, 0.12, 0.13], load(own))
		return
	var off := Vector2(0.02, 0.01) if it.has("soles") else Vector2(0.045, 0.028)      # a loose thing has its shade on the side away from the sun
	_dark(n, it.blot[0], it.blot[1], it.blot[2], it.yaw, Vector3(it.pos[0] + off.x, 0.010, it.pos[2] + off.y), [] if it.has("soles") else [0.12, 0.20, 0.23])
	for b in it.get("soles", []): _dark(n, b[2], b[3], b[5], b[4], Vector3(b[0], 0.012, b[1]), b[6] if b.size() > 6 else [])

func _dark(n: Node3D, w: float, d: float, dark: float, yaw: float, at: Vector3, tint := [], pic: Texture2D = null) -> void:
	var m := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(w, d) * 2.0
	m.mesh = q
	var mat := ShaderMaterial.new()
	mat.shader = load("res://blot.gdshader")
	if tint.size() == 3: mat.set_shader_parameter("tint", Vector3(tint[0], tint[1], tint[2]))
	mat.set_shader_parameter("dark", dark)
	if pic:
		mat.set_shader_parameter("pic", pic)
		mat.set_shader_parameter("drawn", 1.0)
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(m)
	m.top_level = true                                     # flat on the ground although the thing itself leans back; its place counts in the world only once it is in the tree
	m.global_transform = Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), at)

func _mask(x: float, z: float) -> Color:
	var c := Vector2(L.mask.center[0], L.mask.center[1])
	var u := (Vector2(x, z) - c) / float(L.mask.span) + Vector2(0.5, 0.5)
	if u.x < 0 or u.y < 0 or u.x >= 1 or u.y >= 1: return Color(0, 0, 0.5, 1)
	return maskimg.get_pixel(int(u.x * maskimg.get_width()), int(u.y * maskimg.get_height()))

func _grass() -> void:
	maskimg = (load(way % "assets/ground_mask.png") as Texture2D).get_image()
	if maskimg.is_compressed(): maskimg.decompress()
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for spec in [["grass_tuft", int(P.get("tufts", 11000))], ["grass_tall", int(P.get("talls", 1700))]]:
		var src: Node3D = (load("res://assets/%s.glb" % spec[0]) as PackedScene).instantiate()
		var mesh: Mesh = (src.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		var xf: Array[Transform3D] = []
		var cl: Array[Color] = []
		var tall: bool = spec[0] == "grass_tall"
		for i in spec[1]:
			var z := rng.randf_range(-8.6, 3.6)
			var half := lerpf(7.6, 4.7, (z + 8.6) / 12.2)
			var x := 0.58 + rng.randf_range(-half, half)
			var k := _mask(x, z)
			var near := 1.0 - absf(k.g - 0.30) / 0.30       # thicker along the edge of the clearing
			if k.r > (rng.randf_range(0.20, 1.0) if tall else rng.randf_range(0.25, 0.92)): continue      # single tufts stand out into the sand
			if tall and rng.randf() > 0.25 + 0.9 * maxf(near, 0.0): continue
			var s := rng.randf_range(0.75, 1.25)
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s * P.get("gw", 0.90), s * rng.randf_range(0.8, 1.25) * (P.get("ght", 0.80) if tall else P.get("gh", 0.80)), s * P.get("gw", 0.90)))
			xf.append(Transform3D(b, Vector3(x, 0, z)))
			var v: float = 1.0 + rng.randf_range(-1.0, 1.0) * P.get("gv", 0.07)
			cl.append(Color(P.get("gr", 1.0) * (v if v < 1.0 else 1.0 + (v - 1.0) * 1.25), P.get("gg", 1.0) * v, P.get("gb", 1.0) * (v if v < 1.0 else 1.0 + (v - 1.0) * 1.5)))      # light blades are a little drier
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mesh
		mm.instance_count = xf.size()
		for i in xf.size():
			mm.set_instance_transform(i, xf[i])
			mm.set_instance_color(i, cl[i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		var mat := ShaderMaterial.new()
		mat.shader = load("res://grass.gdshader")
		for k in ["mask", "mask_center", "mask_span", "turf_tint", "turf_hue", "ground_shade"]:
			mat.set_shader_parameter(k, turf_mat.get_shader_parameter(k))
		mi.material_override = mat
		grass_mats.append(mat)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		src.free()

func _overlay() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 0                       # below everything else that is drawn on the screen: words and signs stay sharp
	var r := ColorRect.new()
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var m := ShaderMaterial.new()
	m.shader = load("res://overlay.gdshader")
	m.set_shader_parameter("soft", float(P.get("soft", 1.25)))
	m.set_shader_parameter("face_soft", float(P.get("face_soft", 0.65)))
	r.material = m
	finish = m
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(r)
	add_child(cl)

func _faces(more := []) -> void:
	# Tells the last touch where the faces are in the picture: eyes stay dark and clear there. more: faces without a skeleton
	if heads.is_empty(): heads = find_children("*", "Skeleton3D", true, false).filter(func(s: Skeleton3D) -> bool: return s.find_bone("head") >= 0)
	var eye := get_viewport().get_camera_3d()
	var wide := get_viewport().get_visible_rect().size.x
	var at := more.duplicate()
	for s: Skeleton3D in heads: at.append(s.global_transform * s.get_bone_global_pose(s.find_bone("head")) * Vector3(0, 0.19, 0.10))
	var out := PackedVector3Array()
	for a: Vector3 in at.slice(0, 4):
		var p := eye.unproject_position(a)
		out.append(Vector3(p.x, p.y, p.distance_to(eye.unproject_position(a + eye.global_basis.x * 0.21))) / wide)
	finish.set_shader_parameter("faces", out)
	finish.set_shader_parameter("face_count", out.size())

func _hud() -> void:
	# The painted instruments. The same scene draws the playable HUD with other values
	var cl := CanvasLayer.new()
	add_child(cl)
	var h: Control = preload("res://ui/hud.gd").new()
	h.v.merge({"level": 2, "xp": 1.0, "points": 0, "hearts": 5.0, "max_hearts": 5, "sky": "day", "tool": 0, "frame": true, "bag": null, "goal": null,
		"tools": [{"pic": "hand", "have": true}, {"pic": "axe", "have": true}, {"pic": "pickaxe", "have": true}, {"pic": "bow_arrow", "have": true}, {"pic": "leaf", "have": true}, {"pic": "rod", "have": true}]}, true)
	cl.add_child(h)

func _process(_d: float) -> void:
	frames += 1
	if finish: _faces()
	if shot != "" and frames == wait:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(shot)
		print("saved ", shot)
		if bones != "": _dump_bones()
		get_tree().quit()

func _dump_bones() -> void:
	# For tracing: where every bone carries the points of the rest pose, in the world, one entry for each person
	var out := {}
	for sk: Skeleton3D in find_children("*", "Skeleton3D", true, false):
		var o := sk.owner if sk.owner else sk.get_parent()
		var d := {}
		for i in sk.get_bone_count():
			var m := sk.global_transform * sk.get_bone_global_pose(i) * sk.get_bone_global_rest(i).affine_inverse()
			d[sk.get_bone_name(i)] = [m.basis.x.x, m.basis.y.x, m.basis.z.x, m.origin.x, m.basis.x.y, m.basis.y.y, m.basis.z.y, m.origin.y, m.basis.x.z, m.basis.y.z, m.basis.z.z, m.origin.z]
		var w := sk.global_transform
		d["_place"] = [w.basis.x.x, w.basis.y.x, w.basis.z.x, w.origin.x, w.basis.x.y, w.basis.y.y, w.basis.z.y, w.origin.y, w.basis.x.z, w.basis.y.z, w.basis.z.z, w.origin.z]
		out[String(o.name)] = d
	FileAccess.open(bones, FileAccess.WRITE).store_string(JSON.stringify(out))
