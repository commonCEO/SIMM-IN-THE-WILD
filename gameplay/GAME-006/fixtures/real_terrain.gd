## The browser 0.6 terrain for GAME-006 travel: the coast, the lakes and the
## desert pond, the six biomes, heights, the cave halls and solid furniture.
## Each function copies one function from src/model.js or src/game.js; the line
## is named above it. The tests check water, biome and height against 5,016
## points recorded in Node from model.js itself (browser_travel.json).
##
## Same interface as fixtures/arena.gd, so combat_rules.gd and region_rules.gd
## run on either. In a room the furniture of that room and floor is solid too
## (sixth slice). Shelter is a flag the caller sets, as on the arena.
extends RefCounted

const TILE := 32
const WORLD_W := 192          # model.js:1
const WORLD_H := 144          # model.js:1
const SEA_X := 164            # model.js:1 WORLD.seaX
const POND := [110 * 32, 65 * 32, 56.0]   # model.js:104, the desert pond
## model.js:243-244
const DUNGEON_ROOMS := [[27, 18, 11, 13], [9, 23, 12, 12], [11, 42, 16, 12], [39, 40, 14, 14], [49, 23, 16, 11], [49, 8, 15, 10]]
const DUNGEON_CORRIDORS := [[20, 27, 9, 3], [15, 33, 3, 11], [25, 46, 16, 3], [44, 31, 3, 12], [36, 27, 15, 3], [55, 16, 3, 9]]
## model.js:122, [cx, cy, r, top]
const HILLS := [[23, 28, 5, 2], [39, 36, 6, 3], [21, 9, 5, 2], [43, 9, 4, 2]]
const WALL_TYPES := ["wall", "door", "window"]

var sheltered := false
## Fifth slice: walking outside follows the 0.6 heights (combat_rules can_step).
var heights := true


static func _hypot(a: float, b: float) -> float:
	return sqrt(a * a + b * b)


## model.js:103
static func coast_at(y: float) -> float:
	return SEA_X + sin(y / 32 * 0.07) * 4 + sin(y / 32 * 0.17) * 2


## model.js:88
static func lake_water(x: float, y: float) -> bool:
	var tx := x / 32
	var ty := y / 32
	return (pow(tx - 15, 2) / 36 + pow(ty - 19, 2) / 65 < 1) or (pow(tx - 53, 2) / 32 + pow(ty - 39, 2) / 27 < 1)


## model.js:104 inWater (game.js:50 water): judged at the tile centre.
func water(x: float, y: float) -> bool:
	var cx := (floorf(x / 32) + 0.5) * 32
	var cy := (floorf(y / 32) + 0.5) * 32
	return cx >= coast_at(cy) * 32 or _hypot(cx - POND[0], cy - POND[1]) < POND[2] or lake_water(cx, cy)


## model.js:105-113
func biome_at(x: float, y: float) -> String:
	var tx := x / 32
	var ty := y / 32
	var wave := sin(tx * 0.13) * 0.08 + cos(ty * 0.19) * 0.06
	if tx >= coast_at(y):
		return "sea"
	if _hypot((tx - 132) / 18, (ty - 112) / 20) < 1 + wave:
		return "volcano"
	if _hypot((tx - 94) / 49, (ty - 14) / 29) < 1 + wave:
		return "snow"
	if _hypot((tx - 54) / 49, (ty - 105) / 36) < 1 + wave:
		return "jungle"
	if _hypot((tx - 110) / 29, (ty - 64) / 29) < 1 + wave:
		return "desert"
	return "forest"


## model.js:114-123
func height_at(x: float, y: float) -> int:
	if water(x, y):
		return 0
	var tx := floori(x / 32)
	var ty := floori(y / 32)
	if tx >= coast_at((ty + 0.5) * 32) - 3:
		return 0
	if _hypot(tx + 0.5 - 31, ty + 0.5 - 29) < 12:
		return 0
	if ty >= 27 and ty <= 30 and tx >= 30 and tx <= 66:
		return 0
	var biome := biome_at((tx + 0.5) * 32, (ty + 0.5) * 32)
	if biome == "snow":
		var peak := maxf(0, 10 - _hypot((tx - 94) * 0.32, (ty - 10) * 0.55))
		return maxi(1, floori(peak))
	if absi(tx - 132) <= 2 and ty >= 111 and ty <= 127:
		return 0
	if biome == "volcano":
		return maxi(0, floori(6 - _hypot(tx - 132, ty - 108) * 0.45))
	if biome == "desert":
		return maxi(0, floori(1.4 + sin(tx * 0.65) * cos(ty * 0.4) * 1.6))
	var h := 0
	for hill in HILLS:
		h = maxi(h, maxi(0, ceili(hill[3] * (1 - _hypot(tx - hill[0], ty - hill[1]) / hill[2]))))
	return h


