extends RefCounted
## DEMO ONLY. Runs step_policy.gd on one fixture map in the order browser 0.6
## update() runs a frame: time and the jump timer first (also while paused),
## then the pause check, then the action cooldown, then movement. Presses
## arrive between frames, like browser keydown and readPad. Progress lives
## here and stays the same across maps; only the demo spend key changes it.
## A target press is recorded but its action (chop, gather, go ashore) is not
## run. With several targets in range the nearest wins; the browser aim, tool
## and target-lock scoring (src/game.js:354-358) is not modelled.

const Policy := preload("res://step_policy.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Progress := preload("res://fixtures/progress.gd")

var scenario := ""
var terrain: RefCounted
var body: Dictionary = {}
var progress: Dictionary = Progress.make(3)
var lang := "et"
var elapsed := 0.0
var cooldown := 0.0
var paused := false
var speed_effect := false
var last_move: Dictionary = {}
var last_press := ""
var last_target: Dictionary = {}
var counts: Dictionary = {}


func load_scenario(id: String) -> void:
	scenario = id
	terrain = Scenarios.terrain(id)
	reset_position()


func reset_position() -> void:
	body = Scenarios.body(scenario)
	cooldown = 0.0
	paused = false
	last_move = {}
	last_press = ""
	last_target = {}
	counts = {"jump": 0, "target": 0, "refused": 0, "ignored": 0, "paused": 0, "ledge_frames": 0, "blocked_frames": 0}


func leap() -> int:
	return Progress.rank(progress, "leap")


## One frame in browser update() order.
func frame(dt: float, input: Vector2) -> void:
	elapsed += dt
	Policy.tick(body, dt)
	if paused:
		return
	cooldown = maxf(0.0, cooldown - dt)
	last_move = Policy.move(body, input, dt, leap(), elapsed, terrain.height_at, terrain.obstruction_at, speed_effect)
	if last_move.x == Policy.S_LEDGE or last_move.y == Policy.S_LEDGE:
		counts.ledge_frames += 1
	if last_move.x == Policy.S_BLOCKED or last_move.y == Policy.S_BLOCKED:
		counts.blocked_frames += 1


func current_target() -> Dictionary:
	if Policy.boat_has_target(body):
		return {"kind": "boatExit", "label": Policy.TEXT[lang].ashore}
	var best: Dictionary = {}
	var best_d := INF
	for t in terrain.targets():
		if Policy.target_counts(body, t.pos, t.kind, terrain.height_at):
			var d: float = body.pos.distance_to(t.pos)
			if d < best_d:
				best_d = d
				best = t.duplicate()
				best.label = Scenarios.LABEL[lang][t.what]
	return best


## key is Policy.K_INTERACT (E, pad A) or Policy.K_JUMP (F).
func press(key: String) -> String:
	if paused:
		counts.paused += 1
		last_press = "paused"
		return last_press
	var t := current_target()
	last_press = Policy.press(body, key, not t.is_empty(), cooldown, terrain.height_at)
	counts[last_press] += 1
	if last_press == Policy.P_TARGET:
		last_target = t
		if t.kind == "resource":
			cooldown = Policy.COLLECT_COOLDOWN
	return last_press


## Space or pad X with an axe-like tool: browser attack() (src/game.js:403).
func swing() -> bool:
	if paused or cooldown > 0.0:
		return false
	cooldown = Policy.ATTACK_COOLDOWN
	return true


## Browser rotateCamera: no turning in a cave or a room.
func rotate_camera(d: int) -> bool:
	if paused or body.place != Policy.OUTSIDE:
		return false
	body.camera = posmod(int(body.camera) + d, 4)
	return true


func spend_point() -> String:
	return Progress.spend_next(progress)


func toggle_pause() -> void:
	paused = not paused


func toggle_language() -> void:
	lang = "en" if lang == "et" else "et"


func prompt() -> String:
	var t := current_target()
	return Policy.prompt(lang, String(t.get("label", "")), Policy.hint_active(body, elapsed))


func view() -> Dictionary:
	var h: Callable = terrain.height_at
	return {
		"level": int(h.call(body.pos)),
		"jumping": Policy.is_jumping(body),
		"jump_left": float(body.jump),
		"origin": body.jump_origin,
		"ceiling": Policy.ceiling(body, leap(), h),
		"leap": leap(),
		"gather": Progress.rank(progress, "gather"),
		"points": int(progress.points),
		"camera": int(body.camera),
		"boat": bool(body.in_boat),
		"place": String(body.place),
		"cooldown": cooldown,
		"paused": paused,
		"hint": Policy.hint_active(body, elapsed),
		"prompt": prompt(),
		"prompt_visible": not paused,
	}
