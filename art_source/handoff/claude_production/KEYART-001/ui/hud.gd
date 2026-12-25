extends Control
# What the player sees while walking: hearts, sun, hotbar as in the painting, plus the few things a new player needs:
# the current goal in pictures, one button prompt at the thing itself, and the bag.
# The scene fills v; this script only draws it. rects tells the scene what the mouse is over.
const Kit := preload("res://ui/kit.gd")

var v := {
	"level": 2, "xp": 1.0, "points": 0, "hearts": 5.0, "max_hearts": 5, "food": 100.0, "food_show": 0.0,
	"sky": "day", "sky_left": 1.0, "tools": [], "tool": 0, "tool_name": "", "tool_show": 0.0, "tool_bump": -1,
	"bag": null, "goal": null, "prompt": null, "rows": [], "flying": [], "pad": false, "numbers": false, "frame": false, "bubble": null, "note": "", "note_show": 0.0,
}
var rects := {}
var scale_ui := 1.0
var t := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func u() -> float:
	return minf(size.x / 2048.0, size.y / 1270.0) * scale_ui


func _process(d: float) -> void:
	t += d
	queue_redraw()


func panel(r: Rect2, radius: float, line: Color, w: float, fill := Kit.INK, glow := 10.0) -> void:
	var k := u()
	draw_style_box(Kit.box(fill, line, w * k, radius * k, glow * k, Color(0.02, 0.05, 0.03, 0.30)), r)


func _draw() -> void:
	rects.clear()
	var k := u()
	if v.frame:
		draw_style_box(Kit.box(Color(0, 0, 0, 0), Color("d8c687e6"), 3.0 * k, 17 * k), Rect2(Vector2.ONE * k, size - Vector2.ONE * 2 * k))
	_level(k)
	_hearts(k)
	_sky(k)
	_hotbar(k)
	if v.goal != null and v.bubble == null: _goal(k)
	if v.bubble != null: _bubble(k)
	elif v.prompt != null: _prompt(k)
	_rows(k)
	_flying(k)


# ---------------------------------------------------------------- top left
func _level(k: float) -> void:
	var r := Rect2(Vector2(20, 17) * k, Vector2(118, 110) * k)
	rects["level"] = r
	panel(r, 13, Kit.CREAM, 4.5)
	if v.xp < 1.0:
		# the growing bar at the foot of the box is the way to the next level
		var b := Rect2(r.position + Vector2(16, 86) * k, Vector2(86, 10) * k)
		draw_style_box(Kit.box(Color("2f3d31"), Color(0, 0, 0, 0), 0, 5 * k), b)
		if v.xp > 0.02: draw_style_box(Kit.box(Kit.GOOD, Color(0, 0, 0, 0), 0, 5 * k), Rect2(b.position, Vector2(maxf(b.size.x * v.xp, 10 * k), b.size.y)))
	Kit.write(self, str(v.level), r.position + Vector2(59, 55 if v.xp >= 1.0 else 44) * k, (75 if v.xp >= 1.0 else 60) * k, Color("f7dba0"), 1, 700, true)
	if v.points > 0:
		var p := r.position + Vector2(112, 8) * k
		var s := 1.0 + 0.10 * sin(t * 5.0)
		draw_circle(p, 24 * k * s, Color("1f3a16"), true, -1, true)
		draw_circle(p, 21 * k * s, Kit.GOOD, true, -1, true)
		Kit.star(self, p, 15 * k * s, Color("fffbe2"))


