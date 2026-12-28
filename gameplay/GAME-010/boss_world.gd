extends RefCounted
## GAME-009: puts a boss of boss_rules.gd into the world of GAME-006 (combat_rules.gd, region_rules.gd, both copied unchanged).
##
## Off unless enable(w, defs, true) is called; without it frame() only hands over to region_rules.gd: browser 0.6, frame by frame.
## The boss takes part in 0.6's fighting as one more creature: swings and arrows find it by the old rules, its health is counted here.
## Hearts, invulnerable seconds, bag, XP and save are those of 0.6.
##
## How a game calls it, instead of Region.frame and Region.key_down:
##   Boss.enable(w, defs)                        once; loading another save or walking into a cave is noticed by itself
##   for e in Boss.frame(w, dt, pad, now_ms):    every frame; it runs Region.frame inside, or the game's own frame when given as `world`
##   Boss.key_down(w, code, repeat)              every key; key_up stays Region.key_up
## A and E ask the boss first (the present, a friendly word) and go on to region_rules.gd when there is nothing.

const Combat := preload("combat_rules.gd")
const Region := preload("region_rules.gd")
const Rules := preload("boss_rules.gd")

const TILE := 32.0
const STAND_IN := 1000000.0          # health of the entity that takes the knocks; what is missing after a frame was a knock
const REST := 1.6                    # seconds between the last heart and the new start at the door
const GIFT_REACH := 48.0
const FRIEND_REACH := 66.0
const SWING_REACH := 52.0            # game.js:410 counts from the middle of a creature, which is right for a bat
const WIDE := 20.0                   # a boss is wider: so much further away a swing still lands
const ARROW_WIDE := 24.0             # and so far beside the middle an arrow still lands (0.6: 20 from the middle)
const OUT_OF_SIGHT := 320.0        # px: the window of the PC version shows about 200 px up and down
const OUTSIDE_RANGE := 960.0         # a boss of the open land is there when its hall is nearer than this
const TOUCH := 28.0                  # game.js:475 hurts Simm within 25 of a creature. The stand-in never comes this near


## Switches the encounters on or off. `defs` is the "bosses" part of data/bosses.json. options: {"calm": true} = marked places push
## the boss's fire past Simm without taking a heart (for the youngest). A record with mistakes is reported and left out.
static func enable(w: Dictionary, defs: Dictionary, on := true, options := {}) -> void:
	w.boss_on = on
	w.boss_defs = {}
	for id in defs:
		var bad := Rules.check(defs[id])
		if bad.is_empty():                                   # a present that the bag does not know would look like a full bag for ever
			for thing in defs[id].gift.items:
				if not w.state.inventory.has(thing):
					bad.append("the bag does not know the present %s" % thing)
		if bad.is_empty():
			w.boss_defs[id] = defs[id]
		else:
			push_warning("boss %s is left out: %s" % [id, ", ".join(bad)])
	w.boss_options = options
	if on:
		arrive(w, true)
	else:
		_leave(w)
		w.erase("boss_rest")


## The boss of the place where Simm is now, or "". With several in one place it is the one whose hall is nearest.
static func here(w: Dictionary) -> String:
	if not w.get("boss_on", false):
		return ""
	var where := ""
	if Combat._in_cave(w.state):
		where = Combat._cave_kind(w.state)
	elif Combat.is_outside(w):
		where = "outside"
	var best := ""
	var least := OUTSIDE_RANGE if where == "outside" else INF
	var p := Vector2(w.state.player.x, w.state.player.y)
	for id in w.boss_defs:
		if w.boss_defs[id].where != where:
			continue
		var room := Rules.hall(w.boss_defs[id])
		var d := p.distance_to(p.clamp(room.position, room.end))
		if not _appears(w, id, d):
			continue
		if d < least:
			least = d
			best = id
	return best


## A boss with "appears" comes only when that note is true in the save, such as "crystalFound": the first way to the crystal of 0.6 stays
## as it was. When the note becomes true while Simm is there, the boss waits until the hall is out of sight and never pops up.
static func _appears(w: Dictionary, id: String, far: float) -> bool:
	var note: String = w.boss_defs[id].get("appears", "")
	if note == "" or w.get("boss_id", "") == id:
		return true
	if not w.has("boss_waits"):
		w.boss_waits = {}
	if not bool(w.state.get(note, false)):
		w.boss_waits[id] = true
		return false
	if w.boss_waits.has(id) and far <= OUT_OF_SIGHT:
		return false
	w.boss_waits.erase(id)
	return true


