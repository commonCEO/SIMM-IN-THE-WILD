extends Control
## The pause sheet of the demo: go on, calm fight, language, sound. Pad, keys and mouse.
const Kit := preload("res://ui/kit.gd")

signal chosen(id: String)

var rows: Array = []                     # {id, text, value, sub}
var title := ""
var pad := false
var at := 0
var _rects: Array = []


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false


func open() -> void:
	at = 0
	visible = true
	queue_redraw()


func move(d: int) -> void:
	at = posmod(at + d, rows.size())
	queue_redraw()


func press() -> void:
	chosen.emit(rows[at].id)


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouse:
		for i in _rects.size():
			if (_rects[i] as Rect2).has_point(ev.position):
				if at != i:
					at = i
					queue_redraw()
				if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT: press()


func _draw() -> void:
	var k := minf(size.x / 2048.0, size.y / 1270.0)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.05, 0.04, 0.55))
	var s := Vector2(860, 210 + 132 * rows.size()) * k
	var r := Rect2(size / 2 - s / 2, s)
	draw_style_box(Kit.box(Kit.INK_DEEP, Kit.CREAM, 5 * k, 44 * k, 18 * k), r)
	Kit.write(self, title, Vector2(r.get_center().x, r.position.y + 76 * k), 72 * k, Kit.CREAM, 1, 700)
	_rects = []
	for i in rows.size():
		var q := Rect2(r.position + Vector2(50, 150 + 132 * i) * k, Vector2(s.x - 100 * k, 112 * k))
		_rects.append(q)
		var on := i == at
		draw_style_box(Kit.box(Kit.SLOT_ON if on else Kit.SLOT, Kit.CREAM if on else Kit.LINE_DIM, (5.0 if on else 2.0) * k, 26 * k), q)
		var sub: String = rows[i].get("sub", "")
		Kit.write(self, rows[i].text, q.position + Vector2(36, 38 if sub != "" else 56) * k, 46 * k, Kit.TEXT, 0, 700)
		if sub != "": Kit.write(self, sub, q.position + Vector2(36, 82) * k, 34 * k, Kit.TEXT_DIM, 0, 600)
		var value: String = rows[i].get("value", "")
		if value != "": Kit.write(self, value, Vector2(q.end.x - 36 * k - Kit.width(value, 44 * k, 700), q.position.y + 56 * k), 44 * k, Kit.GOOD, 0, 700)
		if on: Kit.glyph(self, "a", Vector2(q.end.x + 12 * k, q.get_center().y), 58 * k, pad)
