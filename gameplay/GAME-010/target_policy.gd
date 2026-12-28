extends RefCounted
## GAME-004B: which action wins. The browser 0.6 target candidates, target lock,
## prompt line and the A / E and X answers, copied from src/game.js:
##   chooseTarget :354-358, getTarget :360-378, interact :379-392,
##   extraInteract :625-638 (names only), beginAction :400, endAction :401,
##   attack :402-413, collect :346-353 (tool check only), prompt :481-482.
##
## Static functions only. Nothing here reads input, nodes, time or files.
## The caller passes a snapshot of the world and the lock it keeps between calls,
## and stores the lock that comes back. The prompt and every press call resolve()
## on the snapshot of that moment, so they give one answer for one world.
##
## Snapshot (Dictionary), positions and distances in browser pixels (32 per tile):
##   place "outside" | "cave" | "room", cave_kind ("forest"), in_boat, whale_x, whale_y,
##   player_x, player_y, aim_x, aim_y, tool (selected tool id), owned_tools (Array),
##   world_age, sources (Array), walls (Array of {id, x, y}),
##   creatures (Array of {id, x, y, in_cave, cave_kind, hp}).
## Source (Dictionary): kind, id (stable, never reused for another object), x, y,
##   in_cave (false), cave_kind ("forest"), and by kind: drop item, amount, room ("");
##   resource type, alive (true), removed (false); npc name; rainbow claimed, until;
##   crystal found; alien arrived, friend; garden crop_label_et, crop_label_en.
## UI (Dictionary): started, paused, death, cooldown, build, pad, fishing,
##   charge_power (below 0 when not charging), rod_shore, cliff_hint.
## Lock: null or {kind, id, x, y}.

const OUTSIDE := "outside"
const CAVE := "cave"
const ROOM := "room"

## Range per kind in browser pixels; a candidate counts when its distance is below it.
const RANGE := {
	"drop": 40.0, "resource": 45.0, "chest": 42.0, "crystal": 48.0, "exit": 48.0,
	"npc": 44.0, "garden": 42.0, "boat": 42.0, "door": 42.0, "rainbow": 45.0,
	"prefab": 55.0, "volcano": 60.0, "campRest": 35.0, "bench": 46.0, "cave": 58.0,
	"fire": 48.0, "furnace": 48.0, "alien": 55.0,
}
const WHALE_RANGE := 240.0

## Insertion order of getTarget. Ties in score keep this order (the browser sort is stable).
## Within one group the caller's source order is kept: world order in 0.6.
const GROUPS := {
	"outside": [["drop"], ["resource"], ["npc"], ["chest", "garden", "boat", "door"], ["rainbow"],
		["prefab"], ["volcano"], ["campRest"], ["bench"], ["cave"], ["fire", "furnace"], ["alien"]],
	"cave": [["drop"], ["resource"], ["chest"], ["crystal"], ["exit"]],
}
## Kinds whose cave check ignores the cave kind (the same hall in both caves in 0.6).
const ANY_CAVE_KIND := ["crystal", "exit"]
## Kinds that are not interactions in chooseTarget.
const NOT_INTERACTION := ["resource", "drop"]
const MINE_TYPES := ["stone", "ironOre", "copperOre"]
const FORAGE_TYPES := ["branch", "pebble", "sand"]
## 0.6 builds a new home object on every getTarget call (src/model.js:262), so the
## lock never finds the home door again. Copied; see the README.
const FRESH_REF_KINDS := ["prefab"]

const AIM_WEIGHT := 4.0
const TOOL_BONUS := 18.0
const RESOURCE_PENALTY := 8.0
const LOCK_MARGIN := 2.0

const COLLECT_COOLDOWN := 0.28
const ATTACK_COOLDOWN := 0.35
const BOW_COOLDOWN := 0.25
const WALL_RANGE := 53.0
const CREATURE_RANGE := 52.0

