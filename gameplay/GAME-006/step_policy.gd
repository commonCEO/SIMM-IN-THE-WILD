extends RefCounted
## GAME-004 step policy: the browser 0.6 rule for walking, jumping and Leap on
## logical terrain levels. Sources: src/game.js:61 (jump), :382 (A / E with no
## target jumps), :455-462 (blocked), :497-499 (move and step), :481-482
## (prompts) and src/model.js:124 (canStep), :151 (jump timer). Static
## functions only. No Godot world scale, art, collision shapes or saves.
##
## Units: one logical tile is 1.0, which is 32 browser pixels. Levels are
## integers. The caller passes two checks:
##   height_at: Callable(Vector2) -> int, the terrain level at a point.
##   obstruction_at: Callable(Vector2) -> String, one of the O_* values.
## The PC build can answer both from its own terrain and colliders.
##
## A body is a Dictionary made by new_body(). The functions read and change it
## in place, the way browser 0.6 changes state.player and state.jump.

const TILE_PX := 32.0
const JUMP_SECONDS := 0.65
const LEDGE_HINT_SECONDS := 1.2
const WALK_PX_PER_S := 105.0
const BOAT_PX_PER_S := 85.0
const SPEED_EFFECT := 1.5
const STICK_DEADZONE := 0.18
const LEAP_MAX := 2
## Cooldowns set by browser 0.6 after an action (src/game.js:383 and :403).
const COLLECT_COOLDOWN := 0.28
const ATTACK_COOLDOWN := 0.35

## Target ranges from getTarget (src/game.js:364-366), in tiles.
const RANGE := {
	"drop": 40.0 / 32.0,
	"resource": 45.0 / 32.0,
	"chest": 42.0 / 32.0,
	"crystal": 48.0 / 32.0,
	"exit": 48.0 / 32.0,
}

## Where the body is. Browser isOutside() is "not in a cave and not in a room".
## Rooms are not modelled here.
const OUTSIDE := "outside"
const CAVE := "cave"

## Obstruction answers. Trees and rocks are not obstructions in 0.6.
const O_FREE := ""
const O_EDGE := "edge"
const O_WATER := "water"
const O_SEA := "sea"
const O_SOLID := "solid"

## Results of a press.
const P_TARGET := "target"
const P_JUMP := "jump"
const P_REFUSED := "refused"
const P_IGNORED := "ignored"

## Results of one axis of a move.
const S_OK := "ok"
const S_BLOCKED := "blocked"
const S_LEDGE := "ledge"

## The two keys. "interact" is E on the keyboard and A on the pad. "jump" is F
## on the keyboard. Browser 0.6 has no separate jump button on the pad.
const K_INTERACT := "interact"
const K_JUMP := "jump"

const TEXT := {
	"et": {
		"jump": "A / E · Hüppa",
		"ledge": "Kõrgusaste · A / E või F · Hüppa üles",
		"target": "A / E · %s",
		"ashore": "Astu kaldale",
	},
	"en": {
		"jump": "A / E · Jump",
		"ledge": "Ledge · A / E or F · Jump up",
		"target": "A / E · %s",
		"ashore": "Go ashore",
	},
}


static func new_body(pos: Vector2, place := OUTSIDE, in_boat := false) -> Dictionary:
	return {
		"pos": pos,
		"place": place,
		"in_boat": in_boat,
		"camera": 0,
		"jump": 0.0,
		"jump_origin": null,
		"jumps": 0,
		"hint_until": 0.0,
	}


static func is_jumping(body: Dictionary) -> bool:
	return body.jump > 0.0


## Highest level a jump from origin may land on with this Leap rank.
static func allowance(origin: int, leap: int) -> int:
	return origin + 1 + leap


## Highest level the body may step onto now. Walking: its own level, so any
## descent is fine. Jumping: the takeoff level plus one plus Leap, even after
## it has already climbed during this jump (src/model.js:124).
static func ceiling(body: Dictionary, leap: int, height_at: Callable) -> int:
	var here := int(height_at.call(body.pos))
	if not is_jumping(body):
		return here
	var origin = body.jump_origin
	return allowance(here if origin == null else int(origin), leap)


static func can_step(body: Dictionary, to: Vector2, leap: int, height_at: Callable) -> bool:
	return int(height_at.call(to)) <= ceiling(body, leap, height_at)


## Browser blocked() for the outside and the cave. In a cave only the cave
## walls count. Outside the map edge always blocks; a boat may only move on
## sea water; on foot any water or solid thing blocks.
static func is_blocked(body: Dictionary, to: Vector2, obstruction_at: Callable) -> bool:
	var o := String(obstruction_at.call(to))
	if body.place == CAVE:
		return o != O_FREE
	if o == O_EDGE:
		return true
	if body.in_boat:
		return o != O_SEA
	return o != O_FREE


