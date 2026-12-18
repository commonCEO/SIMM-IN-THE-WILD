extends Control
## DEMO ONLY. Placeholder top-down view of one map, drawn from target_controller.gd.
## Each source has its range circle: the player must stand inside it for the
## source to count. Candidates show their score; the yellow ring is the target,
## a blue ring marks the best fresh score when the lock holds another target.
## Keyboard and controller. No art, no world scale, no saves, no file access.

const Policy := preload("res://target_policy.gd")
const Maps := preload("res://fixtures/maps.gd")
const Controller := preload("res://demo/target_controller.gd")
const DemoInput := preload("res://demo/demo_input.gd")

const MOVES := ["move_left", "move_right", "move_up", "move_down"]
const ACTIONS := [
	"move_left", "move_right", "move_up", "move_down", "interact", "use_tool",
	"tool_next", "tool_prev", "demo_aim_left", "demo_aim_right", "demo_mode",
	"demo_language", "demo_reset", "map_prev", "map_next",
]

const SCALE := 2.5
const MAP_AT := Vector2(20, 84)
const MAP_SIZE := Vector2(600, 560)
const ROWS := 6

const HELP := {
	"et": "MÄNG: WASD / nooled / vasak kang liigu · E / A suhtle · Tühik / X tööriist · LB / RB tööriist · parem kang siht\nDEMO: T / G tööriist · J / K pööra sihti · M / Y režiim · L / Back keel · Backspace / D-pad alla algusesse · PgUp / PgDn / Tab, D-pad vasak / parem, 1 kuni 6 kaart",
	"en": "GAME: WASD / arrows / left stick move · E / A interact · Space / X use the tool · LB / RB tool · right stick aim\nDEMO: T / G tool · J / K turn the aim · M / Y mode · L / Back language · Backspace / D-pad down restart · PgUp / PgDn / Tab, D-pad left / right, 1 to 6 map",
}