## Item names from src/model.js:5 with their src/i18n.js English text.
const NAMES := {
	"bone": ["Luu", "Bone"], "cloth": ["Kangas", "Cloth"], "fang": ["Kihv", "Fang"], "fur": ["Karusnahk", "Fur"],
	"frostShard": ["Jääkild", "Frost shard"], "trollMoss": ["Trollisammal", "Troll moss"], "gold": ["Kuld", "Gold"],
	"banana": ["Banaan", "Banana"], "salve": ["Ravisalv", "Healing salve"], "wood": ["Puit", "Wood"],
	"stone": ["Kivi", "Stone"], "berries": ["Marjad", "Berries"], "crystal": ["Kristall", "Crystal"],
	"star": ["Tähemetall", "Star metal"], "herbs": ["Maitsetaim", "Herb"], "meat": ["Metsloomaliha", "Wild meat"],
	"roast": ["Küpseliha", "Roast meat"], "stew": ["Metsahautis", "Forest stew"], "ironOre": ["Rauamaak", "Iron ore"],
	"copperOre": ["Vasemaak", "Copper ore"], "iron": ["Rauakang", "Iron ingot"], "copper": ["Vasekang", "Copper ingot"],
	"slab": ["Kiviplaat", "Stone slab"], "fish": ["Kala", "Fish"], "cookedFish": ["Küpsetatud kala", "Cooked fish"],
	"carrot": ["Porgand", "Carrot"], "potato": ["Kartul", "Potato"], "magicFlower": ["Võlulill", "Magic flower"],
	"healPotion": ["Tervendav jook", "Healing potion"], "speedPotion": ["Kiirusejook", "Speed potion"],
	"peacePotion": ["Loomasõbra jook", "Animal friendship potion"], "water": ["Joogivesi", "Drinking water"],
	"pearl": ["Merepärl", "Sea pearl"], "fiber": ["Taimekiud", "Plant fibre"], "sand": ["Liiv", "Sand"],
	"glass": ["Klaas", "Glass"], "bakedPotato": ["Küpsekartul", "Baked potato"],
}

## Fixed labels per kind, [et, en].
const KIND_LABEL := {
	"chest": ["Ava hoiukast", "Open storage chest"], "crystal": ["Võta metsakristall", "Collect forest crystal"],
	"exit": ["Mine metsa", "Return to the forest"], "garden": ["Istuta peenrasse", "Plant crops"],
	"boat": ["Istu paati", "Board boat"], "door": ["Ava uks / sisene majja", "Open door / enter house"],
	"rainbow": ["Otsi vikerkaare lõpust kulda", "Search for gold at the rainbow's end"],
	"prefab": ["Sisene koju", "Enter your home"], "volcano": ["Sisene vulkaani", "Enter the volcano"],
	"campRest": ["Puhka järgmise hommikuni", "Rest until morning"], "bench": ["Kasuta meisterdamislauda", "Use crafting bench"],
	"cave": ["Sisene salakoopasse", "Enter hidden cave"], "fire": ["Lõke ja toiduvalmistamine", "Campfire and cooking"],
	"furnace": ["Sulatusahi", "Furnace"], "alien": ["Ütle Nupsile tere", "Say hello to Nups"],
	"whale": ["Sõbralik vaalapüük", "Friendly whale encounter"], "boatExit": ["Astu kaldale", "Go ashore"],
}
## Resource labels by type, [et, en]; anything else is berries.
const RESOURCE_LABEL := {
	"branch": ["Korja oks", "Pick up branch"], "pebble": ["Korja väike kivi", "Pick up pebble"],
	"sand": ["Korja liiva", "Collect sand"], "stump": ["Eemalda känd", "Remove stump"],
	"wood": ["Raiu puud", "Chop tree"], "herbs": ["Korja maitsetaimi", "Gather herbs"],
	"cactus": ["Kogu kaktusevett", "Collect cactus water"], "berries": ["Korja marju", "Gather berries"],
}
const PROMPT := {
	"et": {
		"build_mouse": "Hiir · Vali ruut   E / klõps · Ehita   Q · Pööra   Esc · Lõpeta",
		"build_pad": "Parem kang / ristnupud · Vali ruut   A · Ehita   X · Pööra   B · Lõpeta",
		"fishing": "Õng vees… kala näkkab varsti",
		"charge": "Vibu laeb · %d%% · vabasta RT / tühik",
		"target": "A / E · %s",
		"rod": "RT / tühik · Püüa kala",
		"jump": "A / E · Hüppa",
		"ledge": "Kõrgusaste · A / E või F · Hüppa üles",
		"mine": "Kaevanda %s", "drop": "Korja %s (%d)", "npc": "Räägi: %s",
	},
	"en": {
		"build_mouse": "Mouse · Select tile   E / click · Build   Q · Rotate   Esc · Finish",
		"build_pad": "Right stick / D-pad · Select tile   A · Build   X · Rotate   B · Finish",
		"fishing": "Line cast… a fish will bite soon",
		"charge": "Bow charging · %d%% · release RT / Space",
		"target": "A / E · %s",
		"rod": "RT / Space · Catch fish",
		"jump": "A / E · Jump",
		"ledge": "Ledge · A / E or F · Jump up",
		"mine": "Mine %s", "drop": "Pick up %s (%d)", "npc": "Talk to: %s",
	},
}
## What A / E does with each kind of target (interact and extraInteract).
const ACTION := {
	"resource": "collect", "drop": "pick_up", "bench": "open_craft", "fire": "open_fire", "furnace": "open_furnace",
	"chest": "open_chest", "garden": "open_garden", "npc": "talk", "whale": "whale", "boatExit": "go_ashore",
	"campRest": "rest", "prefab": "enter_home", "rainbow": "claim_rainbow", "crystal": "take_crystal",
	"alien": "greet_nups", "door": "door", "boat": "board_boat", "exit": "leave_cave",
	"cave": "enter_cave", "volcano": "enter_volcano",
}


