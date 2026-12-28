extends RefCounted
# Every window as a plain list of boxes, pictures and words in the units of the 2048 x 1270 painting.
# Nothing is drawn here, so the tests can measure what a child would see: text size, contrast, words, what can be reached.
# At 1920 x 1080 one unit is 0.85 px, so the smallest allowed text (31 units) is 26 px there.
const Kit := preload("res://ui/kit.gd")

const SMALL := 31.0
const BODY := 34.0
const BACK := Color("16231bf5")
const CARD := Color("22332680")
const CARD_BG := Color("1b2a20")          # the colour a card really has on the window, for the contrast test
const TABS := [["bag", "bag"], ["goals", "table"], ["skills", "star"], ["map", "leaf"]]
const FILTERS := [["now", "hand"], ["tools", "pickaxe"], ["food", "stew"], ["home", "bed"], ["light", "torch"], ["all", "chest"]]
const PLACE_PIC := {"bench": "bench", "fire": "fire", "furnace": "furnace", "water": "water"}
const SKILL_PIC := {"combat": "bow", "quickdraw": "bow_arrow", "guardian": "heart", "craft": "table", "mason": "slab", "smelter": "furnace", "gather": "leaf", "logger": "axe", "angler": "rod", "leap": "stairs", "star": "star", "frost": "frostShard", "helper": "berries"}
const QUEST_PIC := ["wood", "pickaxe", "torch", "crystal", "star", "door", "bed", "beacon"]

var c                                   # camp.gd
var ui: Dictionary                      # page, focus, filter, scroll, say, places, pad
var o: Array = []


func _init(camp, state: Dictionary) -> void:
	c = camp
	ui = state


func build() -> Array:
	o = []
	match ui.page:
		"bag", "goals", "skills", "map":
			_frame()
			call("_" + ui.page)
		"pause": _pause()
		"settings": _settings()
		"help": _help()
		"new": _new()
		"plant": _plant()
		"chest": _chest()
		"title": _title()
		"card": _card()
	return o


# ---------------------------------------------------------------- small parts
func box(r: Rect2, fill := CARD, line := Kit.LINE_DIM, w := 2.0, rad := 22.0, glow := 0.0) -> void:
	o.append({"k": "box", "r": r, "fill": fill, "line": line, "w": w, "rad": rad, "glow": glow})


func text(t: String, at: Vector2, size := BODY, color := Kit.TEXT, align := 0, room := 9999.0, weight := 600, bg := CARD_BG) -> void:
	o.append({"k": "text", "t": t, "at": at, "s": Kit.fit(t, size, room, weight), "c": color, "a": align, "room": room, "w": weight, "bg": bg})


func lines(t: String, at: Vector2, size: float, room: float, color := Kit.TEXT, align := 0, step := 0.0, bg := CARD_BG) -> int:
	var n := 0
	for l in Kit.wrap(t, size, room, 600):
		text(l, at + Vector2(0, n * (step if step > 0.0 else size * 1.28)), size, color, align, room, 600, bg)
		n += 1
	return n


func pic(id: String, at: Vector2, size: float, tint := Color.WHITE) -> void:
	o.append({"k": "pic", "id": id, "at": at, "s": size, "tint": tint})


func mark(kind: String, at: Vector2, size: float, color := Kit.CREAM) -> void:
	o.append({"k": "sign", "sign": kind, "at": at, "s": size, "c": color})


func glyph(g: String, at: Vector2, h := 50.0) -> float:
	o.append({"k": "glyph", "g": g, "at": at, "h": h})
	return Kit.glyph_width(g, h, ui.pad)


func area(id: String, r: Rect2, rad := 22.0, act := true) -> void:
	# Something the focus can stand on. act: A does something here
	o.append({"k": "area", "id": id, "r": r, "rad": rad, "act": act})


func click(id: String, r: Rect2) -> void:
	# Only for the mouse; with the controller the same thing has its own button
	o.append({"k": "click", "id": id, "r": r})


func big(id: String, r: Rect2, t: String, on := true, g := "", p := "") -> void:
	# The big button: a picture of the button to press, the word, and a picture of the thing
	var fill := Color("3f7a24") if on else Color("2a352c")
	box(r, fill, Kit.GOOD if on else Kit.LINE_DIM, 4.0 if on else 2.0, 28)
	var size := 44.0 if on else 36.0
	var gw := Kit.glyph_width(g, 56, ui.pad) + 16 if g != "" else 0.0
	var pw := 72.0 if p != "" else 0.0
	var room := r.size.x - 40 - gw - pw
	size = Kit.fit(t, size, room, 700)
	var w := gw + Kit.width(t, size, 700) + pw
	var x := r.get_center().x - w / 2
	var y := r.get_center().y
	if g != "": glyph(g, Vector2(x, y), 56)
	text(t, Vector2(x + gw, y), size, Color.WHITE if on else Color("d5d8c4"), 0, room + 1, 700, fill)
	if p != "": pic(p, Vector2(x + w - 28, y), 66)
	if id != "": click(id, r)


