extends Node
# Photographs item models as transparent pictures for the hotbar, the bag and the recipe book.
# User args: --in=folder --out=folder [--px=512] [--only=a,b]
# Poses: roll turns the picture (tools lean to the right as in the painting), yaw and pitch show the volume of loose items.
const TOOL := {"roll": -34.0, "yaw": -14.0, "pitch": 4.0}
const FLAT := {"roll": 0.0, "yaw": 0.0, "pitch": 0.0}
const LOOSE := {"roll": 0.0, "yaw": -28.0, "pitch": 24.0}
const STAND := {"roll": 0.0, "yaw": -14.0, "pitch": 10.0}
const POSE := {
	"hand": FLAT, "leaf": {"roll": 0.0, "yaw": 0.0, "pitch": 0.0}, "heart": FLAT, "star": {"roll": -8.0, "yaw": -16.0, "pitch": 8.0},
	"axe": TOOL, "ironAxe": TOOL, "pickaxe": TOOL, "copperPickaxe": TOOL, "torch": {"roll": -22.0, "yaw": 0.0, "pitch": 4.0},
	"bow": {"roll": -8.0, "yaw": 0.0, "pitch": 0.0}, "bow_arrow": {"roll": 28.0, "yaw": 0.0, "pitch": 0.0}, "boneBow": {"roll": 28.0, "yaw": 0.0, "pitch": 0.0},
	"rod": {"roll": -6.0, "yaw": 0.0, "pitch": 0.0},
	"bone": STAND, "fang": STAND, "fur": STAND, "banana": STAND, "fish": {"roll": 14.0, "yaw": 0.0, "pitch": 6.0}, "cookedFish": {"roll": 14.0, "yaw": 0.0, "pitch": 6.0},
	"roof": {"roll": 0.0, "yaw": 152.0, "pitch": 26.0},
	"meat": STAND, "roast": STAND, "carrot": {"roll": -32.0, "yaw": 0.0, "pitch": 6.0}, "herbs": STAND, "magicFlower": {"roll": 0.0, "yaw": 0.0, "pitch": 14.0},
	"healPotion": STAND, "speedPotion": STAND, "peacePotion": STAND, "water": STAND, "crystal": STAND, "frostShard": STAND, "glass": {"roll": 0.0, "yaw": -22.0, "pitch": 8.0}, "salve": {"roll": 0.0, "yaw": -10.0, "pitch": 24.0},
}

# Heads of the characters for the goals page and the map: [middle of the picture above the ground, height of the picture, turn]
const FACE := {"simm": [1.115, 0.66, 16.0], "leina": [1.225, 0.62, 10.0], "bronkings": [1.565, 0.58, 10.0], "nups": [0.475, 0.50, 16.0]}

func _ready() -> void:
	var o := {"in": "items", "out": "icons", "px": "512", "only": ""}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		if kv.size() == 2: o[kv[0]] = kv[1]
	var vp := SubViewport.new()
	vp.size = Vector2i(int(o.px), int(o.px))
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.own_world_3d = true
	add_child(vp)
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("f4ead8")
	e.ambient_light_energy = 0.62
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = e
	vp.add_child(we)
	var sun: DirectionalLight3D
	for l in [[-38.0, -34.0, "fff1d6", 0.84], [-12.0, 55.0, "dfe8ff", 0.18], [-70.0, 170.0, "fff6e0", 0.35]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = Vector3(l[0], l[1], 0)
		s.light_color = Color(l[2])
		s.light_energy = l[3]
		s.light_specular = 0.6
		vp.add_child(s)
		if sun == null: sun = s
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.position = Vector3(0, 0, 10)
	cam.near = 0.1
	cam.far = 40.0
	vp.add_child(cam)
	cam.current = true
	DirAccess.make_dir_recursive_absolute(o.out)
	var names := []
	for f in DirAccess.get_files_at(o.in):
		if f.ends_with(".glb") and (o.only == "" or f.get_basename() in String(o.only).split(",")): names.append(f.get_basename())
	for n in names:
		var d := GLTFDocument.new()
		var st := GLTFState.new()
		if d.append_from_file(String(o.in).path_join(n + ".glb"), st) != OK:
			push_error("cannot read " + n)
			continue
		var node := d.generate_scene(st) as Node3D
		if FACE.has(n):
			vp.add_child(node)
			node.rotation_degrees.y = FACE[n][2]
			if n != "nups": Look.people(node)
			sun.light_energy = 0.84 if n == "nups" else 1.75          # the paint of the people is made for the sun of the key art
			e.ambient_light_energy = 0.62 if n == "nups" else 0.80
			var ap := node.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if ap:
				ap.play("idle")
				ap.seek(0.4, true)
				ap.pause()
			cam.position = Vector3(0, FACE[n][0], 10)
			cam.size = FACE[n][1]
			for i in 4: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			vp.get_texture().get_image().save_png(String(o.out).path_join("face_" + n + ".png"))
			node.queue_free()
			await get_tree().process_frame
			continue
		var p: Dictionary = POSE.get(n, LOOSE)
		var turn := Basis(Vector3.BACK, deg_to_rad(p.roll)) * Basis(Vector3.RIGHT, deg_to_rad(p.pitch)) * Basis(Vector3.UP, deg_to_rad(p.yaw))
		node.transform = Transform3D(turn, Vector3.ZERO)
		vp.add_child(node)
		var lo := Vector2(1e9, 1e9)
		var hi := Vector2(-1e9, -1e9)
		for mi in node.find_children("*", "MeshInstance3D", true, false):
			for k in mi.mesh.get_surface_count():
				for v in mi.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]:
					var q: Vector3 = mi.global_transform * v
					lo = lo.min(Vector2(q.x, q.y))
					hi = hi.max(Vector2(q.x, q.y))
		var c := (lo + hi) / 2
		cam.position = Vector3(c.x, c.y, 10)
		cam.size = maxf(hi.x - lo.x, hi.y - lo.y) * 1.06
		for i in 3: await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png(String(o.out).path_join(n + ".png"))
		node.free()
	print("icons ", names.size())
	get_tree().quit()
