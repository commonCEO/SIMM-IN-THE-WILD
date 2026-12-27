extends RefCounted
# A player made of script. It holds a controller: every move and every press goes through the same input as a real one.
# It follows what the screen shows: the rings under the things the goal needs, the prompt, the focus in a window.
const OPEN := [Vector2(0.2, -1.0), Vector2(0.5, -0.2), Vector2(-0.3, -0.7)]
var m                                    # main.gd
var presses := 0
var log_ := []                           # [seconds, what]
var t := 0.0
var rest := 1.0                          # a short wait after each press, as a person has
var way := PackedVector2Array()
var way_to := Vector2.INF
var last := pos_none()
var stuck := 0.0
var goal := ""
var greet_nups := true
var press_for := {}                      # goal -> presses
var _held := ""
var _open := 0
var _spot := {}
var _going := ""
var _read := ""                          # the words that were on the screen last


static func pos_none() -> Vector2:
	return Vector2(999, 999)


func _init(main) -> void:
	m = main


# ---------------------------------------------------------------- the controller
func send(e: InputEvent) -> void:
	e.device = 0
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func press(b: String, wait := 0.35) -> void:
	for id in m.BUTTON:
		if m.BUTTON[id] != b: continue
		for on in [true, false]:
			var e := InputEventJoypadButton.new()
			e.button_index = id
			e.pressed = on
			send(e)
	presses += 1
	press_for[goal] = int(press_for.get(goal, 0)) + 1
	rest = wait


func hold(b: String, on: bool) -> void:
	if (_held == b) == on: return
	for id in m.BUTTON:
		if m.BUTTON[id] != b: continue
		var e := InputEventJoypadButton.new()
		e.button_index = id
		e.pressed = on
		send(e)
	if on:
		presses += 1
		press_for[goal] = int(press_for.get(goal, 0)) + 1
	_held = b if on else ""


func stick(v: Vector2) -> void:
	for i in 2:
		var e := InputEventJoypadMotion.new()
		e.axis = JOY_AXIS_LEFT_X if i == 0 else JOY_AXIS_LEFT_Y
		e.axis_value = v[i]
		send(e)


# ---------------------------------------------------------------- walking
func go(to: Vector2) -> bool:
	# one moment of walking there; true when it is reached
	if m.pos.distance_to(to) < 0.10:
		stick(Vector2.ZERO)
		way.clear()
		way_to = pos_none()
		return true
	if way_to.distance_to(to) > 0.05 or way.is_empty() or stuck > 0.8:
		way = m.world.yard.path(m.pos, to)
		way_to = to
		stuck = 0.0
	while way.size() > 1 and m.pos.distance_to(way[0]) < 0.12: way.remove_at(0)
	var d: Vector2 = (way[0] if way.size() else to) - m.pos
	if d.length() < 0.08 and way.size(): way.remove_at(0)
	stick(d.normalized() * clampf(d.length() * 5.0, 0.45, 1.0))
	stuck = stuck + 1.0 / 30 if m.pos.distance_to(last) < 0.01 else 0.0
	last = m.pos
	return false


func use(key: String) -> bool:
	# walk to a thing until the screen offers it, then press A
	if m.target == key and m.hud.v.prompt != null and m.hud.v.prompt.key == "a":
		stick(Vector2.ZERO)
		press("a")
		return true
	if key == "nups": go(m.world.nups.at)
	else: go(spot(key))
	return false


func spot(key: String) -> Vector2:
	# where to stand for a thing; looked up again only when something in the clearing has changed
	var now := [key, m.c.s.gone.size(), m.world.yard.things.size()]
	if _spot.get("for") != now: _spot = {"for": now, "at": m.world.yard.stand(key, m.pos, m._there)}
	return _spot.at


func new_words(what: String, seconds: float) -> bool:
	# something new to read: a person needs a moment for it
	if what == _read: return false
	_read = what
	if what != "": rest = seconds
	return what != ""


func note(what: String) -> void:
	log_.append([t, what])


# ---------------------------------------------------------------- one moment of thinking
func think(dt: float) -> void:
	t += dt
	rest -= dt
	var g: Dictionary = m.c.goal()
	var id: String = g.get("id", "none") + (":" + g.step if g.has("step") else "") + (":" + g.who if g.has("who") else "")
	if id != goal:
		if goal != "": note("done " + goal)
		goal = id
	if rest > 0.0 or m.fade.p > 0.0 or m.mode == "sleep":
		hold("a", false)
		return
	if m.win.is_open():
		stick(Vector2.ZERO)
		hold("a", false)
		var page: String = m.win.ui.page
		if new_words(page + str(m.win.ui.card.get("title", "")) if page == "card" else page, 1.6 if page == "card" else 0.9): return
		return _window(g)
	if m.mode == "build": return _build()
	if not m.talk.is_empty():
		if new_words("talk" + m.talk.step, 1.5): return
		return press("a", 0.3)
	new_words("", 0.0)
	if not m.busy.is_empty():
		if m.busy.kind != "work": hold("a", false)
		return stick(Vector2.ZERO)
	if greet_nups and m.c.s.nups.come and m.world.nups.visible and not m.c.s.nups.friend:
		use("nups")
		return
	if g.is_empty(): return stick(Vector2.ZERO)
	_play(g)


func _window(g: Dictionary) -> void:
	match m.win.ui.page:
		"title": press("a", 0.5)
		"card": press("a", 1.0)
		"plant": press("a", 0.6)
		"bag":
			var id: String = g.get("id", "")
			if not m.c.by_id.has(id): return press("b")
			var st: Dictionary = m.c.status(id, m.win.ui.places)
			if st.act in ["make", "step", "build"] and m.win.ui.focus == "recipe:" + id: press("a", 0.6)
			else: press("b")
		_: press("b")


func _build() -> void:
	if m.building.ok:
		stick(Vector2.ZERO)
		return press("a", 0.6)
	if go(OPEN[_open % OPEN.size()]): _open += 1       # the place in front is taken: some steps further the thing stands elsewhere


func _play(g: Dictionary) -> void:
	var want: Dictionary = m.c.wanted()
	for id in ["leina", "bronkings", "bench", "tent"]:
		if want.has(id):
			use(id)
			return
	if want.has("garden"):
		for i in m.c.beds():
			var crop: String = m.c.s.placed[i].get("crop", "")
			if (g.step == "plant" and crop == "") or (g.step == "pick" and crop == "carrot" and m.c.progress(i) >= 1.0):
				use(m.c.s.placed[i].key)
				return
	if want.is_empty():
		# everything for a built thing is in the bag: a free spot and the building button
		if go(Vector2(0.35, -1.0)): press("y", 0.6)
		return
	var best := ""
	var d := INF
	for key in m.world.yard.things:
		var th: Dictionary = m.world.yard.things[key]
		if not m._there(key): continue
		var ok := false
		for item in m.GIVES: ok = ok or (want.has(item) and th.kind in m.GIVES[item] and m.c.can_work(th.kind) == "")
		if not ok: continue
		var k: float = m.world.yard.gap(key, m.pos) + (0.8 if th.kind in m.WORK else 0.0) - (0.4 if key == _going else 0.0)
		if k < d:
			d = k
			best = key
	_going = best
	if best == "":
		note("nothing left for " + str(want.keys()))
		use("tent")
		return
	if m.world.yard.things[best].kind in m.WORK and m.target == best:
		stick(Vector2.ZERO)
		hold("a", true)
		return
	hold("a", false)
	use(best)
