extends "res://clearing.gd"
# The painted clearing as a place to play in: the same light, ground, plants and camera as the key art scene, with people
# that move, things that can be used and pieces that can be built. It shows what main.gd tells it and decides nothing.
const Yard := preload("res://yard.gd")
const Actor := preload("res://demo/actor.gd")
const Nups := preload("res://demo/nups.gd")
const Moss := preload("res://demo/moss.gd")

const ASPECT := 2048.0 / 1270.0
const GLOW := {"fire": [0.80, 3.4, "ffa552"], "torch": [0.0, 1.5, "ffb060"], "yardLamp": [0.98, 2.2, "ffd890"], "deskLamp": [0.3, 1.4, "ffd890"], "wallLamp": [0.4, 1.4, "ffd890"], "crystalLamp": [0.4, 1.8, "b9a0ff"], "frostLamp": [0.4, 1.8, "a0e0ff"], "goldLamp": [0.4, 2.0, "ffe08a"], "beacon": [1.2, 3.2, "ffe9a0"], "furnace": [0.3, 1.2, "ff9040"]}
const LAMP := 4                          # the layer of things that shine: they take no part in the shadows of their own light
const PLANTS := [Vector2(-0.25, -0.14), Vector2(0.0, -0.14), Vector2(0.25, -0.14), Vector2(-0.25, 0.14), Vector2(0.0, 0.14), Vector2(0.25, 0.14)]

var yard
var cam: Camera3D
var sun: DirectionalLight3D
var soft: DirectionalLight3D
var near_light: DirectionalLight3D       # from the front, only on people
var back_light: DirectionalLight3D       # from the ground, only on people
var trunk_light: DirectionalLight3D      # from the left, only on the pale trunks of the birch
var env: Environment
var people := {}                         # simm, leina, bronkings
var nups: Nups
var _moss := []                          # the four creatures of the night
var _tufts := []                         # what they left behind
var nodes := {}                          # key of a thing -> its node
var home := {}                           # key -> the transform it belongs to
var other := {}                          # key -> what is seen when it was used: stump, picked bush, rubble
var beds := {}                           # key -> what is drawn in the raised bed
var lights := []                         # [light, energy, kind]
var fx := []                             # small movements: {t, d, f(p), end, key of the thing that moves or ""}
var ghost: Node3D
var ghost_id := ""
var night := 0.0
var clock := 0.0
var _count := 0
var _rings := []
var _spot: MeshInstance3D
var _low := PackedVector3Array()         # the rings in which the grass lies low now
var _flies := []
var _tool: Node3D
var held := ""                           # which tool that is
var _torch: OmniLight3D
var _veils := []                         # trees that can stand between the camera and Simm: {key, at, s, mats, a}


func _ready() -> void:
	P["hud"] = 0.0
	P["key"] = 0.0                       # the light layer of the people belongs to the stance of the key picture
	P["apart"] = 0.0                     # a tree can be felled here, so it throws its own shade and takes it along
	yard = Yard.new(JSON.parse_string(FileAccess.get_file_as_string("res://layout.json")))
	super()
	set_process(false)
	nups = Nups.new()
	nups.visible = false
	for c in get_children():
		if c is Camera3D: cam = c
		if c is WorldEnvironment: env = c.environment
		if c is DirectionalLight3D:
			if c.shadow_enabled: sun = c
			elif c.name == &"face": near_light = c
			elif c.name == &"bounce": back_light = c
			elif c.name == &"trunk": trunk_light = c
			else: soft = c
	get_viewport().size_changed.connect(_frame)
	_frame()
	add_child(nups)
	for i in 4:
		_moss.append(Moss.new(i))
		_moss[i].visible = false
		add_child(_moss[i])
	_torch = _light("torch", Vector3.ZERO)
	_torch.visible = false
	for i in 9: _rings.append(_ring())
	_spot = _ring()
	var ball := SphereMesh.new()
	ball.radius = 0.022
	ball.height = 0.044
	ball.radial_segments = 8
	ball.rings = 4
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(2.2, 2.3, 0.9)
	ball.material = m
	for i in 16:
		var f := MeshInstance3D.new()
		f.mesh = ball
		f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		f.visible = false
		add_child(f)
		_flies.append([f, Vector3(-3.0 + 7.2 * fmod(i * 0.618, 1.0), 0.5 + 0.7 * fmod(i * 0.37, 1.0), -4.6 + 6.0 * fmod(i * 0.77, 1.0)), i * 1.7])


