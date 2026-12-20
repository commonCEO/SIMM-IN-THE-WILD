## GAME-007 first slice: the browser 0.6 title screen.
##
## A portable copy of what the 0.6 title screen does before the game starts:
## the art gate (src/game.js:880-881), the two title actions by pad (game.js:549,
## :564), by keyboard (game.js:526-530) and by click (game.js:126), the text for a
## found save (game.js:127), start() (game.js:125), startNewGame (game.js:199-207)
## and the new-game question (game.js:291 with closeModal :132 and activateMenu
## :189). Texts are 0.6's own, in Estonian and in English as src/i18n.js gives them.
##
## One object per page load. The caller gives the stored text, the language, the
## fresh state, Simm's start point, the start animals and a terrain; then feeds
## art_loaded() or art_failed(), pad frames, keys and clicks; view() reads the
## screen and the store. events holds what 0.6 does that this module does not run
## (toasts, the shore check, night zombies, clearing the NPC space).
extends RefCounted

const SaveRules := preload("res://save_rules.gd")

const PAD_A := 0
const PAD_B := 1
const PAD_Y := 3
const PAD_MENU := 9
const PAD_UP := 12
const PAD_DOWN := 13
const PAD_LEFT := 14
const PAD_RIGHT := 15
const NIGHT := 300.0           # game.js:125, zombies on a start at night
const BUTTONS := ["startButton", "newGameButton", "pauseButton", "cancelNewGame", "confirmNewGame"]

## src/index.html (start, new_game, load_status, intro) and the tr() strings of
## game.js:125, :127, :206, :287-288, :291, :881, in each language.
const TEXT := {
	"et": {
		"start": "Alusta seiklust \u2192",
		"new_game": "Uus m\u00e4ng ",
		"load_status": "Mets \u00e4rkab\u2026 kohe algab seiklus.",
		"intro": "\u00dcks v\u00e4ike avastaja. Terve maailm v\u00f5imalusi. Leia metsa saladused, ehita oma kodu ja saa s\u00f5braks t\u00e4htedelt saabunud Nupsiga.",
		"continue": "J\u00e4tka seiklust \u2192",
		"intro_found": "Sinu mets, varud ja ehitised on alles. Versioon 0.6.0 ootab uut seiklust.",
		"ready": "WASD + hiir v\u00f5i Xboxi pult \u00b7 A alustab \u00b7 Y uus m\u00e4ng",
		"art_failed": "Uus kunst ei laadunud. V\u00e4rskenda lehte.",
		"welcome_back": "Tere tagasi, Simm!",
		"welcome_new": "Karjon teab, kus koobas peitub. A / E suhtleb v\u00f5i h\u00fcppab. View / I avab men\u00fc\u00fc.",
		"new_adventure": "Uus seiklus algab. Tere tulemast Rohelaande, Simm!",
		"newgame_eyebrow": "UUS ALGUS",
		"newgame_title": "Alustame uut seiklust?",
		"cancelNewGame": "J\u00e4ta praegune seiklus alles",
		"confirmNewGame": "Jah, alusta uut m\u00e4ngu",
	},
	"en": {
		"start": "Start adventure \u2192",
		"new_game": "New game ",
		"load_status": "The forest is waking\u2026 your adventure begins soon.",
		"intro": "One little explorer. A world of possibilities. Discover forest secrets, build a home and befriend Nups from the stars.",
		"continue": "Continue adventure \u2192",
		"intro_found": "Your world, supplies and buildings are saved. Version 0.6.0 awaits a new adventure.",
		"ready": "WASD + mouse or Xbox controller \u00b7 A starts \u00b7 Y new game",
		"art_failed": "The artwork could not load. Please reload the page.",
		"welcome_back": "Welcome back, Simm!",
		"welcome_new": "Karjon knows where the cave is hidden. A / E interacts or jumps. View / I opens the menu.",
		"new_adventure": "A new adventure begins. Welcome to Greenwood, Simm!",
		"newgame_eyebrow": "A FRESH START",
		"newgame_title": "Start a new adventure?",
		"cancelNewGame": "Keep my current adventure",
		"confirmNewGame": "Yes, start a new game",
	},
}