const TEXT := {
	"et": {
		"title": "GAME-004B · MILLINE TEGEVUS VÕIDAB (BRAUSER 0.6)",
		"cands": "Kandidaadid skoori järgi (kaugus · skoor, väiksem võidab)",
		"none_in_range": "Ükski sihtmärk pole ulatuses.",
		"other_level": "Ulatuses, aga teisel tasemel (ei loe): %s",
		"boat": "Paadis: vaal alla 240 px, muidu kaldale; lukku ei muudeta.",
		"held": "hoitud",
		"lock": "Lukk: %s",
		"lock_none": "puudub",
		"lock_held": "%s (hoitud, ilma lukuta võidaks %s)",
		"press": "Viimane vajutus: %s",
		"press_none": "-",
		"effect": "Demo tagajärg: %s",
		"state": "Tööriist: %s · Režiim: %s · Taastumine: %.2f s",
		"where": "Siht: x %.2f, y %.2f · Asukoht: %d, %d · Tase %d",
		"sources": {"e": "E", "a": "pad A", "space": "Tühik", "x": "pad X"},
		"tools": {"hand": "käsi", "axe": "kirves", "pickaxe": "kirka", "bow": "vibu", "torch": "tõrvik", "rod": "õng"},
		"modes": {"play": "mäng", "build": "ehitus", "fishing": "õng vees", "bow_charge": "vibu laeb", "ledge_hint": "astme vihje"},
		"actions": {
			"ignored": "ei midagi (taastumine, paus või mäng pole alanud)",
			"build_place": "ehita valitud ruudule", "rotate_build": "pööra ehitist",
			"room_not_covered": "toas: siin pole kaetud (G4-18)", "jump": "hüpe",
			"need_pickaxe_torch": "vaja kirkat ja tõrvikut", "collect": "korja", "pick_up": "korja maast",
			"open_craft": "ava meisterdamislaud", "open_fire": "ava lõke", "open_furnace": "ava sulatusahi",
			"open_chest": "ava hoiukast", "open_garden": "ava peenar", "talk": "räägi", "whale": "vaala kohtumine",
			"go_ashore": "astu kaldale", "rest": "puhka hommikuni", "enter_home": "sisene koju",
			"claim_rainbow": "otsi vikerkaare kulda", "take_crystal": "võta kristall", "greet_nups": "tervita Nupsi",
			"door": "ava uks", "board_boat": "istu paati", "leave_cave": "mine metsa", "enter_cave": "sisene koopasse",
			"enter_volcano": "sisene vulkaani", "bow_shot": "vibu laseb kohe", "fish": "viska õng",
			"hit_wall": "löö seina", "hit_creature": "löö looma", "swing_collect": "löö ja korja", "swing": "löö tühja",
			"space_bow_hold_not_covered": "tühik ja vibu: hoidmine pole siin kaetud (G4-23)",
		},
		"effects": {
			"wrong_tool": "vale tööriist, midagi ei korjatud", "stump": "puu langes, känd jääb",
			"used_up": "ressurss kasutatud", "removed": "känd eemaldatud", "picked": "korjatud",
			"nups_friend": "Nups on sõber", "crystal_taken": "kristall võetud",
		},
	},
	"en": {
		"title": "GAME-004B · WHICH ACTION WINS (BROWSER 0.6)",
		"cands": "Candidates by score (distance · score, lower wins)",
		"none_in_range": "No target in range.",
		"other_level": "In range but on another level (not counted): %s",
		"boat": "In the boat: the whale below 240 px, else go ashore; the lock is left alone.",
		"held": "held",
		"lock": "Lock: %s",
		"lock_none": "none",
		"lock_held": "%s (held, without the lock %s would win)",
		"press": "Last press: %s",
		"press_none": "-",
		"effect": "Demo effect: %s",
		"state": "Tool: %s · Mode: %s · Cooldown: %.2f s",
		"where": "Aim: x %.2f, y %.2f · Position: %d, %d · Level %d",
		"sources": {"e": "E", "a": "pad A", "space": "Space", "x": "pad X"},
		"tools": {"hand": "hand", "axe": "axe", "pickaxe": "pickaxe", "bow": "bow", "torch": "torch", "rod": "fishing rod"},
		"modes": {"play": "play", "build": "build", "fishing": "line cast", "bow_charge": "bow charging", "ledge_hint": "ledge hint"},
		"actions": {
			"ignored": "nothing (cooldown, pause or not started)",
			"build_place": "build on the selected tile", "rotate_build": "rotate the building",
			"room_not_covered": "in a room: not covered here (G4-18)", "jump": "jump",
			"need_pickaxe_torch": "needs a pickaxe and a torch", "collect": "collect", "pick_up": "pick up",
			"open_craft": "open the crafting bench", "open_fire": "open the campfire", "open_furnace": "open the furnace",
			"open_chest": "open the chest", "open_garden": "open the garden", "talk": "talk", "whale": "whale encounter",
			"go_ashore": "go ashore", "rest": "rest until morning", "enter_home": "enter home",
			"claim_rainbow": "search for the rainbow gold", "take_crystal": "take the crystal", "greet_nups": "greet Nups",
			"door": "open the door", "board_boat": "board the boat", "leave_cave": "return to the forest", "enter_cave": "enter the cave",
			"enter_volcano": "enter the volcano", "bow_shot": "the bow shoots at once", "fish": "cast the line",
			"hit_wall": "hit the wall", "hit_creature": "hit the creature", "swing_collect": "swing and collect", "swing": "swing at nothing",
			"space_bow_hold_not_covered": "Space with the bow: the hold is not covered here (G4-23)",
		},
		"effects": {
			"wrong_tool": "wrong tool, nothing collected", "stump": "the tree is down, the stump stays",
			"used_up": "resource used up", "removed": "stump removed", "picked": "picked up",
			"nups_friend": "Nups is a friend", "crystal_taken": "crystal taken",
		},
	},
}

