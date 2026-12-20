extends RefCounted
# GAME-007 ninth slice: three play rules of browser 0.6 that no package
# replayed before. The chest menu's single moves and stack moves (model.js:83,
# :84, :132; game.js:562, :578, :579, :596 to :599, :628), the regrowth of
# resources (model.js:152 to :156; game.js:352, :453, :506, :808; gatherLoose,
# model.js:198) and the speed potion in play (model.js:149, :151; game.js:492,
# :498, :882).
#
# The tenth slice adds drops inside a room: the bag's Drop, the drop lifetime,
# the targets inside a room and A on a drop (its section near the end).
#
# The twelfth slice adds the shore recovery on a page load and one pad read in
# play at a chest with the rod (the section at the end).
#
# Every function is pure: dictionaries and arrays in, new ones out. The browser
# recordings in fixtures/play_route.json, fixtures/room_route.json and
# fixtures/shore_chest_route.json are replayed against these functions in
# tests/run_tests.gd.

const STACK_SIZE := 20
const BAG_SLOTS := 20
# game.js:578, :598 and :347, through tr.
const BAG_FULL_TOAST := "Seljakott on t\u00e4is. Tee ruumi v\u00f5i kasuta hoiukasti."

# --- The bag and the chest -------------------------------------------------

# model.js:83: each item takes ceil(count / 20) slots.
static func used_slots(inventory: Dictionary) -> int:
	var n := 0
	for v in inventory.values():
		n += ceili(float(v) / STACK_SIZE)
	return n

# model.js:84: the id must be a key of the bag, the amount a whole number of at
# least 0, and the bag must not go over its slots (bagSlots, or 20 when unset).
static func can_add(inventory: Dictionary, bag_slots: int, id: String, amount: int) -> bool:
	if not inventory.has(id) or amount < 0:
		return false
	var after := inventory.duplicate()
	after[id] = int(after[id]) + amount
	return used_slots(after) <= (bag_slots if bag_slots > 0 else BAG_SLOTS)

# model.js:132 to :135. names is the list of item ids (model.js names). A
# deposit has no limit; a withdrawal needs the chest's count and room in the
# bag. An emptied chest item stays in the chest at 0.
static func transfer(inventory: Dictionary, chest: Dictionary, id: String, to_chest: bool, amount: int, bag_slots: int, names: Array) -> Dictionary:
	var out := {"ok": false, "inventory": inventory.duplicate(), "chest": chest.duplicate()}
	if not names.has(id) or amount < 1:
		return out
	if to_chest:
		if int(inventory.get(id, 0)) < amount:
			return out
		out.inventory[id] = int(inventory[id]) - amount
		out.chest[id] = int(chest.get(id, 0)) + amount
	else:
		if int(chest.get(id, 0)) < amount or not can_add(inventory, bag_slots, id, amount):
			return out
		out.inventory[id] = int(inventory[id]) + amount
		out.chest[id] = int(chest[id]) - amount
	out.ok = true
	return out

# game.js:578: the amount a stack move takes. Up to 20 of the source's count;
# a withdrawal counts down until the bag can take it, so a full bag gives 0.
static func stack_amount(inventory: Dictionary, chest: Dictionary, id: String, to_chest: bool, bag_slots: int) -> int:
	var source: Dictionary = inventory if to_chest else chest
	var amount: int = mini(STACK_SIZE, int(source.get(id, 0)))
	if not to_chest:
		while amount > 0 and not can_add(inventory, bag_slots, id, amount):
			amount -= 1
	return amount

# game.js:578 (X, and A on a stack button) and game.js:598 (A on a row). On
# success the game saves and opens the chest menu again; on failure it shows the
# bag-full toast, whichever way the move went, and keeps the menu as it is.
static func move(inventory: Dictionary, chest: Dictionary, id: String, to_chest: bool, stack: bool, bag_slots: int, names: Array) -> Dictionary:
	var amount := stack_amount(inventory, chest, id, to_chest, bag_slots) if stack else 1
	var r := transfer(inventory, chest, id, to_chest, amount, bag_slots, names) if amount > 0 else {"ok": false, "inventory": inventory.duplicate(), "chest": chest.duplicate()}
	r["amount"] = amount if r.ok else 0
	r["toast"] = "" if r.ok else BAG_FULL_TOAST
	r["reopen"] = r.ok
	return r

