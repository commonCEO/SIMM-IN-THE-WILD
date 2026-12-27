class_name BossRules
extends RefCounted
## GAME-009: the rules of a boss encounter for children. Pure: no nodes, no files, no clock, no save.
##
## Everything that makes one boss different from the next stands in a data record (data/bosses.json): its hall, its attacks, how long
## it warns, when it rests, how much it holds out, what it gives. This file only knows the order of things:
##
##   sleep -> wake -> (pause -> warn -> strike) for every attack of the pattern -> tired -> again ... -> cool -> won
##
## Promises that hold for every boss, checked in tests/run_tests.gd:
## - Nothing hurts without a warning. The place that will be hit is fixed when the warning begins and does not follow Simm.
## - Never more than one attack at a time. Touching a boss does not hurt, it only stands in the way.
## - The boss hurts only inside its hall. Walking out is always possible and ends the attack.
## - When Simm runs out of hearts nothing is lost, and what was reached (a new stage) stays reached.
##
## Units are those of browser 0.6: pixels, 32 to a tile, x to the right, y towards the viewer, seconds.

const TILE := 32.0
const DONE := ["cool", "won"]
const DEAF := ["sleep", "wake", "turn", "cool", "won"]     # a knock does not count in these


# ------------------------------------------------------------------------------------------------ the saved record

## What the save keeps for one boss. A missing or damaged record becomes a fresh one.
static func record(saved) -> Dictionary:
	var r := {"won": false, "gift": "none", "tries": 0, "stage": 0, "day": 0, "at": []}
	if not saved is Dictionary:
		return r
	var won = saved.get("won", false)
	r.won = won is bool and won
	r.tries = _count(saved.get("tries", 0))
	r.stage = _count(saved.get("stage", 0))
	r.day = _count(saved.get("day", 0))
	if r.won:                                              # won, and no gift noted: it still waits, it is never lost
		r.gift = "taken" if str(saved.get("gift", "")) == "taken" else "waiting"
	var at = saved.get("at", [])
	if at is Array and at.size() == 2 and _number(at[0]) and _number(at[1]):
		r.at = [float(at[0]), float(at[1])]
	return r


static func _number(v) -> bool:
	return (v is int or v is float) and is_finite(float(v))


static func _count(v) -> int:
	return clampi(int(v), 0, 9999) if _number(v) else 0


# ------------------------------------------------------------------------------------------------ the fight

## A new visit to the hall. `rec` is record(), `seed_` any whole number (the same number gives the same fight).
static func open(def: Dictionary, rec: Dictionary, seed_ := 1) -> Dictionary:
	var stage := clampi(int(rec.stage), 0, def.stages.size() - 1)
	var home := place(def.home)
	var f := {"mode": "sleep", "t": 0.0, "d": 0.0, "x": home.x, "y": home.y, "face": PI / 2, "stage": stage, "step": 0,
		"hp": _hp(def, stage), "max": float(def.health), "attack": "", "shapes": [], "struck": false, "away": 0.0,
		"tries": int(rec.tries), "seed": seed_ & 0x7fffffff}
	if rec.won:
		f.mode = "won"
		f.hp = 0.0
		if rec.at.size() == 2:
			f.x = rec.at[0]
			f.y = rec.at[1]
	return f


static func place(tile: Array) -> Vector2:
	return Vector2(tile[0], tile[1]) * TILE


static func hall(def: Dictionary) -> Rect2:
	return Rect2(place(def.hall), Vector2(def.hall[2], def.hall[3]) * TILE)


static func in_hall(def: Dictionary, x: float, y: float) -> bool:
	return hall(def).has_point(Vector2(x, y))


## The health at which a stage begins.
static func _hp(def: Dictionary, stage: int) -> float:
	return float(def.health) * float(def.stages[stage].from)


## How much longer the boss warns after `tries` lost visits: 1.0, then a step more each time up to the limit.
static func patience(def: Dictionary, tries: int) -> float:
	return 1.0 + minf(float(def.help.most), tries * float(def.help.step))


