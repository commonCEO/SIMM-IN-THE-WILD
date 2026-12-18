extends Control
## DEMO ONLY. Placeholder crystal hall drawn from crystal_controller.gd. Left:
## the trial, where the crystal waits. Right: browser 0.6 add-or-drop, fed the
## same presses. Keyboard and controller. No art, no saves, no file access.

const Claim := preload("res://crystal_claim.gd")
const MockCave := preload("res://fixtures/mock_cave.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Controller := preload("res://demo/crystal_controller.gd")
const DemoInput := preload("res://demo/demo_input.gd")

const ACTIONS := [
	"take", "demo_eat", "demo_gather", "demo_cave", "demo_time",
	"demo_save", "demo_load", "demo_language", "scenario_prev", "scenario_next",
]

const HELP := {
	"et": "A / Enter / Space / E: võta kristall või maas olevad asjad\nDEMO: X söö 1 · Y/G korja 1 kivi · LB/C teine koobas · RB/H +300 s aega · D-pad üles/K salvesta · D-pad alla/O laadi · LT/RT, PgUp/PgDn/Tab, 0 kuni 8: stsenaarium · Start/L: keel",
	"en": "A / Enter / Space / E: take the crystal or items on the floor\nDEMO: X eat 1 · Y/G pick up 1 stone · LB/C other cave · RB/H +300 s of time · D-pad up/K save · D-pad down/O load · LT/RT, PgUp/PgDn/Tab, 0 to 8: scenario · Start/L: language",
}

const COLUMN_TEXT := {
	"et": {
		"trial": "KATSE: KRISTALL OOTAB",
		"base": "BRAUSER 0.6: LISA VÕI PANE MAHA",
		"bag": "SELJAKOTT",
		"crystal": "KRISTALL",
		"flag": "crystal_found",
		"drops": "MAAS",
		"none": "-",
		"left": "%d s jäänud",
		"empty": "(kristalli pole)",
		"title": "GAME-003 · KOOPAKRISTALL",
	},
	"en": {
		"trial": "TRIAL: THE CRYSTAL WAITS",
		"base": "BROWSER 0.6: ADD OR DROP",
		"bag": "BACKPACK",
		"crystal": "CRYSTAL",
		"flag": "crystal_found",
		"drops": "ON THE FLOOR",
		"none": "-",
		"left": "%d s left",
		"empty": "(no crystal)",
		"title": "GAME-003 · CAVE CRYSTAL",
	},
}

const COLOR_BG := Color("17201f")
const COLOR_PANEL := Color("243331")
const COLOR_TEXT := Color("eef0e6")
const COLOR_DIM := Color("a9b3a4")
const COLOR_FOCUS := Color("f1d793")
const COLOR_WAIT := Color("f0a868")
const COLOR_OK := Color("9fd89a")

var ctl
var _held := {}
var press_count := 0

var _title: Label
var _scenario: Label
var _demo: Label
var _help: Label
var _cols := {}


func _ready() -> void:
	DemoInput.install()
	ctl = Controller.new()
	_build_ui()
	load_scenario("room")


func load_scenario(id: String) -> void:
	ctl.load_scenario(id)
	_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Returns true when the event was used. Tests call this directly.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.physical_keycode
		if k >= KEY_0 and k < KEY_0 + Scenarios.ORDER.size():
			load_scenario(Scenarios.ORDER[k - KEY_0])
			return true
	var used := false
	for action in ACTIONS:
		if ev.is_action(action):
			used = true
			if _edge(ev, action):
				_do(action)
	return used


## True only on the change from released to pressed. Key echo, a held pad
## button and a second device pressing the same action do not count again.
func _edge(ev: InputEvent, action: String) -> bool:
	var down := ev.is_action_pressed(action, true)
	var was: bool = _held.get(action, false)
	_held[action] = down
	return down and not was


func _do(action: String) -> void:
	match action:
		"take":
			press_count += 1
			ctl.take()
		"demo_eat":
			ctl.eat()
		"demo_gather":
			ctl.gather()
		"demo_cave":
			ctl.switch_cave()
		"demo_time":
			ctl.pass_time()
		"demo_save":
			ctl.save_point()
		"demo_load":
			ctl.load_point()
		"demo_language":
			ctl.toggle_language()
		"scenario_prev", "scenario_next":
			var i: int = Scenarios.ORDER.find(ctl.scenario)
			var d := -1 if action == "scenario_prev" else 1
			ctl.load_scenario(Scenarios.ORDER[posmod(i + d, Scenarios.ORDER.size())])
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
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	return sb


## The browser 0.6 crystal shape (src/game.js:721), three times larger.
func _gem(parent: Node, at: Vector2) -> Node2D:
	var g := Node2D.new()
	g.position = at
	parent.add_child(g)
	var shapes := [
		[[0, -37], [-13, -18], [0, 1], [13, -18], "5d9fc2"],
		[[0, -37], [-13, -18], [0, -13], "b6f4e2"],
		[[0, -37], [0, -13], [13, -18], "80ceda"],
		[[-13, -18], [0, -13], [0, 1], "6dbbcc"],
	]
	for s in shapes:
		var p := Polygon2D.new()
		var pts := PackedVector2Array()
		for i in s.size() - 1:
			pts.append(Vector2(s[i][0], s[i][1]) * 3.0)
		p.polygon = pts
		p.color = Color(s[s.size() - 1])
		g.add_child(p)
	return g


func _column(key: String, x: float) -> Dictionary:
	var panel := PanelContainer.new()
	panel.position = Vector2(x, 78)
	panel.custom_minimum_size = Vector2(604, 500)
	panel.add_theme_stylebox_override("panel", _panel_style(COLOR_FOCUS if key == "trial" else COLOR_DIM))
	add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	panel.add_child(box)
	var c := {}
	c["head"] = _label(box, 19, COLOR_FOCUS if key == "trial" else COLOR_TEXT)
	c["cave"] = _label(box, 16, COLOR_DIM)
	var stage := Control.new()
	stage.custom_minimum_size = Vector2(576, 140)
	box.add_child(stage)
	c["gem"] = _gem(stage, Vector2(288, 118))
	c["empty"] = _label(stage, 16, COLOR_DIM)
	c["empty"].position = Vector2(220, 60)
	c["prompt"] = _label(box, 20, COLOR_TEXT)
	c["space"] = _label(box, 18, COLOR_WAIT, true)
	c["reward"] = _label(box, 15, COLOR_DIM)
	c["message"] = _label(box, 17, COLOR_OK, true)
	c["message"].custom_minimum_size = Vector2(576, 48)
	c["state"] = _label(box, 15, COLOR_TEXT, true)
	c["state"].custom_minimum_size = Vector2(576, 0)
	return c


func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = COLOR_BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	_title = _label(self, 22, COLOR_TEXT)
	_title.position = Vector2(24, 12)
	_scenario = _label(self, 16, COLOR_DIM)
	_scenario.position = Vector2(24, 44)
	_cols["trial"] = _column("trial", 24)
	_cols["base"] = _column("base", 652)
	_demo = _label(self, 16, COLOR_FOCUS, true)
	_demo.position = Vector2(24, 592)
	_demo.size = Vector2(1232, 26)
	_help = _label(self, 14, COLOR_DIM, true)
	_help.position = Vector2(24, 630)
	_help.custom_minimum_size = Vector2(1232, 0)
	_help.size = Vector2(1232, 80)


func _bag_line(w, t: Dictionary) -> String:
	return "%s %d/%d · %s %d · XP %d" % [t["bag"], MockCave.used_slots(w.bag), w.slots, t["crystal"], int(w.bag.get("crystal", 0)), w.xp]


func _drops_line(w, t: Dictionary) -> String:
	var parts := PackedStringArray()
	for d in w.drops:
		parts.append("%s ×%d · %s · %s" % [ctl.names().get(d["id"], d["id"]), int(d["amount"]), Claim.text(ctl.lang, d["cave"]), t["left"] % w.drop_seconds_left(d)])
	return "%s: %s" % [t["drops"], "; ".join(parts) if not parts.is_empty() else t["none"]]


func _redraw() -> void:
	if _title == null:
		return
	var lang: String = ctl.lang
	var t: Dictionary = COLUMN_TEXT[lang]
	_title.text = t["title"]
	_scenario.text = "%s · %s" % [Scenarios.title(ctl.scenario, lang), lang.to_upper()]

	var v: Dictionary = ctl.view()
	var tc: Dictionary = _cols["trial"]
	tc["head"].text = t["trial"]
	tc["cave"].text = "%s · %s" % [v["cave"], v["label"]]
	tc["gem"].visible = v["gem_visible"]
	tc["empty"].visible = not v["gem_visible"]
	tc["empty"].text = t["empty"]
	tc["prompt"].text = ("[A] " + v["prompt"]) if v["prompt"] != "" else ""
	tc["space"].text = v["space"]
	tc["reward"].text = v["reward"]
	tc["message"].text = ctl.trial_message
	tc["state"].text = "%s\n%s: %s · %s\n%s" % [_bag_line(ctl.trial, t), t["flag"], str(ctl.trial.is_flag_set(Claim.FLAG)).to_lower(), v["journal"], _drops_line(ctl.trial, t)]

	var b = ctl.base
	var bc: Dictionary = _cols["base"]
	var bvis: bool = ctl.base_gem_visible()
	var bfound: bool = b.is_flag_set(Claim.FLAG)
	bc["head"].text = t["base"]
	bc["cave"].text = Claim.text(lang, b.cave)
	bc["gem"].visible = bvis
	bc["empty"].visible = not bvis
	bc["empty"].text = t["empty"]
	bc["prompt"].text = ("[A] " + Claim.text(lang, "prompt")) if bvis else ""
	bc["space"].text = ""
	bc["reward"].text = Claim.reward_line(b.grant, b.grant_xp, ctl.names(), lang) if bvis else ""
	bc["message"].text = ctl.base_message
	bc["state"].text = "%s\n%s: %s · %s: %s\n%s" % [_bag_line(b, t), t["flag"], str(bfound).to_lower(), Claim.text(lang, "journal_step"), Claim.text(lang, "journal_done" if bfound else "journal_open"), _drops_line(b, t)]

	_demo.text = ctl.demo_message
	_help.text = HELP[lang]
