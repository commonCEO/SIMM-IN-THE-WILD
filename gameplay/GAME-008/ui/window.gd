extends Control
# Draws the open window and moves the focus. What is on a page comes from pages.gd, what is allowed comes from camp.gd.
# The scene calls press(), move() and point(); it hears back through the signal did(what, arg).
signal did(what: String, arg: String)
const Kit := preload("res://ui/kit.gd")
const Pages := preload("res://ui/pages.gd")
const MAIN := ["bag", "goals", "skills", "map"]
const WAKE := 0.6         # seconds before a card takes a press: a child who keeps pressing A still sees the card
const START := {"bag": "recipe:", "goals": "quest:", "skills": "skill:gather", "map": "map", "pause": "go_on", "settings": "lang:", "help": "back", "new": "keep", "title": "", "card": "ok", "plant": "crop:carrot", "chest": "inside:"}

var c
var ui := {"page": "", "focus": "", "filter": "now", "scroll": 0, "say": {}, "places": [], "pad": false, "marks": [], "card": {}, "saved": false, "sel": "", "chest": -1}
var list: Array = []
var memory := {}
var stack: Array = []
var t := 0.0
var pulse := 0.0
var asleep := 0.0
var map_picture: Texture2D


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func is_open() -> bool:
	return ui.page != ""


# ---------------------------------------------------------------- opening and closing
func show_page(page: String, focus := "", back_again := false) -> void:
	# A main page opens where it was left. A page that is returned to stands on the button that led away from it.
	if ui.page != "": memory[ui.page] = ui.focus
	ui.page = page
	ui.say = {}
	ui.scroll = 0
	ui.focus = focus if focus != "" else memory.get(page, "") if back_again or (page in MAIN and page != "bag") else ""
	rebuild()


func open_bag(goal: String) -> void:
	# The bag opens on the goal's recipe when it is known; a player does not have to search for it.
	# The goals page starts on the step that is next, also when another step was looked at the day before.
	memory.erase("goals")
	ui.filter = "now"
	show_page("bag", "recipe:" + goal if c.by_id.has(goal) else "")


func open_chest(i: int) -> void:
	# into an empty chest things can only be put, so the focus starts in the bag
	ui.chest = i
	var st: Array = c.stacks()
	show_page("chest", "mine:%s#0" % st[0].id if c.chest_stacks(i).is_empty() and st.size() else "")


func open_card(d: Dictionary) -> void:
	ui.card = d
	show_page("card")
	asleep = WAKE


func step(d: float) -> void:
	asleep = maxf(0.0, asleep - d)


func close() -> void:
	if ui.page != "": memory[ui.page] = ui.focus
	ui.page = ""
	asleep = 0.0
	stack.clear()
	list = []
	queue_redraw()


func rebuild() -> void:
	list = Pages.new(c, ui).build()
	var ids := areas().map(func(a): return a.id)
	if not ids.has(ui.focus):
		var want: String = START.get(ui.page, "")
		var pick := ""
		if ui.page == "bag" and ui.focus.begins_with("item:"):
			for i in ids:
				if i.begins_with("item:"): pick = i
		if ui.page == "settings": pick = "lang:" + c.lang
		if ui.page == "goals": pick = "quest:%d" % Pages.quests_done(c).find(false)
		if pick == "":
			for i in ids:
				if want == "" or i.begins_with(want):
					pick = i
					break
		if pick == "" and ids.size(): pick = ids[0]
		ui.focus = pick
		list = Pages.new(c, ui).build()
	queue_redraw()


func areas() -> Array:
	return list.filter(func(e): return e.k == "area")


# ---------------------------------------------------------------- moving the focus
func move(d: Vector2) -> bool:
	if ui.page == "": return false
	if ui.focus.begins_with("recipe:") and d.x == 0 and _row(int(d.y)): return true
	var from := Rect2()
	for a in areas():
		if a.id == ui.focus: from = a.r
	var best := ""
	var score := INF
	for a in areas():
		if a.id == ui.focus: continue
		var v: Vector2 = a.r.get_center() - from.get_center()
		var along := v.dot(d)
		if along < 4.0: continue
		if ui.page == "settings" and d.x != 0 and absf(v.y) > 60.0: continue      # left and right choose in one row and never jump to another
		# distance between the edges sideways: things in the same row or column win
		var side := 0.0
		if d.x != 0: side = maxf(0.0, maxf(a.r.position.y - from.end.y, from.position.y - a.r.end.y) + 8) + absf(v.y) * 0.25
		else: side = maxf(0.0, maxf(a.r.position.x - from.end.x, from.position.x - a.r.end.x) + 8) + absf(v.x) * 0.25
		var k := along + side * 3.0
		if k < score:
			score = k
			best = a.id
	if best == "": return false
	_focus(best)
	return true


