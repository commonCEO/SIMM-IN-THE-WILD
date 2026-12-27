extends RefCounted
# The clearing as plain numbers: where Simm can walk, what is in front of Simm, how to get there and where something fits.
# No nodes and no input, so tests can run it. Metres; x to the right, y of a Vector2 is the scene's z, towards the player.
# Places come from layout.json, the measured layout of the approved painting.

const BODY := 0.20                 # Simm's own radius
const REACH := 0.62                # from Simm's middle to the surface of a thing
const TURN := deg_to_rad(45.0)     # one step when a built thing is turned
const FOOT := 0.22                 # a pebble at the foot of a big thing counts as this much nearer for Simm standing right at it, or the big one would always win
const GRID := 0.25                 # built things snap to this grid, so beds and walls line up without care

# Simm's middle stays inside this line. It follows the painting: not under the front trees and not behind the hotbar.
const EDGE: Array[Vector2] = [Vector2(-3.05, -4.55), Vector2(-1.7, -4.95), Vector2(2.25, -4.95), Vector2(2.32, -4.45), Vector2(2.52, -4.05), Vector2(2.90, -3.72), Vector2(3.40, -3.53), Vector2(3.86, -3.69), Vector2(4.25, -3.2), Vector2(4.3, -0.75), Vector2(3.0, 0.05),
	Vector2(2.15, 0.75), Vector2(1.65, 1.6), Vector2(-1.05, 1.6), Vector2(-2.6, 1.0), Vector2(-3.05, 0.55)]

# What stands on the ground: half size of the footprint, rounding, own turn is added to the turn in the layout
const SOLID := {
	"tent": {"half": Vector2(0.66, 0.34), "r": 0.10},
	"bench": {"half": Vector2(0.45, 0.23), "r": 0.08, "off": Vector2(0.05, 0.02)},
	"boulder": {"half": Vector2(0.12, 0.0), "r": 0.42},
	"berry_bush": {"half": Vector2.ZERO, "r": 0.36}, "berry_bush_b": {"half": Vector2.ZERO, "r": 0.36}, "berry_small": {"half": Vector2.ZERO, "r": 0.22},
	"flower_mound": {"half": Vector2(0.27, 0.12), "r": 0.26, "off": Vector2(0.0, 0.02)},
	"oak": {"half": Vector2.ZERO, "r": 0.44}, "oak_smith": {"half": Vector2.ZERO, "r": 0.44}, "oak_front": {"half": Vector2.ZERO, "r": 0.44}, "oak_low": {"half": Vector2.ZERO, "r": 0.44}, "birch": {"half": Vector2(0.2, 0.0), "r": 0.22}, "pine": {"half": Vector2.ZERO, "r": 0.28}, "pine_tall": {"half": Vector2.ZERO, "r": 0.28}, "pine_leina": {"half": Vector2.ZERO, "r": 0.28}, "pine_back": {"half": Vector2.ZERO, "r": 0.28}, "pine_left": {"half": Vector2.ZERO, "r": 0.28}, "pine_front": {"half": Vector2.ZERO, "r": 0.28}, "pine_right": {"half": Vector2.ZERO, "r": 0.28},
	"mound_a": {"half": Vector2(0.18, 0.10), "r": 0.36}, "mound_b": {"half": Vector2(0.12, 0.0), "r": 0.26}, "bush_foot": {"half": Vector2(0.12, 0.0), "r": 0.26}, "bush_buds": {"half": Vector2(0.12, 0.0), "r": 0.26}, "mound_lime": {"half": Vector2(0.22, 0.05), "r": 0.30}, "mound_dark": {"half": Vector2(0.22, 0.05), "r": 0.30},
	"leina": {"half": Vector2.ZERO, "r": 0.24}, "bronkings": {"half": Vector2.ZERO, "r": 0.27},
}
const KIND := {
	"log_a": "branch", "log_b": "branch", "log_c": "branch", "stone_a": "pebble", "stone_b": "pebble", "stone_c": "pebble", "herbs_hb001": "herb", "berry_bush": "bush", "berry_bush_b": "bush", "berry_small": "bush",
	"oak": "tree", "oak_smith": "tree", "oak_front": "tree", "oak_low": "tree", "birch": "tree", "pine": "tree", "pine_tall": "tree", "pine_leina": "tree", "pine_back": "tree", "pine_left": "tree", "pine_front": "tree", "pine_right": "tree", "boulder": "boulder", "bench": "bench", "tent": "tent", "leina": "leina", "bronkings": "bronkings",
}
# Footprints of what a player can build, half sizes in metres, front towards the player
const PIECE := {
	"fire": Vector2(0.34, 0.34), "garden": Vector2(0.45, 0.35), "chest": Vector2(0.30, 0.22), "table": Vector2(0.47, 0.28), "bed": Vector2(0.37, 0.69), "furnace": Vector2(0.34, 0.32),
	"nest": Vector2(0.40, 0.40), "boat": Vector2(0.80, 0.42), "floor": Vector2(0.42, 0.42), "stoneFloor": Vector2(0.42, 0.42), "wall": Vector2(0.50, 0.07), "window": Vector2(0.50, 0.07),
	"door": Vector2(0.34, 0.08), "stairs": Vector2(0.42, 0.42), "roof": Vector2(0.45, 0.45), "ceiling": Vector2(0.42, 0.42),
}
const FLAT := ["floor", "stoneFloor"]     # these can be walked on and built on

