extends RefCounted
# Shared look of the interface: colours, letters, panels and button pictures.
# Every size is in the pixels of the 2048 x 1270 painting; the caller multiplies by its own scale u.

const INK := Color("131d14d2")
const INK_DEEP := Color("0c1712f2")
const SLOT := Color("1a281e8c")
const SLOT_ON := Color("4c4826d0")
const CREAM := Color("f3e0a6")
const LINE := Color("eadcaa")
const LINE_DIM := Color("8c9a7e70")
const LINE_SOFT := Color("b9bfa0b0")
const TEXT := Color("fbf3dc")
const TEXT_DIM := Color("c9cdb4")
const CORAL := Color("f4705c")
const GOOD := Color("a7d64a")
const NEED := Color("ffb35c")
const SUN := Color("ffb62e")

const PAD_COLOR := {"a": Color("6fb23c"), "b": Color("d8503f"), "x": Color("3f86d0"), "y": Color("e0ac2b")}
const KEYS := {"a": "E", "b": "Esc", "x": "", "y": "B", "lb": "1", "rb": "6", "view": "I", "menu": "Esc", "rt": "", "lt": "R", "ls": "WASD"}

const PRESS := 92.0           # the smallest place to press, 78 px at 1920 x 1080. The drawing on it may be smaller
const LETTER := 0.65          # height of the letters in a button picture, as a part of the picture: 48 units give 31, the smallest text allowed

static var listen := false     # the tests switch this on and read in `heard` what was written, and how large
static var heard := []
static var _boxes := {}
static var _fonts := {}
static var _pics := {}


static func box(fill: Color, line := Color(0, 0, 0, 0), w := 0.0, r := 0.0, glow := 0.0, glow_color := Color(0, 0, 0, 0.35)) -> StyleBoxFlat:
	var key := [fill, line, roundf(w * 4), roundf(r), roundf(glow), glow_color]
	if not _boxes.has(key):
		var b := StyleBoxFlat.new()
		b.bg_color = fill
		b.border_color = line
		b.border_blend = false
		b.set_border_width_all(int(maxf(roundf(w), 1.0 if w > 0.0 else 0.0)))
		b.set_corner_radius_all(int(r))
		b.corner_detail = 10
		b.anti_aliasing = true
		b.shadow_color = glow_color
		b.shadow_size = int(glow)
		_boxes[key] = b
	return _boxes[key]


static func font(weight := 600, serif := false) -> Font:
	var key := [weight, serif]
	if not _fonts.has(key):
		if serif:
			_fonts[key] = load("res://ui/fonts/level_number.ttf")
		else:
			var f := FontVariation.new()
			f.base_font = load("res://ui/fonts/outfit.ttf")
			f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): weight}
			_fonts[key] = f
	return _fonts[key]


static func pic(id: String) -> Texture2D:
	# Pictures get their own smaller copies here, so they stay clean in small slots whatever the import settings are.
	if not _pics.has(id):
		var path := "res://icons/%s.png" % id
		if not ResourceLoader.exists(path):
			push_warning("no picture for " + id)
			path = "res://icons/hand.png"
		var im := (load(path) as Texture2D).get_image()
		if im.is_compressed(): im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		im.fix_alpha_edges()
		im.generate_mipmaps()
		_pics[id] = ImageTexture.create_from_image(im)
	return _pics[id]


static func has_pic(id: String) -> bool:
	return ResourceLoader.exists("res://icons/%s.png" % id)


static func draw_pic(ci: CanvasItem, id: String, center: Vector2, size: float, tint := Color.WHITE) -> void:
	var t := pic(id)
	var s := Vector2(t.get_width(), t.get_height())
	s *= size / maxf(s.x, s.y)
	ci.draw_texture_rect(t, Rect2(center - s / 2, s), false, tint)


static func width(text: String, size: float, weight := 600, serif := false) -> float:
	return font(weight, serif).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, int(roundf(size))).x


static func fit(text: String, size: float, room: float, weight := 600) -> float:
	# The largest size up to the wanted one at which the text fits; never below 70 percent of it.
	var w := width(text, size, weight)
	return size if w <= room else maxf(floorf(size * room / w), size * 0.7)


