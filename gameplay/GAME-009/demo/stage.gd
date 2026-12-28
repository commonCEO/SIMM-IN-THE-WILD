extends Node3D
## GAME-009 demo: everything that is seen. main.gd says what is; this file shows it.
## One metre is 40 pixels of browser 0.6 (a tile is 0.80 m); x to the right, z towards the viewer.

const Actor := preload("res://demo/actor.gd")
const Figure := preload("res://demo/figure.gd")
const Look := preload("res://look.gd")
const Rules := preload("res://boss_rules.gd")
const Boss := preload("res://boss_world.gd")
const PX := 0.025
const TILT := 39.8                                     # the camera of the PC version
const HIGH := 8.0                                      # metres from the lower to the upper edge of the window
const WAVE := 0.30                                     # seconds that the wave from the boss needs to a single mark

var cam := Camera3D.new()
var simm: Actor
var boss: Figure                                       # the one of this scene
var scenes: Dictionary                                 # data/scenes.json
var scene := {}
var _open := 0.0                                        # how far the flowers of a friend are out, 0 to 1
var mouth := Vector3.ZERO                              # the entrance outside, in metres
var figures := {}
var places := {}                                       # file name -> {root, env, lamps}
var _env: Dictionary
var _lights: Array
var _burst := 99                                       # how many places of this strike have struck
var place := ""
var world_env := WorldEnvironment.new()
var lava: ShaderMaterial
var _sent := false                                      # the wave to a single mark is on its way
var _through: ShaderMaterial
var aim := Vector3.ZERO                                # what the camera looks at
var _marks: Array = []
var _bits: Array = []                                  # small things that fly: {n, v, life, all}
var _pool: Array = []
var _bats := {}
var _shield: MeshInstance3D
var _gift: Node3D
var _tool: Node3D
var _held := "-"
var _swing := 1.0
var _was := Vector2.ZERO
var _shake := 0.0
var _t := 0.0
var _drops: Array = []


func _ready() -> void:
	lava = ShaderMaterial.new()
	lava.shader = load("res://lava.gdshader")
	_env = JSON.parse_string(FileAccess.get_file_as_string("res://data/env.json"))
	_lights = JSON.parse_string(FileAccess.get_file_as_string("res://data/lights.json"))
	add_child(world_env)
	scenes = JSON.parse_string(FileAccess.get_file_as_string("res://data/scenes.json")).scenes
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = HIGH
	cam.near = 0.5
	cam.far = 60.0
	cam.rotation_degrees = Vector3(-TILT, 0, 0)
	add_child(cam)
	cam.current = true
	simm = Actor.new()
	simm.name = "simm"
	add_child(simm)
	simm.setup({"asset": "simm", "scale": 1.0, "lean": 10.0, "yaw": 0.0, "pos": [0, 0, 0]}, 5)
	var seen := ShaderMaterial.new()
	_through = seen
	seen.shader = load("res://seen.gdshader")
	for m: MeshInstance3D in simm.find_children("*", "MeshInstance3D", true, false): m.material_overlay = seen
	for i in 4: _mark()
	for i in 48:
		var b := _ball(0.10, _clay("8a6f60"))
		add_child(b)
		_pool.append(b)
	_shield = MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.72
	s.height = 1.7
	_shield.mesh = s
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shield.gdshader")
	_shield.material_override = sm
	_shield.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_shield)
	_gift = Node3D.new()
	add_child(_gift)
	var chest: Node3D = (load("res://items/chest.glb") as PackedScene).instantiate()
	chest.scale = Vector3.ONE * 0.8
	_gift.add_child(chest)
	var star: Node3D = (load("res://items/star.glb") as PackedScene).instantiate()
	star.name = "star"
	_gift.add_child(star)
	_gift.visible = false


## The places and the figure of one boss of bosses.json. Built when it is first needed.
func set_scene(id: String) -> void:
	scene = scenes[id]
	mouth = Vector3(scene.mouth[0] * 32 * PX, 0, scene.mouth[1] * 32 * PX)
	for p in ["hall", "entrance"]:
		if not places.has(scene[p]): places[scene[p]] = _built(scene[p]) if scene.has("builder") else _place(scene[p], p == "entrance", _env[scene[p]], _lights)
	if not figures.has(id):
		figures[id] = Figure.new()
		add_child(figures[id])
		figures[id].setup(scene)
	boss = figures[id]
	for f in figures: figures[f].visible = f == id
	for i in _pool.size(): _pool[i].material_override = _glowing() if i % 2 else _clay(scene.bits[1])
	for d in _drops: _dress(d)
	place = ""