const LEVEL_COLORS := ["5f8f4e", "78a65a", "97bb68", "b9cd7e"]
const COLOR_BG := Color("17201f")
const COLOR_PANEL := Color("243331")
const COLOR_TEXT := Color("eef0e6")
const COLOR_DIM := Color("a9b3a4")
const COLOR_FOCUS := Color("f1d793")
const COLOR_BEST := Color("8fc8f0")
const COLOR_WARN := Color("f0a868")

var ctl
var auto_frames := true
var _held := {}
var _left := Vector2.ZERO
var _right := Vector2.ZERO

var _map: Control
var _title: Label
var _subtitle: Label
var _prompt: Label
var _prompt_box: PanelContainer
var _lines := {}
var _rows: Array = []
var _help: Label


func _ready() -> void:
	DemoInput.install()
	ctl = Controller.new()
	_build_ui()
	load_map(Maps.ORDER[0])


func load_map(id: String) -> void:
	ctl.load_map(id)
	_redraw()


func _process(delta: float) -> void:
	if auto_frames:
		step(delta)


## One frame with the current held keys and sticks. Tests call this directly.
func step(dt: float) -> void:
	ctl.frame(dt, move_now(), _right)
	_redraw()


func move_now() -> Vector2:
	var v := Vector2(float(is_down("move_right")) - float(is_down("move_left")), float(is_down("move_down")) - float(is_down("move_up")))
	if _left.length() > Controller.MOVE_DEADZONE:
		v += _left
	return v.limit_length(1.0)


func is_down(action: String) -> bool:
	return not (_held.get(action, {}) as Dictionary).is_empty()


func _unhandled_input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Returns true when the event was used. Tests call this directly.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventJoypadButton or ev is InputEventJoypadMotion:
		ctl.set_pad(true)
	elif ev is InputEventKey:
		ctl.set_pad(false)
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.physical_keycode
		if k >= KEY_1 and k < KEY_1 + Maps.ORDER.size():
			load_map(Maps.ORDER[k - KEY_1])
			return true
	if ev is InputEventJoypadMotion:
		match ev.axis:
			JOY_AXIS_LEFT_X:
				_left.x = ev.axis_value
			JOY_AXIS_LEFT_Y:
				_left.y = ev.axis_value
			JOY_AXIS_RIGHT_X:
				_right.x = ev.axis_value
			JOY_AXIS_RIGHT_Y:
				_right.y = ev.axis_value
			_:
				return false
		return true
	var used := false
	for action in ACTIONS:
		if ev.is_action(action):
			used = true
			if _edge(ev, action) and not MOVES.has(action):
				_do(action, ev)
	return used


## True only when this key or button goes from released to pressed. Key echo
## and a held pad button do not count again. Each key and button is tracked on
## its own, as browser keydown and readPad are, so E and pad A are separate.
func _edge(ev: InputEvent, action: String) -> bool:
	var src := _source(ev)
	var held: Dictionary = _held.get(action, {})
	var was := held.has(src)
	if ev.is_action_pressed(action, true):
		held[src] = true
	else:
		held.erase(src)
	_held[action] = held
	return held.has(src) and not was


func _source(ev: InputEvent) -> String:
	if ev is InputEventKey:
		return "key%d" % ev.physical_keycode
	if ev is InputEventJoypadButton:
		return "pad%d" % ev.button_index
	return "other"


func _do(action: String, ev: InputEvent) -> void:
	var pad: bool = ev is InputEventJoypadButton
	match action:
		"interact":
			ctl.press_interact("a" if pad else "e")
		"use_tool":
			ctl.press_x("x" if pad else "space")
		"tool_next":
			ctl.cycle_tool(1)
		"tool_prev":
			ctl.cycle_tool(-1)
		"demo_aim_left":
			ctl.turn_aim(-1)
		"demo_aim_right":
			ctl.turn_aim(1)
		"demo_mode":
			ctl.cycle_mode()
		"demo_language":
			ctl.toggle_language()
		"demo_reset":
			ctl.reset()
		"map_prev", "map_next":
			var i: int = Maps.ORDER.find(ctl.map_id)
			var d := -1 if action == "map_prev" else 1
			ctl.load_map(Maps.ORDER[posmod(i + d, Maps.ORDER.size())])
	_redraw()