# game.js:579 and :598: a key is "in:id" or "out:id" for a row and the same
# with ":stack" for its stack button.
static func key_parts(key: String) -> Dictionary:
	var p := key.split(":")
	return {"to_chest": p[0] == "in", "id": p[1] if p.size() > 1 else "", "stack": p.size() > 2 and p[2] == "stack"}

# What a press does on a focused key: A on a row moves one, A on a stack button
# and X on either move a stack (game.js:562, :579, :598).
static func press(button: String, key: String) -> Dictionary:
	var k := key_parts(key)
	if button == "x":
		return {"to_chest": k.to_chest, "id": k.id, "stack": true}
	return {"to_chest": k.to_chest, "id": k.id, "stack": k.stack}

# game.js:598: the menu's buttons in order. The bag's items, then the chest's,
# each with a count above 0: the row, then its stack button.
static func chest_keys(inventory: Dictionary, chest: Dictionary) -> Array:
	var keys: Array = []
	for side in [["in:", inventory], ["out:", chest]]:
		for id in side[1]:
			if int(side[1][id]) > 0:
				keys.append(side[0] + id)
				keys.append(side[0] + id + ":stack")
	return keys

# game.js:598: the stack button's number is min(20, the source's count). It
# does not look at the room in the bag.
static func stack_label_count(count: int) -> int:
	return mini(STACK_SIZE, count)

# openModal (game.js): after a move the menu opens again on the same key if it
# is still there; else on the first button (the chest menu has no ready flags).
static func focus_after(saved_key: String, keys: Array) -> String:
	if keys.is_empty():
		return ""
	var keep := keys.find(saved_key)
	return keys[keep] if keep >= 0 else keys[0]

# --- Regrowth --------------------------------------------------------------

# model.js:152 with the forageDefs keys (model.js:185).
const REGROW_TYPES := ["wood", "herbs", "berries", "cactus", "branch", "pebble", "sand"]
const FORAGE_DELAY := {"branch": 360, "pebble": 720, "sand": 360}
const NPC_GAP_WOOD := 56.0
const NPC_GAP := 18.0
const BUILDING_GAP := 30.0

# model.js:153: a dead resource with no time gets one at the first check.
static func first_due(type: String, world_age: float) -> float:
	return world_age + (1080.0 if type == "wood" else 720.0 if type == "pebble" else 360.0)

# The time a resource gets when it dies: a chop or a pick (game.js:352), a pick
# up of a loose one (gatherLoose, model.js:198) or a building put on it
# (game.js:453).
static func death_due(cause: String, type: String, world_age: float) -> float:
	match cause:
		"chop":
			return world_age + (1080.0 if type == "wood" else 360.0)
		"gather":
			return world_age + float(FORAGE_DELAY[type])
		"build":
			return world_age + 360.0
	return -1.0

static func in_yard(home: Dictionary, x: float, y: float) -> bool:
	if not (int(home.get("level", 0)) > 0 or home.get("order") != null):
		return false
	var hx := float(home.x)
	var hy := float(home.y)
	return x > (hx - 3) * 32 and x < (hx + 4) * 32 and y > (hy - 4) * 32 and y < (hy + 5) * 32

# model.js:263.
static func prefab_blocked(home: Dictionary, x: float, y: float) -> bool:
	var hx := float(home.get("x", 24))
	var hy := float(home.get("y", 33))
	return int(home.get("level", 0)) > 0 and x > (hx - 2) * 32 and x < (hx + 3) * 32 and y > (hy - 3) * 32 and y < (hy + 0.4) * 32

# Why a dead resource does not come back at this check, or "" when it does.
# The order is that of model.js:152 to :155. "due" is the time it waits for.
static func regrow_block(r: Dictionary, due: float, world_age: float, home: Dictionary, npcs: Array, buildings: Array) -> String:
	if r.get("in_cave", false):
		return "cave"
	if r.alive:
		return "alive"
	if not REGROW_TYPES.has(r.type):
		return "type"
	if world_age < due:
		return "time"
	if in_yard(home, r.x, r.y):
		return "yard"
	if prefab_blocked(home, r.x, r.y):
		return "prefab"
	var gap := NPC_GAP_WOOD if r.type == "wood" else NPC_GAP
	for n in npcs:
		if Vector2(float(n.x) - r.x, float(n.y) - r.y).length() < gap:
			return "npc"
	for b in buildings:
		if absf((float(b.x) + 0.5) * 32 - r.x) < BUILDING_GAP and absf((float(b.y) + 0.5) * 32 - r.y) < BUILDING_GAP:
			return "building"
	return ""