## One more place on the floor, with the drop that may fall on it.
func _mark() -> void:
	var q := MeshInstance3D.new()
	q.mesh = PlaneMesh.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://mark.gdshader")
	m.set_shader_parameter("seen", 0.0)
	q.material_override = m
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	q.visible = false
	add_child(q)
	_marks.append(q)
	var d := _ball(0.30, _clay("8a6f60"))
	if scene: _dress(d)
	add_child(d)
	_drops.append(d)


## What falls from above: a glowing drop, a blunt crystal or an acorn with its cap.
func _dress(d: MeshInstance3D) -> void:
	var kind: String = scene.get("falls", "drop")
	d.material_override = _clay(scene.bits[1]) if kind == "acorn" else _glowing()
	var s: SphereMesh = d.mesh
	s.radial_segments = 6 if kind == "crystal" else 16
	s.rings = 1 if kind == "crystal" else 8
	s.height = {"drop": 0.6, "crystal": 0.95, "acorn": 0.74}[kind]
	if not d.has_node("cap"):
		var cap := _ball(0.33, _clay("6b4a2c"))
		cap.name = "cap"
		cap.mesh.is_hemisphere = true
		cap.mesh.height = 0.27
		cap.position.y = 0.08
		d.add_child(cap)
		var stem := _ball(0.06, cap.material_override)
		stem.mesh.height = 0.26
		stem.position.y = 0.33
		stem.visible = true
		cap.add_child(stem)
	d.get_node("cap").visible = kind == "acorn"


## A place in the open, which a script of its own puts together. `bloom`: flowers that come when the boss is a friend.
func _built(id: String) -> Dictionary:
	var root := Node3D.new()
	root.name = id
	add_child(root)
	var made: Dictionary = load(scene.builder).build(root)
	return {"root": root, "env": made.env, "lamps": [], "bloom": made.bloom}


func _place(id: String, outside: bool, p: Dictionary, lights: Array) -> Dictionary:
	var root := Node3D.new()
	root.name = id
	add_child(root)
	if outside: root.position = mouth
	var e: Environment = Look.environment(p)
	if str(p.get("ambient_color", "")) != "":
		e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.ambient_light_color = Color(p.ambient_color)
	for l in [Look.sun(p), Look.fill(p), Look.face(p), Look.bounce(p)]: root.add_child(l)
	var m: Node3D = (load("res://assets/%s.glb" % id) as PackedScene).instantiate()
	root.add_child(m)
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			if mi.mesh.surface_get_material(i).resource_name.begins_with("lava"):
				mi.set_surface_override_material(i, lava)
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var lamps := []
	for l in lights:
		if l.scene != id: continue
		var o := OmniLight3D.new()
		o.position = Vector3(l.at[0], l.at[1], l.at[2])
		o.light_color = Color(l.color)
		o.light_energy = float(l.energy) * float(p.get("light_scale", 1.0))
		o.omni_range = l.range
		o.omni_attenuation = p.get("light_attenuation", 1.0)
		o.light_specular = p.get("light_specular", 0.1)
		root.add_child(o)
		lamps.append(o)
	return {"root": root, "env": e, "lamps": lamps}


static func at(x: float, y: float, up := 0.0) -> Vector3:
	return Vector3(x * PX, up, y * PX)