## The list of 0.6 in which swings and arrows look: the bats of a cave, outside the creatures of the night, which are never saved.
static func _others(w: Dictionary, def: Dictionary) -> Array:
	return w.zombies if def.where == "outside" else w.bats


static func _is_here(b: Dictionary, def: Dictionary) -> bool:
	return def.where == "outside" or Combat._entity_cave_kind(b) == def.where


static func record(w: Dictionary, id: String) -> Dictionary:
	var all = w.state.get("bosses", null)
	return Rules.record(all.get(id, null) if all is Dictionary else null)


static func _keep(w: Dictionary, id: String, rec: Dictionary) -> void:
	if not w.state.get("bosses", null) is Dictionary:
		w.state.bosses = {}
	w.state.bosses[id] = rec


## Builds the visit. A page that was loaded inside the hall puts Simm at its door, so that a fight never starts with a loading screen.
static func arrive(w: Dictionary, fresh := false) -> void:
	_leave(w)
	w.boss_rest = null
	fresh = fresh or not is_same(w.get("boss_simm", null), w.state.player)
	w.boss_simm = w.state.player                            # a new one after every load
	var id := here(w)
	if id == "":
		return
	var def: Dictionary = w.boss_defs[id]
	var rec := record(w, id)
	w.boss = Rules.open(def, rec, 1742 + rec.tries * 977 + int(w.state.day) * 31)
	w.boss_id = id
	var p: Dictionary = w.state.player
	if fresh and not rec.won and Rules.in_hall(def, p.x, p.y):      # not when Simm steps out of a house that stands in the hall
		_to_door(w, def)
	for i in range(w.bats.size() - 1, -1, -1):               # the bats that live in this hall are somewhere else
		var b: Dictionary = w.bats[i]
		if def.where != "outside" and _is_here(b, def) and _quiet(def, b.x, b.y):
			w.boss_bats.append(b)
			w.bats.remove_at(i)
	if not w.boss.mode in Rules.DONE:
		w.boss_body = {"x": w.boss.x, "y": w.boss.y, "hp": STAND_IN, "phase": 0.0, "hit": 0, "boss": id}
		if def.where != "outside":
			w.boss_body.caveKind = def.where
		_others(w, def).append(w.boss_body)


static func _leave(w: Dictionary) -> void:
	_body_off(w)
	if is_same(w.get("boss_simm", null), w.state.player):          # after a load 0.6 has built all its bats anew
		w.bats.append_array(w.get("boss_bats", []))
	w.boss_bats = []
	w.boss = {}
	w.boss_id = ""


static func _quiet(def: Dictionary, x: float, y: float) -> bool:
	for r in def.get("quiet", []):
		if Rect2(r[0] * TILE, r[1] * TILE, r[2] * TILE, r[3] * TILE).has_point(Vector2(x, y)):
			return true
	return false


## The door, or the nearest place beside it when somebody has built something there. Never inside the hall.
static func _free_near(w: Dictionary, def: Dictionary, at: Vector2) -> Vector2:
	for r in 40:
		for i in (24 if r else 1):
			var q := at + Vector2.from_angle(PI + TAU * i / 24.0) * r * 8.0
			if Rules.in_hall(def, q.x, q.y) or Combat.blocked(w, q.x, q.y): continue
			var ways := 0                                    # a gap between two chests is no place to stand
			for k in 8:
				var n := q + Vector2.from_angle(TAU * k / 8.0) * 12.0
				if not Combat.blocked(w, n.x, n.y): ways += 1
			if ways >= 5: return q
	return at


static func _to_door(w: Dictionary, def: Dictionary) -> void:
	var at := _free_near(w, def, Rules.place(def.door))
	w.state.player.x = at.x
	w.state.player.y = at.y
	w.state.player.walk = 0
	w.charge = null
	w.arrows.clear()