# ---------------------------------------------------------------- the frame with four picture tabs
func _frame() -> void:
	box(Rect2(104, 206, 1840, 944), BACK, Kit.LINE_SOFT, 3.0, 34, 24)
	for i in TABS.size():
		var id: String = TABS[i][0]
		var r := Rect2(403 + i * 314, 62, 300, 118)
		var on: bool = ui.page == id
		box(r, Color("4c4826") if on else Color("16231be8"), Kit.CREAM if on else Kit.LINE_DIM, 5.0 if on else 2.0, 26)
		if id == "goals": mark("flag", r.position + Vector2(58, 59), 70)
		elif id == "map": mark("map", r.position + Vector2(58, 59), 74)
		else: pic(TABS[i][1], r.position + Vector2(58, 59), 78)
		text(c.say("tab_" + id), r.position + Vector2(104, 59), 38, Color("fff4cf") if on else Kit.TEXT, 0, 172, 700, Color("4c4826") if on else Color("16231b"))
		if id == "skills" and c.s.points > 0: mark("news", r.position + Vector2(280, 14), 46)
		click("tab:" + id, r)
		if not ui.pad: text(str(i + 1), r.position + Vector2(26, 26), SMALL, Kit.CREAM, 1, 60, 700, Color("16231b"))
	if ui.pad:
		glyph("lb", Vector2(403 - 90, 121), 52)
		glyph("rb", Vector2(403 + 4 * 314, 121), 52)
	_foot([["b", c.say("close")]])


func _foot(list: Array, x := 1024.0) -> void:
	var w := -40.0
	for f in list: w += Kit.glyph_width(f[0], 48, ui.pad) + 14 + Kit.width(f[1], BODY, 700) + 40
	x -= w / 2
	box(Rect2(x - 30, 1172, w + 60, 74), Color("111b16f0"), Kit.LINE_DIM, 2, 37)
	for f in list:
		var a := x
		x += glyph(f[0], Vector2(x, 1209), 48) + 14
		text(f[1], Vector2(x, 1209), BODY, Kit.TEXT, 0, 600, 700, Color("111b16"))
		x += Kit.width(f[1], BODY, 700) + 40
		click("key:" + f[0], Rect2(a - 10, 1209 - Kit.PRESS / 2, x - a - 20, Kit.PRESS))


# ---------------------------------------------------------------- bag and making in one window
func _bag() -> void:
	var filter: String = ui.filter
	for i in FILTERS.size():
		var r := Rect2(140 + i * 120, 236, 106, 92)
		var on: bool = FILTERS[i][0] == filter
		box(r, Color("4c4826") if on else Kit.SLOT, Kit.CREAM if on else Kit.LINE_DIM, 4.0 if on else 2.0, 20)
		pic(FILTERS[i][1], r.get_center(), 66)
		area("filter:" + FILTERS[i][0], r, 20)
	text(c.say("f_" + filter), Vector2(142, 364), 36, Kit.CREAM, 0, 400, 700)
	var list: Array = c.book(filter, ui.places)
	if filter == "now" and c.hidden_count() > 0:
		mark("question", Vector2(816, 362), 40, Kit.TEXT_DIM)
		text("+%d" % c.hidden_count(), Vector2(786, 364), SMALL, Kit.TEXT_DIM, 2, 200, 700)
	var rows := ceili(list.size() / 5.0)
	var first := clampi(ui.scroll, 0, maxi(0, rows - 5))
	for i in range(first * 5, mini(list.size(), first * 5 + 25)):
		var e: Dictionary = list[i]
		var k := i - first * 5
		var r := Rect2(140 + (k % 5) * 143, 394 + (k / 5) * 143, 130, 130)
		var can: bool = e.act != "none"
		var mine: bool = e.why == "have"
		box(r, Color("33481f") if can else Kit.SLOT, Kit.GOOD if can else Kit.LINE_DIM, 3.5 if can else 2.0, 22)
		pic(e.id, r.get_center() - Vector2(0, 0 if can or mine else 8), 92, Color.WHITE if can or mine else Color(0.62, 0.66, 0.60, 0.80))
		if mine: mark("tick", r.position + Vector2(108, 22), 34)
		elif PLACE_PIC.has(e.why):
			# everything is in the bag, only the place is missing: show the place
			o.append({"k": "disc", "at": r.position + Vector2(100, 100), "s": 30.0})
			pic(PLACE_PIC[e.why], r.position + Vector2(100, 100), 44)
		elif not can:
			# how much of the material is already there
			o.append({"k": "bar", "r": Rect2(r.position + Vector2(20, 108), Vector2(90, 11)), "p": e.part, "c": Kit.NEED})
		if e.id == c.goal_id(): mark("flag", r.position + Vector2(24, 24), 44)
		area("recipe:" + e.id, r)
	if rows > 5:
		if first > 0: mark("up", Vector2(868, 420), 36)
		if first < rows - 5: mark("down", Vector2(868, 1090), 36)
	# the middle: one thing, large
	var f: String = ui.focus
	if f.begins_with("item:"): _item_card(f.substr(5).split("#")[0])
	else:
		var id: String = f.substr(7) if f.begins_with("recipe:") else str(ui.get("sel", ""))
		if id == "" or not list.any(func(e): return e.id == id): id = list[0].id if list.size() else ""
		if id != "": _recipe_card(id)
	# the bag at the right, always in view
	pic("bag", Vector2(1448, 282), 70)
	text(c.say("tab_bag"), Vector2(1496, 284), 38, Kit.TEXT, 0, 240, 700)
	text("%d/%d" % [c.used(), c.s.slots], Vector2(1906, 284), 36, Kit.NEED if c.used() >= c.s.slots else Kit.TEXT_DIM, 2, 160, 700)
	var st: Array = c.stacks()
	var cols := 4 if c.s.slots <= 20 else 5
	var side := 114.0 if cols == 4 else 92.0
	var gap := 12.0 if cols == 4 else 8.0
	for i in c.s.slots:
		var r := Rect2(1414 + (i % cols) * (side + gap), 332 + (i / cols) * (side + gap), side, side)
		box(r, Kit.SLOT, Kit.LINE_DIM, 2, 18)
		if i >= st.size(): continue
		pic(st[i].id, r.get_center() - Vector2(4, 4), side * 0.70)
		if st[i].n > 1: o.append({"k": "count", "t": str(st[i].n), "at": r.end - Vector2(12, 22), "s": 35.0})
		if c.s.new.get(st[i].id, false): mark("news", r.position + Vector2(16, 16), 30)
		area("item:%s#%d" % [st[i].id, i], r, 18, c.data.foods.has(st[i].id))
	if st.is_empty(): text(c.say("empty_bag"), Vector2(1660, 1010), BODY, Kit.TEXT_DIM, 1, 480)