static func write(ci: CanvasItem, text: String, at: Vector2, size: float, color := TEXT, align := 0, weight := 600, serif := false, outline := 0.0) -> float:
	# align: 0 left, 1 centre, 2 right. at.y is the middle of the capital letters.
	var f := font(weight, serif)
	var n := int(roundf(size))
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, n).x
	var p := Vector2(at.x - [0.0, w / 2, w][align], at.y + size * (0.34 if serif else 0.35))
	if listen: heard.append([text, size])
	if outline > 0.0: ci.draw_string_outline(f, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, n, int(outline), Color(0.04, 0.08, 0.06, 0.85 * color.a))
	ci.draw_string(f, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, n, color)
	return w


static func wrap(text: String, size: float, room: float, weight := 500) -> PackedStringArray:
	var out := PackedStringArray()
	var line := ""
	for word in text.split(" "):
		var t := word if line == "" else line + " " + word
		if line != "" and width(t, size, weight) > room:
			out.append(line)
			line = word
		else:
			line = t
	if line != "": out.append(line)
	return out


# ---------------------------------------------------------------- pictures of buttons
static func letters(kind: String, pad: bool) -> String:
	# The letters inside a button picture; empty where the picture needs none.
	if pad: return "" if kind in ["ls", "view", "menu"] else kind.to_upper()
	return KEYS.get(kind, kind)


static func glyph_width(kind: String, h: float, pad: bool) -> float:
	if pad and (PAD_COLOR.has(kind) or kind in ["ls", "view", "menu"]): return h
	if pad: return h * 1.45
	if kind == "rt": return h * 0.72
	if kind == "x": return h * 1.7
	return maxf(h, width(letters(kind, pad), h * LETTER, 700) + h * 0.5)


static func glyph(ci: CanvasItem, kind: String, left: Vector2, h: float, pad: bool, press := 0.0) -> float:
	# A controller button or a key cap, drawn from its left middle. Returns its width.
	var w := glyph_width(kind, h, pad)
	var c := left + Vector2(w / 2, 0)
	var d := Vector2(0, h * 0.05 * press)
	if pad and PAD_COLOR.has(kind):
		var col: Color = PAD_COLOR[kind]
		ci.draw_circle(c + Vector2(0, h * 0.05), h * 0.5, Color(0, 0, 0, 0.45), true, -1, true)
		ci.draw_circle(c + d, h * 0.5, col.darkened(0.25), true, -1, true)
		ci.draw_circle(c + d - Vector2(0, h * 0.03), h * 0.44, col, true, -1, true)
		write(ci, letters(kind, pad), c + d - Vector2(0, h * 0.02), h * LETTER, Color.WHITE, 1, 800)
	elif pad and kind == "ls":
		ci.draw_circle(c, h * 0.5, Color("2b3a33"), true, -1, true)
		ci.draw_arc(c, h * 0.47, 0, TAU, 40, LINE_SOFT, h * 0.05, true)
		ci.draw_circle(c, h * 0.27, CREAM, true, -1, true)
		for i in 4: _arrow(ci, c + Vector2.RIGHT.rotated(i * PI / 2) * h * 0.385, i * PI / 2, h * 0.085, CREAM)
	elif pad and kind in ["view", "menu"]:
		ci.draw_circle(c, h * 0.5, Color("2b3a33"), true, -1, true)
		ci.draw_arc(c, h * 0.47, 0, TAU, 40, LINE_SOFT, h * 0.05, true)
		if kind == "menu":
			for i in 3: ci.draw_rect(Rect2(c + Vector2(-h * 0.2, h * (-0.17 + 0.14 * i)), Vector2(h * 0.4, h * 0.07)), CREAM)
		else:
			ci.draw_style_box(box(Color(0, 0, 0, 0), CREAM, h * 0.055, h * 0.05), Rect2(c + Vector2(-0.21, -0.20) * h, Vector2(0.29, 0.29) * h))
			ci.draw_style_box(box(Color("2b3a33"), CREAM, h * 0.055, h * 0.05), Rect2(c + Vector2(-0.07, -0.08) * h, Vector2(0.29, 0.29) * h))
	elif pad:
		ci.draw_style_box(box(Color("2b3a33"), LINE_SOFT, h * 0.05, h * 0.26), Rect2(left - Vector2(0, h * 0.36), Vector2(w, h * 0.72)))
		write(ci, letters(kind, pad), c, h * LETTER, CREAM, 1, 800)
	elif kind == "rt":
		var r := Rect2(left + Vector2(0, -h * 0.5), Vector2(w, h))
		ci.draw_style_box(box(Color("f2ead2"), Color("56604f"), h * 0.04, h * 0.32), r)
		ci.draw_style_box(box(Color("f0a63a"), Color("56604f"), h * 0.04, h * 0.1), Rect2(r.position + Vector2(w * 0.08, h * 0.05), Vector2(w * 0.42, h * 0.40)))
		ci.draw_line(r.position + Vector2(w * 0.5, h * 0.05), r.position + Vector2(w * 0.5, h * 0.45), Color("56604f"), h * 0.04)
	else:
		var r := Rect2(left + Vector2(0, -h * 0.5), Vector2(w, h))
		ci.draw_style_box(box(Color("8f8a72"), Color(0, 0, 0, 0), 0, h * 0.2), Rect2(r.position + Vector2(0, h * 0.06), r.size))
		ci.draw_style_box(box(Color("f7f0da"), Color("cfc6a4"), h * 0.04, h * 0.2), Rect2(r.position + d, Vector2(w, h * 0.94)))
		if kind == "x":                      # the space bar, drawn so that it needs no word
			var y := c.y + d.y
			ci.draw_polyline(PackedVector2Array([Vector2(c.x - h * 0.5, y), Vector2(c.x - h * 0.5, y + h * 0.14), Vector2(c.x + h * 0.5, y + h * 0.14), Vector2(c.x + h * 0.5, y)]), Color("26352c"), h * 0.07, true)
		else: write(ci, letters(kind, pad), c + d - Vector2(0, h * 0.03), h * LETTER, Color("26352c"), 1, 700)
	return w