# ------------------------------------------------------------------ drawing

func _label(parent: Node, size_px: int, color: Color, wrap := false) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size_px)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(l)
	return l


func _panel_style(border: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = COLOR_PANEL
	sb.border_color = border
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = COLOR_BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	_title = _label(self, 22, COLOR_FOCUS)
	_title.position = Vector2(20, 14)
	_subtitle = _label(self, 18, COLOR_TEXT)
	_subtitle.position = Vector2(20, 48)
	_map = Control.new()
	_map.position = MAP_AT
	_map.custom_minimum_size = MAP_SIZE
	_map.size = MAP_SIZE
	_map.clip_contents = true
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.draw.connect(_draw_map)
	add_child(_map)
	_prompt_box = PanelContainer.new()
	_prompt_box.position = Vector2(640, 84)
	_prompt_box.custom_minimum_size = Vector2(620, 52)
	_prompt_box.add_theme_stylebox_override("panel", _panel_style(COLOR_FOCUS))
	add_child(_prompt_box)
	_prompt = _label(_prompt_box, 21, COLOR_FOCUS)
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var panel := PanelContainer.new()
	panel.position = Vector2(640, 148)
	panel.custom_minimum_size = Vector2(620, 440)
	panel.size = Vector2(620, 440)
	panel.add_theme_stylebox_override("panel", _panel_style(COLOR_DIM))
	add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 5)
	panel.add_child(box)
	_lines.try = _label(box, 16, COLOR_FOCUS, true)
	_lines.cands = _label(box, 16, COLOR_DIM)
	for i in ROWS:
		_rows.append(_label(box, 16, COLOR_TEXT))
	_lines.other = _label(box, 16, COLOR_WARN, true)
	_lines.lock = _label(box, 16, COLOR_TEXT, true)
	_lines.press = _label(box, 16, COLOR_TEXT, true)
	_lines.effect = _label(box, 16, COLOR_WARN, true)
	_lines.state = _label(box, 16, COLOR_TEXT)
	_lines.where = _label(box, 16, COLOR_DIM)
	_help = _label(self, 14, COLOR_DIM, true)
	_help.position = Vector2(640, 600)
	_help.custom_minimum_size = Vector2(620, 0)
	_help.size = Vector2(620, 110)


func _row_label(c: Dictionary, lang: String) -> String:
	return String(c["label_" + lang])