func _hint(y: float, x := 880.0) -> void:
	# the answer appears here, next to the button that was pressed
	var a: Dictionary = ui.get("say", {})
	if a.is_empty(): return
	var good: bool = a.get("good", true)
	var r := Rect2(x, y, 500, 78)
	var fill := Color("33481f") if good else Color("55401c")
	box(r, fill, Kit.GOOD if good else Kit.NEED, 3, 24)
	if good: mark("tick", r.position + Vector2(44, 39), 46)
	else: mark("note", r.position + Vector2(44, 39), 46, Kit.NEED)
	var pw := 70.0 if a.get("pic", "") != "" else 0.0
	text(a.text, r.position + Vector2(82, 39), 36, Color.WHITE, 0, 404 - pw, 700, fill)
	if pw > 0: pic(a.pic, r.position + Vector2(456, 39), 64)


func _chest() -> void:
	# Chest and bag side by side, as in Minecraft. One press sends the whole stack to the other side.
	box(Rect2(104, 96, 1840, 1054), BACK, Kit.LINE_SOFT, 3.0, 34, 24)
	var there: bool = ui.focus.begins_with("inside:")
	var id: String = ui.focus.split(":")[1].split("#")[0] if ui.focus.contains(":") else ""
	_slots("inside:", 140.0, "chest", c.item_name("chest"), c.chest_stacks(ui.chest), c.CHEST_SLOTS)
	_slots("mine:", 1110.0, "bag", c.say("tab_bag"), c.stacks(), c.s.slots)
	if id != "":
		o.append({"k": "disc", "at": Vector2(1024, 570), "s": 66.0})
		mark("right" if there else "left", Vector2(1024, 570), 78)
	if ui.get("say", {}).size(): _hint(918.0, 774.0)
	elif id != "":
		var w := Kit.width(c.item_name(id), 44, 700)
		pic(id, Vector2(1024 - w / 2 - 20, 956), 82)
		text(c.item_name(id), Vector2(1024 - w / 2 + 34, 956), 44, Kit.CREAM, 0, 700, 700)
	var hw := Kit.width(c.say("chest_hint"), BODY, 600)
	pic("bench", Vector2(1024 - hw / 2 - 24, 1074), 78)
	text(c.say("chest_hint"), Vector2(1024 - hw / 2 + 30, 1074), BODY, Kit.TEXT, 0, 900)
	var f := []
	if id != "": f.append(["a", c.say("take_out" if there else "put_in")])
	if c.s.bag.keys().any(func(k): return c.s.placed[ui.chest].items.has(k)): f.append(["x", c.say("put_same")])
	_foot(f + [["b", c.say("close")]])