## One frame of the whole world. `world` is the game's own frame with the arguments (w, dt, pad, now_ms); without it Region.frame runs.
## Returns what the boss did: the events of Rules.tick and Rules.knock, {"type": "fall"} (no hearts left), {"type": "again"} (Simm stands
## at the door with all hearts), and for A or E {"type": "gift"} (taken), {"type": "full"} (no room, it waits), {"type": "greet"} (the friend).
static func frame(w: Dictionary, dt: float, pad, now_ms: float, world := Callable()) -> Array:
	var go: Callable = world if world.is_valid() else Callable(Region, "frame")
	if not w.get("boss_on", false):
		go.call(w, dt, pad, now_ms)
		return []
	if not is_same(w.get("boss_simm", null), w.state.player) or here(w) != w.get("boss_id", ""):
		arrive(w)                                            # another save, or Simm came into a cave or left it
	var ev := []
	if w.boss_rest != null:                                  # a short dark moment, nothing can be pressed
		w.boss_rest.t += dt
		w.invulnerable = 3.0
		Combat.read_pad(w, null, now_ms)
		if w.boss_rest.t >= REST * 0.5 and not w.boss_rest.moved:
			w.boss_rest.moved = true
			_again(w)
		if w.boss_rest.t >= REST:
			w.boss_rest = null
			ev.append({"type": "again"})
		return ev
	pad = _ask(w, pad, ev)
	_place_body(w, dt)
	var facing := _facing(w)
	if facing:                                              # hunger waits: in front of a boss only marked places take hearts
		w.state.starve = 0
	var well: bool = w.death == null
	var before := []
	if w.boss_id != "":
		for b in w.bats + w.zombies + w.animals:
			before.append([b, b.x, b.y])
	# A knock moves a creature 12 along the aim (game.js:415), and one that comes within 25 hurts (game.js:475). When Simm strikes while looking away,
	# the stand-in would be pushed onto Simm: beside a boss nothing hurts but the warned attacks, which are counted below.
	var near: bool = w.boss_body != null and w.invulnerable <= 0.0 \
		and Vector2(w.boss_body.x - w.state.player.x, w.boss_body.y - w.state.player.y).length() < TOUCH + 14.0
	if near:
		w.invulnerable = dt + 0.001
	go.call(w, dt, pad, now_ms)
	if near:
		w.invulnerable = 0.0
	if not is_same(w.boss_simm, w.state.player) or here(w) != w.boss_id:
		arrive(w)
	if facing and well and w.death != null and w.boss_id != "":   # the last heart in the hall, whatever took it
		w.death = null
		_fall(w, w.boss_id)
		ev.append({"type": "fall"})
	if w.boss.is_empty() or w.paused or not w.started or w.death != null or w.boss_rest != null:
		return ev
	var id: String = w.boss_id
	var def: Dictionary = w.boss_defs[id]
	var f: Dictionary = w.boss
	var p: Dictionary = w.state.player
	for was in before:                                       # other creatures do not come into the quiet part
		var b: Dictionary = was[0]
		if not b.has("boss") and _is_here(b, def) and _quiet(def, b.x, b.y) and not _quiet(def, was[1], was[2]):
			b.x = was[1]
			b.y = was[2]
	if def.where == "outside":                               # and the night puts none there
		for i in range(w.zombies.size() - 1, -1, -1):
			if not w.zombies[i].has("boss") and _quiet(def, w.zombies[i].x, w.zombies[i].y):
				w.zombies.remove_at(i)
	if w.boss_body != null:
		var n: float = STAND_IN - w.boss_body.hp
		w.boss_body.hp = STAND_IN
		if n > 0.0 and Rules.in_hall(def, p.x, p.y):          # an arrow from outside the hall does nothing: the boss could not answer
			ev.append_array(Rules.knock(f, def, n))
	ev.append_array(Rules.tick(f, def, dt, p))
	for r in def.get("rims", []):                            # a pool with a stone rim: Simm does not step in by accident
		_off(p, Vector2(r[0], r[1]) * TILE, float(r[2]))
	var out := Rules.push_out(f, def, p.x, p.y)
	if not Combat.blocked(w, out.x, out.y) or Combat.blocked(w, p.x, p.y):      # never into a chest that stands beside the boss
		p.x = out.x
		p.y = out.y
	_place_body(w, 0.0)                                      # keys strike between two frames
	for e in ev.duplicate():
		_answer(w, id, def, f, e, ev)
	return ev


## 0.6 looks at one point of a creature. A boss is as wide as its body, so that point moves inside the body: towards Simm when a swing
## would fall just short, towards an arrow that flies past the middle.
static func _place_body(w: Dictionary, dt: float) -> void:
	var b = w.get("boss_body", null)
	if b == null or w.boss.is_empty():
		return
	var others := _others(w, w.boss_defs[w.boss_id])
	if Combat._index_of(others, b) < 0:                      # 0.6 empties the list of the night at dusk and at dawn
		others.append(b)
	var f: Dictionary = w.boss
	var c := Vector2(f.x, f.y)
	var p := Vector2(w.state.player.x, w.state.player.y)
	var at := c + (p - c).normalized() * clampf(p.distance_to(c) - SWING_REACH + 1.0, 0.0, WIDE)
	for a in w.arrows:
		var q := Vector2(a.x + a.vx * dt, a.y + a.vy * dt + 10.0)          # game.js:477 aims 10 above the feet
		var r := c + (q - c).limit_length(ARROW_WIDE)
		if q.distance_to(c) < 20.0 + ARROW_WIDE and r.distance_to(p) > TOUCH:
			at = r
	b.x = at.x
	b.y = at.y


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
		"knock":                                             # noted at once, so that every later save has it
			var rec := record(w, id)
			rec.left = maxf(0.001, snappedf(f.hp / f.max, 0.001))
			_keep(w, id, rec)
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
	var body = w.get("boss_body", null)
	if body != null:
		for list in [w.bats, w.zombies]:
			var i := Combat._index_of(list, body)
			if i >= 0:
				list.remove_at(i)
	w.boss_body = null