# One call of regrowResources at a world age. resources: dictionaries with id,
# x, y, type, alive, removed, hp, in_cave. regrowth: the id as a whole number in
# a String ("268") to its time.
# Returns new copies of both.
static func regrow(resources: Array, regrowth: Dictionary, world_age: float, home: Dictionary, npcs: Array, buildings: Array) -> Dictionary:
	var rs: Array = []
	var times := regrowth.duplicate()
	for r0 in resources:
		var r: Dictionary = r0.duplicate()
		if not (r.get("in_cave", false) or r.alive or not REGROW_TYPES.has(r.type)):
			var key := str(int(r.id))
			if not times.has(key):
				times[key] = first_due(r.type, world_age)
			if regrow_block(r, float(times[key]), world_age, home, npcs, buildings) == "":
				r.alive = true
				r.removed = false
				r.hp = 3
				times.erase(key)
		rs.append(r)
	return {"resources": rs, "regrowth": times}

# game.js:506: worldTick counts frame seconds; at 1 or more it is set to 0 (not
# reduced by 1) and the check runs, before advanceTime adds this frame's time.
static func world_tick(tick: float, dt: float) -> Dictionary:
	var t := tick + dt
	return {"tick": 0.0 if t >= 1.0 else t, "check": t >= 1.0}

# game.js:808: resting adds what is left of the day, then the check runs.
static func sleep(world_age: float, time: float, day: int) -> Dictionary:
	return {"world_age": world_age + 360.0 - time, "time": 0.0, "day": day + 1}

# --- The speed potion ------------------------------------------------------

const WALK_SPEED := 105.0
const BOAT_SPEED := 85.0
const SPEED_FACTOR := 1.5
const SPEED_SECONDS := 90.0
const PEACE_SECONDS := 120.0

# game.js:498.
static func move_speed(in_boat: bool, speed_left: float) -> float:
	return (BOAT_SPEED if in_boat else WALK_SPEED) * (SPEED_FACTOR if speed_left > 0 else 1.0)

# model.js:149: a speed potion sets 90 seconds and a peace potion 120, whatever
# is left. Returns the new effects, or null when the id is no such potion or the
# bag has none.
static func drink(effects: Dictionary, id: String, count: int):
	if count < 1:
		return null
	var e := effects.duplicate()
	if id == "speedPotion":
		e["speed"] = SPEED_SECONDS
	elif id == "peacePotion":
		e["peace"] = PEACE_SECONDS
	else:
		return null
	return e

# model.js:151.
static func tick_effects(effects: Dictionary, dt: float) -> Dictionary:
	var e := {}
	for k in effects:
		e[k] = maxf(0.0, float(effects[k]) - dt)
	return e

# One running frame (game.js:882, :492, :498): the effects count down first,
# then the speed is read. A paused frame does neither, as frame() does not call
# update while paused.
static func frame(effects: Dictionary, dt: float, in_boat: bool, paused: bool) -> Dictionary:
	if paused:
		return {"effects": effects.duplicate(), "speed": 0.0}
	var e := tick_effects(effects, dt)
	return {"effects": e, "speed": move_speed(in_boat, float(e.get("speed", 0.0)))}

# --- Drops inside a room (tenth slice) -------------------------------------
# The bag's Drop (game.js:66, model.js:86), the drop lifetime (model.js:4,
# :82), the targets inside a room (interiorTarget, game.js:619 to :623) and
# the choice among them (chooseTarget, game.js:354 to :358), A on a drop
# (game.js:384) and the drops outside (game.js:364) and as drawn (game.js:855).
# Replayed against fixtures/room_route.json.

const DROP_LIFETIME := 600.0
const DROP_AHEAD := 20.0
const DROP_RANGE := 40.0
const ROOM_ITEM_RANGE := 45.0
const ROOM_EXIT_RANGE := 50.0
const TILE := 32.0
const ROOM_EXIT := {"x": 192.0, "y": 256.0}
const ROOM_LABELS := {"chest": "Ava hoiukast", "stairs": "Mine j\u00e4rgmisele korrusele", "bed": "Puhka voodis", "fire": "Valmista toitu", "furnace": "Sulata"}
const EXIT_DOWN := "Mine alumisele korrusele"
const EXIT_OUT := "Mine \u00f5ue"
const ROOM_DROP_PREFIX := "Korja "
const PICKED_UP := "Korjasid oma asjad \u00fcles."
const BAG_FULL := "Seljakott on t\u00e4is."
const DROPPED := "Panid \u00fche maha. A / E korjab selle tagasi."