# ---------- candidates ----------

static func _f(d: Dictionary, key: String, fallback):
	return d[key] if d.has(key) else fallback


static func _scene_ok(src: Dictionary, snap: Dictionary) -> bool:
	var in_cave: bool = snap.get("place", OUTSIDE) == CAVE
	if bool(_f(src, "in_cave", false)) != in_cave:
		return false
	if in_cave and not ANY_CAVE_KIND.has(src.kind) and str(_f(src, "cave_kind", "forest")) != str(_f(snap, "cave_kind", "forest")):
		return false
	if src.kind == "drop" and str(_f(src, "room", "")) != "":
		return false
	return true


static func _exists(src: Dictionary, snap: Dictionary) -> bool:
	match src.kind:
		"resource":
			return bool(_f(src, "alive", true)) or (src.get("type", "") == "wood" and not bool(_f(src, "removed", false)))
		"rainbow":
			return not bool(_f(src, "claimed", false)) and float(_f(src, "until", 0.0)) > float(_f(snap, "world_age", 0.0))
		"crystal":
			return not bool(_f(src, "found", false))
		"alien":
			return bool(_f(src, "arrived", false)) and not bool(_f(src, "friend", false))
	return true


static func label(src: Dictionary, lang: String) -> String:
	var i := 0 if lang == "et" else 1
	var t: Dictionary = PROMPT["et" if i == 0 else "en"]
	match src.kind:
		"drop":
			var item: String = src.get("item", "")
			var name: String = NAMES[item][i] if NAMES.has(item) else item
			return t.drop % [name.to_lower(), int(_f(src, "amount", 0))]
		"resource":
			var kind: String = src.get("type", "")
			if FORAGE_TYPES.has(kind):
				return RESOURCE_LABEL[kind][i]
			if not bool(_f(src, "alive", true)):
				return RESOURCE_LABEL.stump[i]
			if kind == "wood":
				return RESOURCE_LABEL.wood[i]
			if MINE_TYPES.has(kind):
				return t.mine % String(NAMES[kind][i]).to_lower()
			if kind == "herbs" or kind == "cactus":
				return RESOURCE_LABEL[kind][i]
			return RESOURCE_LABEL.berries[i]
		"npc":
			return t.npc % str(_f(src, "name", ""))
		"garden":
			var crop: String = str(_f(src, "crop_label_" + ("et" if i == 0 else "en"), ""))
			return crop if crop != "" else KIND_LABEL.garden[i]
	return KIND_LABEL[src.kind][i]


static func _candidate(src: Dictionary, d: float) -> Dictionary:
	return {"kind": src.kind, "id": src.id, "x": float(src.x), "y": float(src.y), "d": d,
		"type": src.get("type", ""), "label_et": label(src, "et"), "label_en": label(src, "en")}


## Candidates in 0.6 insertion order: kind group first, then the caller's order.
## A source counts when it exists, belongs to this scene, is closer than its range
## and, outside, stands on the player's level (height_at(x, y) -> int).
static func candidates(snap: Dictionary, height_at: Callable) -> Array:
	var out: Array = []
	var place: String = snap.get("place", OUTSIDE)
	if not GROUPS.has(place):
		return out
	var px: float = snap.player_x
	var py: float = snap.player_y
	for group in GROUPS[place]:
		for src in snap.get("sources", []):
			if not group.has(src.kind) or not _scene_ok(src, snap) or not _exists(src, snap):
				continue
			var dx: float = px - float(src.x)
			var dy: float = py - float(src.y)
			var d: float = sqrt(dx * dx + dy * dy)
			if d < RANGE[src.kind] and (place == CAVE or int(height_at.call(float(src.x), float(src.y))) == int(height_at.call(px, py))):
				out.append(_candidate(src, d))
	return out