## One frame. `simm` holds x and y. Returns what happened, in order: Dictionaries with `type`.
static func tick(f: Dictionary, def: Dictionary, dt: float, simm: Dictionary) -> Array:
	var ev := []
	if f.mode == "won":
		return ev
	f.t += dt
	var here := in_hall(def, simm.x, simm.y)
	var way := Vector2(simm.x - f.x, simm.y - f.y)
	if f.mode == "sleep":
		if here and way.length() < float(def.wakeRange):
			_go(f, "wake", def.wake)
			ev.append({"type": "wake"})
		return ev
	if not f.mode in DONE:
		f.away = 0.0 if here else f.away + dt
		if f.away > float(def.calmAfter):
			calm(f, def)
			ev.append({"type": "calm"})
			return ev
	match f.mode:
		"wake", "turn":
			_look(f, way)
			if f.t >= f.d:
				_go(f, "pause", def.pause)
		"pause":
			_look(f, way)
			_step(f, def, dt, way)
			if f.t >= f.d:
				_warn(f, def, simm)
				ev.append({"type": "warn", "attack": f.attack, "time": f.d})
		"warn":
			if f.t >= f.d:
				f.struck = false
				_go(f, "strike", def.attacks[f.attack].strike)
				ev.append({"type": "strike", "attack": f.attack})
		"strike":
			if not f.struck and here and hit_by(f, simm.x, simm.y):
				f.struck = true
				ev.append({"type": "hurt", "attack": f.attack, "hearts": int(def.attacks[f.attack].get("hearts", 1))})
			if f.t >= f.d:
				f.shapes = []
				f.attack = ""
				f.step += 1
				if f.step >= def.stages[f.stage].pattern.size():
					f.step = 0
					_go(f, "tired", def.tired)
					ev.append({"type": "tired"})
				else:
					_go(f, "pause", def.pause)
		"tired":
			if f.t >= f.d:
				_go(f, "pause", def.pause)
				ev.append({"type": "rested"})
		"cool":
			if f.t >= f.d:
				_go(f, "won", 0.0)
				ev.append({"type": "friend"})
	return ev


## Simm lands a knock of `power` (0.6: 1, more with skills, tools and a drawn bow).
static func knock(f: Dictionary, def: Dictionary, power: float) -> Array:
	if f.mode == "sleep":
		_go(f, "wake", def.wake)
		return [{"type": "wake"}]
	if f.mode in DEAF:
		return []
	var tired: bool = f.mode == "tired"
	var n := float(clampi(int(power), 1, int(def.knock.most))) * float(def.knock.tired if tired else def.knock.awake)
	f.hp = maxf(0.0, f.hp - n)
	var ev := [{"type": "knock", "n": n, "tired": tired}]
	if f.hp <= 0.0:
		f.shapes = []
		f.attack = ""
		_go(f, "cool", def.cool)
		ev.append({"type": "won"})
		return ev
	var stage: int = f.stage
	while stage + 1 < def.stages.size() and f.hp <= _hp(def, stage + 1):
		stage += 1
	if stage > f.stage:
		f.stage = stage
		f.step = 0
		f.shapes = []
		f.attack = ""
		_go(f, "turn", def.turn)
		ev.append({"type": "stage", "n": stage})
	return ev


## Simm left the hall or ran out of hearts: the boss goes back to sleep in the middle, with the health of the stage it had reached.
static func calm(f: Dictionary, def: Dictionary) -> void:
	var home := place(def.home)
	f.x = home.x
	f.y = home.y
	f.face = PI / 2
	f.hp = _hp(def, f.stage)
	f.step = 0
	f.shapes = []
	f.attack = ""
	f.away = 0.0
	_go(f, "sleep", 0.0)


static func _go(f: Dictionary, mode: String, d) -> void:
	f.mode = mode
	f.t = 0.0
	f.d = float(d)


static func _look(f: Dictionary, way: Vector2) -> void:
	if way.length() > 1.0:
		f.face = way.angle()


## Between two attacks the boss walks a little towards Simm, but stays near the middle: there is always room behind it.
static func _step(f: Dictionary, def: Dictionary, dt: float, way: Vector2) -> void:
	if way.length() < float(def.keepOff):
		return
	var to := Vector2(f.x, f.y) + way.normalized() * float(def.speed) * dt
	var a := place([def.leash[0], def.leash[1]])
	var b := place([def.leash[2], def.leash[3]])
	f.x = clampf(to.x, a.x, b.x)
	f.y = clampf(to.y, a.y, b.y)


# ------------------------------------------------------------------------------------------------ attacks

## The next attack of the pattern. An entry is a name, or {"near": a, "far": b} for the distance of Simm.
static func _next(f: Dictionary, def: Dictionary, simm: Dictionary) -> String:
	var e = def.stages[f.stage].pattern[f.step]
	if e is Dictionary:
		return e.near if Vector2(simm.x - f.x, simm.y - f.y).length() < float(def.nearRange) else e.far
	return e


