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
const KEYS := {"a": "E", "b": "Esc", "x": "Q", "y": "B", "lb": "1", "rb": "6", "view": "I", "menu": "Esc", "rt": "", "ls": "WASD"}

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
	return size if w <= room else maxf(size * room / w, size * 0.7)


static func write(ci: CanvasItem, text: String, at: Vector2, size: float, color := TEXT, align := 0, weight := 600, serif := false, outline := 0.0) -> float:
	# align: 0 left, 1 centre, 2 right. at.y is the middle of the capital letters.
	var f := font(weight, serif)
	var n := int(roundf(size))
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, n).x
	var p := Vector2(at.x - [0.0, w / 2, w][align], at.y + size * (0.34 if serif else 0.35))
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
static func glyph_width(kind: String, h: float, pad: bool) -> float:
	if pad and (PAD_COLOR.has(kind) or kind in ["ls", "view", "menu"]): return h
	if pad: return h * 1.45
	if kind == "rt": return h * 0.72
	var t: String = KEYS.get(kind, kind)
	return maxf(h, width(t, h * 0.56, 700) + h * 0.55)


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
		write(ci, kind.to_upper(), c + d - Vector2(0, h * 0.02), h * 0.62, Color.WHITE, 1, 800)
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
		write(ci, kind.to_upper(), c, h * 0.5, CREAM, 1, 800)
	elif kind == "rt":
		var r := Rect2(left + Vector2(0, -h * 0.5), Vector2(w, h))
		ci.draw_style_box(box(Color("f2ead2"), Color("56604f"), h * 0.04, h * 0.32), r)
		ci.draw_style_box(box(Color("f0a63a"), Color("56604f"), h * 0.04, h * 0.1), Rect2(r.position + Vector2(w * 0.08, h * 0.05), Vector2(w * 0.42, h * 0.40)))
		ci.draw_line(r.position + Vector2(w * 0.5, h * 0.05), r.position + Vector2(w * 0.5, h * 0.45), Color("56604f"), h * 0.04)
	else:
		var r := Rect2(left + Vector2(0, -h * 0.5), Vector2(w, h))
		ci.draw_style_box(box(Color("8f8a72"), Color(0, 0, 0, 0), 0, h * 0.2), Rect2(r.position + Vector2(0, h * 0.06), r.size))
		ci.draw_style_box(box(Color("f7f0da"), Color("cfc6a4"), h * 0.04, h * 0.2), Rect2(r.position + d, Vector2(w, h * 0.94)))
		write(ci, KEYS.get(kind, kind), c + d - Vector2(0, h * 0.03), h * 0.56, Color("26352c"), 1, 700)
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