# ---------- choice and lock ----------

static func score(c: Dictionary, snap: Dictionary, has_interaction: bool) -> float:
	var n: float = c.d if c.d != 0.0 else 1.0
	var dot: float = ((c.x - float(snap.player_x)) * float(snap.aim_x) + (c.y - float(snap.player_y)) * float(snap.aim_y)) / n
	var resource: bool = c.kind == "resource"
	var tool: String = snap.get("tool", "")
	var tool_match: bool = resource and ((tool == "axe" and c.type == "wood") or (tool == "pickaxe" and MINE_TYPES.has(c.type)))
	return c.d - dot * AIM_WEIGHT - (TOOL_BONUS if tool_match and not has_interaction else 0.0) + (RESOURCE_PENALTY if resource and has_interaction else 0.0)


static func lock_of(c) -> Variant:
	if c == null:
		return null
	return {"kind": c.kind, "id": c.id, "x": c.x, "y": c.y}


static func holds(c: Dictionary, lock) -> bool:
	if lock == null or FRESH_REF_KINDS.has(lock.kind):
		return false
	return c.kind == lock.kind and c.id == lock.id and c.x == lock.x and c.y == lock.y


## chooseTarget: empty clears the lock; else the best score, unless the held target
## scores at most LOCK_MARGIN worse. Ties keep insertion order.
static func choose(cands: Array, snap: Dictionary, lock) -> Dictionary:
	if cands.is_empty():
		return {"target": null, "lock": null, "order": []}
	var has_interaction := false
	for c in cands:
		if not NOT_INTERACTION.has(c.kind):
			has_interaction = true
			break
	var order: Array = []
	for i in cands.size():
		var c: Dictionary = cands[i].duplicate()
		c["score"] = score(c, snap, has_interaction)
		c["index"] = i
		order.append(c)
	order.sort_custom(func(a, b): return a.score < b.score or (a.score == b.score and a.index < b.index))
	var best: Dictionary = order[0]
	var held = null
	for c in order:
		if holds(c, lock):
			held = c
			break
	var chosen: Dictionary = held if held != null and held.score <= best.score + LOCK_MARGIN else best
	return {"target": chosen, "lock": lock_of(chosen), "order": order}


## getTarget: the one answer for the prompt and for every press.
## In a boat: the whale below 240 px, else going ashore; the lock is left alone.
## In a room: not covered here (G4-18); the lock is left alone.
static func resolve(snap: Dictionary, lock, height_at: Callable) -> Dictionary:
	var place: String = snap.get("place", OUTSIDE)
	if place == ROOM:
		return {"target": null, "lock": lock, "order": [], "room_not_covered": true}
	if bool(snap.get("in_boat", false)):
		var px: float = snap.player_x
		var py: float = snap.player_y
		var wx: float = float(snap.get("whale_x", -1e9))
		var wy: float = float(snap.get("whale_y", -1e9))
		var src: Dictionary
		if sqrt((px - wx) * (px - wx) + (py - wy) * (py - wy)) < WHALE_RANGE:
			src = {"kind": "whale", "id": "whale", "x": wx, "y": wy}
		else:
			src = {"kind": "boatExit", "id": "boat_exit", "x": px, "y": py}
		var t := _candidate(src, -1.0)
		t.erase("d")
		return {"target": t, "lock": lock, "order": null}
	return choose(candidates(snap, height_at), snap, lock)


# ---------- prompt ----------

## The HUD line (src/game.js:481-482). The target is resolve()'s answer for this frame.
static func prompt(lang: String, ui: Dictionary, tool: String, target) -> String:
	var t: Dictionary = PROMPT["et" if lang == "et" else "en"]
	var line: String
	if bool(ui.get("build", false)):
		line = t.build_pad if bool(ui.get("pad", false)) else t.build_mouse
	elif bool(ui.get("fishing", false)):
		line = t.fishing
	elif float(ui.get("charge_power", -1.0)) >= 0.0:
		line = t.charge % int(floor(float(ui.charge_power) * 100.0 + 0.5))
	elif target != null:
		line = t.target % target["label_" + ("et" if lang == "et" else "en")]
	elif tool == "rod" and bool(ui.get("rod_shore", false)):
		line = t.rod
	else:
		line = t.jump
	if not bool(ui.get("build", false)) and target == null and bool(ui.get("cliff_hint", false)):
		line = t.ledge
	return line


# ---------- presses ----------