var lang := "et"
var fresh: Dictionary
var start_player: Dictionary
var initial_animals: Array
var terrain

var store = null                 # the text under 'simm-save-v1', or null
var state: Dictionary = {}
var animals: Array = []
var save_found := false
var save_version = 6
var load_threw := ""
## 0.6 stops its own script at load when the merged buildings value is not a list
## (game.js:119 reads state.buildings.some); the title then never comes on.
var script_stopped := false

var assets_ready := false
var started := false
var paused := false
var menu_kind := ""
var menu_buttons: Array = []
var menu_index := 0
var focus = null                 # id of the focused element, "canvas" for the game
var start_text := ""
var start_disabled := true
var new_text := ""
var new_disabled := true
var load_status := ""
var intro := ""
var overlay_hidden := false
var pad_previous := {}
var events: Array = []


func _init(stored, language: String, fresh_state: Dictionary, player: Dictionary, start_animals: Array, world) -> void:
	lang = language
	fresh = fresh_state
	start_player = player
	initial_animals = start_animals
	terrain = world
	store = stored
	var loaded := SaveRules.load_save(stored, fresh, start_player, terrain)
	state = loaded.state
	save_found = loaded.save_found
	save_version = loaded.save_version
	load_threw = loaded.threw
	animals = SaveRules.animals_after_load(state, save_version, save_found, initial_animals, terrain)
	script_stopped = not (state.get("buildings") is Array)
	start_text = t("start")
	new_text = t("new_game")
	load_status = t("load_status")
	intro = t("intro")
	if script_stopped:
		return
	# game.js:127
	if save_found:
		start_text = t("continue")
		intro = t("intro_found")


func t(key: String) -> String:
	return TEXT[lang][key]


func _toast(key: String) -> void:
	events.append(["toast", t(key)])


# ---------- The art gate, game.js:880-881 ----------

func art_loaded() -> void:
	if script_stopped:
		return
	assets_ready = true
	start_disabled = false
	new_disabled = false
	load_status = t("ready")


func art_failed() -> void:
	if script_stopped:
		return
	events.append(["console_error", "Artwork load failed"])
	load_status = t("art_failed")


# ---------- start(), game.js:125 ----------

func start() -> void:
	if not assets_ready:
		return
	events.append(["recover_shore", state.player.x, state.player.y])
	started = true
	if float(state.get("time", 0)) >= NIGHT:
		events.append(["spawn_zombies", state.time])
	overlay_hidden = true
	focus = "canvas"
	_toast("welcome_back" if save_found else "welcome_new")


# ---------- startNewGame, game.js:199-207 ----------

func start_new_game() -> void:
	if not assets_ready:
		return
	state = fresh.duplicate(true)
	state["player"] = start_player.duplicate(true)
	events.append(["clear_npc_space"])
	animals = []
	for a in initial_animals:
		animals.append(a.duplicate(true))
	save_found = false
	close_modal()
	store = SaveRules.save_text(state, animals)
	start()
	_toast("new_adventure")


# ---------- The new-game question, game.js:126, :291, :132, :189 ----------

func open_new_game_question() -> void:
	paused = true
	menu_kind = "newgame"
	menu_buttons = ["cancelNewGame", "confirmNewGame"]
	menu_index = 0
	focus = menu_buttons[0]
	events.append(["modal", "newgame"])


func close_modal() -> void:
	paused = false
	menu_kind = ""
	menu_buttons = []
	focus = "canvas"


func move_menu(step: int) -> void:
	if menu_buttons.is_empty():
		return
	menu_index = clampi(menu_index + step, 0, menu_buttons.size() - 1)
	focus = menu_buttons[menu_index]


func activate_menu() -> void:
	if menu_index < menu_buttons.size():
		click(menu_buttons[menu_index])


