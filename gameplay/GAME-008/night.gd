extends RefCounted
# Who comes at night: four small creatures of moss and mist. Rules only: no nodes, no input, no files.
# Numbers are from browser 0.6 (src/game.js 456 to 477) unless a line says PROPOSAL. Lengths there are pixels at 105 pixels a second
# for Simm; here Simm walks 1.9 m a second, so PX keeps every distance and speed in the same proportion to Simm.
#   var night = Night.new(camp, yard)
#   for e in night.step(dt, simm, lights, waiting): ...      e.kind: come | shape | oh | mist | touch | leave
#   lights: [{at, r}], see light_of(). waiting: true while Simm talks or builds

const PX := 1.9 / 105.0
const MANY := 4                          # spawnZombies(): one on each side of Simm
const START := 260.0 * PX
const SPEED := 23.0 * PX                 # moveEnemy(): Simm is 4.6 times as fast
const FLEE := 55.0 * PX                  # out of the light
const FIRE := 150.0 * PX                 # scaredByFire(): this far a burning fire protects
const TORCH := 110.0 * PX                # and this far the torch in the hand. PROPOSAL: every lamp as well, or a child has to learn which light counts
const TOUCH := 25.0 * PX
const REACH := 52.0 * PX                 # attack(): any creature this near is hit, whichever way Simm looks
const HITS := 2
const SAFE := 2.0                        # damagePlayer(): nobody hurts Simm again so soon, 3 with the skill "guardian"

const XP := 8
const LEFT := {"cloth": 2, "bone": 1}   # drops of "zombie" (src/model.js 222). It lies there until Simm walks over it and has room

const BODY := 0.20                       # PROPOSAL from here on
const MELT := 1.0                        # seconds in the light until only mist is left. In 0.6 they run away from it
const AGAIN := 10.0                      # seconds as mist, then it takes shape again where it is dark
const FIRST := 2.0                       # so long after nightfall nobody is there yet: time to read the sign
const SHAPE := 1.2                       # seconds to take shape. It cannot touch anybody meanwhile
const ROOM := 2.8                        # it never takes shape nearer to Simm than this: seven seconds of walking. START is wider than this clearing
const SHY := 0.12                        # it stops this far in front of a light and looks
const APART := 0.55                      # two of them keep this distance

var c
var yard
var list := []                           # {n, at, hits, state: shape | walk | oh | back | mist | gone, melt: 0..1, t, look, moving}
var safe := 0.0
var came := -1                           # the day whose night has begun
var _edge := []                          # places at the edge of the clearing
var _paths := {}                         # n -> [seconds left, way]


func _init(camp, ground) -> void:
	c = camp
	yard = ground
	var e: Array = yard.EDGE
	for i in e.size():
		var a: Vector2 = e[i]
		var b: Vector2 = e[(i + 1) % e.size()]
		var n := maxi(1, roundi(a.distance_to(b) / 0.35))
		for j in n: _edge.append(a.lerp(b, float(j) / n))


static func light_of(id: String) -> float:
	return FIRE if id in ["fire", "beacon"] else TORCH


func calm() -> bool:
	return c.options.calm


func is_lit(p: Vector2, lights: Array, more := 0.0) -> bool:
	for l in lights:
		if p.distance_to(l.at) < l.r + more: return true
	return false


func clear() -> void:
	# a new adventure, or sleep: nobody is there
	list.clear()
	_paths.clear()
	safe = 0.0


func step(dt: float, simm: Vector2, lights := [], waiting := false) -> Array:
	var out := []
	safe = maxf(0.0, safe - dt)
	var dark: bool = c.sky().sky == "night"
	if not dark: came = -1
	elif came != c.s.day:
		came = c.s.day
		out.append({"kind": "night", "calm": calm()})
		if not calm(): _come(simm, lights)
	for e in list.duplicate():
		e.t += dt
		e.moving = 0.0
		if (not dark or calm()) and e.state != "gone":                     # dawn, or the switch: they go as they came
			if e.state != "mist": out.append({"kind": "leave", "at": e.at})
			e.state = "gone"
		match e.state:
			"gone":
				e.melt = minf(1.0, e.melt + dt / MELT)
				if e.melt >= 1.0: list.erase(e)
			"mist":
				e.melt = 1.0
				if e.t >= AGAIN: _shape(e, simm, lights, out)
			"shape":
				e.melt = maxf(0.0, 1.0 - e.t / SHAPE)
				if is_lit(e.at, lights): _oh(e, out)
				elif e.melt == 0.0: _go(e, "walk")
			"oh":
				e.melt += dt / MELT
				if not e.poof:                                             # it steps back and gets slower. From the border it escapes, from the middle it does not
					e.moving = clampf(1.0 - e.melt, 0.0, 1.0)
					e.at = yard.walk(e.at, _out_of(e.at, lights) * FLEE * e.moving * dt)
				if e.melt >= 1.0:
					out.append({"kind": "mist", "at": e.at})
					_go(e, "gone" if e.hits >= HITS else "mist")
				elif e.hits < HITS and not e.poof and not is_lit(e.at, lights, SHY / 2.0): _go(e, "back")      # a little dark is not enough, or it would flicker at the border
			"back":
				e.melt = maxf(0.0, e.melt - dt / MELT)
				if is_lit(e.at, lights, SHY): e.at = yard.walk(e.at, _out_of(e.at, lights) * FLEE * dt)
				if is_lit(e.at, lights): _oh(e, out)
				elif e.melt == 0.0: _go(e, "walk")
			"walk":
				if is_lit(e.at, lights): _oh(e, out)
				elif not waiting: _walk(e, dt, simm, lights, out)
	return out