static func _cave_kind(kind) -> String:
	return str(kind) if kind != null and str(kind) != "" else "forest"

# model.js:86, from the bag's Drop 20 px ahead of Simm along the aim
# (game.js:66). One of the item leaves the bag. The drop keeps the room and
# floor (null and 0 outside a room), the cave flag and kind, and expires 600
# world seconds after the world age it was made at. None in the bag: nothing.
static func drop_item(inventory: Dictionary, id: String, player: Dictionary, aim: Dictionary, world_age: float, room, level: int, in_cave: bool, cave_kind) -> Dictionary:
	if int(inventory.get(id, 0)) < 1:
		return {"ok": false, "inventory": inventory.duplicate()}
	var inv := inventory.duplicate()
	inv[id] = int(inv[id]) - 1
	return {"ok": true, "inventory": inv, "drop": {"id": id, "amount": 1, "x": float(player.x) + float(aim.x) * DROP_AHEAD, "y": float(player.y) + float(aim.y) * DROP_AHEAD,
		"inCave": in_cave, "caveKind": _cave_kind(cave_kind), "room": room, "level": level, "expires": world_age + DROP_LIFETIME}}

# model.js:82: after a running frame's time is added, a drop stays while its
# expires is above the world age. Resting (game.js:808) moves the world age
# without this; the next running frame's update removes what has passed.
static func keep_drops(drops: Array, world_age: float) -> Array:
	var out := []
	for d in drops:
		if float(d.expires) > world_age:
			out.append(d)
	return out

# sameScene (model.js:127) for a room item: its room and floor are the room's.
static func in_room(b: Dictionary, room_id: String, level: int) -> bool:
	return b.get("room") == room_id and int(b.get("level", 0)) == level

static func _dist(px: float, py: float, x: float, y: float) -> float:
	return sqrt((px - x) * (px - x) + (py - y) * (py - y))

# game.js:619 to :623 (interiorTarget), in its order: the drops of this room
# and floor under 40 px; the chest, stairs, bed, fire and furnace of this floor
# under 45 px from the middle of their tile; the way out at (192, 256) under
# 50 px. A label is a list of tr sources joined after tr: a drop's is "Korja "
# and the item's model.js name, two tr calls, so it has no amount and the name
# as written. names maps an item id to its model.js name. ref is the drop's
# index or the item's index; the way out has none.
static func room_candidates(player: Dictionary, drops: Array, items: Array, room_id: String, level: int, names: Dictionary) -> Array:
	var px := float(player.x)
	var py := float(player.y)
	var out := []
	for i in drops.size():
		var d: Dictionary = drops[i]
		if d.get("room") != room_id or int(d.get("level", 0)) != level:
			continue
		var dd := _dist(px, py, float(d.x), float(d.y))
		if dd < DROP_RANGE:
			out.append({"kind": "drop", "x": float(d.x), "y": float(d.y), "d": dd, "ref": i, "label": [ROOM_DROP_PREFIX, str(names.get(d.id, ""))]})
	for i in items.size():
		var b: Dictionary = items[i]
		if not in_room(b, room_id, level) or not ROOM_LABELS.has(b.type):
			continue
		var bx := (float(b.x) + 0.5) * TILE
		var by := (float(b.y) + 0.5) * TILE
		var bd := _dist(px, py, bx, by)
		if bd < ROOM_ITEM_RANGE:
			out.append({"kind": b.type, "x": bx, "y": by, "d": bd, "ref": i, "label": [ROOM_LABELS[b.type]]})
	var ed := _dist(px, py, ROOM_EXIT.x, ROOM_EXIT.y)
	if ed < ROOM_EXIT_RANGE:
		out.append({"kind": "houseExit", "x": ROOM_EXIT.x, "y": ROOM_EXIT.y, "d": ed, "ref": null, "label": [EXIT_DOWN if level else EXIT_OUT]})
	return out

# chooseTarget's score (game.js:356) for a room candidate: the distance less 4
# times how far the candidate lies along the aim. The resource terms never
# apply in a room: interiorTarget makes no resource candidates.
static func score(c: Dictionary, player: Dictionary, aim: Dictionary) -> float:
	var n: float = float(c.d) if float(c.d) != 0.0 else 1.0
	var dot := ((float(c.x) - float(player.x)) * float(aim.x) + (float(c.y) - float(player.y)) * float(aim.y)) / n
	return float(c.d) - dot * 4.0