func _clay(c: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(c)
	m.roughness = 0.95
	m.metallic_specular = 0.1
	return m


func _glowing() -> StandardMaterial3D:
	var m := _clay(scene.bits[0])
	m.emission_enabled = true
	m.emission = Color(scene.glow)
	m.emission_energy_multiplier = 0.55
	return m


func _ball(r: float, m: Material) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = r
	s.height = 2.0 * r
	s.radial_segments = 16
	s.rings = 8
	n.mesh = s
	n.material_override = m
	n.visible = false
	return n


func screen(p: Vector3) -> Vector2:
	return cam.unproject_position(p)


## The place on the floor under a point of the window, in pixels of 0.6.
func floor_at(p: Vector2) -> Vector2:
	var o := cam.project_ray_origin(p)
	var d := cam.project_ray_normal(p)
	var q := o + d * (-o.y / d.y)
	return Vector2(q.x, q.z) / PX


# ------------------------------------------------------------------------------------------------ every frame

func show_world(w: Dictionary, dt: float, jump := false) -> void:
	_t += dt
	var st: Dictionary = w.state
	var id: String = scene.hall if st.inCave else scene.entrance
	if id != place:
		place = id
		world_env.environment = places[id].env
		for k in places: places[k].root.visible = k == id
		jump = true
	_show_simm(w, dt, jump)
	var f: Dictionary = w.get("boss", {})
	var off := simm.position - boss.position                # behind the boss Simm shines through; elsewhere only behind a wall
	_through.set_shader_parameter("least", 0.42 if not f.is_empty() and absf(off.x) < 1.2 and off.z < -0.1 and off.z > -3.2 else 1.0)
	boss.visible = not f.is_empty()
	if boss.visible:
		boss.all_round = f.mode in ["warn", "strike"] and w.boss_defs[w.boss_id].attacks[f.attack].shape in ["ringSelf", "drops"]
		boss.show_state(f, dt)
	_show_marks(w, f, dt)
	_show_bats(w, dt)
	_show_gift(w, f)
	_show_bloom(f, dt, jump)
	_show_bits(dt)
	_look(w, f, dt, jump)


func _show_simm(w: Dictionary, dt: float, jump: bool) -> void:
	var p: Dictionary = w.state.player
	var here := Vector2(p.x, p.y)
	var go := here - _was
	_was = here
	if jump: go = Vector2.ZERO
	simm.position = Vector3(p.x * PX, 0, p.y * PX)
	var fast := go.length() / maxf(dt, 0.001)
	if fast > 12.0:
		simm.play("walk", 2.1 * clampf(fast / 105.0, 0.4, 1.3))
		simm.speed = 2.1 * clampf(fast / 105.0, 0.4, 1.3)
		if _swing >= 1.0: simm.face(go)
	else: simm.play("idle")
	_swing = minf(1.0, _swing + dt / 0.40)
	simm.rig.bend = [] if _swing >= 1.0 else _arm(_swing)
	simm.step(dt)
	simm.visible = true
	var safe: bool = w.invulnerable > 0.05 and w.get("boss_rest", null) == null and not w.get("boss", {}).get("mode", "") in ["cool", "won"]
	_shield.visible = safe
	_shield.position = simm.position + Vector3(0, 0.68, 0)
	(_shield.material_override as ShaderMaterial).set_shader_parameter("power", clampf(w.invulnerable * 2.0, 0.0, 1.0))


func swing(way: Vector2) -> void:
	_swing = 0.22                                     # the arm is already up: the rule hits at once
	if way.length() > 0.1: simm.face(way)


func _arm(p: float) -> Array:
	var arm := 0.0
	var wrist := 0.0
	var back := 0.0
	if p < 0.36:
		var q := smoothstep(0.0, 1.0, p / 0.36)
		arm = -142.0 * q
		wrist = -18.0 * q
		back = -7.0 * q
	elif p < 0.55:
		var q := pow((p - 0.36) / 0.19, 2.0)
		arm = lerpf(-142.0, -60.0, q)
		wrist = lerpf(-18.0, 34.0, q)
		back = lerpf(-7.0, 15.0, q)
	else:
		var q := smoothstep(0.0, 1.0, (p - 0.55) / 0.45)
		arm = -60.0 * (1.0 - q)
		wrist = 34.0 * (1.0 - q)
		back = 15.0 * (1.0 - q)
	return [[simm.bone("spine"), Quaternion(Vector3.RIGHT, deg_to_rad(back))], [simm.bone("upper_arm_r"), Quaternion(Vector3.RIGHT, deg_to_rad(arm))],
		[simm.bone("hand_r"), Quaternion(Vector3.RIGHT, deg_to_rad(wrist))]]


func hold(id: String) -> void:
	if id == _held: return
	_held = id
	if _tool: simm.drop(_tool)
	_tool = null
	if id == "hand": return
	_tool = (load("res://items/%s.glb" % {"bow": "bow_arrow"}.get(id, id)) as PackedScene).instantiate()
	var up := {"torch": 28.0, "rod": 40.0, "bow": 80.0}.get(id, 62.0) as float
	simm.hold("hand_r", _tool, Transform3D((Basis(Vector3.RIGHT, deg_to_rad(up)) * Basis(Vector3.UP, deg_to_rad(-90.0))).scaled(Vector3.ONE * 1.12), Vector3(0.244, 0.405, 0.062)))


# ------------------------------------------------------------------------------------------------ marks and what falls on them

func _show_marks(w: Dictionary, f: Dictionary, dt: float) -> void:
	var m: Dictionary = {"shapes": []} if f.is_empty() else Rules.marks(f)
	var more: float = 0.0 if f.is_empty() else float(w.boss_defs[w.boss_id].drawnLarger) * PX
	while _marks.size() < m.shapes.size(): _mark()
	var strike: float = 0.0 if m.shapes.is_empty() else float(w.boss_defs[w.boss_id].attacks[f.attack].strike)
	if m.get("strike", false):                              # a row strikes one place after the other
		while _burst < m.shapes.size() and m.t >= float(m.shapes[_burst].get("after", 0.0)):
			_jump_up(m.shapes[_burst], m.shapes.size())
			_burst += 1
	if m.shapes.is_empty() or (not m.strike and f.t < 0.1): _sent = false
	if m.shapes.size() == 1 and not m.strike and not _sent and f.d - f.t < WAVE and m.shapes[0].kind == "circle":
		_sent = true                                        # what the boss does runs through the floor to the marked place
		_run_to(Vector2(f.x, f.y), Vector2(m.shapes[0].x, m.shapes[0].y))
	for i in _marks.size():
		var q: MeshInstance3D = _marks[i]
		var mat: ShaderMaterial = q.material_override
		_drops[i].visible = false
		var over: bool = i < m.shapes.size() and m.strike and m.t > float(m.shapes[i].get("after", 0.0)) + strike
		if i >= m.shapes.size() or over:
			# only after the strike, or when an attack was called off, a place turns pale and fades: it can no longer hurt
			mat.set_shader_parameter("gone", 1.0)
			var left: float = mat.get_shader_parameter("seen") if mat.get_shader_parameter("seen") != null else 0.0
			left = maxf(0.0, left - dt * 5.0)
			mat.set_shader_parameter("seen", left)
			q.visible = left > 0.0
			continue
		var s: Dictionary = m.shapes[i]
		var wide: float = (s.r if s.kind == "circle" else s.w * 0.5) * PX + more
		var reach := 0.0
		if s.kind == "circle":
			q.position = at(s.x, s.y, 0.02 + i * 0.002)
			q.rotation.y = 0.0
		else:
			var a := Vector2(s.x, s.y)
			var b := Vector2(s.x2, s.y2)
			reach = a.distance_to(b) * 0.5 * PX
			q.position = at((a.x + b.x) / 2.0, (a.y + b.y) / 2.0, 0.02)
			q.rotation.y = -(b - a).angle()
		(q.mesh as PlaneMesh).size = Vector2(2.0 * (reach + wide), 2.0 * wide)
		mat.set_shader_parameter("reach", reach)
		mat.set_shader_parameter("wide", wide)
		mat.set_shader_parameter("p", m.p)
		mat.set_shader_parameter("gone", 0.0)
		mat.set_shader_parameter("hit", 1.0 if m.strike and m.t >= float(s.get("after", 0.0)) else 0.0)
		mat.set_shader_parameter("seen", clampf(f.t / 0.12, 0.0, 1.0) if not m.strike else 1.0)
		q.visible = true
		if w.boss_defs[w.boss_id].attacks[f.attack].shape == "drops" and not m.strike and f.d - f.t < 0.6:
			_drops[i].visible = true
			_drops[i].position = at(s.x, s.y, 0.2 + 7.0 * pow((f.d - f.t) / 0.6, 0.8))


func strike(_f: Dictionary) -> void:
	_shake = 1.0
	_burst = 0


## One place is hit: soft stones and warm drops jump up inside it. No flash of the whole window.
func _jump_up(s: Dictionary, all: int) -> void:
	var n := 9 if all > 1 else 22
	var from_it: bool = Vector2(boss.position.x, boss.position.z).distance_to(Vector2(s.x, s.y) * PX) < 0.3
	for i in n:
		var t := float(i) / n
		if s.kind == "circle" and from_it:                      # round the boss: a wave that runs to the edge of the mark
			var d := Vector2.from_angle(TAU * t)
			_bit(at(s.x + d.x * s.r * 0.45, s.y + d.y * s.r * 0.45, 0.1), Vector3(d.x, 0.75, d.y) * float(s.r) * PX * 1.7, 0.42)
		elif s.kind == "circle":
			var d := Vector2.from_angle(TAU * t + 0.4)
			_bit(at(s.x + d.x * s.r * 0.7, s.y + d.y * s.r * 0.7, 0.1), Vector3(d.x, 2.6 + (i % 3) * 0.5, d.y) * 1.1)
		else:
			var q := Vector2(s.x, s.y).lerp(Vector2(s.x2, s.y2), 0.12 + 0.88 * t)
			_bit(at(q.x, q.y, 0.1), Vector3((i % 3 - 1) * 0.7, 2.6 + (i % 4) * 0.5, (i % 2) * 0.8 - 0.4), 0.75, 0.14 * t if all == 1 else 0.0)


func _run_to(a: Vector2, b: Vector2) -> void:
	var far := a.distance_to(b)
	if far < 70.0: return
	for i in 10:
		var q := a.lerp(b, (34.0 + (far - 40.0) * i / 9.0) / far)
		_bit(at(q.x + (i % 3 - 1) * 5.0, q.y, 0.06), Vector3((i % 2) * 0.6 - 0.3, 1.9, 0.0), 0.38, WAVE * i / 9.0)


func knock(from: Vector2) -> void:
	boss.knocked()
	var c := boss.global_position + Vector3(from.x, 0, from.y).normalized() * 0.65 + Vector3(0, 0.9, 0)
	for i in 6: _bit(c, Vector3(cos(i * 1.05) * 1.4, 2.0 + (i % 2), sin(i * 1.05) * 1.4), 0.5)


func _bit(p: Vector3, v: Vector3, life := 0.75, wait := 0.0) -> void:
	if _pool.is_empty(): return
	var n: MeshInstance3D = _pool.pop_back()
	n.position = p
	n.visible = wait <= 0.0
	_bits.append({"n": n, "v": v, "life": life, "all": life, "wait": wait})


func _show_bits(dt: float) -> void:
	for b in _bits.duplicate():
		b.wait -= dt
		if b.wait > 0.0: continue
		b.n.visible = true
		b.life -= dt
		b.v.y -= 9.0 * dt
		b.n.position += b.v * dt
		if b.n.position.y < 0.08:
			b.n.position.y = 0.08
			b.v = Vector3(b.v.x * 0.5, -b.v.y * 0.35, b.v.z * 0.5)
		b.n.scale = Vector3.ONE * clampf(b.life / b.all * 1.6, 0.01, 1.0)
		if b.life <= 0.0:
			b.n.visible = false
			b.n.scale = Vector3.ONE
			_pool.append(b.n)
			_bits.erase(b)
	_shake = move_toward(_shake, 0.0, dt * 4.0)


# ------------------------------------------------------------------------------------------------ bats, gift, camera

func _show_bats(w: Dictionary, _dt: float) -> void:
	var live := {}
	for i in w.bats.size():
		var b: Dictionary = w.bats[i]
		if b.has("boss") or not w.state.inCave or Boss.Combat._entity_cave_kind(b) != w.state.caveKind: continue
		var p := at(b.x, b.y, 1.05)
		if absf(p.x - aim.x) > 9.0 or absf(p.z - aim.z) > 8.0: continue
		var key := "%d" % roundi(float(b.phase) * 1000.0)
		live[key] = true
		if not _bats.has(key): _bats[key] = _bat()
		var n: Node3D = _bats[key]
		n.position = p + Vector3(0, 0.08 * sin(_t * 3.0 + b.phase), 0)
		for side in [-1, 1]: (n.get_child(1 if side < 0 else 2) as Node3D).rotation.z = side * (0.25 + 0.55 * sin(_t * 11.0 + b.phase))
	for k in _bats.keys():
		if not live.has(k):
			_bats[k].queue_free()
			_bats.erase(k)


## A small round bat: the browser has a picture, the project has no model yet.
func _bat() -> Node3D:
	var n := Node3D.new()
	add_child(n)
	var skin := _clay("7a6488")
	var body := _ball(0.15, skin)
	body.visible = true
	n.add_child(body)
	for side in [-1, 1]:
		var arm := Node3D.new()
		var wing := _ball(0.17, _clay("9a80a6"))
		wing.visible = true
		wing.scale = Vector3(1.0, 0.18, 0.62)
		wing.position.x = side * 0.24
		arm.add_child(wing)
		n.add_child(arm)
	for side in [-1, 1]:
		var ear := _ball(0.055, skin)
		ear.visible = true
		ear.position = Vector3(side * 0.08, 0.15, 0)
		n.add_child(ear)
		var eye := _ball(0.028, _clay("2a2030"))
		eye.visible = true
		eye.position = Vector3(side * 0.055, 0.045, 0.135)
		n.add_child(eye)
	return n


func _show_bloom(f: Dictionary, dt: float, jump: bool) -> void:
	var bloom: Node3D = places[place].get("bloom", null)
	if bloom == null: return
	var full := 1.0 if not f.is_empty() and f.mode in ["cool", "won"] else 0.0
	_open = full if jump else move_toward(_open, full, dt / 2.5)
	bloom.visible = _open > 0.0
	for n in bloom.get_children(): n.scale = Vector3.ONE * maxf(0.01, smoothstep(0.0, 1.0, _open))


func _show_gift(w: Dictionary, f: Dictionary) -> void:
	_gift.visible = not f.is_empty() and f.mode == "won" and Boss.record(w, w.boss_id).gift == "waiting"
	if not _gift.visible: return
	var p := Rules.gift_at(w.boss_defs[w.boss_id], f)
	_gift.position = at(p.x, p.y)
	var star: Node3D = _gift.get_node("star")
	star.position = Vector3(0, 0.95 + 0.06 * sin(_t * 2.4), 0)
	star.rotation.y = _t * 1.2


func _look(w: Dictionary, f: Dictionary, dt: float, jump: bool) -> void:
	var to := simm.position + Vector3(0, 0, -0.35)
	if place == scene.entrance and place != scene.hall: to = Vector3(lerpf(mouth.x, simm.position.x, 0.4), 0, clampf(simm.position.z - 0.4, mouth.z + 1.9, mouth.z + 3.4))
	elif not f.is_empty():
		var d: Dictionary = w.boss_defs[w.boss_id]
		# In the hall the camera stands still: the whole floor, every mark and the boss are in the window, and Simm stays above the tool bar.
		# A narrow window follows a little. In the corridor it goes over softly into the camera that follows Simm.
		var room := Rules.hall(d)
		var p := Vector2(w.state.player.x, w.state.player.y)
		var far := p.distance_to(p.clamp(room.position, room.end)) / 32.0
		if far < 6.0:
			var c := room.get_center() * PX
			var view := get_viewport().get_visible_rect().size
			var half := HIGH * 0.5 * view.x / view.y
			var spare := maxf(0.0, room.size.x * PX * 0.5 + 0.3 - half)
			var still := Vector3(clampf(simm.position.x, c.x - spare, c.x + spare), 0, maxf(c.y + 0.4, simm.position.z - 3.55))
			# In the open the way comes from the side, so the camera goes over sooner, and Simm never leaves the window.
			to = still.lerp(to, smoothstep(0.0, 4.5, far) if scene.get("outside", false) else smoothstep(2.5, 6.0, far))
			to.x = clampf(to.x, simm.position.x - half + 1.1, simm.position.x + half - 1.1)
	aim = to if jump else aim.lerp(to, 1.0 - exp(-4.5 * dt))
	var bump := Vector3(0, sin(_shake * 22.0) * 0.05 * _shake, 0)
	cam.position = aim + cam.basis.z * 22.0 + Vector3(0, 0.45, 0) + bump
	for p in places:
		for l in places[p].lamps: l.visible = p == place and (l.global_position - aim).length() < 12.0