func _process(_d: float) -> void:
	pass                                 # main.gd calls step()


# ---------------------------------------------------------------- nobody gets lost behind a tree
# Half width and height of the crown for a tree of scale 1, measured from the models: [half width, lowest leaves, top, pointed]
const CROWN := {"oak": [1.66, 1.25, 3.15, false], "oak_smith": [1.68, 1.15, 3.27, false], "oak_front": [1.62, 1.09, 3.05, false], "oak_low": [1.58, 1.05, 3.05, false], "birch": [1.20, 1.30, 3.13, false], "pine": [1.10, 0.60, 3.2, true], "pine_tall": [1.12, 0.10, 3.35, true], "pine_leina": [1.30, 0.70, 3.2, true], "pine_back": [1.04, 0.56, 3.2, true], "pine_left": [1.00, 0.79, 3.2, true], "pine_front": [1.24, 0.45, 3.2, true], "pine_right": [1.30, 0.77, 3.2, true]}

func _veil_of(it: Dictionary, n: Node3D) -> void:
	if not CROWN.has(it.asset) or it.pos[2] < -5.0 or absf(it.pos[0] - 0.7) > 4.6: return
	var mats := []
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var own: Material = m.get_surface_override_material(i)         # a tree further back in the wood has a darker tone
			var mat: Material = (own if own else m.mesh.surface_get_material(i)).duplicate()
			if mat is ShaderMaterial: mat.shader = load("res://veil.gdshader")         # the same picture, but it can turn half open
			else:
				mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_OBJECT_DITHER
				mat.distance_fade_min_distance = 0.0
			_fade(mat, 0.01)
			m.set_surface_override_material(i, mat)
			mats.append(mat)
	_veils.append({"asset": it.asset, "n": n, "s": float(it.scale), "mats": mats, "a": 1.0})


func _fade(mat: Material, far: float) -> void:
	if mat is ShaderMaterial: mat.set_shader_parameter("fade_far", far)
	else: mat.distance_fade_max_distance = far


func hidden(v: Dictionary, p: Vector2) -> float:
	# how much of Simm this tree covers, 0 to 1: eight points of the body against the outline of the crown
	var o: Vector3 = v.n.position
	var c: Array = CROWN[v.asset]
	if o.z + 0.55 * c[0] * v.s < p.y: return 0.0
	var foot := screen(o)
	var up: Vector2 = (screen(v.n.transform * Vector3(0, c[2], 0)) - foot) / c[2]
	var side: Vector2 = (screen(o + Vector3(v.s, 0, 0)) - foot)
	var a := screen(Vector3(p.x, 0.0, p.y))
	var b := screen(people.simm.head())
	var n := 0
	for i in 8:
		var q := a.lerp(b, 0.12 + 0.25 * (i >> 1)) + side.normalized() * a.distance_to(b) * (0.10 if i & 1 else -0.10) - foot
		var x: float = q.dot(side) / side.length_squared()
		var y: float = (q - side * x).dot(up) / up.length_squared()
		var h: float = (y - c[1]) / (c[2] - c[1])
		if h < 0.0 or h > 1.0: continue
		if absf(x) < c[0] * (1.0 - h if c[3] else sqrt(maxf(0.0, 1.0 - pow(2.0 * h - 1.0, 2.0)))): n += 1
	return n / 8.0


func _see(dt: float) -> void:
	# a tree that covers a good part of Simm turns half open
	var p := Vector2(people.simm.position.x, people.simm.position.z)
	for v in _veils:
		var to := 0.36 if v.n.visible and hidden(v, p) >= (0.25 if v.a < 1.0 else 0.37) else 1.0
		if v.a == to: continue
		v.a = move_toward(v.a, to, dt * 2.6)
		for m in v.mats: _fade(m, 0.01 if v.a >= 1.0 else v.n.position.distance_to(cam.position) / v.a)