static func _arrow(ci: CanvasItem, at: Vector2, turn: float, r: float, color: Color) -> void:
	var p := PackedVector2Array()
	for a in [0.0, 2.35, -2.35]: p.append(at + Vector2.RIGHT.rotated(turn + a) * r)
	ci.draw_colored_polygon(p, color)
	p.append(p[0])
	ci.draw_polyline(p, color, 1.0, true)


static func tick(ci: CanvasItem, c: Vector2, r: float, fill := GOOD) -> void:
	ci.draw_circle(c, r, Color("1c3512"), true, -1, true)
	ci.draw_circle(c, r * 0.86, fill, true, -1, true)
	ci.draw_polyline(PackedVector2Array([c + Vector2(-0.42, 0.02) * r, c + Vector2(-0.10, 0.36) * r, c + Vector2(0.46, -0.34) * r]), Color("17300d"), r * 0.26, true)


# ---------------------------------------------------------------- sky
static func sun(ci: CanvasItem, c: Vector2, r: float, color := SUN) -> void:
	# The painted sun: a soft disc with eight short separate rays.
	for i in 8:
		var d := Vector2.UP.rotated(i * TAU / 8)
		var s := d.orthogonal()
		var p := PackedVector2Array([c + d * r * 1.22 + s * r * 0.14, c + d * r * 1.30 + s * r * 0.17, c + d * r * 1.68 + s * r * 0.04, c + d * r * 1.70, c + d * r * 1.68 - s * r * 0.04, c + d * r * 1.30 - s * r * 0.17, c + d * r * 1.22 - s * r * 0.14])
		ci.draw_colored_polygon(p, color)
		p.append(p[0])
		ci.draw_polyline(p, color, maxf(r * 0.06, 1.0), true)
	ci.draw_circle(c, r, color.darkened(0.10), true, -1, true)
	for i in 7:
		var k := i / 6.0
		ci.draw_circle(c + Vector2(-0.12, -0.14) * r * k, r * (0.95 - 0.55 * k), color.darkened(0.08).lerp(Color("ffd873"), k * 0.8), true, -1, true)


static func moon(ci: CanvasItem, c: Vector2, r: float, back: Color) -> void:
	ci.draw_circle(c, r, Color("dfe7ff"), true, -1, true)
	ci.draw_circle(c + Vector2(0.42, -0.24) * r, r * 0.84, back, true, -1, true)
	for s in [Vector2(0.75, -0.75), Vector2(1.15, 0.05), Vector2(0.55, 0.45)]: star(ci, c + s * r, r * 0.17, Color("fff2b8"))