func _hearts(k: float) -> void:
	var n: int = v.max_hearts
	var r := Rect2(Vector2(171, 36) * k, Vector2(103 + 56 * (n - 1), 84) * k)
	panel(r, 42, Kit.LINE_SOFT, 2.5)
	for i in n:
		var c := r.position + Vector2(50 + 56 * i, 43) * k
		var full := clampf(v.hearts - i, 0, 1)
		var beat := 1.0
		if v.hearts <= 2.0 and i < ceili(v.hearts): beat = 1.0 + 0.09 * maxf(0.0, sin(t * 6.0))
		if full < 1.0: Kit.draw_pic(self, "heart", c, 45 * k, Color(0.12, 0.17, 0.14, 0.95))
		if full >= 1.0: Kit.draw_pic(self, "heart", c, 45 * k * beat, Color(1.0, 0.99, 0.98))
		elif full > 0.0: _part("heart", c, 45 * k * beat, full)
	if v.food_show > 0.01 and v.bubble == null:
		# five drumsticks appear when food matters: under 70 percent, or right after eating
		var a: float = v.food_show
		var q := Rect2(r.position + Vector2(r.size.x + 20 * k, 0), Vector2(327, 84) * k)
		draw_set_transform(Vector2(0, -20 * k * (1 - a)))
		draw_style_box(Kit.box(Color(Kit.INK, Kit.INK.a * a), Color(Kit.LINE_SOFT, Kit.LINE_SOFT.a * a), 2.5 * k, 42 * k), q)
		for i in 5:
			var c := q.position + Vector2(50 + 56 * i, 42) * k
			var full := clampf(v.food / 20.0 - i, 0, 1)
			if full < 1.0: Kit.draw_pic(self, "roast", c, 50 * k, Color(0.13, 0.17, 0.14, a))
			if full >= 0.99: Kit.draw_pic(self, "roast", c, 50 * k, Color(1, 1, 1, a))
			elif full > 0.05: _part("roast", c, 50 * k, full, a)
		draw_set_transform(Vector2.ZERO)


func _part(id: String, c: Vector2, s: float, full: float, a := 1.0) -> void:
	var p := Kit.pic(id)
	var ps := Vector2(p.get_width(), p.get_height())
	draw_texture_rect_region(p, Rect2(c - Vector2(s, s) / 2, Vector2(s * full, s)), Rect2(Vector2.ZERO, Vector2(ps.x * full, ps.y)), Color(1, 1, 1, a))


# ---------------------------------------------------------------- top right
func _sky(k: float) -> void:
	var r := Rect2(Vector2(size.x - 149 * k, 34 * k), Vector2(116, 102) * k)
	rects["sky"] = r
	panel(r, 24, Kit.LINE_SOFT, 2.5)
	var c := r.get_center()
	if v.sky == "night":
		Kit.moon(self, c - Vector2(6, 0) * k, 27 * k, Color("131f19"))
	elif v.sky == "dusk":
		# the sun stands on the horizon and gets lower: go home
		var low: float = 1.0 - v.sky_left
		var y := c.y + (6 + 20 * low) * k
		Kit.sun(self, Vector2(c.x, y), 21 * k, Color("ff8a3c"))
		draw_style_box(Kit.box(Color("14201a"), Color(0, 0, 0, 0), 0, 18 * k), Rect2(Vector2(r.position.x + 5 * k, c.y + 24 * k), Vector2(r.size.x - 10 * k, 22 * k)))
		draw_line(Vector2(r.position.x + 16 * k, c.y + 24 * k), Vector2(r.end.x - 16 * k, c.y + 24 * k), Color("ff8a3c"), 4 * k, true)
	else:
		Kit.sun(self, c + Vector2(0, 1) * k, 22 * k)