static func tool_ok(target: Dictionary, tool: String) -> bool:
	var kind: String = target.get("type", "")
	if FORAGE_TYPES.has(kind):
		return true
	if kind == "wood":
		return tool == "axe"
	if MINE_TYPES.has(kind):
		return tool == "pickaxe"
	return true


static func _result(action: String, target, lock, cooldown: float) -> Dictionary:
	return {"action": action, "target": target, "lock": lock, "cooldown": cooldown, "tool_ok": null, "hit": null}


## E or pad A (interact). Same function for both. Asks resolve() again at the press.
static func press_interact(snap: Dictionary, lock, ui: Dictionary, height_at: Callable) -> Dictionary:
	var cooldown: float = float(ui.get("cooldown", 0.0))
	if not bool(ui.get("started", true)) or bool(ui.get("paused", false)) or bool(ui.get("death", false)) or cooldown > 0.0:
		return _result("ignored", null, lock, cooldown)
	if bool(ui.get("build", false)):
		return _result("build_place", null, lock, cooldown)
	var r := resolve(snap, lock, height_at)
	if r.get("room_not_covered", false):
		return _result("room_not_covered", null, lock, cooldown)
	var t = r.target
	if t == null:
		return _result("jump", null, r.lock, cooldown)
	var action: String = ACTION[t.kind]
	if t.kind == "cave" or t.kind == "volcano":
		var owned: Array = snap.get("owned_tools", [])
		if not owned.has("pickaxe") or not owned.has("torch"):
			action = "need_pickaxe_torch"
	var out := _result(action, t, r.lock, COLLECT_COOLDOWN if t.kind == "resource" else cooldown)
	if t.kind == "resource":
		out.tool_ok = tool_ok(t, snap.get("tool", ""))
	return out


static func _nearest(list: Array, px: float, py: float, limit: float):
	var best = null
	var best_d := INF
	for e in list:
		var d: float = sqrt((float(e.x) - px) * (float(e.x) - px) + (float(e.y) - py) * (float(e.y) - py))
		if d < limit and d < best_d:
			best = e
			best_d = d
	return best


## Pad X (src/game.js:566, then beginAction, endAction and attack). It does not use
## the prompt: build rotates, the bow shoots, the rod fishes; otherwise a swing hits a
## wall (axe, outside), else a creature, and only then collects a resource target.
static func press_x(snap: Dictionary, lock, ui: Dictionary, height_at: Callable) -> Dictionary:
	var cooldown: float = float(ui.get("cooldown", 0.0))
	if not bool(ui.get("started", true)) or bool(ui.get("paused", false)) or bool(ui.get("death", false)):
		return _result("ignored", null, lock, cooldown)
	if bool(ui.get("build", false)):
		return _result("rotate_build", null, lock, cooldown)
	var tool: String = snap.get("tool", "")
	if tool == "bow":
		return _result("bow_shot", null, lock, BOW_COOLDOWN)
	if tool == "rod":
		return _result("fish", null, lock, cooldown)
	if cooldown > 0.0:
		return _result("ignored", null, lock, cooldown)
	var place: String = snap.get("place", OUTSIDE)
	var px: float = snap.player_x
	var py: float = snap.player_y
	if tool == "axe" and place == OUTSIDE:
		var wall = _nearest(snap.get("walls", []), px, py, WALL_RANGE)
		if wall != null:
			var hit_wall := _result("hit_wall", null, lock, ATTACK_COOLDOWN)
			hit_wall.hit = wall.id
			return hit_wall
	var living: Array = []
	if place != ROOM:
		for e in snap.get("creatures", []):
			var e_cave := bool(_f(e, "in_cave", false))
			if place == CAVE:
				if e_cave and str(_f(e, "cave_kind", "forest")) == str(_f(snap, "cave_kind", "forest")) and float(_f(e, "hp", 1.0)) > 0.0:
					living.append(e)
			elif not e_cave:
				living.append(e)
	var creature = _nearest(living, px, py, CREATURE_RANGE)
	if creature != null:
		var hit := _result("hit_creature", null, lock, ATTACK_COOLDOWN)
		hit.hit = creature.id
		return hit
	var r := resolve(snap, lock, height_at)
	if r.get("room_not_covered", false):
		return _result("room_not_covered", null, lock, ATTACK_COOLDOWN)
	var t = r.target
	if t != null and t.kind == "resource":
		var out := _result("swing_collect", t, r.lock, ATTACK_COOLDOWN)
		out.tool_ok = tool_ok(t, tool)
		return out
	return _result("swing", t, r.lock, ATTACK_COOLDOWN)