func _slots(side: String, x: float, picture: String, title: String, st: Array, slots: int) -> void:
	pic(picture, Vector2(x + 44, 172), 88)
	text(title, Vector2(x + 102, 174), 42, Kit.CREAM, 0, 480, 700)
	text("%d/%d" % [st.size(), slots], Vector2(x + 798, 174), 36, Kit.NEED if st.size() >= slots else Kit.TEXT_DIM, 2, 180, 700)
	var rows := 4 if slots <= 20 else 5
	var cols := ceili(slots / float(rows))
	var gap := 12.0 if cols < 8 else 8.0
	var a := minf((798 - (cols - 1) * gap) / cols, (636 - (rows - 1) * gap) / rows)
	for i in slots:
		var r := Rect2(x + (i % cols) * (a + gap), 236 + (i / cols) * (a + gap), a, a)
		box(r, Kit.SLOT, Kit.LINE_DIM, 2, 20)
		if i >= st.size(): continue
		pic(st[i].id, r.get_center() - Vector2(4, 4), a * 0.70)
		if st[i].n > 1: o.append({"k": "count", "t": str(st[i].n), "at": r.end - Vector2(14, 24), "s": 38.0})
		area("%s%s#%d" % [side, st[i].id, i], r, 20)
	# an empty side keeps one place for the focus, so that the last press does not throw it over to the other side
	if st.is_empty(): area(side + "#0", Rect2(x, 236, a, a), 20, false)


func _recipe_card(id: String) -> void:
	var st: Dictionary = c.status(id, ui.places)
	var need: Array = c.need(id)
	o.append({"k": "disc", "at": Vector2(1130, 352), "s": 104.0})
	pic(id, Vector2(1130, 350), 186)
	var name: String = c.recipe_name(id)
	if c.quantity(id) > 1: name += " \u00d7%d" % c.quantity(id)
	text(name, Vector2(1130, 494), 44, Kit.CREAM, 1, 500, 700)
	var h := 86.0 if need.size() <= 4 else 72.0
	var y := 536.0
	var lack := ""
	for n in need:
		var ok: bool = n.have >= n.need
		if not ok and lack == "": lack = n.pic
		var r := Rect2(880, y, 500, h - 8)
		box(r, CARD, Kit.LINE_DIM, 2, 20)
		pic(n.pic, r.position + Vector2(50, r.size.y / 2), h * 0.74)
		if c.in_bag(n.pic) < mini(n.have, n.need): pic("chest", r.position + Vector2(76, r.size.y / 2 + 17), 38)      # some of it lies in the chest
		text(c.item_name(n.pic), r.position + Vector2(100, r.size.y / 2), BODY, Kit.TEXT, 0, 240)
		text("%d/%d" % [mini(n.have, n.need), n.need], r.position + Vector2(432, r.size.y / 2), 38, Kit.TEXT if ok else Kit.NEED, 2, 110, 700)
		mark("tick" if ok else "empty", r.position + Vector2(464, r.size.y / 2), 38)
		y += h
	if need.is_empty(): y += 10
	if ui.get("say", {}).size(): _hint(926.0)
	elif lack != "" and st.act != "step" and c.words.has("s_" + lack):
		# where to get the first thing that is missing
		var r := Rect2(880, y + 6, 500, 88)
		pic(lack, r.position + Vector2(50, 44), 58)
		var n := Kit.wrap(c.say("s_" + lack), SMALL, 400, 600).size()
		lines(c.say("s_" + lack), r.position + Vector2(96, 44 if n == 1 else 24), SMALL, 400, Kit.NEED, 0, 39)
	var b := Rect2(880, 1020, 500, 100)
	match st.act:
		"make": big("do", b, c.say("b_make"), true, "a", c.output(id))
		"build": big("do", b, c.say("b_build"), true, "a", id)
		"step": big("do", b, c.say("b_first"), true, "a", c.output(st.step))
		_:
			var p: String = {"basic": st.get("step", ""), "missing": lack}.get(st.why, PLACE_PIC.get(st.why, ""))
			big("do", b, c.say("b_" + st.why), false, "", p)


func _item_card(id: String) -> void:
	o.append({"k": "disc", "at": Vector2(1130, 352), "s": 104.0})
	pic(id, Vector2(1130, 350), 176)
	text(c.item_name(id), Vector2(1130, 494), 44, Kit.CREAM, 1, 500, 700)
	var use: Array = c.used_for(id)
	if use.size():
		text(c.say("used_for"), Vector2(1130, 558), BODY, Kit.TEXT, 1, 500)
		for i in mini(use.size(), 8):
			var n := mini(use.size() - (i / 4) * 4, 4)
			var r := Rect2(1130 - n * 60 + (i % 4) * 120 + 5, 592 + (i / 4) * 120, 110, 110)
			box(r, Kit.SLOT, Kit.LINE_DIM, 2, 20)
			pic(use[i], r.get_center(), 80)
	if ui.get("say", {}).size(): _hint(926.0)
	if c.data.foods.has(id):
		var full: bool = c.s.food >= 100.0 and c.s.health >= c.max_health()
		if not ui.get("say", {}).size():
			for i in 5:
				var on: bool = c.s.food / 20.0 - i > 0.5
				pic("roast", Vector2(1010 + i * 60, 962), 54, Color.WHITE if on else Color(0.20, 0.25, 0.21, 1))
		big("do", Rect2(880, 1020, 500, 100), c.say("not_hungry") if full else c.say("eat"), not full, "" if full else "a", id)


# ---------------------------------------------------------------- goals: pictures, a path, two people
static func quests_done(c) -> Array:
	return [c.s.seen.has("wood"), c.s.tools.has("pickaxe"), c.s.tools.has("torch"), false, false, false, false, false]