func _redraw() -> void:
	if _title == null:
		return
	var lang: String = ctl.lang
	var t: Dictionary = TEXT[lang]
	var v: Dictionary = ctl.view
	_title.text = t.title
	_subtitle.text = "%d / %d · %s" % [Maps.ORDER.find(ctl.map_id) + 1, Maps.ORDER.size(), Maps.TITLE[lang][ctl.map_id]]
	_prompt.text = ctl.prompt_line
	_lines.try.text = Maps.TRY[lang][ctl.map_id]
	var order = v.get("order")
	var target = v.get("target")
	_lines.cands.text = t.cands
	for i in ROWS:
		var text := ""
		if order == null:
			text = t.boat if i == 0 else ""
		elif order.is_empty():
			text = t.none_in_range if i == 0 else ""
		elif i < order.size():
			var c: Dictionary = order[i]
			var is_target: bool = target != null and c.id == target.id and c.kind == target.kind
			text = "%s %d. %s (%s) · %.1f · %.2f" % [">" if is_target else " ", i + 1, _row_label(c, lang), c.id, c.d, c.score]
			if is_target and i > 0:
				text += " · " + t.held
		_rows[i].text = text
		_rows[i].add_theme_color_override("font_color", COLOR_FOCUS if text.begins_with(">") else COLOR_TEXT)
	var other := _other_level(lang)
	_lines.other.text = t.other_level % ", ".join(other) if not other.is_empty() else ""
	var lock = ctl.lock
	var best = ctl.best_without_lock()
	var lock_text: String = t.lock_none
	if lock != null:
		lock_text = String(lock.id)
		if best != null and target != null and best.id != target.id:
			lock_text = t.lock_held % [String(target.id), String(best.id)]
	_lines.lock.text = t.lock % lock_text
	var lp: Dictionary = ctl.last_press
	if lp.is_empty():
		_lines.press.text = t.press % t.press_none
		_lines.effect.text = ""
	else:
		var r: Dictionary = lp.result
		var what: String = "%s · %s" % [t.sources[lp.source], t.actions[r.action]]
		if r.target != null:
			what += " · %s" % _row_label(r.target, lang)
		if r.hit != null:
			what += " · %s" % r.hit
		_lines.press.text = t.press % what
		_lines.effect.text = t.effect % t.effects[lp.effect] if lp.effect != "" else ""
	_lines.state.text = t.state % [t.tools[ctl.tool()], t.modes[ctl.mode], float(ctl.world.w.ui.cooldown)]
	var p: Vector2 = ctl.player()
	var a: Vector2 = ctl.aim()
	_lines.where.text = t.where % [a.x, a.y, int(round(p.x)), int(round(p.y)), ctl.height_at(p.x, p.y)]
	_help.text = HELP[lang]
	_map.queue_redraw()


## Sources in range that the level check leaves out (outside only), for the panel.
func _other_level(lang: String) -> PackedStringArray:
	var out := PackedStringArray()
	var snap: Dictionary = ctl.snapshot()
	if snap.place != Policy.OUTSIDE or bool(snap.in_boat):
		return out
	var p: Vector2 = ctl.player()
	var here: int = ctl.height_at(p.x, p.y)
	for s in snap.sources:
		if not Policy._scene_ok(s, snap) or not Policy._exists(s, snap):
			continue
		if p.distance_to(Vector2(s.x, s.y)) < float(Policy.RANGE[s.kind]) and ctl.height_at(s.x, s.y) != here:
			out.append(Policy.label(s, lang))
	return out


func _to_screen(p: Vector2) -> Vector2:
	return MAP_SIZE * 0.5 + (p - ctl.player()) * SCALE


