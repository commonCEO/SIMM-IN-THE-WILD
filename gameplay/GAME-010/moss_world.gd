extends RefCounted
## GAME-010: puts the moss creatures of night.gd (GAME-008, copied unchanged) into the world of GAME-006 (combat_rules.gd, region_rules.gd,
## both copied unchanged), in the place of the four human figures of browser 0.6.
##
## How a game calls it, instead of Region.frame:
##   Moss.enable(w)                              once. Loading another save is noticed by itself
##   for e in Moss.frame(w, dt, pad, now_ms):    every frame; it runs Region.frame inside, or the game's own frame when given as `world`
##   Moss.set_calm(w, true)                      the switch "Rahulik oo": nobody comes at night
##   for m in Moss.creatures(w): draw(m)         draw these. Never draw w.zombies: only stand-ins without a picture are in it
## Together with the bosses of GAME-009:   Boss.frame(w, dt, pad, now_ms, Moss.frame)   and then read w.moss_events
##
## Swings, arrows, loot, XP, hearts, safe seconds, defeat and save are those of 0.6. night.gd counts in metres; PX is its scale, so that
## every distance and speed here is the one of 0.6 in pixels.

const Combat := preload("combat_rules.gd")
const Region := preload("region_rules.gd")
const Night := preload("night.gd")

const PX := Night.PX
const TILE := 32.0
const STAND_IN := 1000000.0       # health of the entity that takes the knocks. What is missing after a frame was a knock
const KEEP := 46.0                # px: a stand-in never comes nearer to Simm. A swing reaches 52, and 0.6 would hurt within 25 on its own
const PLACES := 48                # places on the circle around Simm where one can take shape. Four of them are the four sides of 0.6
const LAMPS := ["beacon", "deskLamp", "wallLamp", "yardLamp", "crystalLamp", "frostLamp", "goldLamp"]      # what shines in 0.6, when it stands outside
const LOOT := "zombie"            # the name of the loot in the table of 0.6 (src/model.js 222)


## What night.gd asks camp.gd, answered from the world of 0.6.
class Camp:
	var w := {}
	var options := {"calm": false}
	var s: Dictionary:
		get: return w.state

	func sky() -> Dictionary:
		return {"sky": "night" if w.state.time >= 300 else "day"}


## What night.gd asks yard.gd: the ground of 0.6, in the measure of night.gd.
class Ground:
	const EDGE := []
	var w := {}

	func open(p: Vector2) -> bool:
		return not Combat.blocked(w, p.x / PX, p.y / PX, true, false)

	func free_at(p: Vector2, r: float) -> bool:
		for q in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r)]:
			if not open(p + q): return false
		return true

	func push(p: Vector2, _r: float) -> Vector2:
		return p

	func walk(from: Vector2, by: Vector2) -> Vector2:            # moveEnemy(), game.js:475: one axis after the other
		var p := from
		if open(Vector2(p.x + by.x, p.y)): p.x += by.x
		if open(Vector2(p.x, p.y + by.y)): p.y += by.y
		return p

	func path(_from: Vector2, to: Vector2) -> PackedVector2Array:   # straight on, as in 0.6
		return PackedVector2Array([to])


class BigNight extends "night.gd":
	## A creature takes shape on the circle of 0.6 around Simm (game.js:473) and Nups slows it (game.js:474 and 475).
	func _shape(e: Dictionary, simm: Vector2, lights: Array, out: Array) -> void:
		_edge.clear()
		for i in PLACES: _edge.append(simm + Vector2.from_angle(TAU * i / PLACES) * START)
		super(e, simm, lights, out)

	func _walk(e: Dictionary, dt: float, simm: Vector2, lights: Array, out: Array) -> void:
		if c.w.terrain.is_sheltered(c.w):                        # closed walls protect: isSheltered(), game.js:456 and 475
			e.look = simm - e.at
			return
		var slow := 1.0
		if Combat.slowed(c.w, {"x": e.at.x / PX, "y": e.at.y / PX}):
			slow = maxf(0.25, 0.6 - 0.08 * Combat._skill(c.w.state, "star"))
		super(e, dt * slow, simm, lights, out)


## Switches the creatures on. Without it, or after `on` = false, frame() only hands over to the game: browser 0.6, frame by frame.
static func enable(w: Dictionary, on := true, options := {}) -> void:
	if not on:
		if w.get("moss", null) != null:
			for e in w.moss.night.list: _body_off(w, e)
		w.moss = null
		return
	var camp := Camp.new()
	camp.options.merge(options, true)
	var ground := Ground.new()
	w.moss = {"camp": camp, "ground": ground, "night": BigNight.new(camp, ground), "simm": w.state.player}
	w.moss_events = []
	_no_figures(w)


static func set_calm(w: Dictionary, on: bool) -> void:
	w.moss.camp.options.calm = on


static func is_calm(w: Dictionary) -> bool:
	return w.get("moss", null) != null and w.moss.camp.options.calm


## What there is to draw, in pixels of 0.6: n (0 to 3, which of the four), x, y, look (where to), melt (0 whole, 1 only mist), moving (0 to 1), state.
static func creatures(w: Dictionary) -> Array:
	if w.get("moss", null) == null or not Combat.is_outside(w): return []
	return w.moss.night.list.filter(func(e): return e.state != "mist").map(func(e):
		return {"n": e.n, "x": e.at.x / PX, "y": e.at.y / PX, "look": e.look.normalized(), "melt": minf(1.0, e.melt), "moving": e.moving, "state": e.state})