func _row(dy: int) -> bool:
	var all: Array = c.book(ui.filter, ui.places).map(func(e): return e.id)
	var i := all.find(ui.focus.substr(7))
	var j := i + dy * 5
	if j < 0: return false
	if j >= all.size():
		if i / 5 == (all.size() - 1) / 5: return false
		j = all.size() - 1
	var row := j / 5
	ui.scroll = clampi(ui.scroll, row - 4, row)
	_focus("recipe:" + all[j])
	return true


func _focus(id: String) -> void:
	if ui.focus == id: return
	ui.focus = id
	ui.say = {}
	if id.begins_with("recipe:"): ui.sel = id.substr(7)
	if id.begins_with("item:"): c.s.new.erase(id.substr(5).split("#")[0])
	pulse = 1.0
	rebuild()
	did.emit("moved", id)


# ---------------------------------------------------------------- buttons
func press(b: String) -> void:
	if asleep > 0.0: return
	match b:
		"a": use(ui.focus)
		"x":
			if ui.page == "chest": _put_same()
		"b": back()
		"lb", "rb":
			if ui.page in MAIN: use("tab:" + MAIN[posmod(MAIN.find(ui.page) + (1 if b == "rb" else -1), 4)])
		"lt", "rt":
			if ui.page == "bag":
				var ids := Pages.FILTERS.map(func(f): return f[0])
				_filter(ids[posmod(ids.find(ui.filter) + (1 if b == "rt" else -1), ids.size())])
		"view":
			if ui.page in MAIN: back()
		"menu":
			if ui.page != "title" and ui.page != "card": back()


func back() -> void:
	match ui.page:
		"title": pass
		"card": use("ok")
		"new", "settings", "help": show_page(stack.pop_back() if stack.size() else "pause", "", true)
		_:
			close()
			did.emit("closed", "")


func _filter(id: String) -> void:
	var stay: bool = ui.focus.begins_with("filter:")
	ui.filter = id
	ui.scroll = 0
	ui.say = {}
	ui.focus = "filter:" + id if stay else ""
	rebuild()


func use(id: String) -> void:
	var p := id.split(":")
	match p[0]:
		"tab":
			show_page(p[1])
			did.emit("moved", id)
		"key": press(p[1])
		"filter": _filter(p[1])
		"do":
			if ui.focus.begins_with("recipe:") or ui.focus.begins_with("item:") or ui.focus.begins_with("skill:"): use(ui.focus)
			elif ui.page == "bag" and ui.sel != "": use("recipe:" + ui.sel)
			elif ui.page == "skills": use("skill:gather")
		"recipe": _make(p[1])
		"item": _eat(p[1].split("#")[0])
		"inside", "mine": _move_stack(id)
		"skill":
			if c.learn(p[1]):
				did.emit("learned", p[1])
				rebuild()
			else: did.emit("no", "")
		"help", "settings":
			stack.append(ui.page)
			show_page(p[0])
		"new_game":
			stack.append(ui.page)
			show_page("new")
		"keep": back()
		"lang":
			c.lang = p[1]
			rebuild()
			did.emit("option", "lang")
		"size":
			c.options.size = int(p[1])
			rebuild()
			did.emit("option", "size")
		"auto":
			c.options.auto_tool = p[1] == "1"
			rebuild()
			did.emit("option", "auto")
		"sound":
			c.options.sound = p[1] == "1"
			rebuild()
			did.emit("option", "sound")
		"calm":
			c.options.calm = p[1] == "1"
			rebuild()
			did.emit("option", "calm")
		"back": back()
		"crop":
			close()
			did.emit("plant", p[1])
		"go_on", "play", "ok", "stop":
			close()
			did.emit(p[0], "")
		"start_over":
			close()
			did.emit("start_over", "")


func _make(id: String) -> void:
	var st: Dictionary = c.status(id, ui.places)
	ui.sel = id
	if st.act == "build":
		close()
		did.emit("build", id)
		return
	if st.act == "none":
		# the reason is on the button already; say it once more where the eyes are
		var p: String = Pages.PLACE_PIC.get(st.why, st.get("step", ""))
		if st.why == "missing": p = st.lack[0].pic
		ui.say = {"text": c.say("b_" + st.why), "pic": p, "good": st.why == "have"}
		rebuild()
		did.emit("no", id)
		return
	var r: Dictionary = c.make(id, ui.places)
	if not r.ok: return
	ui.say = {"text": c.say("made") if r.n == 1 else "+%d" % r.n, "pic": r.id, "good": true}
	rebuild()
	did.emit("made", r.id)
	if r.level_up: did.emit("level", "")