func _frame() -> void:
	# The picture always fills the window. A 16:9 window shows the painting's full width. A wider one shows more at the
	# sides (behind the trees there is only grass), so that nobody's head is ever cut off at the top.
	var s := get_viewport().get_visible_rect().size
	cam.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(L.camera.fov) / 2.0) * minf(1.0, ASPECT / minf(s.x / maxf(s.y, 1.0), 16.0 / 9.0))))


func _place(it: Dictionary) -> void:
	var i := _count
	_count += 1
	if it.has("anim"):
		var a := Actor.new()
		a.name = it.asset
		add_child(a)
		a.setup(it, i + 3)
		if it.has("blot"):
			_dark(a, it.blot[0], it.blot[1], it.blot[2], it.yaw, a.position)
			a.shade = a.get_child(-1)
		people[it.asset] = a
		nodes[it.asset] = a
		return
	super(it)
	var n := get_child(-1) as Node3D
	_veil_of(it, n)
	for key in yard.things:
		if yard.things[key].get("i", -1) == i:
			nodes[key] = n
			home[key] = n.transform


# ---------------------------------------------------------------- places on the screen
func screen(p: Vector3) -> Vector2:
	return cam.unproject_position(p)


func ground(at: Vector2) -> Vector2:
	# the place on the ground under a point of the screen
	var a := cam.project_ray_origin(at)
	var d := cam.project_ray_normal(at)
	var q := a + d * (-a.y / d.y)
	return Vector2(q.x, q.z)


const TOP := {"tree": 1.25, "boulder": 0.72, "bush": 0.86, "bench": 0.98, "tent": 1.45, "herb": 0.42, "branch": 0.26, "pebble": 0.28, "fire": 0.75, "garden": 0.55, "chest": 0.62, "table": 0.62,
	"bed": 0.86, "furnace": 1.0, "wall": 1.02, "window": 1.02, "door": 1.08, "beacon": 1.4, "yardLamp": 1.2, "roof": 0.9, "stairs": 0.7, "nest": 0.4}


func over(key: String) -> Vector2:
	# where a sign for this thing hangs on the screen
	if people.has(key): return screen(people[key].head())
	if key == "nups": return screen(nups.top())
	var t: Dictionary = yard.things[key]
	return screen(Vector3(t.at.x, TOP.get(t.kind, 0.6), t.at.y))


func face_rect(id: String) -> Rect2:
	# where a face is on the screen, so that no sign covers it
	var n: Node3D = nups if id == "nups" else people[id]
	var top: float = {"simm": 1.42, "leina": 1.53, "bronkings": 1.77, "nups": 0.62}[id]
	var chin: float = {"simm": 0.88, "leina": 1.08, "bronkings": 1.32, "nups": 0.26}[id]
	var a := screen(n.to_global(Vector3(0, top, 0)))
	var b := screen(n.to_global(Vector3(0, chin, 0)))
	var h := a.distance_to(b)
	return Rect2((a + b) / 2 - Vector2(h * 0.45, h * 0.5), Vector2(h * 0.9, h))


# ---------------------------------------------------------------- using things
func _add(d: float, f: Callable, end := Callable(), key := "") -> void:
	fx.append({"t": 0.0, "d": d, "f": f, "end": end, "key": key})


func _still(key: String) -> void:
	# This thing is taken away or set back: its movements end here, or they would go on with a thing that is no longer there.
	# The chips have no key. They run to their end, where their pieces are freed.
	fx = fx.filter(func(e): return e.key != key)


func shake(key: String, power := 1.0) -> void:
	var n: Node3D = nodes[key]
	var b: Transform3D = home[key]
	_add(0.34, func(p: float) -> void:
		n.transform = Transform3D(Basis(Vector3.FORWARD, 0.045 * power * sin(p * 26.0) * (1.0 - p)) * b.basis, b.origin), Callable(), key)


