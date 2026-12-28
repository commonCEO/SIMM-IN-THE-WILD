extends RefCounted
## GAME-009 fixtures: a new world at the volcano entrance, and players made of rules that only press what a pad can press.
## They see what a child sees: the marks on the floor and what Lavatron does. They are not a child.

const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Rules := preload("res://boss_rules.gd")
const Boss := preload("res://boss_world.gd")
const Terrain := preload("res://fixtures/real_terrain.gd")

const ITEMS := ["bone", "cloth", "fang", "fur", "frostShard", "trollMoss", "gold", "banana", "salve", "wood", "stone", "berries", "crystal",
	"star", "herbs", "meat", "roast", "stew", "ironOre", "copperOre", "iron", "copper", "slab", "fish", "cookedFish", "carrot",
	"potato", "magicFlower", "healPotion", "speedPotion", "peacePotion", "water", "pearl", "fiber", "sand", "glass", "bakedPotato"]      # model.js:5
const DT := 1.0 / 60.0

## name: [seconds until a new mark is noticed, seconds between two taps, share of the marks that are overlooked, how close the walk is]
const KINDS := {"quick": [0.25, 0.40, 0.0, 1.0], "child": [0.70, 0.55, 0.10, 0.85], "beginner": [1.00, 0.80, 0.30, 0.70]}

var w: Dictionary
var now := 0.0
var events := []
var kind := "child"
var tap := 0.0
var seen := 0.0
var skip := false
var last_mark := ""
var luck: RandomNumberGenerator


static func defs() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/bosses.json")).bosses


static func scene(id: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/scenes.json")).scenes[id]


## The mouth of the cave of a boss, or the first step of the way to a boss outside.
static func mouth(id := "lavatron") -> Vector2:
	if defs()[id].where == "outside":
		var s: Array = scene(id).mouth
		return Vector2(s[0], s[1]) * 32.0
	var m: Dictionary = Region.VOLCANO if defs()[id].where == "volcano" else Region.CAVE
	return Vector2(m.x, m.y)


## A world just before the cave of a boss, with the two tools that 0.6 asks for.
static func world(tools := ["hand", "axe", "pickaxe", "torch"], on := true, id := "lavatron") -> Dictionary:
	var st := Combat.fresh_state(ITEMS)
	st.tools = tools.duplicate()
	st.player.x = mouth(id).x
	st.player.y = mouth(id).y + (0.0 if defs()[id].where == "outside" else 112.0)
	st.meteorArrived = true
	if defs()[id].has("appears"):
		st[defs()[id].appears] = true
	var w_ := Combat.new_world(st, Terrain.new(), {}, ITEMS)
	Region.add_region_fields(w_)
	Combat.build_bats(w_)
	Combat.start(w_)
	w_.tool = 1
	if on:
		Boss.enable(w_, defs(), true)
	return w_


## The same, already at the door of the hall.
static func at_door(tools := ["hand", "axe", "pickaxe", "torch"], on := true, id := "lavatron") -> Dictionary:
	var w_ := world(tools, false, id)
	var def: Dictionary = defs()[id]
	if def.where != "outside":
		Region.enter_cave(w_, def.where)
	w_.state.player.x = def.door[0] * 32.0
	w_.state.player.y = def.door[1] * 32.0
	if on:
		Boss.enable(w_, defs(), true)
	return w_


func _init(w_: Dictionary, kind_ := "child", seed_ := 1) -> void:
	w = w_
	kind = kind_
	luck = RandomNumberGenerator.new()
	luck.seed = seed_


func frame(buttons := [], way := Vector2.ZERO, dt := DT) -> Array:
	now += dt * 1000.0
	var ev := Boss.frame(w, dt, {"buttons": buttons, "axes": [way.x, way.y, 0.0, 0.0]}, now)
	w.log.clear()
	events.append_array(ev)
	return ev


func press(b: int) -> Array:
	return frame([b]) + frame()


func pos() -> Vector2:
	return Vector2(w.state.player.x, w.state.player.y)


func walk_to(to: Vector2, near := 6.0, limit := 60.0) -> bool:
	var t := 0.0
	while pos().distance_to(to) > near and t < limit:
		frame([], (to - pos()).normalized())
		t += DT
	return pos().distance_to(to) <= near


## The route of the README, tile by tile: mouth of the cave, A, corridor to the east room, corridor to the last hall.
func walk_in(id := "lavatron") -> bool:
	if w.boss_defs[id].where == "outside":
		return scene(id).way.all(func(t): return walk_to(Vector2(t[0], t[1]) * 32.0))
	if not walk_to(mouth(id) + Vector2(0, 40)):
		return false
	press(0)
	if not w.state.inCave:
		return false
	for t in [[32.0, 28.4], [50.5, 28.4], [56.5, 26.0], [56.5, 19.4]]:
		if not walk_to(Vector2(t[0], t[1]) * 32.0):
			return false
	return true


## Fights until the boss is a friend, `limit` seconds are over or `stop` says true. Returns the seconds.
func fight(limit := 600.0, stop := Callable()) -> float:
	var t := 0.0
	while t < limit and w.boss.get("mode", "") != "won" and not (stop.is_valid() and stop.call()):
		_play()
		t += DT
	return t


func _play() -> void:
	var f: Dictionary = w.boss
	var how: Array = KINDS[kind]
	var p := pos()
	tap -= DT
	var m := Rules.marks(f)
	var id: String = str(f.attack, f.step, m.shapes[0]) if m.shapes.size() else ""
	if id != last_mark:
		last_mark = id
		seen = 0.0
		skip = luck.randf() < how[2]
	seen += DT
	var way := Vector2.ZERO
	var buttons := []
	var boss := Vector2(f.x, f.y)
	if m.shapes.size() and seen > how[0] and not skip:
		way = _out(m.shapes, p)
	elif f.mode == "sleep" or not Rules.in_hall(w.boss_defs[w.boss_id], p.x, p.y):
		way = (boss - p).normalized()
	elif p.distance_to(boss) > 46.0 and (m.shapes.is_empty() or not _near(m.shapes, p + (boss - p).normalized() * 20.0)):
		way = (boss - p).normalized() * how[3]
	if p.distance_to(boss) < 51.0 and tap <= 0.0 and not f.mode in Rules.DEAF:
		buttons = [2]
		tap = how[1]
	frame(buttons, way)


func _near(shapes: Array, p: Vector2) -> bool:
	for s in shapes:
		var g: Dictionary = s.duplicate()
		if g.has("r"): g.r += 12.0
		else: g.w += 24.0
		if Rules.inside(g, p.x, p.y):
			return true
	return false


## The shortest straight way out of the marks.
func _out(shapes: Array, p: Vector2) -> Vector2:
	if not _near(shapes, p):
		return Vector2.ZERO
	var best := Vector2.ZERO
	var least := INF
	for i in 24:
		var d := Vector2.from_angle(TAU * i / 24.0)
		var far := 8.0
		while far < 260.0:
			var q := p + d * far
			if w.terrain.blocked(w, q.x, q.y, false, true) or q.distance_to(Vector2(w.boss.x, w.boss.y)) < 36.0:
				far = INF
				break
			if not _near(shapes, q):
				break
			far += 8.0
		if far < least:
			least = far
			best = d
	return best
