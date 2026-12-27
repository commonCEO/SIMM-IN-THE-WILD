class_name BossWorld
extends RefCounted
## GAME-009: puts a boss of boss_rules.gd into the world of GAME-006 (combat_rules.gd, region_rules.gd, both copied unchanged).
##
## Off unless enable(w, defs, true) is called; without it the world is that of browser 0.6, frame by frame.
## The boss takes part in 0.6's fighting as one more entity of the cave: swings and arrows find it by the old rules, its health is
## counted here. Hearts, invulnerable seconds, bag, XP and save are those of 0.6.
##
## Call order: arrive(w) after a load, after entering a cave and after enable(); then frame(w, dt, pad, now_ms) instead of Combat.frame.

const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Rules := preload("res://boss_rules.gd")

const TILE := 32.0
const STAND_IN := 1000000.0          # health of the entity that takes the knocks; what is missing after a frame was a knock
const REST := 1.6                    # seconds between the last heart and the new start at the door
const GIFT_REACH := 48.0
const FRIEND_REACH := 66.0


## Switches the encounters on or off. `defs` is the "bosses" part of data/bosses.json. options: {"calm": true} = marked places push
## the boss's fire past Simm without taking a heart (for the youngest).
static func enable(w: Dictionary, defs: Dictionary, on := true, options := {}) -> void:
	w.boss_on = on
	w.boss_defs = defs
	w.boss_options = options
	if on:
		arrive(w)
	else:
		_leave(w)
		w.erase("boss_rest")


## The boss of the place where Simm is now, or "".
static func here(w: Dictionary) -> String:
	if not w.get("boss_on", false) or not Combat._in_cave(w.state):
		return ""
	for id in w.boss_defs:
		if w.boss_defs[id].caveKind == Combat._cave_kind(w.state):
			return id
	return ""


static func record(w: Dictionary, id: String) -> Dictionary:
	var all = w.state.get("bosses", null)
	return Rules.record(all.get(id, null) if all is Dictionary else null)


static func _keep(w: Dictionary, id: String, rec: Dictionary) -> void:
	if not w.state.get("bosses", null) is Dictionary:
		w.state.bosses = {}
	w.state.bosses[id] = rec


## Builds the visit. A page that was loaded inside the hall puts Simm at its door, so that a fight never starts with a loading screen.
static func arrive(w: Dictionary) -> void:
	_leave(w)
	var id := here(w)
	if id == "":
		return
	var def: Dictionary = w.boss_defs[id]
	var rec := record(w, id)
	w.boss = Rules.open(def, rec, 1742 + rec.tries * 977 + int(w.state.day) * 31)
	w.boss_id = id
	var p: Dictionary = w.state.player
	if not rec.won and Rules.in_hall(def, p.x, p.y):
		_to_door(w, def)
	for i in range(w.bats.size() - 1, -1, -1):               # the bats that live in this hall are somewhere else
		var b: Dictionary = w.bats[i]
		if Combat._entity_cave_kind(b) == def.caveKind and _quiet(def, b.x, b.y):
			w.boss_bats.append(b)
			w.bats.remove_at(i)
	if not w.boss.mode in Rules.DONE:
		w.boss_body = {"x": w.boss.x, "y": w.boss.y, "hp": STAND_IN, "phase": 0.0, "hit": 0, "caveKind": def.caveKind, "boss": id}
		w.bats.append(w.boss_body)


static func _leave(w: Dictionary) -> void:
	var body = w.get("boss_body", null)
	if body != null:
		var i := Combat._index_of(w.bats, body)
		if i >= 0:
			w.bats.remove_at(i)
	for b in w.get("boss_bats", []):
		w.bats.append(b)
	w.boss_bats = []
	w.boss_body = null
	w.boss = {}
	w.boss_id = ""


static func _quiet(def: Dictionary, x: float, y: float) -> bool:
	for r in def.get("quiet", []):
		if Rect2(r[0] * TILE, r[1] * TILE, r[2] * TILE, r[3] * TILE).has_point(Vector2(x, y)):
			return true
	return false


static func _to_door(w: Dictionary, def: Dictionary) -> void:
	var at := Rules.place(def.door)
	w.state.player.x = at.x
	w.state.player.y = at.y
	w.state.player.walk = 0
	w.charge = null
	w.arrows.clear()


## One frame of the whole world. Returns what the boss did: the events of Rules.tick and Rules.knock, and
## {"type": "fall"} (no hearts left), {"type": "again"} (Simm stands at the door with all hearts).
static func frame(w: Dictionary, dt: float, pad, now_ms: float) -> Array:
	if not w.get("boss_on", false):
		Combat.frame(w, dt, pad, now_ms)
		return []
	var ev := []
	if w.get("boss_rest", null) != null:                     # a short dark moment, nothing can be pressed
		w.boss_rest.t += dt
		w.keys = {}
		w.invulnerable = 3.0
		Combat.read_pad(w, null, now_ms)
		if w.boss_rest.t >= REST * 0.5 and not w.boss_rest.moved:
			w.boss_rest.moved = true
			_again(w)
		if w.boss_rest.t >= REST:
			w.boss_rest = null
			ev.append({"type": "again"})
		return ev
	if here(w) != w.get("boss_id", ""):                      # entered or left the cave since the last frame
		arrive(w)
	var before := []
	for b in w.bats:
		before.append([b, b.x, b.y])
	Combat.frame(w, dt, pad, now_ms)
	if here(w) != w.get("boss_id", ""):
		arrive(w)
	if w.boss.is_empty() or w.paused or not w.started or w.death != null:
		return ev
	var id: String = w.boss_id
	var def: Dictionary = w.boss_defs[id]
	var f: Dictionary = w.boss
	var p: Dictionary = w.state.player
	for was in before:                                       # other bats do not fly into the quiet part
		var b: Dictionary = was[0]
		if not b.has("boss") and Combat._entity_cave_kind(b) == def.caveKind and _quiet(def, b.x, b.y):
			b.x = was[1]
			b.y = was[2]
	if w.boss_body != null:
		var n: float = STAND_IN - w.boss_body.hp
		w.boss_body.hp = STAND_IN
		if n > 0.0:
			ev.append_array(Rules.knock(f, def, n))
	ev.append_array(Rules.tick(f, def, dt, p))
	for r in def.get("rims", []):                            # a pool with a stone rim: Simm does not step in by accident
		_off(p, Vector2(r[0], r[1]) * TILE, float(r[2]))
	var out := Rules.push_out(f, def, p.x, p.y)
	p.x = out.x
	p.y = out.y
	if w.boss_body != null:
		w.boss_body.x = f.x
		w.boss_body.y = f.y
	for e in ev.duplicate():
		_answer(w, id, def, f, e, ev)
	return ev