func chips(at: Vector3, color: Color, n := 8, up := 1.6, small := 0.05) -> void:
	# little pieces that fly off, drawn as boxes: wood, stone, leaves
	var list := []
	var rng := RandomNumberGenerator.new()
	rng.seed = int(clock * 1000.0) + n
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 1.0
	for i in n:
		var m := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(small, small * 0.35, small * 0.7) * rng.randf_range(0.6, 1.3)
		b.material = mat
		m.mesh = b
		add_child(m)
		list.append([m, Vector3(rng.randf_range(-1.1, 1.1), rng.randf_range(0.5, 1.0) * up, rng.randf_range(-0.6, 0.9)), rng.randf_range(4.0, 11.0)])
	_add(0.62, func(p: float) -> void:
		for q in list:
			q[0].position = at + q[1] * p * 0.62 + Vector3(0, -3.4 * p * p * 0.62, 0)
			q[0].rotation = Vector3(p * q[2], p * q[2] * 0.7, 0)
			q[0].scale = Vector3.ONE * clampf(2.6 - 2.6 * p, 0.05, 1.0),
	func() -> void:
		for q in list: q[0].queue_free())


func used(key: String, from: Vector2) -> void:
	# A thing was taken: it jumps up and is gone, the tree falls away from Simm, the bush loses its berries
	var t: Dictionary = yard.things[key]
	var n: Node3D = nodes[key]
	var b: Transform3D = home[key]
	match t.kind:
		"tree":
			_swap(key, "stump", 1.75)
			var way: Vector2 = (t.at - from).normalized()
			var axis := Vector3(way.y, 0, -way.x)
			_add(0.95, func(p: float) -> void:
				var a := deg_to_rad(86.0) * (p * p * (1.0 if p < 0.92 else 1.0 - 0.05 * sin((p - 0.92) * 40.0)))
				n.transform = Transform3D(Basis(axis, a) * b.basis, b.origin),
			func() -> void:
				chips(Vector3(t.at.x + way.x * 1.2, 0.35, t.at.y + way.y * 1.2), Color("7da32e"), 22, 1.8, 0.09)
				_add(0.25, func(p: float) -> void: n.scale = b.basis.get_scale() * maxf(0.02, 1.0 - p), func() -> void:
					n.visible = false
					n.transform = b, key), key)
		"boulder":
			n.visible = false
			yard.open(key, true)
			_swap(key, "rubble", 1.0)
		"bush":
			n.visible = false
			_swap(key, L["items"][yard.things[key].i].asset + "_bare", 1.0)          # every bush has a picked twin: the same leaves without berries
		_:
			_add(0.20, func(p: float) -> void:
				n.transform = Transform3D(b.basis * Basis.from_scale(Vector3.ONE * maxf(0.03, 1.0 - p * p)), b.origin + Vector3(0, 0.55 * p, 0)),
			func() -> void:
				n.visible = false
				n.transform = b, key)


func _swap(key: String, to: String, s: float) -> void:
	if not other.has(key):
		var o := Node3D.new()
		var b: Transform3D = home[key]
		if to == "rubble":
			# all four stay clear of the boots of Bronkings, who turns to Simm on the spot
			for q in [["stone_b", Vector3(-0.22, 0, 0.05), 1.0], ["stone_a", Vector3(0.06, 0, 0.08), 0.9], ["stone_b", Vector3(0.05, 0, -0.34), 0.8], ["stone_c", Vector3(-0.16, 0, -0.24), 1.2]]:
				var r: Node3D = (load("res://assets/%s.glb" % q[0]) as PackedScene).instantiate()
				r.position = q[1]
				r.rotation.y = q[1].x * 9.0
				r.scale = Vector3.ONE * q[2]
				o.add_child(r)
			o.position = b.origin
		else:
			o.add_child((load("res://assets/%s.glb" % to) as PackedScene).instantiate())
			o.transform = b if to != "stump" else Transform3D(Basis.from_scale(Vector3.ONE * s), b.origin)
			if to.ends_with("_bare"): _tint(o, L["items"][yard.things[key].i])             # the same leaves in the same light
		add_child(o)
		if to.ends_with("_bare") and L["items"][yard.things[key].i].has("blot"): _blot(o, L["items"][yard.things[key].i])             # and the same soft dark patch on the ground
		other[key] = o
	other[key].visible = true


func back(key: String) -> void:
	# it has grown back
	_still(key)
	nodes[key].visible = true
	nodes[key].transform = home[key]
	yard.open(key, false)
	if other.has(key): other[key].visible = false


