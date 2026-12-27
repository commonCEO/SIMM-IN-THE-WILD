extends Control
## The green bar of a boss: name, bar, a mark where the next stage begins, and under it the words for a warning. It hangs at the top of the
## window, as the bar of a boss does in Minecraft, so it never covers Simm, a face or a mark. When Simm comes under it, it lets see through.
const Kit := preload("res://ui/kit.gd")

var v := {"on": false, "name": "", "hp": 1.0, "max": 1.0, "marks": [], "words": "", "tired": false, "a": 0.0}
var rect := Rect2()
var quiet := false                        # a banner is on the screen
var hud: Control                         # its places in the window are taken
var _calm := 1.0
var _shown := 1.0                        # the pale end of the bar that follows more slowly
var _bump := 0.0
var _was := 1.0
var _thin := 1.0
var words := Rect2()                     # the place of the warning in words
var _t := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(dt: float) -> void:
	_t += dt
	v.a = move_toward(v.a, 1.0 if v.on else 0.0, dt * 3.0)
	_calm = move_toward(_calm, 0.0 if quiet else 1.0, dt * 5.0)
	var p: float = v.hp / maxf(1.0, v.max)
	if p < _was - 0.0001: _bump = 1.0
	_was = p
	_bump = move_toward(_bump, 0.0, dt * 5.0)
	var simm: Rect2 = hud.v.heads.get("simm", Rect2()) if hud != null else Rect2()
	_thin = move_toward(_thin, 0.35 if simm.has_area() and (rect.intersects(simm) or words.intersects(simm)) else 1.0, dt * 4.0)
	_shown = p if p > _shown else move_toward(_shown, p, dt * 0.35)
	queue_redraw()


func _draw() -> void:
	rect = Rect2()
	words = Rect2()
	if v.a * _calm <= 0.0: return
	var k := minf(size.x / 2048.0, size.y / 1270.0)
	var a: float = v.a * _calm * _thin
	var s := Vector2(560, 104) * k
	var r := Rect2(Vector2(size.x / 2 - s.x / 2, 20 * k), s)
	for id in ["hearts", "goal", "sky"]:
		var o: Rect2 = hud.rects.get(id, Rect2()) if hud != null else Rect2()
		if o.has_area() and r.intersects(o): r.position.y = o.end.y + 12 * k
	rect = r
	if v.words != "":
		var w := Kit.width(v.words, 40 * k, 700) + 56 * k
		words = Rect2(Vector2(size.x / 2 - w / 2, r.end.y + 10 * k), Vector2(w, 66 * k))
		var goal: Rect2 = hud.rects.get("goal", Rect2()) if hud != null else Rect2()
		if goal.has_area() and words.intersects(goal.grow(8 * k)): words.position.x = goal.end.x + 12 * k      # long words in a small window: to the right
		draw_style_box(Kit.box(Color(Kit.INK_DEEP, 0.92 * a), Color(Color("ffb35a"), a), 3.5 * k, 33 * k, 10 * k, Color(0, 0, 0, 0.3 * a)), words)
		Kit.write(self, v.words, words.get_center(), 40 * k, Color(Kit.TEXT, a), 1, 700)
	draw_style_box(Kit.box(Color(Kit.INK_DEEP, 0.90 * a), Color(Kit.CREAM, a), 3.5 * k, 30 * k, 12 * k, Color(0, 0, 0, 0.3 * a)), r)
	Kit.write(self, v.name, Vector2(r.get_center().x, r.position.y + 30 * k), 38 * k, Color(Kit.TEXT, a), 1, 700)
	var b := Rect2(r.position + Vector2(24, 56) * k, Vector2(s.x - 48 * k, 30 * k))
	b = b.grow(2.5 * k * _bump)
	draw_style_box(Kit.box(Color(Color("25332a"), a), Color(Color("0c1712"), a), 2.0 * k, 15 * k), b)
	var p: float = clampf(v.hp / maxf(1.0, v.max), 0.0, 1.0)
	if _shown > p + 0.002: _part(b, _shown, Color(Color("fff2c4"), a), k)
	if p > 0.0:
		var c := Kit.GOOD.lerp(Color("d8ff8a"), 0.5 * _bump + (0.18 + 0.18 * sin(_t * 6.0) if v.tired else 0.0))
		_part(b, p, Color(c, a), k)
		draw_style_box(Kit.box(Color(1, 1, 1, 0.22 * a), Color(0, 0, 0, 0), 0, 5 * k), Rect2(b.position + Vector2(9, 5) * k, Vector2(maxf(0.0, b.size.x * p - 18 * k), 7 * k)))
	for q in v.marks:
		var x: float = b.position.x + b.size.x * q
		draw_line(Vector2(x, b.position.y - 5 * k), Vector2(x, b.end.y + 5 * k), Color(Kit.CREAM, a), 5 * k, true)


func _part(b: Rect2, p: float, c: Color, k: float) -> void:
	draw_style_box(Kit.box(c, Color(0, 0, 0, 0), 0, 13 * k), Rect2(b.position + Vector2(2, 2) * k, Vector2(maxf(26 * k, (b.size.x - 4 * k) * p), b.size.y - 4 * k)))