## model.js:247
static func dungeon_floor(x: float, y: float) -> bool:
	var tx := x / 32
	var ty := y / 32
	for r in DUNGEON_ROOMS + DUNGEON_CORRIDORS:
		if tx >= r[0] and tx < r[0] + r[2] and ty >= r[1] and ty < r[1] + r[3]:
			return true
	return false


## model.js:248
static func dungeon_blocked(x: float, y: float) -> bool:
	for d in [[-7, -7], [7, -7], [-7, 7], [7, 7]]:
		if not dungeon_floor(x + d[0], y + d[1]):
			return true
	return false


## model.js:257, :263 homeState and prefabBlocked.
static func prefab_blocked(st: Dictionary, x: float, y: float) -> bool:
	var h: Dictionary = st.get("home", {"level": 0, "x": 24, "y": 33})
	return int(h.get("level", 0)) > 0 and x > (h.x - 2) * 32 and x < (h.x + 3) * 32 and y > (h.y - 3) * 32 and y < (h.y + 0.4) * 32


## model.js:89
static func wall_orientation(b: Dictionary, buildings: Array) -> String:
	if b.get("rotation", null):
		return str(b.rotation)
	for n in buildings:
		if n != b and WALL_TYPES.has(n.type) and n.x == b.x and (n.y == b.y + 1 or n.y == b.y - 1):
			return "v"
	return "h"


## model.js:200-208
static func building_bounds(b: Dictionary, buildings: Array) -> Array:
	var cx: float = (b.x + 0.5) * 32
	var cy: float = (b.y + 0.5) * 32
	var box := func(bw: float, bh: float): return [cx - bw / 2, cy - bh / 2, bw, bh]
	if WALL_TYPES.has(b.type):
		if b.type == "door" and b.get("open", false):
			return []
		var vertical := wall_orientation(b, buildings) == "v"
		var horizontal := not vertical
		if not horizontal and not b.get("rotation", null):
			for n in buildings:
				if n != b and WALL_TYPES.has(n.type) and n.y == b.y and absi(int(n.x) - int(b.x)) == 1:
					horizontal = true
					break
		var out := []
		if horizontal:
			out.append(box.call(32.0, 10.0))
		if vertical:
			out.append(box.call(10.0, 32.0))
		return out
	match b.type:
		"chest":
			return [box.call(28.0, 16.0)]
		"table":
			return [box.call(32.0, 18.0)]
		"bed":
			return [box.call(26.0, 30.0)]
	return []


## model.js:209, radius 5.
static func solid_building(buildings: Array, x: float, y: float, radius := 5.0) -> bool:
	for b in buildings:
		for rect in building_bounds(b, buildings):
			var dx: float = x - maxf(rect[0], minf(x, rect[0] + rect[2]))
			var dy: float = y - maxf(rect[1], minf(y, rect[1] + rect[3]))
			if dx * dx + dy * dy < radius * radius:
				return true
	return false


func solid_building_at(w: Dictionary, x: float, y: float) -> bool:
	return solid_building(w.state.get("buildings", []), x, y)


## model.js:127-128 sameScene and sceneBuildings: in a room, the items of that
## room and floor; outside, the buildings.
static func scene_items(st: Dictionary) -> Array:
	var inter = st.get("interior", null)
	if inter == null:
		return st.get("buildings", [])
	var out := []
	for b in st.get("roomItems", []):
		if _or_null(b.get("room", null)) == _or_null(inter.get("id", null)) and _or_zero(b.get("level", 0)) == _or_zero(inter.get("level", 0)):
			out.append(b)
	return out


## JavaScript's `v||null` and `v||0` for the values a save holds.
static func _or_null(v):
	return null if v == null or str(v) == "" else v


static func _or_zero(v) -> float:
	return 0.0 if v == null else float(v)


## game.js:457-463. In a room: the room's edge and its solid furniture
## (solidBuildingAt over worldItems, sixth slice).
func blocked(w: Dictionary, x: float, y: float, enemy: bool, in_cave: bool) -> bool:
	var st: Dictionary = w.state
	if st.get("interior", null) != null:
		return x < 2 * 32 or x > 10 * 32 or y < 2 * 32 or y > 8 * 32 or solid_building(scene_items(st), x, y)
	if in_cave:
		return dungeon_blocked(x, y)
	if x < 60 or y < 70 or x > WORLD_W * TILE - 38 or y > WORLD_H * TILE - 60:
		return true
	if st.get("boatId", null) != null and not enemy:
		return not water(x, y) or biome_at((floorf(x / 32) + 0.5) * 32, (floorf(y / 32) + 0.5) * 32) != "sea"
	return water(x, y) or prefab_blocked(st, x, y) or solid_building(st.get("buildings", []), x, y)


func is_sheltered(_w: Dictionary) -> bool:
	return sheltered