func _goals() -> void:
	var g: Dictionary = c.goal()
	box(Rect2(140, 240, 1768, 390), CARD, Kit.CREAM, 3, 30)
	if g.is_empty(): mark("tick", Vector2(1024, 430), 170)
	elif g.need.is_empty():
		# nothing to carry: one large picture and the words
		o.append({"k": "disc", "at": Vector2(400, 435), "s": 150.0})
		pic(g.pic, Vector2(400, 435), 250)
		text(g.text, Vector2(620, 435), 84, Kit.CREAM, 0, 1220, 700)
	else:
		text(g.text, Vector2(184, 296), 52, Kit.CREAM, 0, 1100, 700)
		var n: int = g.need.size()
		var x := 184.0
		var lack := ""
		for i in n:
			var e: Dictionary = g.need[i]
			var ok: bool = e.have >= e.need
			if not ok and lack == "": lack = e.pic
			if i > 0:
				text("+", Vector2(x + 26, 436), 60, Kit.TEXT_DIM, 1, 60, 700)
				x += 52
			var r := Rect2(x, 344, 250, 184)
			box(r, Kit.SLOT, Kit.GOOD if ok else Kit.LINE_DIM, 3, 24)
			pic(e.pic, r.position + Vector2(125, 74), 116)
			text("%d/%d" % [mini(e.have, e.need), e.need], r.position + Vector2(125, 156), 40, Kit.TEXT, 1, 200, 700)
			if ok: mark("tick", r.position + Vector2(222, 28), 44)
			x += 250
		if n > 0:
			mark("right", Vector2(x + 60, 436), 60)
			x += 120
		o.append({"k": "disc", "at": Vector2(x + 110, 430), "s": 108.0})
		pic(g.pic, Vector2(x + 110, 430), 180)
		if lack != "" and c.words.has("s_" + lack):
			pic(lack, Vector2(212, 580), 60)
			text(c.say("s_" + lack), Vector2(254, 580), 36, Kit.TEXT, 0, 1500)
	# the long way of the whole game as a row of pictures; what is behind you has a tick
	var done := quests_done(c)
	var now := done.find(false)
	o.append({"k": "path", "from": Vector2(250, 734), "to": Vector2(1798, 734), "p": float(now) / 7.0})
	for i in 8:
		var at := Vector2(250 + i * 221, 734)
		o.append({"k": "disc", "at": at, "s": 64.0 if i == now else 54.0, "ring": i == now})
		pic(QUEST_PIC[i], at, 86 if i == now else 72, Color.WHITE if i <= now else Color(0.55, 0.60, 0.55, 0.75))
		if done[i]: mark("tick", at + Vector2(40, -38), 38)
		area("quest:%d" % i, Rect2(at - Vector2(66, 66), Vector2(132, 132)), 66, false)
	var k: int = int(ui.focus.substr(6)) if ui.focus.begins_with("quest:") else now
	text(c.data.quests[c.lang][k], Vector2(clampf(250 + k * 221, 420, 1628), 836), 38, Kit.CREAM, 1, 700, 700)
	for i in 2:
		var p: Dictionary = c.data.people[i]
		var r := Rect2(140 + i * 894, 884, 874, 236)
		box(r, CARD, Kit.LINE_DIM, 2, 30)
		pic("face_leina" if p.id == "ranger" else "face_bronkings", r.position + Vector2(122, 118), 206)
		text(p.name.capitalize(), r.position + Vector2(244, 50), 42, Kit.CREAM, 0, 400, 700)
		o.append({"k": "flower", "at": r.position + Vector2(806, 58), "s": 86.0, "n": c.friend(p.id).petals})
		var x := r.position.x + 244
		for m in p.request:
			var q := Rect2(x, r.position.y + 92, 206, 112)
			box(q, Kit.SLOT, Kit.LINE_DIM, 2, 22)
			pic(m, q.position + Vector2(58, 56), 90)
			if c.s.helped.get(p.id, false): text("\u00d7%d" % int(p.request[m]), q.position + Vector2(110, 56), 38, Kit.TEXT, 0, 90, 700)
			else: text("%d/%d" % [mini(c.have(m), int(p.request[m])), int(p.request[m])], q.position + Vector2(110, 56), 38, Kit.TEXT, 0, 90, 700)
			x += 222
		if c.s.helped.get(p.id, false): mark("tick", Vector2(x + 40, r.position.y + 148), 70)
		else:
			mark("right", Vector2(x + 34, r.position.y + 148), 46)
			x += 80
			for m in p.reward:
				pic(m, Vector2(x + 48, r.position.y + 144), 92)
				text("\u00d7%d" % int(p.reward[m]), Vector2(x + 98, r.position.y + 168), 36, Kit.TEXT, 0, 70, 700)
				x += 158
		area("person:" + p.id, r, 30, false)