# game.js:354 to :358: no candidate clears the lock. The lowest score is best;
# on equal scores the earlier candidate stays first, as the browser's sort is
# stable. The locked candidate (same kind, ref and place) is kept while its
# score is at most 2 above the best. The choice becomes the lock.
static func choose(candidates: Array, player: Dictionary, aim: Dictionary, lock) -> Dictionary:
	if candidates.is_empty():
		return {"target": null, "lock": null}
	var best: Dictionary = candidates[0]
	var best_s := score(best, player, aim)
	for c in candidates:
		var s := score(c, player, aim)
		if s < best_s:
			best = c
			best_s = s
	var chosen := best
	if lock != null:
		for c in candidates:
			if c.kind == lock.kind and c.get("ref") == lock.get("ref") and float(c.x) == float(lock.x) and float(c.y) == float(lock.y):
				if score(c, player, aim) <= best_s + 2.0:
					chosen = c
				break
	return {"target": chosen, "lock": {"kind": chosen.kind, "ref": chosen.get("ref"), "x": chosen.x, "y": chosen.y}}

# game.js:384: A on a drop puts its amount in the bag when the bag can take it
# (model.js:84), takes the drop away and toasts PICKED_UP; otherwise nothing
# changes and the toast is BAG_FULL. A full bag still takes an item whose last
# stack has room.
static func pick_up(inventory: Dictionary, bag_slots: int, drops: Array, index: int) -> Dictionary:
	var d: Dictionary = drops[index]
	if not can_add(inventory, bag_slots, d.id, int(d.amount)):
		return {"ok": false, "inventory": inventory.duplicate(), "drops": drops.duplicate(), "toast": BAG_FULL}
	var inv := inventory.duplicate()
	inv[d.id] = int(inv[d.id]) + int(d.amount)
	var rest := drops.duplicate()
	rest.remove_at(index)
	return {"ok": true, "inventory": inv, "drops": rest, "toast": PICKED_UP}

# game.js:364: outside, a drop is a candidate only in the same place (the world,
# or a cave of the same kind) and with no room. Its label is one tr template:
# "Korja ", the name in lower case and the amount in brackets. game.js:5 reads
# names through localizedData, so the name is already in the language before
# toLowerCase: pass the names as read in that language ("Wood" in English), then
# tr the whole label ("Korja wood (1)" gives "Pick up wood (1)").
static func outdoor_drop(d: Dictionary, in_cave: bool, cave_kind) -> bool:
	if bool(d.get("inCave", false)) != in_cave:
		return false
	if in_cave and _cave_kind(d.get("caveKind")) != _cave_kind(cave_kind):
		return false
	return not d.get("room")

static func outdoor_label(d: Dictionary, names: Dictionary) -> String:
	return "Korja %s (%d)" % [str(names.get(d.id, "")).to_lower(), int(d.amount)]

# game.js:855: a drop is drawn in the same place and in the same room and floor
# (no room and floor 0 outside).
static func drawn(d: Dictionary, in_cave: bool, cave_kind, room_id, level: int) -> bool:
	if bool(d.get("inCave", false)) != in_cave:
		return false
	if in_cave and _cave_kind(d.get("caveKind")) != _cave_kind(cave_kind):
		return false
	var dr = d.get("room") if d.get("room") else null
	var r = room_id if room_id else null
	return dr == r and int(d.get("level", 0)) == level

# --- Twelfth slice: the shore on a load, one pad read at a chest -------------

# Math.hypot as V8 computes it: the larger value first divides both, the
# squares are summed with a compensation in argument order, and the root is
# multiplied back. Two centres with the same squared distance can come out one
# unit in the last place apart (fixtures/shore_chest_route.json), so the plain
# sqrt(a * a + b * b) is not used here.
static func js_hypot(a: float, b: float) -> float:
	var m := maxf(absf(a), absf(b))
	if m == 0.0:
		return 0.0
	var sum := 0.0
	var compensation := 0.0
	for v in [absf(a), absf(b)]:
		var r: float = v / m
		var summand := r * r - compensation
		var preliminary := sum + summand
		compensation = (preliminary - sum) - summand
		sum = preliminary
	return sqrt(sum) * m