# ---------------------------------------------------------------- building
func _model(id: String) -> Node3D:
	var n: Node3D = (load("res://%s.glb" % ("assets/bed_empty" if id == "garden" else "items/" + id)) as PackedScene).instantiate()
	return n


func add_piece(key: String, id: String, at: Vector2, turn: int) -> void:
	var o := Node3D.new()
	o.add_child(_model(id))
	add_child(o)
	nodes[key] = o
	home[key] = _stand(id, at, turn)
	o.transform = home[key]
	if GLOW.has(id):
		var l := _light(id, Vector3(0, GLOW[id][0], 0.05))
		for q in o.find_children("*", "MeshInstance3D", true, false): q.layers = LAMP
		o.add_child(l)
		lights.append([l, GLOW[id][1], id, key])
	yard.add_piece(key, id, at, turn)
	var b: Transform3D = home[key]
	_add(0.28, func(p: float) -> void:
		var k := 1.0 + 0.16 * sin(p * PI) * (1.0 - p)
		o.transform = Transform3D(b.basis * Basis.from_scale(Vector3(2.0 - k, k, 2.0 - k)), b.origin), Callable(), key)


func _stand(_id: String, at: Vector2, turn: int) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, turn * Yard.TURN), Vector3(at.x, 0.0, at.y))


func remove_piece(key: String) -> void:
	_still(key)
	lights = lights.filter(func(l): return l[3] != key)
	nodes[key].queue_free()
	nodes.erase(key)
	home.erase(key)
	beds.erase(key)
	yard.remove_piece(key)


func show_ghost(id: String, at: Vector2, turn: int, ok: bool) -> void:
	if ghost_id != id:
		hide_ghost()
		ghost = Node3D.new()
		ghost.add_child(_model(id))
		add_child(ghost)
		ghost_id = id
	ghost.transform = _stand(id, at, turn)
	ghost.position.y = 0.05 + 0.03 * sin(clock * 5.0)
	var tint := StandardMaterial3D.new()
	tint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tint.albedo_color = Color(0.55, 1.0, 0.45, 0.28) if ok else Color(1.0, 0.25, 0.15, 0.55)
	for m in ghost.find_children("*", "MeshInstance3D", true, false):
		m.material_overlay = tint
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var half: Vector2 = Yard.PIECE.get(id, Vector2(0.24, 0.24))
	_lay(_spot, at, maxf(half.x, half.y) + 0.28, Color("9ee86a") if ok else Color("ff7a4a"))
	_press_grass()


func hide_ghost() -> void:
	if ghost: ghost.queue_free()
	ghost = null
	ghost_id = ""
	_spot.visible = false
	_press_grass()


func bed(key: String, crop: String, p: float) -> void:
	# the plants in a raised bed: a sprout, half grown, ripe
	var stage := 0 if crop == "" else 1 if p < 0.34 else 2 if p < 1.0 else 3
	var state := "%s%d" % [crop, stage]
	if not beds.has(key): beds[key] = {"state": "", "node": null}
	var b: Dictionary = beds[key]
	if b.state != state:
		if b.node: b.node.queue_free()
		b.node = Node3D.new()
		b.state = state
		nodes[key].add_child(b.node)
		if stage > 0:
			var scene: PackedScene = load("res://assets/%s.glb" % ("sprout" if stage == 1 else "%s_%d" % [crop, stage]))
			for i in PLANTS.size():
				var n: Node3D = scene.instantiate()
				n.position = Vector3(PLANTS[i].x, 0.145, PLANTS[i].y)
				n.rotation.y = i * 1.7
				b.node.add_child(n)
	if stage in [1, 2]:
		for n in b.node.get_children(): n.scale = Vector3.ONE * (0.70 + 0.75 * p if stage == 1 else 0.72 + 0.30 * p)


# ---------------------------------------------------------------- light and small things
func _light(id: String, at: Vector3) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = Color(GLOW[id][2])
	l.light_energy = 0.0
	l.omni_range = 4.6 if id in ["fire", "beacon"] else 3.4
	l.omni_attenuation = 1.3
	l.light_specular = 0.1
	l.shadow_enabled = id == "fire"
	l.shadow_caster_mask = ~LAMP         # its own stones and flame would draw thin lines across the ground
	l.shadow_blur = 2.0
	l.position = at
	add_child(l)
	if id != "torch": remove_child(l)
	return l