var things := {}                    # key -> {kind, at, i (place in layout.json), solid}: everything that can be used
var solids := {}                    # key -> {at, half, r, turn}
var _paths: AStarGrid2D
var _stale := true


func _init(layout: Dictionary) -> void:
	var items: Array = layout["items"]
	for i in items.size():
		var it: Dictionary = items[i]
		var at := Vector2(it.pos[0], it.pos[2])
		var key := "%s_%d" % [it.asset, i]
		if it.asset in ["leina", "bronkings", "bench", "tent", "boulder"]: key = it.asset
		var s: Dictionary = SOLID.get(it.asset, {})
		if not s.is_empty():
			var turn := deg_to_rad(it.yaw)
			var o: Vector2 = s.get("off", Vector2.ZERO) * float(it.scale)
			# a turn to the left seen from above: x towards the player's right, z towards the player
			solids[key] = {"at": at + _turned(o, turn), "half": s.half * float(it.scale), "r": s.r * float(it.scale), "turn": turn}
		if KIND.has(it.asset): things[key] = {"kind": KIND[it.asset], "at": at, "i": i}
	# only pebbles: a plant that grows inside a big thing stays scenery
	for key in things:
		if things[key].kind == "pebble": things[key]["foot"] = solids.values().any(func(o): return distance(o, things[key].at) < 0.10)
	# a thing that cannot be reached from the walkable ground is only scenery
	for key in things.keys():
		var p := clamp_in(things[key].at)
		if gap(key, p) > REACH - 0.02: things.erase(key)
	for key in things.keys():
		if stand(key, Vector2.ZERO) == Vector2.INF: things.erase(key)


func near(asset: String, at: Vector2) -> String:
	# The key of the thing made from this model that lies nearest to a place. The number in a key is the place in layout.json
	# and changes when the scene is laid out again, so tests and pictures ask here instead of writing the number down.
	var best := ""
	for key in things:
		if not key.begins_with(asset + "_") or not key.trim_prefix(asset + "_").is_valid_int(): continue
		if best == "" or things[key].at.distance_squared_to(at) < things[best].at.distance_squared_to(at): best = key
	return best


static func _turned(v: Vector2, a: float) -> Vector2:
	# Basis(UP, a) applied to (x, 0, z)
	return Vector2(v.x * cos(a) + v.y * sin(a), -v.x * sin(a) + v.y * cos(a))


# ---------------------------------------------------------------- distances
static func distance(o: Dictionary, p: Vector2) -> float:
	var q: Vector2 = _turned(p - o.at, -o.turn).abs() - o.half
	return q.max(Vector2.ZERO).length() + minf(maxf(q.x, q.y), 0.0) - o.r


static func _out(o: Dictionary, p: Vector2) -> Vector2:
	# the shortest way out of a thing
	var l := _turned(p - o.at, -o.turn)
	var q: Vector2 = l.abs() - o.half
	var n := Vector2(signf(l.x) if l.x != 0.0 else 1.0, 0.0) if q.x > q.y else Vector2(0.0, signf(l.y) if l.y != 0.0 else 1.0)
	if q.x > 0.0 and q.y > 0.0: n = (Vector2(signf(l.x) * q.x, signf(l.y) * q.y)).normalized()
	return _turned(n, o.turn)


func gap(key: String, p: Vector2) -> float:
	# how far Simm's middle is from the thing's surface, or from the middle of a loose thing
	if solids.has(key): return maxf(0.0, distance(solids[key], p))
	return maxf(0.0, (things[key].at as Vector2).distance_to(p) - 0.12)


