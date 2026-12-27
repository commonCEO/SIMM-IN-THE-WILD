extends "res://clearing.gd"
# Draws ui/map_camp.jpg, the picture of the map page: the clearing from straight above, without people and without the lean of
# the painting. The rectangle is the one that main.gd uses for the marks: MAP. User args: --shot=file --wait=frames
const MAP := Rect2(-4.95, -5.75, 10.70, 7.60)


func _ready() -> void:
	P["hud"] = 0.0
	plain = true
	super()


func _camera(_c: Dictionary) -> void:
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = MAP.size.y
	cam.position = Vector3(MAP.get_center().x, 12.0, MAP.get_center().y)
	cam.rotation_degrees = Vector3(-90, 0, 0)
	cam.near = 0.5
	cam.far = 20.0
	add_child(cam)
	cam.current = true


func _place(it: Dictionary) -> void:
	if it.has("anim"): return
	var flat := it.duplicate()
	flat["lean"] = 0.0
	flat["squash"] = [1.0, 1.0, 1.0]
	flat.erase("light")                  # the soft light of the plants was measured for the slanted camera
	super(flat)


func _shade(_s: Array, _sun: DirectionalLight3D) -> void:
	pass                                 # no shade of trees outside the picture