func _ring() -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(2, 2)
	m.mesh = p
	var s := ShaderMaterial.new()
	s.shader = load("res://ring.gdshader")
	s.render_priority = 1
	m.material_override = s
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	add_child(m)
	return m


func _lay(m: MeshInstance3D, at: Vector2, r: float, color: Color) -> void:
	m.visible = true
	m.position = Vector3(at.x, 0.035, at.y)
	m.scale = Vector3(r, 1, r)
	(m.material_override as ShaderMaterial).set_shader_parameter("tint", color)


func rings(list: Array) -> void:
	# {at, r}: soft light under what the goal needs, the nearest first and brightest
	for i in _rings.size():
		if i < list.size(): _lay(_rings[i], list[i].at, list[i].r, Color(Color("ffdc7a"), maxf(0.34, 1.0 - 0.17 * i)))
		else: _rings[i].visible = false
	_press_grass()


func _press_grass() -> void:
	# blades inside a ring lie low: a tip that pokes through the light would be a dark speck in it
	var now := PackedVector3Array()
	for m: MeshInstance3D in _rings + [_spot]:
		if m.visible: now.append(Vector3(m.position.x, m.position.z, m.scale.x))
	if now == _low: return
	_low = now
	var all := now.duplicate()
	all.resize(10)
	for mat: ShaderMaterial in grass_mats:
		mat.set_shader_parameter("lit", all)
		mat.set_shader_parameter("lit_count", now.size())


func hold_tool(id: String) -> void:
	# The chosen tool in Simm's right hand. The grip is where the hand is in the rest pose, the head points forward.
	if id == "hand": id = ""
	if id == held: return
	held = id
	var a: Actor = people.simm
	if _tool: a.drop(_tool)
	_tool = null
	_torch.visible = id == "torch"
	if id == "": return
	_tool = (load("res://items/%s.glb" % {"bow": "bow_arrow"}.get(id, id)) as PackedScene).instantiate()
	var b := Basis(Vector3.UP, deg_to_rad(-90.0)) * Basis(Vector3.FORWARD, deg_to_rad(0.0))
	var up := {"torch": 28.0, "rod": 40.0, "bow": 80.0}.get(id, 62.0) as float
	a.hold("hand_r", _tool, Transform3D((Basis(Vector3.RIGHT, deg_to_rad(up)) * b).scaled(Vector3.ONE * 1.12), Vector3(0.244, 0.405, 0.062)))


func creatures(list: Array, tufts: Array) -> void:
	# The rules say who is there (night.gd). Here the models follow
	for q in _moss: q.visible = false
	for e in list:
		var q: Node3D = _moss[e.n]
		q.at = e.at
		q.look(e.look)
		q.moving = move_toward(q.moving, e.moving, 0.08)
		q.melt = e.melt
		q.oh = e.state == "oh" or e.hits > 0 and e.t < 0.8
		q.visible = e.state != "mist"
	for i in maxi(tufts.size(), _tufts.size()):
		if i >= _tufts.size():
			_tufts.append(Moss.new(i, true))
			add_child(_tufts[i])
		_tufts[i].visible = i < tufts.size()
		if i < tufts.size(): _tufts[i].at = tufts[i].at


func set_hour(dusk: float, dark: float) -> void:
	# three lights in one: day as in the painting, a low orange sun, and a blue night in which everything can still be read
	night = dark
	var warm := dusk * (1.0 - dark)
	sun.light_color = Color("ffdfae").lerp(Color("ff9850"), warm).lerp(Color("8fb2ff"), dark)
	sun.light_energy = lerpf(lerpf(2.7, 2.4, warm), 0.85, dark)
	sun.rotation_degrees.x = -lerpf(lerpf(47.0, 28.0, warm), 52.0, dark)
	soft.light_color = Color("fff0d8").lerp(Color("7f9cff"), dark)
	soft.light_energy = lerpf(0.06, 0.20, dark)
	near_light.light_color = Color("fff0cc").lerp(Color("dcd0e4"), dark)          # faces stay the colour of skin under the moon
	near_light.light_energy = lerpf(1.8, 1.0, dark)
	back_light.light_color = Color("ffd9c4").lerp(Color("7f9cff"), dark)
	back_light.light_energy = lerpf(0.62, 0.35, dark)
	trunk_light.light_color = Color("ffdfa4").lerp(Color("8fb2ff"), dark)
	trunk_light.light_energy = lerpf(1.25, 0.30, dark)
	nups.glow(dark)
	env.ambient_light_energy = lerpf(0.34, 0.42, dark)
	env.ambient_light_color = Color("5a78c8")
	env.ambient_light_sky_contribution = 1.0 - 0.75 * dark
	env.adjustment_saturation = lerpf(1.06, 0.90, dark)