## A click on a button by id. A disabled button does nothing.
func click(id: String) -> void:
	if script_stopped:
		return
	match id:
		"startButton":
			if not start_disabled:
				start()
		"newGameButton":
			if not new_disabled:
				if save_found:
					open_new_game_question()
				else:
					start_new_game()
		"cancelNewGame":
			if menu_kind == "newgame":
				close_modal()
		"confirmNewGame":
			if menu_kind == "newgame":
				start_new_game()


# ---------- The pad, game.js:547-572 ----------

## One frame of the pad with the buttons held down in it.
func pad_frame(down: Array) -> void:
	if script_stopped:
		return
	var pressed := func(i: int) -> bool: return i in down and not pad_previous.get(i, false)
	if not assets_ready:
		_remember(down)
		return
	if paused:
		if pressed.call(PAD_B) or pressed.call(PAD_MENU):
			close_modal()
		else:
			# One button per press; 0.6 also repeats a held direction (:556-557).
			# The two buttons sit side by side, so up and down find nothing.
			if pressed.call(PAD_LEFT):
				move_menu(-1)
			elif pressed.call(PAD_RIGHT):
				move_menu(1)
			if pressed.call(PAD_A):
				activate_menu()
	elif not started:
		if pressed.call(PAD_A):
			start()
		if pressed.call(PAD_Y):
			if save_found:
				open_new_game_question()
			else:
				start_new_game()
	_remember(down)


func _remember(down: Array) -> void:
	pad_previous = {}
	for i in down:
		pad_previous[i] = true


# ---------- The keyboard, game.js:526-530 ----------

## One key press. focus_on, when given, is the element focused before it.
func key(code: String, focus_on = null) -> void:
	if script_stopped:
		return
	if focus_on != null:
		focus = focus_on
	var prevented := code in ["Space", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Escape"]
	if paused:
		if code == "Escape":
			close_modal()
		elif code in ["ArrowRight", "KeyD"]:
			move_menu(1)
		elif code in ["ArrowLeft", "KeyA"]:
			move_menu(-1)
		elif code in ["ArrowDown", "KeyS", "ArrowUp", "KeyW"]:
			pass  # side by side: nothing above or below
		elif code == "Enter" or code == "Space":
			prevented = true
			activate_menu()
		return
	if code == "Escape":
		return
	if not started:
		if code == "Enter" and not (focus in BUTTONS):
			start()
		elif code == "Enter" and not prevented and focus in BUTTONS:
			# The browser's own action for Enter on a focused button: a click.
			click(focus)
		return


# ---------- Reading ----------

func stored_summary():
	if store == null:
		return null
	var parsed = JSON.parse_string(store)
	if not (parsed is Dictionary):
		return null
	var st = parsed.get("state", {})
	var inv = st.get("inventory", {}) if st is Dictionary else {}
	return {"version": parsed.get("version"), "day": st.get("day"), "x": st.get("player", {}).get("x"),
		"y": st.get("player", {}).get("y"), "wood": inv.get("wood") if inv is Dictionary else null}


func view() -> Dictionary:
	var modal_buttons := []
	for id in menu_buttons:
		modal_buttons.append([id, t(id)])
	return {
		"started": started, "paused": paused, "menu_kind": menu_kind if menu_kind != "" else null, "save_found": save_found,
		"assets_ready": assets_ready, "focus": focus, "start_text": start_text, "start_disabled": start_disabled,
		"new_text": new_text, "new_disabled": new_disabled, "load_status": load_status, "intro": intro,
		"overlay_hidden": overlay_hidden, "modal_open": menu_kind != "", "modal_buttons": modal_buttons,
		"modal_eyebrow": t("newgame_eyebrow") if menu_kind == "newgame" else null,
		"modal_title": t("newgame_title") if menu_kind == "newgame" else null,
		"day": state.get("day"), "x": state.player.x, "y": state.player.y, "wood": state.inventory.get("wood"),
		"time": state.get("time"), "stored": stored_summary(),
	}


func take_events() -> Array:
	var out := events
	events = []
	return out