func _move_stack(id: String) -> void:
	# The whole stack goes to the other side. The focus stays on this side, so a row can be emptied by pressing A again and again.
	var side := id.split(":")[0]
	var item := id.split(":")[1].split("#")[0]
	var slot := int(id.split("#")[1])
	var from: Array = c.stacks() if side == "mine" else c.chest_stacks(ui.chest)
	if slot >= from.size(): return
	var n: int = c.store(ui.chest, item, from[slot].n) if side == "mine" else c.fetch(ui.chest, item, from[slot].n)
	if n == 0:
		ui.say = {"text": c.say("b_chest_full" if side == "mine" else "b_full"), "pic": "chest" if side == "mine" else "bag", "good": false}
		rebuild()
		did.emit("no", "")
		return
	ui.say = {}
	_stay(side, slot)
	did.emit("moved_stack", item)


func _stay(side: String, slot: int) -> void:
	var st: Array = c.stacks() if side == "mine" else c.chest_stacks(ui.chest)
	ui.focus = "%s:%s#%d" % [side, st[mini(slot, st.size() - 1)].id, mini(slot, st.size() - 1)] if st.size() else side + ":#0"
	rebuild()


func _put_same() -> void:
	var n: int = c.store_same(ui.chest)
	ui.say = {"text": "+%d" % n, "pic": "chest", "good": true} if n else {}
	var p: PackedStringArray = (ui.focus as String).split(":")
	if p.size() > 1: _stay(p[0], int(p[1].split("#")[1]))
	else: rebuild()
	did.emit("moved_stack" if n else "no", "")


func _eat(id: String) -> void:
	if not c.data.foods.has(id): return
	var r: Dictionary = c.eat(id)
	ui.say = {"text": c.say("eat") + "!", "pic": id, "good": true} if r.ok else {"text": c.say(r.why), "good": false}
	rebuild()
	did.emit("ate" if r.ok else "no", id)


# ---------------------------------------------------------------- mouse
func u() -> float:
	return minf(size.x / 2048.0, size.y / 1270.0)


func offset() -> Vector2:
	return (size - Vector2(2048, 1270) * u()) / 2


func point(at: Vector2) -> String:
	# The mouse is over something: the focus goes there. Returns the id.
	var q := (at - offset()) / u()
	for a in areas():
		if a.r.has_point(q):
			_focus(a.id)
			return a.id
	return ""


func click(at: Vector2) -> bool:
	if asleep > 0.0: return false
	var q := (at - offset()) / u()
	for e in list:
		if e.k == "click" and e.r.has_point(q):
			use(e.id)
			return true
	for a in areas():
		if a.r.has_point(q):
			var same: bool = ui.focus == a.id
			_focus(a.id)
			# a recipe is only chosen by the first click; the large button or a second click makes it
			if not (a.id.begins_with("recipe:") or a.id.begins_with("item:") or a.id.begins_with("skill:")) or (same and ui.get("clicked", "") == a.id): use(a.id)
			ui.clicked = a.id
			return true
	return false


# ---------------------------------------------------------------- drawing
func _process(d: float) -> void:
	t += d
	pulse = maxf(0.0, pulse - d * 5.0)
	if ui.page != "": queue_redraw()