static func star(ci: CanvasItem, c: Vector2, r: float, color: Color) -> void:
	var p := PackedVector2Array()
	for i in 10: p.append(c + Vector2.UP.rotated(i * PI / 5) * r * (1.0 if i % 2 == 0 else 0.46))
	ci.draw_colored_polygon(p, color)


static func flower(ci: CanvasItem, c: Vector2, s: float, petals: float, on_light := false) -> void:
	# Friendship: five petals round a yellow heart of the flower. A half petal is a bud. Not a heart, because hearts are health.
	var r := s * 0.215
	for i in 5:
		var d := Vector2.UP.rotated(i * TAU / 5)
		var full := clampf(petals - i, 0.0, 1.0)
		var p := c + d * s * 0.27
		if full < 1.0:
			ci.draw_circle(p, r * 0.92, Color("cdbd94") if on_light else Color("3d5040"), true, -1, true)
			ci.draw_circle(p, r * 0.70, Color("efe3c2") if on_light else Color("22332a"), true, -1, true)
		if full > 0.0:
			var k := 1.0 if full >= 1.0 else 0.62
			ci.draw_circle(p, r * k * 1.06, Color("a8324e"), true, -1, true)
			ci.draw_circle(p, r * k * 0.90, Color("ff8fa6"), true, -1, true)
			ci.draw_circle(p + d * r * 0.22 * k, r * k * 0.48, Color("ffc3cd"), true, -1, true)
	ci.draw_circle(c, s * 0.155, Color("8a5a12"), true, -1, true)
	ci.draw_circle(c, s * 0.125, Color("ffd45a"), true, -1, true)