# ---------------------------------------------------------------- skills as four little trees
func _skills() -> void:
	mark("star", Vector2(1024 - 60, 270), 60, Color("ffd45a"))
	text(str(c.s.points), Vector2(1024 - 10, 272), 50, Kit.TEXT, 0, 90, 700)
	var x := 140.0
	for b in ["gather", "craft", "combat", "star"]:
		var kids: Array = c.data.skills.filter(func(k): return k.branch == b and k.requires != null)
		var w := 442.0
		var root := Vector2(x + w / 2, 400)
		for i in kids.size():
			var at := Vector2(x + w / 2 + (i - (kids.size() - 1) / 2.0) * 142, 620)
			o.append({"k": "line", "a": root, "b": at, "c": Kit.GOOD if int(c.s.skills.get(b, 0)) else Kit.LINE_DIM})
		_node(c.skill(b), root, 74)
		for i in kids.size(): _node(kids[i], Vector2(x + w / 2 + (i - (kids.size() - 1) / 2.0) * 142, 620), 60)
		x += w
	var id: String = ui.focus.substr(6) if ui.focus.begins_with("skill:") else "gather"
	var k: Dictionary = c.skill(id)
	var r := Rect2(140, 760, 1768, 360)
	box(r, CARD, Kit.LINE_DIM, 2, 30)
	o.append({"k": "disc", "at": r.position + Vector2(180, 180), "s": 120.0})
	pic(SKILL_PIC[id], r.position + Vector2(180, 180), 190)
	text(k.name[c.lang], r.position + Vector2(350, 70), 50, Kit.CREAM, 0, 800, 700)
	for i in int(k.max):
		mark("star" if i < int(c.s.skills.get(id, 0)) else "star_empty", r.position + Vector2(376 + i * 56, 136), 46, Color("ffd45a"))
	lines(k.description[c.lang], r.position + Vector2(350, 206), 36, 860, Kit.TEXT, 0, 50)
	var why: String = c.can_learn(id)
	var b := Rect2(1420, 890, 450, 110)
	if why == "": big("do", b, c.say("learn"), true, "a")
	elif why == "learned": big("do", b, c.say("learned"), false)
	elif why == "learn_first": big("do", b, c.say("learn_first"), false, "", SKILL_PIC[k.requires])
	else: big("do", b, c.say("need_point"), false)


func _node(k: Dictionary, at: Vector2, r: float) -> void:
	var rank := int(c.s.skills.get(k.id, 0))
	var open: bool = c.can_learn(k.id) == ""
	o.append({"k": "disc", "at": at, "s": r, "ring": open, "on": rank > 0})
	var shut: bool = c.can_learn(k.id) == "learn_first"
	pic(SKILL_PIC[k.id], at, r * 1.42, Color.WHITE if not shut else Color(0.5, 0.55, 0.5, 0.7))
	if shut: mark("lock", at + Vector2(r * 0.72, r * 0.62), 40)
	elif rank > 0: mark("tick", at + Vector2(r * 0.72, -r * 0.66), 38)
	area("skill:" + k.id, Rect2(at - Vector2(r, r), Vector2(r, r) * 2), r)


# ---------------------------------------------------------------- map
func _map() -> void:
	o.append({"k": "map", "r": Rect2(140, 240, 1240, 880)})
	var list := [["you", "face_simm", ""], ["leina", "face_leina", ""], ["bronkings", "face_bronkings", ""], ["bench", "bench", ""], ["tent", "tent", ""]]
	for i in list.size():
		var y := 300.0 + i * 160
		o.append({"k": "disc", "at": Vector2(1500, y + 10), "s": 58.0})
		pic(list[i][1], Vector2(1500, y + 10), 100 if i < 3 else 84)
		text({"you": c.say("you"), "leina": "Leina", "bronkings": "Bronkings"}.get(list[i][0], c.say(list[i][0]) if c.words.has(list[i][0]) else ""), Vector2(1586, y + 10), 42, Kit.TEXT, 0, 320, 700)
	area("map", Rect2(140, 240, 1240, 880), 30, false)


# ---------------------------------------------------------------- pause and what hangs from it
func _panel(w: float, h: float, title: String) -> Rect2:
	var r := Rect2(1024 - w / 2, 635 - h / 2, w, h)
	box(r, BACK, Kit.LINE_SOFT, 3, 40, 24)
	if title != "": text(title, Vector2(1024, r.position.y + 74), 60, Kit.CREAM, 1, w - 80, 700)
	return r


func _choice(id: String, r: Rect2, icon: String, t: String, go := false) -> void:
	# go: the one thing most players want here, in the green that means "press A" on every other page
	var fill := Color("3f7a24") if go else Color("2b3f2f")
	box(r, fill, Kit.GOOD if go else Kit.LINE_DIM, 4 if go else 2, 30)
	mark(icon, r.position + Vector2(84, r.size.y / 2), 76 if go else 70)
	text(t, r.position + Vector2(160, r.size.y / 2), 56 if go else 46, Color.WHITE if go else Kit.TEXT, 0, r.size.x - 190, 700, fill)
	area(id, r, 30)


