extends RefCounted
## DEMO ONLY. Runs one placeholder map with target_policy.gd in the browser 0.6
## frame order: a press acts when it arrives (keyboard events and pad buttons land
## before the frame), then the frame lowers the cooldown, moves the player, sets
## the aim and asks resolve() for the prompt. The prompt and a press both call
## resolve() on the world of that moment and both store the lock that comes back.
##
## Demo stand-ins, not browser rules: movement at a fixed speed that stops at a
## level change (the real step rule is GAME-004), J / K turning the aim in place
## of the mouse, the mode toggles that set the HUD flags, and the press effects
## (a collected resource is used up at once, a picked drop disappears, Nups and
## the crystal are marked done). Hit points, combat, the bow, fishing, building
## and the menus that an action opens are out of scope.

const Policy := preload("res://target_policy.gd")
const CaseWorld := preload("res://fixtures/case_world.gd")
const Maps := preload("res://fixtures/maps.gd")

const SPEED := 105.0
const MOVE_DEADZONE := 0.18  # left stick, src/game.js readPad
const AIM_STICK := 0.2  # right stick, src/game.js:573
const AIM_TURN := PI / 18.0  # 10 degrees per J / K press
const TOOLS := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]  # src/model.js tools
const MODES := ["play", "build", "fishing", "bow_charge", "ledge_hint"]
const CHARGE_SECONDS := 0.6  # shown as 50 % with the 1.2 s full charge

var map_id := ""
var world: CaseWorld
var lock = null
var lang := "et"
var mode := "play"
var pad := false
var view: Dictionary = {}
var prompt_line := ""
var last_press: Dictionary = {}
var presses: Array = []
var frames := 0


func load_map(id: String) -> void:
	map_id = id
	world = CaseWorld.new(Maps.world(id))
	lock = null
	mode = "play"
	last_press = {}
	presses = []
	frames = 0
	_sync_ui()
	_resolve_view()


func reset() -> void:
	load_map(map_id)


func height_at(x: float, y: float) -> int:
	return world.height_at(x, y)


func snapshot() -> Dictionary:
	_sync_ui()
	return world.snapshot()


func ui() -> Dictionary:
	_sync_ui()
	return world.ui()


func player() -> Vector2:
	return Vector2(float(world.w.player[0]), float(world.w.player[1]))


func aim() -> Vector2:
	return Vector2(float(world.w.aim[0]), float(world.w.aim[1]))


func tool() -> String:
	return world.w.tool


# ---------- frame ----------

## One browser frame after the presses: cooldown, movement, aim, then the prompt.
func frame(dt: float, move: Vector2, stick: Vector2) -> void:
	frames += 1
	var w: Dictionary = world.w
	w.ui.cooldown = max(0.0, float(w.ui.cooldown) - dt)
	if move.length() > 1.0:
		move = move.normalized()
	if move.length() > 0.0:
		_move(move * SPEED * dt)
	if stick.length() > AIM_STICK:
		var a := stick.normalized()
		w.aim = [a.x, a.y]
	elif move.length() > 0.0:
		var m := move.normalized()
		w.aim = [m.x, m.y]
	_sync_ui()
	_resolve_view()


func _move(d: Vector2) -> void:
	var p := player()
	var cave: bool = world.w.place == Policy.CAVE
	var here: int = world.height_at(p.x, p.y)
	if cave or world.height_at(p.x + d.x, p.y) == here:
		p.x += d.x
	if cave or world.height_at(p.x, p.y + d.y) == here:
		p.y += d.y
	world.w.player = [p.x, p.y]


func _sync_ui() -> void:
	var u: Dictionary = world.w.ui
	u.build = mode == "build"
	u.pad = pad
	u.fishing = mode == "fishing"
	u.charge_time = CHARGE_SECONDS if mode == "bow_charge" else -1.0
	u.cliff_hint = mode == "ledge_hint"


func _resolve_view() -> void:
	view = Policy.resolve(world.snapshot(), lock, height_at)
	lock = view.lock
	prompt_line = Policy.prompt(lang, world.ui(), tool(), view.target)


## The prompt text again after a language or mode change, without a new resolve.
func _restate() -> void:
	_sync_ui()
	prompt_line = Policy.prompt(lang, world.ui(), tool(), view.get("target"))


# ---------- presses ----------

## E on the keyboard or A on the pad. Both call the same module function.
func press_interact(source: String) -> Dictionary:
	var r := Policy.press_interact(snapshot(), lock, world.ui(), height_at)
	return _after(source, "interact", r)


## Space on the keyboard or X on the pad. Pad X shoots the bow at once
## (src/game.js:566); Space charges it while held and shoots on release
## (src/game.js:532-534). The hold is out of scope, so Space with the bow is
## only recorded.
func press_x(source: String) -> Dictionary:
	var r: Dictionary
	if source == "space" and tool() == "bow" and mode != "build":
		r = {"action": "space_bow_hold_not_covered", "target": null, "lock": lock,
			"cooldown": float(world.w.ui.cooldown), "tool_ok": null, "hit": null}
	else:
		r = Policy.press_x(snapshot(), lock, world.ui(), height_at)
	return _after(source, "x", r)


func _after(source: String, button: String, r: Dictionary) -> Dictionary:
	lock = r.lock
	world.set_cooldown(r.cooldown)
	var effect := _effect(r)
	last_press = {"source": source, "button": button, "result": r, "effect": effect, "frame": frames}
	presses.append(last_press)
	return r


## Demo stand-ins for what the action changes on the map.
func _effect(r: Dictionary) -> String:
	var t = r.target
	match r.action:
		"collect", "swing_collect":
			if not bool(r.tool_ok):
				return "wrong_tool"
			var s := _source(t.id)
			if s.is_empty():
				return ""
			if bool(s.get("alive", true)):
				s.alive = false
				return "stump" if s.type == "wood" else "used_up"
			s.removed = true
			return "removed"
		"pick_up":
			world.apply({"op": "remove", "id": t.id})
			return "picked"
		"greet_nups":
			world.w.alien_friend = true
			return "nups_friend"
		"take_crystal":
			world.w.crystal_found = true
			return "crystal_taken"
	return ""


func _source(id: String) -> Dictionary:
	for s in world.w.sources:
		if s.id == id:
			return s
	return {}


# ---------- demo toggles ----------

## Next or previous owned tool, as cycleTool (src/game.js:342) on LB / RB.
func cycle_tool(d: int) -> void:
	var owned: Array = world.w.get("owned_tools", [])
	var i: int = TOOLS.find(tool())
	for n in TOOLS.size():
		i = posmod(i + d, TOOLS.size())
		if owned.has(TOOLS[i]):
			break
	world.w.tool = TOOLS[i]
	_restate()


func cycle_mode() -> void:
	mode = MODES[posmod(MODES.find(mode) + 1, MODES.size())]
	_restate()


func turn_aim(d: int) -> void:
	var a := aim().rotated(AIM_TURN * d)
	world.w.aim = [a.x, a.y]


func set_pad(on: bool) -> void:
	if pad != on:
		pad = on
		_restate()


func toggle_language() -> void:
	lang = "en" if lang == "et" else "et"
	_restate()


## The candidate that would win with no lock, for the panel.
func best_without_lock():
	var order = view.get("order")
	if order == null or order.is_empty():
		return null
	return order[0]