# game.js:466 to :467: the tile centres within 5 tiles of Simm that blocked
# (a Callable of x, y, game.js:457 to :462 outdoors) lets through, in 0.6's
# order: row by row from the top, left to right in a row, then sorted by
# distance. Array.prototype.sort keeps equal distances in that order (it is
# stable since ES2019), so a tie goes to the upper row and then the left tile;
# distances that differ in the last place are not a tie.
static func shore_points(px: float, py: float, blocked: Callable) -> Array:
	var out := []
	for dy in range(-5, 6):
		for dx in range(-5, 6):
			var x := (floorf(px / 32) + dx + 0.5) * 32
			var y := (floorf(py / 32) + dy + 0.5) * 32
			if not bool(blocked.call(x, y)):
				out.append({"x": x, "y": y, "d": js_hypot(x - px, y - py), "i": out.size()})
	# GDScript's sort is not stable, so the scan index breaks equal distances.
	out.sort_custom(func(a, b): return a.d < b.d or (a.d == b.d and a.i < b.i))
	for q in out:
		q.erase("i")
	return out

# game.js:464 to :468, run by start() (:125) when a page load continues: Simm
# outdoors, not in a boat and standing in water (a Callable of x, y) moves to
# the first of shore_points; with none, Simm stays. Returns the place.
static func recover_shore(player: Dictionary, outside: bool, in_boat: bool, water: Callable, blocked: Callable) -> Dictionary:
	var px := float(player.x)
	var py := float(player.y)
	if not outside or in_boat or not bool(water.call(px, py)):
		return {"x": px, "y": py}
	var pts := shore_points(px, py, blocked)
	if pts.is_empty():
		return {"x": px, "y": py}
	return {"x": pts[0].x, "y": pts[0].y}

# The toasts of beginFishing (game.js:422), as tr sources.
const CAST_TOAST := "\u00d5ng vees\u2026 oota natuke ja hoia paigal."
const PACKED_TOAST := "\u00d5ng on kokku pandud."
const NO_SHORE_TOAST := "Kalap\u00fc\u00fcgiks mine veekogu kaldale."

# One pad read in play applied in order, as far as the chest, the menu and the
# cast go. events: options_rules.gd's pad_frame events for the read, in its
# order, which is 0.6's (game.js:566 to :570): A's interact, X's beginAction,
# then Y's, View's, Menu's and up's menus as openModal events (pad_frame opens
# them as it goes), then RT's beginAction. They must be applied in that order:
# judged against the state after the read, A's interact would be refused by a
# menu that opened later in the same read. st: started, paused, death, cooldown
# (actionCooldown), menu (null or a menu kind), target (the kind of getTarget's
# choice, or null), tool (the id in hand), shore (shorePoint finds water),
# fishing and chest_open (chestOpen is set; closeModal does not clear it,
# game.js:628). Returns a new st with toasts (tr sources) and notes (events
# outside these rules, by name).
#   interact (game.js:379 to :382, :628): refused when not started, paused,
#     down or in its cooldown; on a chest it sets chest_open and opens the
#     chest menu.
#   beginAction (:400): refused when not started, paused or down; with the rod
#     it is beginFishing (:422): a running cast ends with PACKED_TOAST, no water
#     gives NO_SHORE_TOAST, else the cast starts with CAST_TOAST.
#   openModal (:283 to :285): refused when down; ends the cast and pauses.
#   openMain is pad_frame's marker before the openModal it makes; it is a note.
static func apply_read(events: Array, st: Dictionary) -> Dictionary:
	var s := st.duplicate(true)
	s.toasts = []
	s.notes = []
	for step in events:
		var name: String = step[0]
		match name:
			"interact":
				if not s.started or s.paused or s.death or float(s.cooldown) > 0.0:
					continue
				if s.target == "chest":
					s.chest_open = true
					s = _open_modal(s, "chest")
				else:
					s.notes.append("interact:" + str(s.target))
			"beginAction":
				if not s.started or s.paused or s.death:
					continue
				if s.tool != "rod":
					s.notes.append("beginAction:" + str(s.tool))
				elif s.fishing:
					s.fishing = false
					s.toasts.append(PACKED_TOAST)
				elif not s.shore:
					s.toasts.append(NO_SHORE_TOAST)
				else:
					s.fishing = true
					s.toasts.append(CAST_TOAST)
			"openModal":
				s = _open_modal(s, str(step[1]))
			_:
				s.notes.append(name)
	return s

static func _open_modal(s: Dictionary, kind: String) -> Dictionary:
	if s.death:
		return s
	s.fishing = false
	s.paused = true
	s.menu = kind
	return s