func _draw() -> void:
	if ui.page == "": return
	var k := u()
	var off := offset()
	var shade: float = {"title": 0.10, "card": 0.45}.get(ui.page, 0.55)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.05, 0.03, shade))
	for e in list:
		match e.k:
			"box": draw_style_box(Kit.box(e.fill, e.line, e.w * k, e.rad * k, e.glow * k, Color(0, 0, 0, 0.35)), Rect2(off + e.r.position * k, e.r.size * k))
			"text": Kit.write(self, e.t, off + e.at * k, e.s * k, e.c, e.a, e.w)
			"count": Kit.write(self, e.t, off + e.at * k, e.s * k, Color.WHITE, 2, 800, false, 9 * k)
			"pic": Kit.draw_pic(self, e.id, off + e.at * k, e.s * k, e.tint)
			"glyph": Kit.glyph(self, e.g, off + e.at * k, e.h * k, ui.pad)
			"sign": Kit.mark(self, e.sign, off + e.at * k, e.s * k, e.c, t)
			"flower": Kit.flower(self, off + e.at * k, e.s * k, e.n)
			"disc":
				var r: float = e.s * k
				var on: bool = e.get("on", false)
				if e.get("ring", false): draw_circle(off + e.at * k, r * (1.10 + 0.03 * sin(t * 4)), Color(Kit.CREAM, 0.30), true, -1, true)
				draw_circle(off + e.at * k, r, Kit.GOOD if on else Kit.CREAM if e.get("ring", false) else Kit.LINE_DIM, true, -1, true)
				draw_circle(off + e.at * k, r - 4 * k, Color("33481f") if on else Color("2b3d2c"), true, -1, true)
			"bar":
				var r := Rect2(off + e.r.position * k, e.r.size * k)
				draw_style_box(Kit.box(Color("0d1711"), Color(0, 0, 0, 0), 0, r.size.y / 2), r)
				if e.p > 0.03: draw_style_box(Kit.box(e.c, Color(0, 0, 0, 0), 0, r.size.y / 2), Rect2(r.position, Vector2(maxf(r.size.x * e.p, r.size.y), r.size.y)))
			"line": draw_line(off + e.a * k, off + e.b * k, e.c, 6 * k, true)
			"path":
				for i in 71:
					var q: Vector2 = e.from.lerp(e.to, i / 70.0)
					draw_circle(off + q * k, 5 * k, Kit.GOOD if i / 70.0 <= e.p else Kit.LINE_DIM, true, -1, true)
			"rays":
				for i in 12:
					var a := i * TAU / 12 + t * 0.25
					var q: Vector2 = off + e.at * k
					draw_colored_polygon(PackedVector2Array([q, q + Vector2.RIGHT.rotated(a - 0.11) * e.s * k, q + Vector2.RIGHT.rotated(a + 0.11) * e.s * k]), Color(1.0, 0.86, 0.45, 0.16))
			"logo":
				var h: float = e.s * k
				Kit.write(self, "SIMM", off + e.at * k + Vector2(0, h * 0.032), h, Color(0.05, 0.10, 0.06, 0.55), 1, 800, false, h * 0.104)
				Kit.write(self, "SIMM", off + e.at * k, h, Color("ffe9b0"), 1, 800, false, h * 0.056)
				Kit.draw_pic(self, "leaf", off + e.at * k + Vector2(1.408, -0.336) * h, h * 0.52)
			"veil":
				# the left side of the picture gets darker, so that the buttons stand out from the leaves
				var x: float = off.x + e.to * k
				var a := Color(0.03, 0.08, 0.05, 0.62)
				draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(x, 0), Vector2(x, size.y), Vector2(0, size.y)]), PackedColorArray([a, Color(a, 0.0), Color(a, 0.0), a]))
			"map": _map(Rect2(off + e.r.position * k, e.r.size * k), k)
	for a in areas():
		if a.id != ui.focus or asleep > WAKE / 2: continue
		var grow := (7.0 + 5.0 * pulse + 1.5 * sin(t * 5.0)) * k
		var r := Rect2(off + a.r.position * k, a.r.size * k).grow(grow)
		draw_style_box(Kit.box(Color(0, 0, 0, 0), Color(0.03, 0.07, 0.04, 0.8), 11 * k, a.rad * k + grow), r.grow(2.5 * k))
		draw_style_box(Kit.box(Color(0, 0, 0, 0), Color("fff0b8"), 6 * k, a.rad * k + grow), r)
	if asleep > 0.0:
		# the buttons of a card come into view when they start to work
		var r := Rect2()
		for e in areas(): r = e.r if r.size == Vector2.ZERO else r.merge(e.r)
		draw_rect(Rect2(off + r.position * k, r.size * k).grow(20 * k), Color(Pages.BACK, clampf(asleep / WAKE * 2.0, 0.0, 1.0)))


func _map(r: Rect2, k: float) -> void:
	draw_style_box(Kit.box(Color("2b3d2c"), Kit.CREAM, 4 * k, 30 * k), r)
	var q := r.grow(-14 * k)
	if map_picture == null and ResourceLoader.exists("res://ui/map_camp.jpg"): map_picture = load("res://ui/map_camp.jpg")
	if map_picture: draw_texture_rect(map_picture, q, false)
	for m in ui.marks:
		var at: Vector2 = q.position + (m.at as Vector2) * q.size
		var big: float = 46.0 if m.get("you", false) else 38.0
		if m.get("goal", false): draw_arc(at, (big + 12 + 4 * sin(t * 5)) * k, 0, TAU, 40, Color("fff0b8"), 6 * k, true)
		draw_circle(at, big * k, Color("16231b"), true, -1, true)
		draw_circle(at, (big - 4) * k, Kit.CREAM if m.get("you", false) else Color("3b513c"), true, -1, true)
		Kit.draw_pic(self, m.pic, at, big * 1.7 * k)