## Browser jump(): no new jump while one is running and none in a boat. The
## takeoff level is stored once, at takeoff.
static func try_jump(body: Dictionary, height_at: Callable) -> bool:
	if body.jump > 0.0 or body.in_boat:
		return false
	body.jump_origin = int(height_at.call(body.pos))
	body.jump = JUMP_SECONDS
	body.jumps += 1
	return true


## One fresh press of a key. interact() returns early during the action
## cooldown; a target in range wins over the jump; with no target it jumps.
## F always tries to jump, cooldown or target.
static func press(body: Dictionary, key: String, has_target: bool, cooldown: float, height_at: Callable) -> String:
	if key == K_INTERACT:
		if cooldown > 0.0:
			return P_IGNORED
		if has_target:
			return P_TARGET
	return P_JUMP if try_jump(body, height_at) else P_REFUSED


## Browser tickEffects runs every frame before the pause check, so the jump
## timer also runs while the game is paused.
static func tick(body: Dictionary, dt: float) -> void:
	body.jump = maxf(0.0, float(body.jump) - dt)


## Keyboard plus left stick, as in update() and readPad(). Each stick axis
## under the deadzone counts as zero.
static func input_vector(left: bool, right: bool, up: bool, down: bool, stick: Vector2) -> Vector2:
	var sx := stick.x if absf(stick.x) > STICK_DEADZONE else 0.0
	var sy := stick.y if absf(stick.y) > STICK_DEADZONE else 0.0
	return Vector2(float(right) - float(left) + sx, float(down) - float(up) + sy)


## Browser rotateVector (src/model.js:125).
static func rotate_vector(v: Vector2, quarter: int) -> Vector2:
	match posmod(quarter, 4):
		1:
			return Vector2(-v.y, v.x)
		2:
			return Vector2(-v.x, -v.y)
		3:
			return Vector2(v.y, -v.x)
	return v


## Tiles per second.
static func speed(body: Dictionary, speed_effect := false) -> float:
	var px := BOAT_PX_PER_S if body.in_boat else WALK_PX_PER_S
	return px * (SPEED_EFFECT if speed_effect else 1.0) / TILE_PX


## One frame of movement. Input longer than 1 is shortened to 1; outside it is
## turned by the camera. The x axis moves first, then y is checked from the
## new x. A ledge refusal outside starts the 1.2 s ledge hint at now.
static func move(body: Dictionary, input: Vector2, dt: float, leap: int, now: float,
		height_at: Callable, obstruction_at: Callable, speed_effect := false) -> Dictionary:
	var n := input.length()
	if n <= 0.0:
		return {"moved": false, "x": "", "y": ""}
	var v := input / n if n > 1.0 else input
	v = rotate_vector(v, -int(body.camera) if body.place == OUTSIDE else 0)
	var s := speed(body, speed_effect)
	var start: Vector2 = body.pos
	var nx: float = start.x + v.x * s * dt
	var ny: float = start.y + v.y * s * dt
	var rx := _step(body, Vector2(nx, start.y), leap, now, height_at, obstruction_at)
	if rx == S_OK:
		body.pos = Vector2(nx, body.pos.y)
	var ry := _step(body, Vector2(body.pos.x, ny), leap, now, height_at, obstruction_at)
	if ry == S_OK:
		body.pos = Vector2(body.pos.x, ny)
	return {"moved": body.pos != start, "x": rx, "y": ry, "dir": v}


static func _step(body: Dictionary, to: Vector2, leap: int, now: float, height_at: Callable, obstruction_at: Callable) -> String:
	if is_blocked(body, to, obstruction_at):
		return S_BLOCKED
	if body.place == OUTSIDE and not can_step(body, to, leap, height_at):
		body.hint_until = now + LEDGE_HINT_SECONDS
		return S_LEDGE
	return S_OK


static func hint_active(body: Dictionary, now: float) -> bool:
	return float(body.hint_until) > now


## getTarget candidate(): in range, and outside only on the body's own level.
## A thing on a ledge above or below is not a target, so it cannot take the
## press meant for a jump. In a cave the level is not checked.
static func target_counts(body: Dictionary, at: Vector2, kind: String, height_at: Callable) -> bool:
	if body.pos.distance_to(at) >= float(RANGE.get(kind, 0.0)):
		return false
	return body.place == CAVE or int(height_at.call(at)) == int(height_at.call(body.pos))


## In a boat browser 0.6 always has a target (go ashore, or the whale), so
## A / E never jumps there.
static func boat_has_target(body: Dictionary) -> bool:
	return bool(body.in_boat)


## The interaction prompt with no build mode, fishing or bow charge
## (src/game.js:481-482). target_label is already in the shown language.
static func prompt(lang: String, target_label: String, hint: bool) -> String:
	var t: Dictionary = TEXT[lang]
	if target_label != "":
		return t.target % target_label
	if hint:
		return t.ledge
	return t.jump