## Simm is in the hall of a boss that is not a friend yet, or in its door.
static func _facing(w: Dictionary) -> bool:
	if w.boss_id == "" or w.boss.mode in Rules.DONE:
		return false
	var def: Dictionary = w.boss_defs[w.boss_id]
	var p: Dictionary = w.state.player
	return Rules.in_hall(def, p.x, p.y) or Rules.place(def.door).distance_to(Vector2(p.x, p.y)) < 64.0


## The last heart in the hall. 0.6 would send Simm to the camp, one day later. Here nothing is lost: no item, no day, no way back to walk.
## What lasts is done and saved at once, only the walk to the door waits for the dark moment.
static func _fall(w: Dictionary, id: String) -> void:
	var rec := record(w, id)
	rec.tries += 1
	_keep(w, id, rec)
	w.boss.tries = rec.tries
	w.boss_rest = {"t": 0.0, "moved": false}
	w.charge = null
	w.state.health = Combat.max_health(w.state)
	w.state.hunger = maxf(w.state.hunger, 40.0)
	w.state.starve = 0
	Combat.save(w)
	Combat._sound(w, "hurt")


static func _again(w: Dictionary) -> void:
	var def: Dictionary = w.boss_defs[w.boss_id]
	Rules.calm(w.boss, def)
	w.boss_body.x = w.boss.x
	w.boss_body.y = w.boss.y
	w.boss_body.hp = STAND_IN
	_to_door(w, def)
	w.state.player.face = 1
	Combat.save(w)


# ------------------------------------------------------------------------------------------------ A / E

## What A does beside the boss: {} | {"kind": "gift"} | {"kind": "friend"}, each with x and y. The waiting present comes first, a word with
## the friend last: a thing that lies there, a crystal or the way out goes before it.
static func target(w: Dictionary) -> Dictionary:
	if w.get("boss", {}).is_empty() or w.boss.mode != "won" or w.paused or w.death != null:
		return {}
	var def: Dictionary = w.boss_defs[w.boss_id]
	var p := Vector2(w.state.player.x, w.state.player.y)
	var at := Rules.gift_at(def, w.boss)
	if record(w, w.boss_id).gift == "waiting":               # no word with the friend before that: the sign would hide the present
		return {"kind": "gift", "x": at.x, "y": at.y} if p.distance_to(at) < GIFT_REACH else {}
	if p.distance_to(Vector2(w.boss.x, w.boss.y)) < FRIEND_REACH and Region.get_target(w).is_empty():
		return {"kind": "friend", "x": w.boss.x, "y": w.boss.y}
	return {}


## A on the controller, asked before the world sees it. A press that the boss answered is hidden from the world until A is let go.
static func _ask(w: Dictionary, pad, ev: Array):
	if w.get("boss_said", "") != "":                         # E, since the last frame
		ev.append({"type": w.boss_said})
	w.boss_said = ""
	var a: bool = pad != null and pad.get("buttons", []).has(0)
	if a and not w.get("boss_a", false) and w.assets_ready:
		var said := use(w)
		w.boss_a_ours = said != ""
		if said != "":
			ev.append({"type": said})
	w.boss_a = a
	if not a or not w.get("boss_a_ours", false):
		return pad
	pad = pad.duplicate()
	pad.buttons = pad.buttons.filter(func(b): return b != 0)
	return pad


## The keyboard. E asks the boss first; everything else goes to region_rules.gd.
static func key_down(w: Dictionary, code: String, repeat := false) -> void:
	if code == "KeyE" and not repeat and w.get("boss_on", false):
		w.boss_said = use(w)
		if w.boss_said != "":
			return
	Region.key_down(w, code, repeat)


## Uses what target() names. Returns "gift" (taken), "full" (no room, it keeps waiting), "greet", or "" when the boss has nothing for Simm.
static func use(w: Dictionary) -> String:
	if not w.started or w.paused or w.death != null or w.get("boss_rest", null) != null:
		return ""
	var t := target(w)
	if t.is_empty():
		return ""
	if t.kind == "friend":
		return "greet"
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