## Every light that keeps them away: the torch in the hand, a burning fire, a lamp outside.
static func lights(w: Dictionary) -> Array:
	var out := []
	var p: Dictionary = w.state.player
	if Combat.tool_id(w) == "torch": out.append({"at": Vector2(p.x, p.y) * PX, "r": Night.TORCH})
	for b in w.state.buildings:
		if b.type == "fire" and b.get("fuel", 0) > 0 or b.type in LAMPS:
			out.append({"at": Vector2(b.x + 0.5, b.y + 0.5) * TILE * PX, "r": Night.light_of(b.type)})
	return out


## One frame of the whole world. `world` is the game's own frame with the arguments (w, dt, pad, now_ms); without it Region.frame runs.
## Returns what happened, {kind, x, y}: night (with `calm`), shape, oh (the light has found one), mist, touch (one heart), hit, last (the
## second hit: loot and XP are given already), leave. The same list stands in w.moss_events until the next frame.
static func frame(w: Dictionary, dt: float, pad, now_ms: float, world := Callable()) -> Array:
	var go: Callable = world if world.is_valid() else Callable(Region, "frame")
	if w.get("moss", null) == null:
		go.call(w, dt, pad, now_ms)
		return []
	w.moss_events = []
	var m: Dictionary = w.moss
	var night = m.night
	_stand(w)
	go.call(w, dt, pad, now_ms)
	if not is_same(m.simm, w.state.player):                  # another save: its night begins anew, as in 0.6 (game.js:125)
		m.simm = w.state.player
		for e in night.list: _body_off(w, e)
		night.clear()
		night.came = -1
	_no_figures(w)
	m.camp.w = w
	m.ground.w = w
	_knocks(w, night)
	if w.started and not w.paused and w.death == null:
		if Combat.is_outside(w):
			var p := Vector2(w.state.player.x, w.state.player.y) * PX
			night.safe = w.invulnerable + dt                     # one clock for everything that hurts
			for e in night.step(dt, p, lights(w), w.build_type != null):
				_tell(w, e)
				if e.kind == "touch": Combat.damage_player(w)
		else:                                                    # in a cave or a house nobody follows, and nobody waits at the door
			for e in night.list:
				if e.state == "gone": continue
				e.state = "mist"
				e.melt = 1.0
				e.t = Night.AGAIN - Night.FIRST - 0.6 * e.n
	elif w.death != null and w.death.restored:               # the next morning after the last heart: nobody waits
		for e in night.list: _body_off(w, e)
		night.clear()
	_stand(w)
	m.camp.w = {}                                            # w holds m: nothing in m may hold w
	m.ground.w = {}
	return w.moss_events


static func _tell(w: Dictionary, e: Dictionary) -> void:
	var out := {"kind": e.kind}
	if e.has("at"):
		out.x = e.at.x / PX
		out.y = e.at.y / PX
	if e.has("calm"): out.calm = e.calm
	w.moss_events.append(out)


## 0.6 puts its four figures into the list at dusk and at the start (game.js:125, 473, 508). They never stay.
static func _no_figures(w: Dictionary) -> void:
	for i in range(w.zombies.size() - 1, -1, -1):
		if not w.zombies[i].has("moss") and not w.zombies[i].has("boss"): w.zombies.remove_at(i)


static func _body_off(w: Dictionary, e: Dictionary) -> void:
	if e.get("body", null) == null: return
	var i := Combat._index_of(w.zombies, e.body)
	if i >= 0: w.zombies.remove_at(i)
	e.body = null


## One entity for each creature that a swing or an arrow can hit, where 0.6 looks for it (game.js:409).
static func _stand(w: Dictionary) -> void:
	var p := Vector2(w.state.player.x, w.state.player.y)
	for i in range(w.zombies.size() - 1, -1, -1):            # whoever has left the list of night.gd
		if w.zombies[i].has("moss") and not w.moss.night.list.any(func(e): return is_same(e.get("body", null), w.zombies[i])): w.zombies.remove_at(i)
	for e in w.moss.night.list:
		if e.state in ["mist", "gone"] or e.hits >= Night.HITS or not Combat.is_outside(w):
			_body_off(w, e)
			continue
		if e.get("body", null) == null:
			e.body = {"x": 0.0, "y": 0.0, "hp": STAND_IN, "hit": 0, "moss": e.n}
			w.zombies.append(e.body)
		var at: Vector2 = e.at / PX
		var d := at.distance_to(p)
		at = p + (at - p).normalized() * maxf(d, KEEP + d * 0.04) if d > 0.01 else p + Vector2(KEEP, 0)      # the nearest one stays the nearest
		e.body.x = at.x
		e.body.y = at.y


static func _knocks(w: Dictionary, night) -> void:
	var p := Vector2(w.state.player.x, w.state.player.y) * PX
	for e in night.list:
		if e.get("body", null) == null: continue
		var n: float = STAND_IN - e.body.hp
		e.body.hp = STAND_IN
		if n > 0.0:
			e.hits = minf(Night.HITS, e.hits + n)
			if e.hits >= Night.HITS:                             # as in night.hit(): moss and mist, gone for this night
				night._go(e, "oh")
				e.poof = true
				_tell(w, {"kind": "last", "at": e.at})
				Combat.drop_loot(w, {"x": e.at.x / PX, "y": e.at.y / PX}, LOOT)
				Combat.gain_xp(w.state, Night.XP)
				Combat.save(w)
			else:
				e.at = night.yard.walk(e.at, (e.at - p).normalized() * 0.40)
				_tell(w, {"kind": "hit", "at": e.at})
		elif Combat._index_of(w.zombies, e.body) < 0:            # somebody took it out, such as a boss whose hall stays quiet
			e.body = null
			night._go(e, "mist")
			_tell(w, {"kind": "mist", "at": e.at})