func step(dt: float) -> void:
	clock += dt
	for a in people.values(): a.step(dt)
	if nups.visible: nups.step(dt)
	for q in _moss + _tufts:
		if q.visible: q.step(dt, night)
	_see(dt)
	if finish: _faces([nups.head.global_position] if nups.visible else [])
	# the soft foreground of the painting begins in front of Simm at every place
	var near: float = -(cam.global_transform.affine_inverse() * people.simm.head()).z
	cam.attributes.dof_blur_near_distance = minf(L.camera.focus - 1.0, near - 0.10)
	for e in fx.duplicate():
		e.t += dt
		var p := clampf(e.t / e.d, 0.0, 1.0)
		e.f.call(p)
		if p >= 1.0:
			fx.erase(e)
			if (e.end as Callable).is_valid(): e.end.call()
	var flick := 1.0 + 0.10 * sin(clock * 11.0) + 0.07 * sin(clock * 17.3 + 1.0)
	for l in lights: l[0].light_energy = l[1] * (0.45 + 0.75 * night) * (flick if l[2] in ["fire", "furnace"] else 1.0)
	if _torch.visible and _tool:
		_torch.light_energy = GLOW.torch[1] * (0.25 + 1.5 * night) * flick
		_torch.global_position = _tool.to_global(Vector3(0, 0.45, 0)) + Vector3(0, 0.80, 0.60)      # above the flame: from below a face looks scary
	for f in _flies:
		f[0].visible = night > 0.25
		if f[0].visible:
			var q: float = clock * 0.5 + f[2]
			f[0].position = f[1] + Vector3(0.45 * sin(q), 0.18 * sin(q * 1.7), 0.35 * cos(q * 0.8))
			f[0].scale = Vector3.ONE * clampf(0.35 + sin(q * 3.1), 0.05, 1.0) * night


# ---------------------------------------------------------------- the falling star
func fall(at: Vector2, landed: Callable) -> void:
	var star := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.16
	ball.height = 0.32
	star.mesh = ball
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(3.0, 2.6, 1.4)
	ball.material = m
	var tail := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 0.13
	cone.height = 2.6
	tail.mesh = cone
	var tm := StandardMaterial3D.new()
	tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tm.albedo_color = Color(1.6, 1.3, 0.6, 0.55)
	cone.material = tm
	var glow := OmniLight3D.new()
	glow.light_color = Color("ffe9a8")
	glow.omni_range = 5.0
	glow.shadow_enabled = false
	star.add_child(glow)
	star.add_child(tail)
	add_child(star)
	var from := Vector3(at.x - 3.6, 6.4, at.y - 2.2)
	var to := Vector3(at.x, 0.15, at.y)
	var way := (to - from).normalized()
	tail.position = -way * 1.35
	tail.basis = Basis(Quaternion(Vector3.UP, -way))
	for q in [star, tail]: q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var wave := _ring()
	_add(1.05, func(p: float) -> void:
		star.position = from.lerp(to, p * p)
		glow.light_energy = 2.0 + 3.0 * p,
	func() -> void:
		star.queue_free()
		chips(to + Vector3(0, 0.1, 0), Color(2.2, 1.9, 0.9), 18, 2.4, 0.06)
		landed.call()
		_add(0.8, func(p: float) -> void:
			_lay(wave, at, 0.3 + 1.5 * p, Color(1.0, 0.92, 0.6, 1.0 - p)), wave.queue_free))
