extends Node3D
# Gallery: the finished plants beside each other under the game camera, with their names
const ROWS := [["oak", "oak_low", "oak_smith", "oak_front", "birch"], ["pine", "pine_back", "pine_left", "pine_tall", "pine_leina", "pine_front", "pine_right"], ["edge_bush", "edge_shrub", "edge_glade", "edge_mound", "edge_sapling", "edge_tuft", "mound_a", "mound_b", "mound_dark"], ["mound_lime", "bush_left", "bush_soft", "bush_foot", "bush_buds", "bush_birch", "daisies", "edge_flowers", "edge_rock"], ["posies", "flower_mound", "berry_bush", "understory_us001", "stone_a", "stone_b", "stone_c", "stump", "boulder"]]
const STEP := [3.0, 2.1, 1.7, 1.7, 1.7]
var n := 0
var out := ""
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.substr(6)
	var Look = load("res://look.gd")
	var we := WorldEnvironment.new()
	we.environment = Look.environment({})
	add_child(we)
	add_child(Look.sun({"shadow_far": 40.0}))
	add_child(Look.tree_sun({"shadow_far": 40.0}))
	add_child(Look.fill({}))
	add_child(Look.trunk({}))
	var mi := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(60, 60)
	mi.mesh = p
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("7c8a3c")
	m.roughness = 1.0
	mi.material_override = m
	add_child(mi)
	for r in ROWS.size():
		for i in ROWS[r].size():
			var a: String = ROWS[r][i]
			var q: Node3D = load("res://assets/%s.glb" % a).instantiate()
			q.position = Vector3((i - (ROWS[r].size() - 1) * 0.5) * STEP[r], 0, [-6.0, -1.6, 1.0, 3.2, 5.6][r])
			if r < 2:
				q.basis = Basis(Vector3.RIGHT, -deg_to_rad(21.0))
				Look.tree(q)
			add_child(q)
			for w: MeshInstance3D in q.find_children("*_wood", "MeshInstance3D", true, false): w.layers |= 32
			var l := Label3D.new()
			l.text = a
			l.font_size = 40
			l.pixel_size = 0.005
			l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			l.no_depth_test = true
			l.position = q.position + Vector3(0, 0.1, 0.5)
			add_child(l)
			var names := []
			for c in q.find_children("*", "MeshInstance3D", true, false):
				for s in c.mesh.get_surface_count(): names.append(c.name + ":" + c.mesh.surface_get_material(s).resource_name)
			if r > 1: print(a, " ", names)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 12.5
	cam.rotation_degrees = Vector3(-39.8, 0, 0)
	cam.position = Vector3(0, 0, -1.5) + cam.basis.z * 24.0
	cam.far = 80.0
	add_child(cam)
	cam.current = true
func _process(_d: float) -> void:
	n += 1
	if n == 6:
		get_viewport().get_texture().get_image().save_png(out + "/gallery.png")
		get_tree().quit()