func inside(p: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(p, PackedVector2Array(EDGE))


func clamp_in(p: Vector2) -> Vector2:
	if inside(p): return p
	var best := p
	var d := INF
	for i in EDGE.size():
		var q := Geometry2D.get_closest_point_to_segment(p, EDGE[i], EDGE[(i + 1) % EDGE.size()])
		if q.distance_to(p) < d:
			d = q.distance_to(p)
			best = q
	return best


# ---------------------------------------------------------------- walking
func push(p: Vector2, body := BODY) -> Vector2:
	# out of everything solid and back over the edge line
	for round_ in 4:
		var hit := false
		for k in solids:
			var o: Dictionary = solids[k]
			if (o.at as Vector2).distance_squared_to(p) > 4.0 or o.get("flat", false) or o.get("open", false): continue
			var d := distance(o, p) - body
			if d < -0.0005:
				p -= _out(o, p) * d
				hit = true
		var q := clamp_in(p)
		if q != p:
			p = q
			hit = true
		if not hit: break
	return p


func walk(p: Vector2, way: Vector2) -> Vector2:
	# in short steps, so nobody jumps through a wall; sliding along things comes from push()
	var n := maxi(1, ceili(way.length() / 0.05))
	for i in n: p = push(p + way / n)
	return p


func free_at(p: Vector2, body := BODY) -> bool:
	return inside(p) and not _in_something(p, body)


func _in_something(p: Vector2, body: float) -> bool:
	for k in solids:
		if not solids[k].get("flat", false) and not solids[k].get("open", false) and distance(solids[k], p) < body - 0.001: return true
	return false


func step_aside(key: String, p: Vector2, there: Callable, body := BODY) -> Vector2:
	# Where somebody goes who stood on the place of a thing that is set back. The shortest way out, or, when that ends in a
	# neighbour, the nearest place from which the thing can be used. Whoever is not in the way stays.
	var q := push(p, body)
	if not _in_something(q, body): return q
	var beside := stand(key, p, there)
	return beside if beside != Vector2.INF else q


func open(key: String, on: bool) -> void:
	# The boulder is mined: its place can be walked over until it is back, but nothing can be built there
	if solids.has(key) and solids[key].get("open", false) != on:
		solids[key]["open"] = on
		_stale = true


func put_solid(key: String, o: Dictionary) -> void:
	solids[key] = o
	_stale = true


func take_solid(key: String) -> void:
	solids.erase(key)
	_stale = true


func path(from: Vector2, to: Vector2) -> PackedVector2Array:
	# For the mouse: a click on the ground or on a thing. Ends as near as Simm can stand.
	const C := 0.2
	if _stale:
		_paths = AStarGrid2D.new()
		_paths.region = Rect2i(-17, -27, 41, 37)
		_paths.cell_size = Vector2(C, C)
		_paths.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_paths.update()
		for y in range(_paths.region.position.y, _paths.region.end.y):
			for x in range(_paths.region.position.x, _paths.region.end.x): _paths.set_point_solid(Vector2i(x, y), not free_at(Vector2(x, y) * C, BODY + 0.02))
		_stale = false
	var a := _near(from, C)
	var b := _near(to, C)
	var out := _paths.get_point_path(a, b, true)
	if out.size() and free_at(to): out.append(to)
	# leave out the corners that can be cut
	var i := 0
	while i + 2 < out.size():
		if _clear(out[i], out[i + 2]): out.remove_at(i + 1)
		else: i += 1
	if out.size() > 1: out.remove_at(0)
	return out


func _near(p: Vector2, c: float) -> Vector2i:
	var best := Vector2i(roundi(p.x / c), roundi(p.y / c)).clamp(_paths.region.position, _paths.region.end - Vector2i.ONE)
	if not _paths.is_point_solid(best): return best
	var d := INF
	var q := best
	for y in range(_paths.region.position.y, _paths.region.end.y):
		for x in range(_paths.region.position.x, _paths.region.end.x):
			var k := (Vector2(x, y) * c).distance_squared_to(p)
			if k < d and not _paths.is_point_solid(Vector2i(x, y)):
				d = k
				q = Vector2i(x, y)
	return q


func _clear(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) / 0.08)
	for i in n + 1:
		if not free_at(a.lerp(b, float(i) / maxi(n, 1)), BODY + 0.01): return false
	return true


# ---------------------------------------------------------------- what is in front of Simm
const STAY := 0.06                 # the chosen thing keeps the choice by this much, so the sign on the screen does not flicker
const HELP := 0.16                 # a thing that the goal needs wins against a neighbour that is a little nearer

func _score(key: String, p: Vector2, facing: Vector2) -> float:
	# near, and rather in front than behind; INF when it is out of reach
	var at: Vector2 = things[key].at
	if absf(at.x - p.x) > 2.0 or absf(at.y - p.y) > 2.0: return INF
	var g := gap(key, p)
	if g > REACH: return INF
	if things[key].get("foot", false): g -= FOOT * clampf((0.45 - g) / 0.15, 0.0, 1.0)
	var way := at - p
	return g + 0.34 * (1.0 - facing.dot(way.normalized() if way.length() > 0.05 else facing))