func _draw_map() -> void:
	var font := ThemeDB.fallback_font
	var w: Dictionary = ctl.world.w
	var cave: bool = w.place == Policy.CAVE
	_map.draw_rect(Rect2(Vector2.ZERO, MAP_SIZE), Color("4a4a52") if cave else Color(LEVEL_COLORS[0]))
	for r in w.get("levels", []):
		var a := _to_screen(Vector2(r.x0, r.y0))
		var b := _to_screen(Vector2(r.x1, r.y1))
		var rect := Rect2(a, b - a)
		_map.draw_rect(rect, Color(LEVEL_COLORS[mini(int(r.level), LEVEL_COLORS.size() - 1)]))
		_map.draw_rect(rect, Color("1d2a1a"), false, 3.0)
		_map.draw_string(font, a + Vector2(6, 18), str(int(r.level)), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0, 0, 0, 0.6))
	var snap: Dictionary = ctl.snapshot()
	var target = ctl.view.get("target")
	var best = ctl.best_without_lock()
	var scores := {}
	var order = ctl.view.get("order")
	if order != null:
		for c in order:
			scores[c.kind + ":" + c.id] = c.score
	for s in snap.sources:
		if float(s.x) < -10000.0 or not Policy._scene_ok(s, snap) or not Policy._exists(s, snap):
			continue
		var at := _to_screen(Vector2(s.x, s.y))
		if not Rect2(Vector2(-200, -200), MAP_SIZE + Vector2(400, 400)).has_point(at):
			continue
		_map.draw_arc(at, float(Policy.RANGE[s.kind]) * SCALE, 0, TAU, 64, Color(1, 1, 1, 0.18), 1.5)
	var drawn := 0
	for s in snap.sources:
		if float(s.x) < -10000.0 or not Policy._scene_ok(s, snap) or not Policy._exists(s, snap):
			continue
		var at := _to_screen(Vector2(s.x, s.y))
		_draw_source(s, at)
		# Labels alternate between two rows so that close sources stay readable.
		var row := 30.0 if drawn % 2 == 0 else 46.0
		drawn += 1
		_map.draw_string(font, at + Vector2(-46, row), Policy.label(s, ctl.lang).left(18), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0, 0, 0, 0.75))
		var key: String = s.kind + ":" + s.id
		if scores.has(key):
			_map.draw_string(font, at + Vector2(-16, -26), "%.1f" % scores[key], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)
		if target != null and target.id == s.id and target.kind == s.kind:
			_map.draw_arc(at, 22, 0, TAU, 48, COLOR_FOCUS, 4.0)
		elif best != null and best.id == s.id and best.kind == s.kind:
			_map.draw_arc(at, 22, 0, TAU, 48, COLOR_BEST, 3.0)
	for wall in w.get("walls", []):
		var at := _to_screen(Vector2(wall.x, wall.y))
		_map.draw_rect(Rect2(at - Vector2(20, 20), Vector2(40, 40)), Color("7a5c3e"))
		_map.draw_string(font, at + Vector2(-14, 4), "wall", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	for e in w.get("creatures", []):
		if bool(e.get("in_cave", false)) != cave:
			continue
		var at := _to_screen(Vector2(e.x, e.y))
		_map.draw_circle(at, 12, Color("d9822b"))
		_map.draw_string(font, at + Vector2(-10, 28), String(e.id), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	var me := _to_screen(ctl.player())
	_map.draw_line(me, me + ctl.aim() * 24.0 * SCALE, COLOR_FOCUS, 3.0)
	_map.draw_circle(me, 10, Color("e8eef2"))
	_map.draw_circle(me, 10, Color("1d2a1a"), false, 2.0)
	_map.draw_rect(Rect2(Vector2.ZERO, MAP_SIZE), COLOR_DIM, false, 2.0)


func _draw_source(s: Dictionary, at: Vector2) -> void:
	match s.kind:
		"resource":
			var alive: bool = bool(s.get("alive", true))
			match String(s.get("type", "")):
				"wood":
					if alive:
						_map.draw_circle(at + Vector2(0, 6), 5, Color("5a3d24"))
						_map.draw_circle(at - Vector2(0, 6), 17, Color("2f6b35"))
					else:
						_map.draw_circle(at, 8, Color("8a6a44"))
				"stone", "ironOre", "copperOre":
					_map.draw_circle(at, 14, Color("8d9095") if s.type == "stone" else Color("9a7f6a"))
				_:
					_map.draw_circle(at, 13, Color("3f7f3c"))
					for o in [Vector2(-5, -3), Vector2(4, -5), Vector2(1, 5)]:
						_map.draw_circle(at + o, 3, Color("c2333f"))
		"drop":
			_map.draw_rect(Rect2(at - Vector2(8, 8), Vector2(16, 16)), Color("c8a46a"))
		"npc":
			_map.draw_circle(at, 12, Color("4f78c4"))
		"alien":
			_map.draw_circle(at, 12, Color("9b6bd1"))
		"crystal":
			_map.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -14), at + Vector2(10, 0), at + Vector2(0, 14), at + Vector2(-10, 0)]), Color("7fe0e6"))
		"exit":
			_map.draw_rect(Rect2(at - Vector2(14, 14), Vector2(28, 28)), Color("26262c"))
		"campRest":
			_map.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -14), at + Vector2(14, 10), at + Vector2(-14, 10)]), Color("d8c79a"))
		"bench":
			_map.draw_rect(Rect2(at - Vector2(14, 8), Vector2(28, 16)), Color("8a5a32"))
		_:
			_map.draw_circle(at, 12, Color("cccccc"))