static func _warn(f: Dictionary, def: Dictionary, simm: Dictionary) -> void:
	f.attack = _next(f, def, simm)
	var a: Dictionary = def.attacks[f.attack]
	var room := hall(def)
	var p := Vector2(clampf(simm.x, room.position.x, room.end.x), clampf(simm.y, room.position.y, room.end.y))
	var at := Vector2(f.x, f.y)
	f.shapes = []
	match a.shape:
		"ringSimm":                                        # a round place where Simm stands now
			f.shapes.append({"kind": "circle", "x": p.x, "y": p.y, "r": float(a.r)})
		"ringSelf":                                        # round the boss: walk away
			f.shapes.append({"kind": "circle", "x": at.x, "y": at.y, "r": float(a.r)})
		"strip":                                           # a straight strip from the boss over Simm to the wall: step aside
			var way := (p - at).normalized() if p.distance_to(at) > 1.0 else Vector2(0, 1)
			var end := at
			while room.has_point(end + way * 4.0):
				end += way * 4.0
			f.shapes.append({"kind": "strip", "x": at.x, "y": at.y, "x2": end.x, "y2": end.y, "w": float(a.w)})
		"drops":                                           # several round places with room between them, one of them under Simm
			f.shapes.append({"kind": "circle", "x": p.x, "y": p.y, "r": float(a.r)})
			var tries := 0
			while f.shapes.size() < int(a.n) and tries < 200:
				tries += 1
				var turn := _rand(f) * TAU
				var far := lerpf(float(a.near), float(a.far), _rand(f))
				var q := p + Vector2(cos(turn), sin(turn)) * far
				if not room.grow(-float(a.r) * 0.5).has_point(q):
					continue
				var free := true
				for s in f.shapes:
					if Vector2(s.x, s.y).distance_to(q) < 2.0 * float(a.r) + float(a.gap):
						free = false
				if free:
					f.shapes.append({"kind": "circle", "x": q.x, "y": q.y, "r": float(a.r)})
	_go(f, "warn", float(a.warn) * patience(def, f.tries))


## Would this place be hit now?
static func hit_by(f: Dictionary, x: float, y: float) -> bool:
	for s in f.shapes:
		if inside(s, x, y):
			return true
	return false


static func inside(s: Dictionary, x: float, y: float) -> bool:
	var p := Vector2(x, y)
	if s.kind == "circle":
		return p.distance_to(Vector2(s.x, s.y)) < s.r
	var a := Vector2(s.x, s.y)
	var b := Vector2(s.x2, s.y2)
	return Geometry2D.get_closest_point_to_segment(p, a, b).distance_to(p) < s.w * 0.5


## What a screen has to show on the floor: the shapes, how far the warning has come (0 to 1), and whether it strikes now.
## Draw them `drawnLarger` pixels larger than they are: a foot on the painted edge is safe.
static func marks(f: Dictionary) -> Dictionary:
	if f.shapes.is_empty() or not f.mode in ["warn", "strike"]:
		return {"shapes": [], "p": 0.0, "strike": false}
	return {"shapes": f.shapes, "p": 1.0 if f.mode == "strike" else clampf(f.t / maxf(0.01, f.d), 0.0, 1.0), "strike": f.mode == "strike"}


## A boss is solid. Where Simm stands after bumping into it.
static func push_out(f: Dictionary, def: Dictionary, x: float, y: float) -> Vector2:
	var p := Vector2(x, y)
	var at := Vector2(f.x, f.y)
	var d := p.distance_to(at)
	if d >= float(def.body):
		return p
	return at + ((p - at) / d if d > 0.01 else Vector2(0, 1)) * float(def.body)


# ------------------------------------------------------------------------------------------------ the gift

static func gift_at(def: Dictionary, f: Dictionary) -> Vector2:
	return Vector2(f.x, f.y + float(def.gift.ahead))


## Takes the gift, all of it or nothing. `add` puts an amount of an item into a COPY of the bag and says whether it fits.
static func take(rec: Dictionary, def: Dictionary, add: Callable) -> bool:
	if not rec.won or rec.gift != "waiting":
		return false
	for id in def.gift.items:
		if not add.call(id, int(def.gift.items[id])):
			return false
	rec.gift = "taken"
	return true


# ------------------------------------------------------------------------------------------------ chance that can be repeated

static func _rand(f: Dictionary) -> float:
	f.seed = (int(f.seed) * 1103515245 + 12345) & 0x7fffffff
	return float(int(f.seed) >> 8 & 0xffff) / 65536.0