func pick(p: Vector2, facing: Vector2, there: Callable, now := "", more := {}, wanted := {}) -> String:
	# The one thing the A button works on. there(key) says whether a thing is still there; wanted holds the keys that the
	# goal needs; more adds places that move, such as Nups: {key: {at, r, add}}. A larger add lets everything else go first.
	var best := ""
	var score := INF
	for key in things:
		var k := _score(key, p, facing)
		if k == INF or not there.call(key): continue
		k -= (STAY if key == now else 0.0) + (HELP if wanted.has(key) else 0.0)
		if k < score:
			score = k
			best = key
	for key in more:
		var way: Vector2 = more[key].at - p
		var d: float = maxf(0.0, way.length() - more[key].r)
		if d > REACH: continue
		var k: float = d + 0.34 * (1.0 - facing.dot(way.normalized())) + more[key].get("add", 0.0) - (STAY if key == now else 0.0)
		if k < score:
			score = k
			best = key
	return best


func stand(key: String, from: Vector2, there := func(_k: String) -> bool: return true) -> Vector2:
	# Where to stand to use a thing: the free spot nearest to Simm from which this thing is chosen, whatever was chosen
	# before. INF when there is none.
	var at: Vector2 = things[key].at
	var near := things.keys().filter(func(k): return k != key and (things[k].at as Vector2).distance_to(at) < 2.6 and there.call(k))
	var best := Vector2.INF
	var d := INF
	for r in [0.30, 0.42, 0.55]:
		for i in 24:
			var q: Vector2 = at + Vector2.RIGHT.rotated(i * TAU / 24) * r
			if solids.has(key):
				var o: Dictionary = solids[key]
				q = o.at + Vector2.RIGHT.rotated(i * TAU / 24) * 1.6
				for j in 40:
					if distance(o, q) < BODY + 0.05 + (r - 0.30): break
					q = q.move_toward(o.at, 0.04)
			var way: float = q.distance_to(from) + (0.0 if r < 0.5 else 0.2)
			if way >= d or not free_at(q, BODY + 0.03): continue
			var f := (at - q).normalized()
			var mine := _score(key, q, f) + STAY + 0.01
			if mine == INF or near.any(func(k): return _score(k, q, f) < mine): continue
			d = way
			best = q
	return best


# ---------------------------------------------------------------- building
static func piece(id: String, at: Vector2, turn: int) -> Dictionary:
	var h: Vector2 = PIECE.get(id, Vector2(0.24, 0.24))
	return {"at": at, "half": h - Vector2(0.02, 0.02), "r": 0.02, "turn": turn * TURN, "flat": id in FLAT}


func in_front(id: String, p: Vector2, facing: Vector2, turn: int) -> Vector2:
	# The place in front of Simm on the grid, far enough that Simm never stands inside the thing
	var o := piece(id, Vector2.ZERO, turn)
	for d in [0.45, 0.55, 0.65, 0.75, 0.85, 0.95, 1.05, 1.15, 1.25, 1.35]:
		o.at = (p + facing * d).snapped(Vector2(GRID, GRID))
		if distance(o, p) >= BODY + 0.03: return o.at
	return o.at


func clear_way(id: String, p: Vector2, facing: Vector2, turn: int, there: Callable, body := []) -> Vector2:
	# The direction nearest to Simm's own in which the thing fits, so that the preview starts on free ground. Simm's own if there is none
	for k in 12:
		var way := facing.rotated(deg_to_rad(30.0) * ceilf(k / 2.0) * (1.0 if k % 2 == 1 else -1.0))
		if fits(id, in_front(id, p, way, turn), turn, there, body): return way
	return facing


func fits(id: String, at: Vector2, turn: int, there: Callable, body := []) -> bool:
	# Free ground under the whole footprint: inside the edge, on nothing solid, on no loose thing and on nobody's feet
	var o := piece(id, at, turn)
	var pts := []
	for x in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		for y in [-1.0, -0.5, 0.0, 0.5, 1.0]: pts.append(at + _turned(Vector2(x, y) * (o.half + Vector2(0.02, 0.02)), o.turn))
	for q in pts:
		if not inside(q): return false
		for k in solids:
			var s: Dictionary = solids[k]
			if s.get("flat", false) and not o.flat: continue
			if distance(s, q) < -0.005: return false
	for k in solids:
		var s: Dictionary = solids[k]
		if s.get("flat", false) and not o.flat: continue
		for c in [Vector2.ZERO, Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
			if distance(o, s.at + _turned(c * (s.half + Vector2(s.r, s.r) * (0.7 if c.x * c.y != 0.0 else 1.0)), s.turn)) < -0.005: return false
	for k in things:
		if not solids.has(k) and there.call(k) and distance(o, things[k].at) < 0.08: return false
	for k in body:
		if distance(o, k) < 0.16: return false
	return true


func add_piece(key: String, id: String, at: Vector2, turn: int) -> void:
	things[key] = {"kind": id, "at": at, "built": true}
	put_solid(key, piece(id, at, turn))


func remove_piece(key: String) -> void:
	things.erase(key)
	take_solid(key)