# ---------------------------------------------------------------- small drawn signs, so that a button does not depend on reading
static func mark(ci: CanvasItem, kind: String, c: Vector2, s: float, color := CREAM, t := 0.0) -> void:
	var h := s / 2
	match kind:
		"tick": tick(ci, c, h)
		"sun": sun(ci, c, h * 0.56)
		"moon": moon(ci, c, h * 0.7, Color("16231b"))
		"empty": ci.draw_arc(c, h * 0.78, 0, TAU, 32, NEED, h * 0.16, true)
		"news":
			ci.draw_circle(c, h * (1.0 + 0.08 * sin(t * 5)), Color("1f3a16"), true, -1, true)
			ci.draw_circle(c, h * 0.88 * (1.0 + 0.08 * sin(t * 5)), GOOD, true, -1, true)
			star(ci, c, h * 0.62, Color("fffbe2"))
		"star": star(ci, c, h, color)
		"star_empty":
			var p := PackedVector2Array()
			for i in 11: p.append(c + Vector2.UP.rotated(i * PI / 5) * h * (0.94 if i % 2 == 0 else 0.44))
			ci.draw_polyline(p, TEXT_DIM, h * 0.12, true)
		"lock":
			ci.draw_circle(c, h, Color("16231b"), true, -1, true)
			ci.draw_arc(c - Vector2(0, h * 0.18), h * 0.28, PI, TAU, 14, CREAM, h * 0.16, true)
			ci.draw_style_box(box(CREAM, Color(0, 0, 0, 0), 0, h * 0.14), Rect2(c + Vector2(-0.44, -0.16) * h, Vector2(0.88, 0.70) * h))
		"play": ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.52, -0.80) * h, c + Vector2(0.86, 0) * h, c + Vector2(-0.52, 0.80) * h]), color)
		"right", "left", "up", "down":
			var turn: float = {"right": 0.0, "left": PI, "up": -PI / 2, "down": PI / 2}[kind]
			var p := PackedVector2Array()
			for q in [Vector2(-0.8, -0.24), Vector2(0.05, -0.24), Vector2(0.05, -0.70), Vector2(0.9, 0), Vector2(0.05, 0.70), Vector2(0.05, 0.24), Vector2(-0.8, 0.24)]: p.append(c + (q as Vector2).rotated(turn) * h)
			ci.draw_colored_polygon(p, color)
		"question": write(ci, "?", c, s, color, 1, 800)
		"note":
			ci.draw_circle(c, h, NEED, true, -1, true)
			write(ci, "!", c, s * 0.82, Color("3a2408"), 1, 800)
		"gear":
			for i in 8:
				var d := Vector2.RIGHT.rotated(i * PI / 4)
				ci.draw_line(c + d * h * 0.5, c + d * h * 0.96, color, h * 0.34, true)
			ci.draw_arc(c, h * 0.50, 0, TAU, 40, color, h * 0.42, true)
		"sprout":
			ci.draw_polyline(PackedVector2Array([c + Vector2(0, 0.95) * h, c + Vector2(0.02, 0.3) * h, c + Vector2(0, -0.1) * h]), Color("8fbf4a"), h * 0.16, true)
			for m in [-1.0, 1.0]:
				var p := PackedVector2Array()
				for i in 17:
					var a := i / 16.0
					var w := sin(a * PI) * 0.34
					p.append(c + (Vector2(m * a * 0.95, -0.08 - a * 0.62 - w * 0.8)) * h)
				for i in range(16, -1, -1):
					var a := i / 16.0
					var w := sin(a * PI) * 0.34
					p.append(c + (Vector2(m * (a * 0.95), -0.08 - a * 0.62 + w * 0.7)) * h)
				ci.draw_colored_polygon(p, GOOD if m > 0 else Color("8fbf4a"))
		"flag":
			ci.draw_line(c + Vector2(-0.5, -0.9) * h, c + Vector2(-0.5, 0.95) * h, Color("c98a4b"), h * 0.16, true)
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.42, -0.86) * h, c + Vector2(0.82, -0.44) * h, c + Vector2(-0.42, 0.06) * h]), CORAL)
		"map":
			for i in 3:
				var x := -0.86 + i * 0.58
				var up := -0.10 if i % 2 == 0 else 0.10
				ci.draw_colored_polygon(PackedVector2Array([c + Vector2(x, -0.62 - up) * h, c + Vector2(x + 0.58, -0.62 + up) * h, c + Vector2(x + 0.58, 0.66 + up) * h, c + Vector2(x, 0.66 - up) * h]), Color("ecd9a0") if i % 2 == 0 else Color("cdb573"))
			for i in 4: ci.draw_circle(c + Vector2(-0.62 + i * 0.30, 0.30 - i * 0.10) * h, h * 0.07, Color("7a5a2a"), true, -1, true)
			write(ci, "\u00d7", c + Vector2(0.56, -0.16) * h, s * 0.46, Color("c8412e"), 1, 800)
		"speech":
			ci.draw_style_box(box(color, Color(0, 0, 0, 0), 0, h * 0.4), Rect2(c + Vector2(-0.95, -0.78) * h, Vector2(1.9, 1.24) * h))
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.5, 0.40) * h, c + Vector2(0.0, 0.40) * h, c + Vector2(-0.55, 0.92) * h]), color)
			for i in 3: ci.draw_circle(c + Vector2(-0.46 + i * 0.46, -0.16) * h, h * 0.13, Color("2b3f2f"), true, -1, true)
		"size":
			write(ci, "A", c + Vector2(-0.42, 0.22) * h, s * 0.56, color, 1, 800)
			write(ci, "A", c + Vector2(0.36, 0) * h, s * 0.95, color, 1, 800)
		"sound":
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.9, -0.28) * h, c + Vector2(-0.5, -0.28) * h, c + Vector2(0.0, -0.72) * h, c + Vector2(0.0, 0.72) * h, c + Vector2(-0.5, 0.28) * h, c + Vector2(-0.9, 0.28) * h]), color)
			for r in [0.42, 0.78]: ci.draw_arc(c + Vector2(0.06, 0) * h, r * h, -0.8, 0.8, 16, color, h * 0.15, true)


static func contrast(a: Color, b: Color) -> float:
	# WCAG contrast ratio of two solid colours
	var l := func(q: Color) -> float:
		var f := func(v: float) -> float: return v / 12.92 if v <= 0.03928 else pow((v + 0.055) / 1.055, 2.4)
		return 0.2126 * f.call(q.r) + 0.7152 * f.call(q.g) + 0.0722 * f.call(q.b)
	var x: float = l.call(a)
	var y: float = l.call(b)
	return (maxf(x, y) + 0.05) / (minf(x, y) + 0.05)