func _go(e: Dictionary, state: String) -> void:
	e.state = state
	e.t = 0.0


func _oh(e: Dictionary, out: Array) -> void:
	# the light has found it
	if e.state != "back": out.append({"kind": "oh", "at": e.at})
	_go(e, "oh")


func _come(simm: Vector2, lights: Array) -> void:
	list.clear()
	_paths.clear()
	for i in MANY:
		list.append({"n": i, "at": Vector2.ZERO, "hits": 0, "state": "mist", "melt": 1.0, "t": AGAIN - FIRST - 0.6 * i, "look": Vector2.DOWN, "moving": 0.0, "poof": false})
		list[i].at = simm + Vector2.RIGHT.rotated(i * PI / 2.0) * START    # where it would like to be. _shape() finds the place


func _shape(e: Dictionary, simm: Vector2, lights: Array, out: Array) -> void:
	# At the edge of the clearing, in the dark, not next to Simm or another one, as near as possible to where it was.
	# When every place is lit it stays mist: a clearing full of lamps is a safe one.
	var best := Vector2.INF
	for q in _edge:
		var p: Vector2 = yard.push(q, BODY)
		if p.distance_to(simm) < ROOM or is_lit(p, lights, SHY) or not yard.free_at(p, BODY): continue
		if list.any(func(o): return o != e and o.state != "mist" and p.distance_to(o.at) < APART * 1.5): continue
		if best == Vector2.INF or p.distance_to(e.at) < best.distance_to(e.at): best = p
	if best == Vector2.INF:
		e.t = AGAIN - 1.0
		return
	e.at = best
	e.look = simm - best
	e.poof = false
	_go(e, "shape")
	e.melt = 1.0
	out.append({"kind": "shape", "at": best})


func _walk(e: Dictionary, dt: float, simm: Vector2, lights: Array, out: Array) -> void:
	e.look = simm - e.at
	if e.at.distance_to(simm) < TOUCH: return _touch(e, out)
	var way := _way(e, dt, simm)
	if way == Vector2.ZERO: return
	for o in list:
		var d: Vector2 = e.at - o.at
		if o != e and o.state != "mist" and d.length() < APART: way += d.normalized() * (1.0 - d.length() / APART) * 1.5
	var to: Vector2 = yard.walk(e.at, way.limit_length(1.0) * SPEED * dt)
	if is_lit(to, lights, SHY) and not is_lit(e.at, lights, SHY): return     # it knows the light: it stays in the dark and looks
	if is_lit(to, lights, SHY): to = yard.walk(e.at, _out_of(e.at, lights) * FLEE * dt)
	e.moving = clampf(to.distance_to(e.at) / (SPEED * dt), 0.0, 1.0) if dt > 0.0 else 0.0
	e.at = to


func _out_of(p: Vector2, lights: Array) -> Vector2:
	var way := Vector2.ZERO
	for l in lights:
		if p.distance_to(l.at) < l.r + SHY: way += (p - l.at).normalized()
	return way.normalized()


func _way(e: Dictionary, dt: float, simm: Vector2) -> Vector2:
	# Round tents and trees. Behind closed walls no way leads to Simm: then it stays where it is, as in 0.6
	var q: Array = _paths.get(e.n, [0.0, PackedVector2Array(), false])
	q[0] -= dt
	if q[0] <= 0.0:
		q[1] = yard.path(e.at, simm)
		q[0] = 0.5 + 0.07 * e.n
		q[2] = q[1].size() > 0 and q[1][-1].distance_to(simm) < 0.45
	_paths[e.n] = q
	if not q[2]: return Vector2.ZERO
	var p: PackedVector2Array = q[1]
	while p.size() > 1 and p[0].distance_to(e.at) < 0.10: p.remove_at(0)
	q[1] = p
	return (p[0] - e.at).normalized() if p.size() > 1 else (simm - e.at).normalized()


func _touch(e: Dictionary, out: Array) -> void:
	# One heart, and the creature itself is so startled that it turns to mist. In 0.6 it stays and takes a heart every two seconds
	if safe > 0.0: return
	safe = SAFE + (1.0 if int(c.s.skills.get("guardian", 0)) > 0 else 0.0)
	out.append({"kind": "touch", "at": e.at})
	_oh(e, [])
	e.poof = true


func near(simm: Vector2) -> Dictionary:
	# which one a swing would reach
	var best := {}
	for e in list:
		if e.state in ["mist", "gone"] or e.hits >= HITS or e.at.distance_to(simm) >= REACH: continue
		if best.is_empty() or e.at.distance_to(simm) < best.at.distance_to(simm): best = e
	return best


func hit(simm: Vector2) -> Dictionary:
	# A swing. The first one makes it hop back, with the second it falls apart into moss and mist and does not come back this night
	var e := near(simm)
	if e.is_empty(): return {}
	e.hits = mini(HITS, e.hits + 1 + int(c.s.skills.get("combat", 0)) + (1 if c.s.gear.get("axe", false) and c.tool_id() == "axe" else 0))
	if e.hits >= HITS:
		_go(e, "oh")
		e.poof = true
		return {"at": e.at, "last": true}
	e.at = yard.walk(e.at, (e.at - simm).normalized() * 0.40)
	return {"at": e.at, "last": false}