# ---------------------------------------------------------------- hotbar
func _hotbar(k: float) -> void:
	var tools: Array = v.tools
	if tools.is_empty(): return
	var n := tools.size()
	var w := (135.0 * n + 25) * k
	var r := Rect2(Vector2(size.x / 2 + (13.5 * k if v.frame else 0.0) - w / 2, size.y - 180 * k), Vector2(w, 136 * k))
	if not v.frame: r.position.y = size.y - 160 * k
	rects["bar"] = r
	panel(r, 36, Kit.LINE_SOFT, 2.5)
	for i in n:
		var q := Rect2(r.position + Vector2(20 + 135 * i, 14) * k, Vector2(121, 108) * k)
		rects["tool%d" % i] = q
		var on: bool = i == v.tool
		var have: bool = tools[i].have
		var dy := 0.0
		if v.tool_bump == i: dy = -absf(sin(t * 7.0)) * 10 * k
		draw_style_box(Kit.box(Kit.SLOT_ON if on else Kit.SLOT, Kit.CREAM if on else Kit.LINE_DIM, (4.5 if on else 2.0) * k, 20 * k), q)
		Kit.draw_pic(self, tools[i].pic, q.get_center() + Vector2(0, dy), (66 if tools[i].pic == "hand" else 78) * k, Color.WHITE if have else Color(0.10, 0.14, 0.12, 0.9))
		if not have: _outline_lock(q.get_center() + Vector2(34, 30) * k, k)
		if v.numbers and not v.pad: Kit.write(self, str(i + 1), q.position + Vector2(18, 20) * k, 31 * k, Kit.CREAM if on else Kit.TEXT_DIM, 1, 700)
	if v.pad and v.numbers:
		var h := 46 * k
		Kit.glyph(self, "lb", Vector2(r.position.x - h * 1.45 - 12 * k, r.get_center().y), h, true)
		Kit.glyph(self, "rb", Vector2(r.end.x + 12 * k, r.get_center().y), h, true)
	if v.tool_show > 0.01 and v.tool_name != "":
		Kit.write(self, v.tool_name, Vector2(r.get_center().x, r.position.y - 30 * k), 40 * k, Color(Kit.TEXT, v.tool_show), 1, 700, false, 9 * k)
	if v.bag != null:
		var b := Rect2(Vector2(r.end.x + (92 if v.pad else 24) * k, r.position.y), Vector2(136, 136) * k)
		rects["bag"] = b
		var bump: float = v.bag.get("bump", 0.0)
		panel(b, 36, Kit.LINE_SOFT, 2.5)
		Kit.draw_pic(self, "bag", b.get_center() - Vector2(0, 9) * k, (88 + 14 * bump) * k)
		var f: float = float(v.bag.used) / v.bag.slots
		var g := Rect2(b.position + Vector2(26, 113) * k, Vector2(84, 9) * k)
		draw_style_box(Kit.box(Color("2f3d31"), Color(0, 0, 0, 0), 0, 4 * k), g)
		if f > 0.01: draw_style_box(Kit.box(Kit.GOOD if f < 0.8 else Kit.NEED, Color(0, 0, 0, 0), 0, 4 * k), Rect2(g.position, Vector2(maxf(g.size.x * f, 9 * k), g.size.y)))
		Kit.glyph(self, "view", Vector2(b.end.x - 30 * k, b.position.y + 4 * k), 42 * k, v.pad)
		if v.bag.get("new", false):
			var p := b.position + Vector2(14, 12) * k
			draw_circle(p, 17 * k * (1.0 + 0.1 * sin(t * 5)), Kit.GOOD, true, -1, true)
			Kit.star(self, p, 11 * k, Color("fffbe2"))


func _outline_lock(c: Vector2, k: float) -> void:
	draw_arc(c - Vector2(0, 6) * k, 7 * k, PI, TAU, 14, Kit.TEXT_DIM, 4 * k, true)
	draw_style_box(Kit.box(Kit.TEXT_DIM, Color(0, 0, 0, 0), 0, 4 * k), Rect2(c + Vector2(-11, -7) * k, Vector2(22, 18) * k))


# ---------------------------------------------------------------- the goal, in pictures
func _goal(k: float) -> void:
	# {pic, text, need: [{pic, have, need}], done: 0..1}
	var g: Dictionary = v.goal
	var x := 20.0
	var need: Array = g.get("need", [])
	var tw := Kit.width(g.text, 38 * k, 700) / k
	var nw := 0.0
	for n in need: nw += 62 + Kit.width("%d/%d" % [mini(n.have, n.need), n.need], 34 * k, 700) / k + 26
	var w := maxf(tw, nw - 26) + 150
	var r := Rect2(Vector2(x, 150) * k, Vector2(w, 124 if need.size() else 104) * k)
	rects["goal"] = r
	panel(r, 28, Kit.LINE_SOFT, 2.5)
	var pc := r.position + Vector2(64, r.size.y / k / 2) * k
	draw_circle(pc, 46 * k, Color("2b3d2c"), true, -1, true)
	Kit.draw_pic(self, g.pic, pc, 78 * k)
	var ty := 36.0 if need.size() else r.size.y / k / 2
	Kit.write(self, g.text, r.position + Vector2(124, ty) * k, 38 * k, Kit.TEXT, 0, 700)
	var cx := 124.0
	for n in need:
		var ok: bool = n.have >= n.need
		Kit.draw_pic(self, n.pic, r.position + Vector2(cx + 24, 86) * k, 50 * k)
		if ok:
			Kit.tick(self, r.position + Vector2(cx + 74, 86) * k, 17 * k)
			cx += 62 + 34 + 26
		else:
			var a := "%d/%d" % [n.have, n.need]
			Kit.write(self, a, r.position + Vector2(cx + 56, 86) * k, 34 * k, Kit.TEXT, 0, 700)
			cx += 62 + Kit.width(a, 34 * k, 700) / k + 26
	if g.get("done", 0.0) > 0.0:
		draw_style_box(Kit.box(Color(Kit.GOOD, 0.35 * g.done), Kit.GOOD, 4 * k, 28 * k), r)
		Kit.tick(self, r.position + Vector2(r.size.x / k - 10, 12) * k, 30 * k * g.done)