func _pause() -> void:
	var r := _panel(820, 800, c.say("pause"))
	var i := 0
	for e in [["go_on", "play"], ["help", "question"], ["settings", "gear"], ["new_game", "sprout"]]:
		_choice(e[0], Rect2(r.position + Vector2(60, 140 + i * 156), Vector2(700, 136)), e[1], c.say(e[0]), i == 0)
		i += 1
	_foot([["a", c.say("choose")], ["b", c.say("go_on")]])


func _new() -> void:
	var r := _panel(980, 640, c.say("sure"))
	text(c.say("sure2"), Vector2(1024, r.position.y + 150), 40, Kit.TEXT, 1, 860)
	_choice("keep", Rect2(r.position + Vector2(90, 216), Vector2(800, 150)), "play", c.say("keep"), true)
	_choice("start_over", Rect2(r.position + Vector2(90, 396), Vector2(800, 150)), "sprout", c.say("start_over"))
	_foot([["a", c.say("choose")], ["b", c.say("back")]])


func _settings() -> void:
	var r := _panel(1300, 900, c.say("settings"))
	var rows := [
		["language", "speech", [["lang:et", "Eesti", c.lang == "et"], ["lang:en", "English", c.lang == "en"]]],
		["size", "size", [["size:0", "A", c.options.size == 0], ["size:1", "A", c.options.size == 1], ["size:2", "A", c.options.size == 2]]],
		["auto", "", [["auto:1", c.say("on"), c.options.auto_tool], ["auto:0", c.say("off"), not c.options.auto_tool]]],
		["sound", "sound", [["sound:1", c.say("on"), c.options.sound], ["sound:0", c.say("off"), not c.options.sound]]],
		["calm", "moon", [["calm:1", c.say("on"), c.options.calm], ["calm:0", c.say("off"), not c.options.calm]]],
	]
	for i in rows.size():
		var y := r.position.y + 130 + i * 142
		if rows[i][1] == "": pic("axe", Vector2(r.position.x + 110, y + 60), 96)
		else: mark(rows[i][1], Vector2(r.position.x + 110, y + 60), 78)
		lines(c.say(rows[i][0]), Vector2(r.position.x + 186, y + (36 if rows[i][0] == "calm" or Kit.width(c.say(rows[i][0]), 42, 600) >= 400 else 60)), 42, 400, Kit.TEXT, 0, 50)
		if rows[i][0] == "calm": text(c.say("calm2"), Vector2(r.position.x + 186, y + 84), SMALL, Kit.TEXT_DIM, 0, 410)
		var n: int = rows[i][2].size()
		var w: float = 620.0 / n - 16
		for j in n:
			var e: Array = rows[i][2][j]
			var q := Rect2(r.position.x + 616 + j * (w + 16), y, w, 120)
			var fill := Color("4c4826") if e[2] else Color("2b3f2f")
			box(q, fill, Kit.CREAM if e[2] else Kit.LINE_DIM, 5 if e[2] else 2, 28)
			text(e[1], q.get_center(), 42 if not e[0].begins_with("size") else 40.0 + j * 18, Kit.TEXT, 1, w - 20, 700, fill)
			if e[2]: mark("tick", q.position + Vector2(w - 26, 24), 40)
			area(e[0], q, 28)
	_foot([["a", c.say("choose")], ["b", c.say("back")]])


func _help() -> void:
	# One card for each button, so that nobody has to guess which picture belongs to which button
	var r := _panel(1440, 900, c.say("help"))
	var rows := [["ls", "h_move", "face_simm"], ["a", "h_act", "hand"], ["x", "h_tool", "axe"], ["y", "h_build", "fire"], ["view", "h_bag", "bag"], ["lb rb", "h_choose", "pickaxe"], ["lt", "h_eat", "roast"], ["b", "h_back", ""], ["menu", "h_pause", ""]]
	for i in rows.size():
		var q := Rect2(r.position + Vector2(50 + (i % 2) * 690, 136 + (i / 2) * 146), Vector2(650, 128))
		box(q, CARD, Kit.LINE_DIM, 2, 26)
		var at := q.position + Vector2(28, 64)
		var w := 0.0
		for g in (rows[i][0] as String).split(" "):
			if g == "rb" and not ui.pad:
				text("\u2026", at + Vector2(w + 12, -6), 44, Kit.TEXT, 1, 40, 700)
				w += 34
			w += glyph(g, at + Vector2(w, 0), 66) + 10
		text(c.say(rows[i][1]), at + Vector2(maxf(w + 14, 130), 0), 40, Kit.TEXT, 0, 330, 700)
		if rows[i][2] != "": pic(rows[i][2], q.position + Vector2(584, 64), 92)
	var b := Rect2(r.position + Vector2(740, 720), Vector2(650, 128))
	box(b, Color("2b3f2f"), Kit.LINE_DIM, 2, 30)
	text(c.say("back"), b.get_center(), 46, Kit.TEXT, 1, 460, 700, Color("2b3f2f"))
	area("back", b, 30)


