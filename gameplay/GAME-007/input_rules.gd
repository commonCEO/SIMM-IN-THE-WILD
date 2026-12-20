extends RefCounted
## GAME-007 fourth slice: the input browser 0.6 reads that the second slice's
## options_rules.gd does not: the pointer on the canvas and on menu buttons
## (src/game.js:162, :536, :539-540), key up, blur, a hidden page and pagehide
## (:534-535), and the camera turn's own rule and toast (:60).
##
## Pure rules, no scene and no nodes. Positions are pairs of floats [x, y],
## not Vector2, since Vector2 is single precision and 0.6 works in doubles.
## The terrain is the caller's: `pointer_world` asks a Callable for the height
## at each point, as 0.6 asks model.js's heightAt.
##
## What is not here: what each call does (the action and the bow, GAME-004D;
## placing, GAME-005C; the menus, their owners), the keys and the pad in the
## nine states of G7-24 (options_rules.gd), and the whale game's own rules
## (GAME-006).

const Options := preload("res://options_rules.gd")

const HEIGHT_STEP := 12.0        # :536, sy + heightAt * 12
const HEIGHT_PASSES := 3         # :536
const FACE_TURN := 0.15          # :539, |aim.x| above this turns Simm

const TEXT := {
	"et": {
		"view": "Vaade: ",
		"names": ["P\u00d5HI", "IDA", "L\u00d5UNA", "L\u00c4\u00c4S"],
		"tail": " \u00b7 Z/V v\u00f5i D-pad \u2190/\u2192",
	},
	"en": {
		"view": "View: ",
		"names": ["NORTH", "EAST", "SOUTH", "WEST"],
		"tail": " \u00b7 Z/V or D-pad \u2190/\u2192",
	},
}


## model.js:125. A quarter turn of a point; only swaps and signs, so it is exact.
## A turn that is not a whole number falls through to the last case, as in 0.6.
static func rotate_vector(x: float, y: float, quarter) -> Array:
	var q := fposmod(float(quarter), 4.0)
	if q == 0.0:
		return [x, y]
	if q == 1.0:
		return [-y, x]
	if q == 2.0:
		return [-x, -y]
	return [y, -x]


## :536. The screen point under the pointer, turned back by the camera, then
## lifted by the height under it three times outdoors.
## `rect`: the canvas box (left, top, width, height); `view`: the world size
## the canvas shows (`viewport`); `cam`: the view's top left.
static func pointer_world(client_x: float, client_y: float, rect: Dictionary, view_w: float, view_h: float,
		cam_x: float, cam_y: float, camera, outside: bool, height_at: Callable) -> Array:
	var sx: float = (client_x - float(rect.left)) * view_w / float(rect.width) + cam_x
	var sy: float = (client_y - float(rect.top)) * view_h / float(rect.height) + cam_y
	var turn = -camera if outside else 0
	var pos := rotate_vector(sx, sy, turn)
	if outside:
		for i in HEIGHT_PASSES:
			pos = rotate_vector(sx, sy + float(height_at.call(pos[0], pos[1])) * HEIGHT_STEP, turn)
	return pos


## :539. A pointer move with any movement takes the mouse as the input, aims
## from Simm to the point and turns Simm when the aim is more than 0.15 to a
## side. A move of 0, 0 changes nothing (returns {}). On Simm's own point the
## aim is 0, 0, since the length 0 is replaced by 1.
static func pointer_move(movement_x: float, movement_y: float, pos: Array, player_x: float, player_y: float, face: int) -> Dictionary:
	if movement_x == 0.0 and movement_y == 0.0:
		return {}
	var dx: float = pos[0] - player_x
	var dy: float = pos[1] - player_y
	var n := Options.js_hypot(dx, dy)
	if n == 0.0 or is_nan(n):
		n = 1.0
	var aim := [dx / n, dy / n]
	var new_face := face
	if absf(aim[0]) > FACE_TURN:
		new_face = -1 if aim[0] < 0.0 else 1
	return {"input_mode": "mouse", "aim": aim, "face": new_face, "pointer": pos}


## :540. A press on the canvas: nothing before the start, in a menu or with Simm
## down; otherwise the mouse is the input, the canvas takes the focus and the
## pointer, and the press places at the pointer while building or starts the
## action. `pos` is pointer_world's answer for the press.
static func pointer_down(started: bool, paused: bool, death: bool, building: bool, pointer_id: int, pos: Array) -> Dictionary:
	if not started or paused or death:
		return {"calls": []}
	var calls := [["focus", "canvas"], ["capture", pointer_id]]
	if building:
		calls.append(["place", pos[0], pos[1]])
	else:
		calls.append(["beginAction"])
	return {"calls": calls, "input_mode": "mouse"}


## :540. pointerup is endAction itself, in every state (0.6 hands it the
## event, which endAction at :401 does not read); pointercancel only drops the
## bow's charge.
static func pointer_up() -> Array:
	return [["endAction"]]


static func pointer_cancel() -> Dictionary:
	return {"charge": null, "calls": []}


## :162. Moving over a menu button that is not the focused one focuses it,
## without scrolling. Returns the button to focus, or -1.
static func menu_pointer_move(button: int, focused: int, movement_x: float, movement_y: float) -> int:
	if (movement_x != 0.0 or movement_y != 0.0) and button >= 0 and button != focused:
		return button
	return -1


## :534. Key up marks the key up (the key stays in the table as false); Space
## also lets go of the whale and ends the action, in every state.
static func key_up(keys: Dictionary, code: String) -> Dictionary:
	var k := keys.duplicate()
	k[code] = false
	if code == "Space":
		return {"keys": k, "whale_held": false, "calls": [["endAction"]]}
	return {"keys": k, "calls": []}


## :535. Blur empties the keys, drops the charge and saves. A visibility change
## also resets the frame clock (`last`), and saves only when the page is hidden.
## pagehide only saves.
static func blur() -> Dictionary:
	return {"keys": {}, "charge": null, "calls": [["save"]]}


static func visibility_change(hidden: bool) -> Dictionary:
	return {"keys": {}, "charge": null, "last": 0.0, "calls": [["save"]] if hidden else []}


static func page_hide() -> Dictionary:
	return {"calls": [["save"]]}


## :60. The camera turn: refused, silently, in a cave or a room; otherwise one
## step round the four views, the pointer forgotten, a redraw and the toast.
## A camera that is not a whole number (only a save written elsewhere can have
## one) steps by 1 and names the view "undefined", as 0.6 does.
static func rotate_camera(camera, in_cave: bool, interior: bool, d: int, lang: String) -> Dictionary:
	if interior or in_cave:
		return {"camera": camera, "calls": [], "pointer_cleared": false}
	var after = fmod(float(camera) + d + 4.0, 4.0)
	if float(camera) == floorf(float(camera)):
		after = int(after)
	var t: Dictionary = TEXT[lang]
	var name := "undefined"
	if typeof(after) == TYPE_INT:
		name = t.names[after]
	return {"camera": after, "calls": [["draw"], ["toast", t.view + name + t.tail]], "pointer_cleared": true}