# ---------------------------------------------------------------- one prompt, at the thing itself
func _prompt(k: float) -> void:
	# {at: Vector2 on screen, key, text, pic (optional), bad (optional)}
	var p: Dictionary = v.prompt
	var h := 54.0 * k
	var gw := Kit.glyph_width(p.key, h, v.pad) if p.key != "" else 0.0
	var ts := 38 * k
	var tw := Kit.width(p.text, ts, 700)
	var pw := 58 * k if p.get("pic", "") != "" else 0.0
	var w := 18 * k + gw + (14 * k if gw > 0 else 0.0) + pw + tw + 26 * k
	var at: Vector2 = p.at
	var r := Rect2(Vector2(clampf(at.x - w / 2, 12 * k, size.x - w - 12 * k), clampf(at.y - 92 * k, 150 * k, size.y - 330 * k)), Vector2(w, 76 * k))
	var tip := Vector2(clampf(at.x, r.position.x + 40 * k, r.end.x - 40 * k), r.end.y)
	panel(r, 38, Kit.CREAM if p.key != "" else Kit.NEED, 3.0, Kit.INK_DEEP)
	draw_colored_polygon(PackedVector2Array([tip + Vector2(-13, -2) * k, tip + Vector2(13, -2) * k, tip + Vector2(0, 16) * k]), Kit.CREAM if p.key != "" else Kit.NEED)
	draw_colored_polygon(PackedVector2Array([tip + Vector2(-11, -5) * k, tip + Vector2(11, -5) * k, tip + Vector2(0, 10) * k]), Kit.INK_DEEP)
	var x := r.position.x + 18 * k
	var y := r.get_center().y
	if p.key != "":
		x += Kit.glyph(self, p.key, Vector2(x, y), h, v.pad, 0.5 + 0.5 * sin(t * 4.0)) + 14 * k
	if pw > 0:
		Kit.draw_pic(self, p.pic, Vector2(x + 24 * k, y), 54 * k)
		x += pw
	Kit.write(self, p.text, Vector2(x, y), ts, Kit.TEXT, 0, 700)