static func _off(p: Dictionary, at: Vector2, r: float) -> void:
	var v := Vector2(p.x, p.y) - at
	if v.length() < r:
		v = (v.normalized() if v.length() > 0.01 else Vector2(0, 1)) * r
		p.x = at.x + v.x
		p.y = at.y + v.y


static func _answer(w: Dictionary, id: String, def: Dictionary, f: Dictionary, e: Dictionary, ev: Array) -> void:
	var st: Dictionary = w.state
	match e.type:
		"hurt":
			if w.boss_options.get("calm", false) or w.invulnerable > 0.0:
				e.type = "missed"
			elif st.health - e.hearts <= 0:
				_fall(w, id)
				ev.append({"type": "fall"})
			else:
				Combat.damage_player(w, e.hearts)
		"stage":
			var rec := record(w, id)
			rec.stage = maxi(rec.stage, e.n)
			_keep(w, id, rec)
			Combat.save(w)
		"won":
			var rec := record(w, id)
			rec.won = true
			rec.gift = "waiting"
			rec.day = int(st.day)
			rec.at = [f.x, f.y]
			_keep(w, id, rec)
			_body_off(w)
			w.invulnerable = maxf(w.invulnerable, 3.0)
			Combat.save(w)


static func _body_off(w: Dictionary) -> void:
	var i := Combat._index_of(w.bats, w.boss_body)
	if i >= 0:
		w.bats.remove_at(i)
	w.boss_body = null


## The last heart in the hall. 0.6 would send Simm to the camp, one day later. Here nothing is lost: no item, no day, no way back to walk.
static func _fall(w: Dictionary, id: String) -> void:
	var rec := record(w, id)
	rec.tries += 1
	_keep(w, id, rec)
	w.boss.tries = rec.tries
	w.boss_rest = {"t": 0.0, "moved": false}
	w.charge = null
	Combat._sound(w, "hurt")


static func _again(w: Dictionary) -> void:
	var def: Dictionary = w.boss_defs[w.boss_id]
	w.state.health = Combat.max_health(w.state)
	Rules.calm(w.boss, def)
	w.boss_body.x = w.boss.x
	w.boss_body.y = w.boss.y
	w.boss_body.hp = STAND_IN
	_to_door(w, def)
	w.state.player.face = 1
	Combat.save(w)


# ------------------------------------------------------------------------------------------------ A / E

## What A does beside the boss: {} | {"kind": "gift"} | {"kind": "friend"}, each with x and y.
static func target(w: Dictionary) -> Dictionary:
	if w.get("boss", {}).is_empty() or w.boss.mode != "won" or w.paused or w.death != null:
		return {}
	var def: Dictionary = w.boss_defs[w.boss_id]
	var p := Vector2(w.state.player.x, w.state.player.y)
	var at := Rules.gift_at(def, w.boss)
	if record(w, w.boss_id).gift == "waiting" and p.distance_to(at) < GIFT_REACH:
		return {"kind": "gift", "x": at.x, "y": at.y}
	if p.distance_to(Vector2(w.boss.x, w.boss.y)) < FRIEND_REACH:
		return {"kind": "friend", "x": w.boss.x, "y": w.boss.y}
	return {}


## A or E. Returns "gift" (taken), "full" (no room, it keeps waiting), "friend", or "" after handing over to region_rules.gd.
static func interact(w: Dictionary) -> String:
	if not w.started or w.paused or w.death != null or w.get("boss_rest", null) != null:
		return ""
	var t := target(w)
	if t.is_empty():
		Region.interact(w)
		if w.get("boss_on", false) and here(w) != w.get("boss_id", ""):
			arrive(w)
		return ""
	if t.kind == "friend":
		return "friend"
	var def: Dictionary = w.boss_defs[w.boss_id]
	var rec := record(w, w.boss_id)
	var trial: Dictionary = {"inventory": w.state.inventory.duplicate(true), "bagSlots": w.state.get("bagSlots", 20)}
	if not Rules.take(rec, def, func(item: String, n: int) -> bool: return Combat.add_item(trial, item, n)):
		return "full"
	w.state.inventory = trial.inventory                      # bag, XP and the note that it is taken change together, then one save
	Combat.gain_xp(w.state, float(def.gift.xp))
	_keep(w, w.boss_id, rec)
	Combat.save(w)
	return "gift"