func _plant() -> void:
	# Five large pictures. The seeds come with the bed and nobody has to water, as in browser 0.6.
	var r := _panel(1500, 700, c.say("plant_title"))
	text(c.say("plant_sub"), Vector2(1024, r.position.y + 156), 38, Kit.TEXT, 1, 1380, 600, Color("16231b"))
	var i := 0
	for id in c.data.crops:
		var q := Rect2(r.position + Vector2(60 + i * 278, 226), Vector2(262, 380))
		box(q, Color("2b3f2f"), Kit.LINE_DIM, 2, 30)
		pic(id, q.position + Vector2(131, 130), 186)
		var name: String = c.item_name(id)
		text(name, q.position + Vector2(131, 262), 40, Kit.TEXT, 1, 236, 700, Color("2b3f2f"))
		text("\u00d7%d" % int(c.data.crops[id].n), q.position + Vector2(131, 326), 44, Kit.CREAM, 1, 200, 700, Color("2b3f2f"))
		if c.goal().get("step", "") == "plant" and id == "carrot": mark("flag", q.position + Vector2(34, 34), 52)
		area("crop:" + id, q, 30)
		i += 1
	_foot([["a", c.say("plant")], ["b", c.say("back")]])


# ---------------------------------------------------------------- title and cards
func _title() -> void:
	# Everything stands in one column at the left, so that Simm, Leina and Bronkings can be seen
	o.append({"k": "veil", "to": 720.0})
	o.append({"k": "logo", "at": Vector2(262, 236), "s": 188.0})
	box(Rect2(30, 352, 480, 76), Color("16231bd0"), Color(0, 0, 0, 0), 0, 38)
	text(c.say("subtitle"), Vector2(270, 390), 44, Color("fff4cf"), 1, 450, 700, Color("26352a"))
	var y := 500.0
	var list := [["go_on", "play"], ["new_game", "sprout"]] if ui.get("saved", false) else [["play", "play"]]
	for e in list:
		_choice(e[0], Rect2(30, y, 480, 150), e[1], c.say(e[0]), e == list[0])
		y += 172
	for i in 2:
		var id: String = ["et", "en"][i]
		var r := Rect2(30 + i * 246, y + 20, 234, 112)
		var fill := Color("4c4826") if c.lang == id else Color("2b3f2f")
		box(r, fill, Kit.CREAM if c.lang == id else Kit.LINE_DIM, 5 if c.lang == id else 2, 28)
		text(["Eesti", "English"][i], r.get_center(), 42, Kit.TEXT, 1, 210, 700, fill)
		area("lang:" + id, r, 28)
	_foot([["a", c.say("choose")]], 270)


func _card() -> void:
	# {pic or sign, title, sub, tiles: [{pic, sign or face, n}], stop}: one good moment, one large button, and in the morning a way to stop
	var d: Dictionary = ui.card
	var tiles: Array = d.get("tiles", []).slice(0, 7)
	var stop: bool = d.get("stop", false)
	var r := _panel(1080, 800 if tiles.size() else 700, "")
	o.append({"k": "rays", "at": Vector2(1024, r.position.y + 196), "s": 250.0})
	o.append({"k": "disc", "at": Vector2(1024, r.position.y + 196), "s": 134.0, "ring": true})
	if d.has("sign"): mark(d.sign, Vector2(1024, r.position.y + 196), 180, Color("ffd45a"))
	else: pic(d.pic, Vector2(1024, r.position.y + 196), 220)
	text(d.title, Vector2(1024, r.position.y + 392), 60, Kit.CREAM, 1, 1000, 700, Color("16231b"))
	if d.get("sub", "") != "": text(d.sub, Vector2(1024, r.position.y + 464), 40, Kit.TEXT, 1, 1000, 600, Color("16231b"))
	for i in tiles.size():
		var e: Dictionary = tiles[i]
		var q := Rect2(1024 - tiles.size() * 70 + i * 140 + 6, r.position.y + 520, 128, 116)
		box(q, Kit.SLOT, Kit.GOOD if e.get("sign", "") == "news" else Kit.LINE_DIM, 3.0 if e.get("sign", "") == "news" else 2.0, 22)
		pic(e.pic, q.get_center(), 90)
		if e.has("face"): pic(e.face, q.position + Vector2(20, 18), 66)
		if e.has("sign"): mark(e.sign, q.position + Vector2(110, 16), 42)
		if int(e.get("n", 0)) > 0: o.append({"k": "count", "t": "+%d" % e.n, "at": q.end - Vector2(10, 20), "s": 36.0})
	var y := r.end.y - 126
	var b := Rect2(1024 - 200, y, 400, 96)
	if stop:
		b = Rect2(1024 - 470, y, 440, 96)
		var q := Rect2(1024 + 30, y, 440, 96)
		box(q, Color("2b3f2f"), Kit.LINE_DIM, 2, 28)
		mark("moon", q.position + Vector2(56, 48), 60)
		text(c.say("stop"), q.position + Vector2(100, 48), 40, Kit.TEXT, 0, 320, 700, Color("2b3f2f"))
		area("stop", q, 28)
	big("ok", b, c.say("go_on"), true, "a")
	area("ok", b, 28)