func _bubble(k: float) -> void:
	# A person talks in pictures: {at, name, text, need: [{pic, have, need}], gives: [{pic, n}], ready}
	var b: Dictionary = v.bubble
	var lines := Kit.wrap(b.text, 38 * k, 620 * k, 600)
	var w := 700.0
	var need: Array = b.get("need", [])
	var gives: Array = b.get("gives", [])
	var h := 92.0 + 48 * lines.size() + (112 if need.size() else 0) + 86
	var at: Vector2 = b.at
	var r := Rect2(Vector2(clampf(at.x - w * k / 2, 12 * k, size.x - (w + 12) * k), clampf(at.y - (h + 30) * k, 14 * k, size.y - (h + 190) * k)), Vector2(w, h) * k)
	rects["bubble"] = r
	draw_style_box(Kit.box(Color("fbf3dcf7"), Color("8a6a3c"), 4 * k, 34 * k, 16 * k, Color(0, 0, 0, 0.35)), r)
	var tip := Vector2(clampf(at.x, r.position.x + 60 * k, r.end.x - 60 * k), r.end.y)
	if at.y > r.end.y:
		draw_colored_polygon(PackedVector2Array([tip + Vector2(-20, -5) * k, tip + Vector2(20, -5) * k, tip + Vector2(0, 26) * k]), Color("8a6a3c"))
		draw_colored_polygon(PackedVector2Array([tip + Vector2(-16, -7) * k, tip + Vector2(16, -7) * k, tip + Vector2(0, 18) * k]), Color("fbf3dc"))
	var dark := Color("33291c")
	Kit.write(self, b.name, r.position + Vector2(40, 46) * k, 40 * k, Color("a2491f"), 0, 800)
	var y := 100.0
	for l in lines:
		Kit.write(self, l, r.position + Vector2(40, y) * k, 38 * k, dark, 0, 600)
		y += 48
	if need.size():
		y += 26
		var x := 40.0
		for n in need:
			draw_style_box(Kit.box(Color("e9dcb8"), Color("b9a26e"), 2.5 * k, 20 * k), Rect2(r.position + Vector2(x, y - 44) * k, Vector2(188, 88) * k))
			Kit.draw_pic(self, n.pic, r.position + Vector2(x + 48, y) * k, 74 * k)
			Kit.write(self, "%d/%d" % [mini(n.have, n.need), n.need], r.position + Vector2(x + 94, y) * k, 38 * k, Color("2f6b1c") if n.have >= n.need else dark, 0, 800)
			x += 204
		Kit._arrow(self, r.position + Vector2(x + 22, y) * k, 0.0, 22 * k, Color("a2491f"))
		x += 62
		for n in gives:
			Kit.draw_pic(self, n.pic, r.position + Vector2(x + 42, y) * k, 78 * k)
			Kit.write(self, "\u00d7%d" % n.n, r.position + Vector2(x + 82, y + 22) * k, 34 * k, dark, 0, 800)
			x += 134
		y += 62
	var gx := r.position.x + 40 * k
	var gy := r.end.y - 48 * k
	for a in b.get("acts", []):
		var on: bool = a.get("on", true)
		var hh := 50 * k
		var gw := Kit.glyph(self, a.key, Vector2(gx, gy), hh, v.pad) if on else 0.0
		Kit.write(self, a.text, Vector2(gx + gw + 12 * k, gy), 36 * k, dark if on else Color("8b7f66"), 0, 700)
		var ww := gw + 12 * k + Kit.width(a.text, 36 * k, 700)
		rects["act_" + a.key] = Rect2(Vector2(gx, gy - hh / 2), Vector2(ww, hh))
		gx += ww + 48 * k


# ---------------------------------------------------------------- what just happened
func _rows(k: float) -> void:
	# {pic, text, a}: newest at the bottom, beside the bag
	if v.bag == null: return
	var b: Rect2 = rects.bag
	var y := b.position.y - 46 * k
	for i in range(v.rows.size() - 1, -1, -1):
		var q: Dictionary = v.rows[i]
		var w := Kit.width(q.text, 36 * k, 700) + (96 if q.pic != "" else 48) * k
		var r := Rect2(Vector2(minf(b.position.x, size.x - w - 14 * k), y - 32 * k), Vector2(w, 64 * k))
		draw_style_box(Kit.box(Color(Kit.INK_DEEP, 0.86 * q.a), Color(Kit.NEED if q.get("bad", false) else Kit.LINE_SOFT, 0.7 * q.a), 2.5 * k, 32 * k), r)
		if q.pic != "": Kit.draw_pic(self, q.pic, r.position + Vector2(38, 32) * k, 50 * k, Color(1, 1, 1, q.a))
		Kit.write(self, q.text, r.position + Vector2(72 if q.pic != "" else 24, 32) * k, 36 * k, Color(Kit.TEXT, q.a), 0, 700)
		y -= 74 * k


func _flying(k: float) -> void:
	# picked up things fly into the bag: {pic, from: Vector2, p: 0..1}
	if v.bag == null: return
	var to: Vector2 = (rects.bag as Rect2).get_center()
	for f in v.flying:
		var p: float = f.p * f.p * (3 - 2 * f.p)
		var at: Vector2 = (f.from as Vector2).lerp(to, p) - Vector2(0, sin(p * PI) * 140 * k)
		Kit.draw_pic(self, f.pic, at, lerpf(92, 56, p) * k)
