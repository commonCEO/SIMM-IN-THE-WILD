extends RefCounted
# The state and the rules behind the new interface. No nodes, no files written, no input: the scene and the windows ask
# this object what is possible and why not. Numbers come from data/game.json, exported from browser 0.6.
# Rules that differ from browser 0.6 are marked PROPOSAL and can be switched off in options.

const PLACE_BENCH := "bench"
const PLACE_FIRE := "fire"
const PLACE_FURNACE := "furnace"
const PLACE_WATER := "water"
const CHEST_SLOTS := 20                  # PROPOSAL: as many as the first bag. Browser 0.6 has no limit
const GOALS := ["pickaxe", "fire", "rest", "torch", "garden", "leina"]
const FACE := {"ranger": "face_leina", "miner": "face_bronkings"}
const HOME := ["floor", "stoneFloor", "wall", "window", "door", "roof", "ceiling", "stairs", "chest", "bed", "table", "garden", "boat", "nest", "furnace", "fire"]
const LIGHT := ["torch", "fire", "deskLamp", "wallLamp", "yardLamp", "crystalLamp", "frostLamp", "goldLamp", "beacon"]
const ORDER := ["pickaxe", "fiber", "axe", "fire", "torch", "chest", "bow", "rod", "table", "bed", "garden", "bag", "furnace", "water", "healPotion"]

var data: Dictionary
var words: Dictionary
var friends: Dictionary                # my own content for the friendship PROPOSAL, kept apart from the exported data
var by_id := {}
var lang := "et"
var options := {"auto_tool": true, "discover": true, "sound": true, "size": 0, "calm": false}      # auto_tool, discover and calm are PROPOSALS
var s := {}


func _init() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string("res://data/game.json"))
	words = JSON.parse_string(FileAccess.get_file_as_string("res://data/text.json"))
	friends = JSON.parse_string(FileAccess.get_file_as_string("res://data/friends.json"))
	for r in data.recipes: by_id[r.id] = r
	fresh()


func fresh() -> void:
	var b: Dictionary = data.start
	s = {
		"bag": {}, "seen": {}, "tools": (b.tools as Array).duplicate(), "gear": {}, "slots": int(b.slots), "health": float(b.health), "food": float(b.hunger),
		"level": int(b.level), "xp": int(b.xp), "points": int(b.points), "skills": {}, "day": int(b.day), "time": float(b.time),
		"tool": 0, "new": {}, "made_today": [], "placed": [], "done": {}, "helped": {}, "food_shown": 0.0,
		"age": 0.0, "friends": {}, "gone": {}, "carry": {}, "tufts": [], "nups": {"come": false, "friend": false, "pets": 0, "day": 0},
	}


# ---------------------------------------------------------------- words
func say(key: String, a := "") -> String:
	return (words[key][lang] as String).replace("{0}", a) if words.has(key) else key


func item_name(id: String) -> String:
	if data.items.has(id): return data.items[id][lang]
	for t in data.tools:
		if t.id == id: return t.name[lang]
	return recipe_name(id)


func recipe_name(id: String) -> String:
	return by_id[id].name[lang].split(" (")[0] if by_id.has(id) else id


# ---------------------------------------------------------------- the bag and the chests
func in_bag(id: String) -> int:
	return int(s.bag.get(id, 0))


func have(id: String) -> int:
	# What the bench, the building and the wishes can use: the bag and every chest of this clearing.
	# Browser 0.6 counts the chests within 120 units of Simm (model.js:129) and takes gifts for people from the bag only.
	var n := in_bag(id)
	for d in s.placed: n += int(d.get("items", {}).get(id, 0))
	return n


func used(box: Dictionary = s.bag) -> int:
	var n := 0
	for id in box: n += ceili(float(box[id]) / float(data.stack))
	return n


func fits(id: String, n: int) -> bool:
	return room(s.bag, s.slots, id) >= n


func room(box: Dictionary, slots: int, id: String) -> int:
	# how many more of this go into the box
	var h := int(box.get(id, 0))
	return (slots - used(box) + ceili(h / float(data.stack))) * int(data.stack) - h


func add(id: String, n: int) -> bool:
	# All or nothing, as addItem in model.js
	if n <= 0 or not fits(id, n): return false
	s.bag[id] = in_bag(id) + n
	if not s.seen.has(id): s.new[id] = true
	s.seen[id] = true
	return true


func stacks(box: Dictionary = s.bag) -> Array:
	var out := []
	for id in box:
		var n: int = box[id]
		while n > 0:
			out.append({"id": id, "n": mini(n, int(data.stack))})
			n -= int(data.stack)
	return out


func _boxes() -> Array:
	var out := [s.bag]
	for d in s.placed:
		if d.has("items"): out.append(d.items)
	return out


func _pay(cost: Dictionary) -> void:
	# from the bag first, then from the chests, as in model.js:129 to 131
	for id in cost:
		var n := int(cost[id])
		for box in _boxes():
			var k := mini(n, int(box.get(id, 0)))
			if k <= 0: continue
			_out_of(box, id, k)
			n -= k


func _out_of(box: Dictionary, id: String, n: int) -> void:
	box[id] = int(box[id]) - n
	if box[id] <= 0: box.erase(id)


func _keep() -> Dictionary:
	# a picture of the bag and the chests, for an exchange that may fail half way
	return {"boxes": _boxes().map(func(b): return b.duplicate()), "seen": s.seen.duplicate(), "new": s.new.duplicate()}


func _undo(old: Dictionary) -> void:
	var now := _boxes()
	for i in now.size():
		now[i].clear()
		now[i].merge(old.boxes[i])
	s.seen = old.seen
	s.new = old.new


func chest_stacks(i: int) -> Array:
	return stacks(s.placed[i].get("items", {}))


func store(i: int, id: String, n: int) -> int:
	# from the bag into this chest, as much as fits; returns how many went over
	var box: Dictionary = s.placed[i].items
	var k := mini(mini(n, in_bag(id)), room(box, CHEST_SLOTS, id))
	if k <= 0: return 0
	_out_of(s.bag, id, k)
	box[id] = int(box.get(id, 0)) + k
	return k


func fetch(i: int, id: String, n: int) -> int:
	# out of this chest into the bag, as much as fits
	var box: Dictionary = s.placed[i].items
	var k := mini(mini(n, int(box.get(id, 0))), room(s.bag, s.slots, id))
	if k <= 0: return 0
	_out_of(box, id, k)
	s.bag[id] = in_bag(id) + k
	return k


func store_same(i: int) -> int:
	# everything of which the chest already has some
	var n := 0
	for id in s.bag.keys():
		if s.placed[i].items.has(id): n += store(i, id, in_bag(id))
	return n


# ---------------------------------------------------------------- making things
func cost(id: String) -> Dictionary:
	# The craft skill takes a tenth off per rank, rounded up, at least one (costFor in game.js)
	var out := {}
	var rank := int(s.skills.get("craft", 0))
	for k in by_id[id].cost: out[k] = maxi(1, ceili(float(by_id[id].cost[k]) * (1.0 - 0.1 * rank) - 0.000001))
	return out


func output(id: String) -> String:
	return by_id[id].get("output", id)


func quantity(id: String) -> int:
	# The skill mason doubles the slabs (model.js:85 and 140)
	return int(by_id[id].get("quantity", 1)) * (2 if id == "slab" and int(s.skills.get("mason", 0)) else 1)


func owned(id: String) -> bool:
	var r: Dictionary = by_id[id]
	if r.get("gear", "") != "": return s.gear.get(r.gear, false)
	if r.get("upgrade", false): return s.slots >= 40
	return not (r.get("build", false) or r.get("item", false) or r.get("cook", false) or r.get("smelt", false)) and s.tools.has(id)


func need(id: String) -> Array:
	var c := cost(id)
	var out := []
	for k in c: out.append({"pic": k, "have": have(k), "need": int(c[k])})
	return out


func missing(id: String) -> Array:
	return need(id).filter(func(n): return n.have < n.need)


func place_for(id: String) -> String:
	var r: Dictionary = by_id[id]
	if r.get("cook", false): return PLACE_FIRE
	if r.get("smelt", false): return PLACE_FURNACE
	if r.get("water", false): return PLACE_WATER
	return "" if r.get("hand", false) or r.get("build", false) else PLACE_BENCH


func step_for(id: String, places: Array) -> String:
	# If everything that is missing can be made right now from the bag, return the first thing to make; else "".
	var first := ""
	var left := {}
	for box in _boxes():
		for k in box: left[k] = int(left.get(k, 0)) + int(box[k])
	var c := cost(id)
	for k in c:
		if have(k) >= int(c[k]): left[k] = have(k) - int(c[k])
	for m in missing(id):
		var way := ""
		for r in data.recipes:
			if output(r.id) != m.pic or r.id == id: continue
			var p := place_for(r.id)
			if p != "" and not places.has(p): continue
			var times := ceili(float(m.need - m.have) / quantity(r.id))
			var c2 := cost(r.id)
			if c2.is_empty(): continue
			var ok := true
			for k in c2: ok = ok and int(left.get(k, 0)) >= int(c2[k]) * times
			if ok:
				way = r.id
				for k in c2: left[k] = int(left[k]) - int(c2[k]) * times
				break
		if way == "": return ""
		if first == "": first = way
	return first


func status(id: String, places: Array) -> Dictionary:
	# What the big button says: {act: make | build | step | none, why, step, lack}
	var r: Dictionary = by_id[id]
	if owned(id): return {"act": "none", "why": "have"}
	if r.get("gear", "") in ["axe", "pickaxe", "bow"] and not s.tools.has(r.gear): return {"act": "none", "why": "basic", "step": r.gear}
	var lack := missing(id)
	var p := place_for(id)
	if lack.size():
		var st := step_for(id, places)
		if st != "": return {"act": "step", "why": "", "step": st, "lack": lack}
		return {"act": "none", "why": "missing", "lack": lack}
	if p != "" and not places.has(p): return {"act": "none", "why": p}
	if r.get("item", false) or r.get("cook", false) or r.get("smelt", false):
		if not _fits_after(id): return {"act": "none", "why": "full"}
	return {"act": "build" if r.get("build", false) else "make", "why": ""}


func _fits_after(id: String) -> bool:
	var old := _keep()
	_pay(cost(id))
	var ok := fits(output(id), quantity(id))
	_undo(old)
	return ok


func make(id: String, places: Array) -> Dictionary:
	# Makes the thing, or its missing part first. Returns {ok, id, n, level_up}. Building is done by place().
	var st := status(id, places)
	if st.act == "step": return make(st.step, places)
	if st.act != "make": return {"ok": false, "why": "build" if st.act == "build" else st.why}
	var r: Dictionary = by_id[id]
	_pay(cost(id))
	var out := output(id)
	var n := quantity(id)
	if r.get("item", false) or r.get("cook", false) or r.get("smelt", false): add(out, n)
	elif r.get("gear", "") != "": s.gear[r.gear] = true
	elif r.get("upgrade", false): s.slots += 5
	else: s.tools.append(id)
	_made(id)
	return {"ok": true, "id": out, "n": n, "level_up": gain(8)}


func place(id: String, at: Vector2, turn := 0) -> Dictionary:
	# Builds the thing. The missing part is not made on the way, so it is refused like any other missing material.
	if not by_id[id].get("build", false): return {"ok": false, "why": "make"}
	var st := status(id, [])
	if st.act != "build": return {"ok": false, "why": "missing" if st.act == "step" else st.why}
	var paid := cost(id)
	_pay(paid)
	s.placed.append({"id": id, "at": at, "turn": turn, "day": s.day, "paid": paid})
	if id == "chest": s.placed[-1]["items"] = {}
	_made(id)
	return {"ok": true, "id": id, "level_up": gain(5)}


# ---------------------------------------------------------------- PROPOSAL: a built thing can be lifted, moved and taken apart
# Browser 0.6 only lets walls be broken, with half the wood back. Here nothing is lost, so a child can try things out.
func can_lift(i: int) -> String:
	return "still_growing" if s.placed[i].get("crop", "") != "" else ""


func lift(i: int) -> bool:
	if not s.carry.is_empty() or can_lift(i) != "": return false
	s.carry = s.placed[i]
	s.placed.remove_at(i)
	return true


func put_down(at: Vector2, turn: int) -> bool:
	if s.carry.is_empty(): return false
	s.carry.at = at
	s.carry.turn = turn
	return put_back()


func put_back() -> bool:
	if s.carry.is_empty(): return false
	s.placed.append(s.carry)
	s.carry = {}
	return true


func take_apart() -> Dictionary:
	# All materials come back, and what lay in a chest, or nothing happens when the bag is too full
	if s.carry.is_empty(): return {"ok": false, "why": "nothing"}
	var old := _keep()
	var paid: Dictionary = s.carry.paid.duplicate()
	for k in s.carry.get("items", {}): paid[k] = int(paid.get(k, 0)) + int(s.carry.items[k])
	for k in paid:
		if not add(k, int(paid[k])):
			_undo(old)
			return {"ok": false, "why": "full"}
	var id: String = s.carry.id
	s.carry = {}
	return {"ok": true, "id": id, "back": paid}


# ---------------------------------------------------------------- the raised bed (model.js:143 to 146)
func plant(i: int, crop: String) -> bool:
	var bed: Dictionary = s.placed[i]
	if bed.id != "garden" or bed.get("crop", "") != "" or not data.crops.has(crop): return false
	bed.crop = crop
	bed.planted = s.age
	s.done["plant"] = true
	return true


func progress(i: int) -> float:
	var bed: Dictionary = s.placed[i]
	return clampf((s.age - bed.planted) / float(data.crops[bed.crop].seconds), 0.0, 1.0) if bed.get("crop", "") != "" else 0.0


func harvest_bed(i: int) -> Dictionary:
	if progress(i) < 1.0: return {"ok": false, "why": "growing"}
	var crop: String = s.placed[i].crop
	var n := int(data.crops[crop].n)
	if not add(crop, n): return {"ok": false, "why": "full"}
	s.placed[i].erase("crop")
	return {"ok": true, "id": crop, "n": n, "level_up": gain(10)}


func beds() -> Array:
	return range(s.placed.size()).filter(func(i): return s.placed[i].id == "garden")


func _made(id: String) -> void:
	if not s.made_today.has(id): s.made_today.append(id)
	s.done[id] = true


func groups(id: String) -> Array:
	var r: Dictionary = by_id[id]
	var out := []
	if r.get("cook", false) or data.foods.has(output(id)) or id in ["water", "salve", "healPotion", "speedPotion", "peacePotion"]: out.append("food")
	if id in HOME: out.append("home")
	if id in LIGHT: out.append("light")
	if out.is_empty() or id == "torch": out.append("tools")
	return out


func known(id: String) -> bool:
	# PROPOSAL: a recipe shows up when all its materials have been in the bag once, or when a goal asks for it.
	if not options.discover or owned(id) or id == goal_id(): return true
	var c: Dictionary = by_id[id].cost
	if c.is_empty(): return false
	for k in c:
		if not s.seen.has(k): return false
	return true


func book(filter: String, places: Array) -> Array:
	# Recipes for one picture filter: what can be made now first, then what is nearly there, then the rest.
	var out := []
	for r in data.recipes:
		if filter == "now":
			if not known(r.id) or owned(r.id): continue
		elif filter != "all" and not groups(r.id).has(filter): continue
		var st := status(r.id, places)
		var part := 0.0
		var nd := need(r.id)
		for n in nd: part += minf(1.0, float(n.have) / n.need) / nd.size()
		if nd.is_empty(): part = 1.0
		var rank := 0 if r.id == goal_id() else 1 if st.act in ["make", "build"] else 2 if st.act == "step" else 4 if st.why == "have" else 3
		var o := ORDER.find(r.id)
		out.append({"id": r.id, "act": st.act, "why": st.why, "part": part, "sort": rank * 1000 + (o if o >= 0 else 100) + (0 if rank < 3 else int((1.0 - part) * 400))})
	out.sort_custom(func(a, b): return a.sort < b.sort if a.sort != b.sort else a.id < b.id)
	return out


func hidden_count() -> int:
	return data.recipes.filter(func(r): return not known(r.id)).size()


func used_for(id: String) -> Array:
	var out := []
	for r in data.recipes:
		if r.cost.has(id) and (known(r.id) or not options.discover): out.append(r.id)
	out.sort_custom(func(a, b): return (ORDER.find(a) if ORDER.has(a) else 99) < (ORDER.find(b) if ORDER.has(b) else 99))
	return out


# ---------------------------------------------------------------- gathering
func tool_id() -> String:
	return data.tools[s.tool].id


func can_work(kind: String) -> String:
	# "" when Simm can work here, else what is missing. PROPOSAL: with auto_tool the right tool comes into the hand by itself.
	var g: Dictionary = data.gather.get(kind, {})
	var t: String = g.get("tool", "")
	if t == "" or tool_id() == t: return ""
	if not s.tools.has(t): return "need_" + t
	return "" if options.auto_tool else "need_" + t


func take_tool(kind: String) -> bool:
	var t: String = data.gather.get(kind, {}).get("tool", "")
	if t == "" or tool_id() == t or not s.tools.has(t) or not options.auto_tool: return false
	for i in data.tools.size():
		if data.tools[i].id == t: s.tool = i
	return true


func power(kind: String) -> int:
	return 1 + int(s.skills.get("gather", 0)) + int({"tree": s.gear.get("axe", false), "boulder": s.gear.get("pickaxe", false)}.get(kind, false))


func is_there(thing: String) -> bool:
	return int(s.gone.get(thing, 0)) <= s.day


func take(thing: String, kind: String) -> Dictionary:
	# Picks a thing of the world up. In browser 0.6 a tree is back after 1080 s (three days), a pebble after 720 s, a branch,
	# berries and herbs after 360 s (game.js:352, model.js:185), and a big stone never (model.js:152).
	# PROPOSAL: a tree needs three nights, everything else one, and it is back in the morning, so the morning can tell about it.
	# The big stone comes back too, because this clearing is the whole world here.
	if not is_there(thing): return {"ok": false, "why": "gone"}
	var r := harvest(kind)
	if r.ok: s.gone[thing] = s.day + (3 if kind == "tree" else 1)
	return r


func harvest(kind: String) -> Dictionary:
	var g: Dictionary = data.gather[kind] if data.gather.has(kind) else {"item": data.loose[kind].item, "n": data.loose[kind].n, "loose": true}
	var n := int(g.n)
	if not g.has("loose"): n += int(s.skills.get("gather", 0)) + (2 if kind == "tree" and int(s.skills.get("logger", 0)) else 0)
	if not add(g.item, n): return {"ok": false, "why": "full"}
	return {"ok": true, "id": g.item, "n": n, "level_up": gain(2 if g.has("loose") else 10)}


func choose_tool(step: int) -> void:
	# LB and RB skip tools that are not made yet
	var n: int = data.tools.size()
	for i in range(1, n + 1):
		var k := posmod(s.tool + step * i, n)
		if s.tools.has(data.tools[k].id):
			s.tool = k
			return


# ---------------------------------------------------------------- body, day and level
func max_health() -> int:
	return 5 + int(s.skills.get("combat", 0)) + (1 if s.gear.get("charm", false) else 0) + (3 if s.skills.get("guardian", 0) else 0)


func gain(n: int) -> bool:
	s.xp += n
	var up := false
	while s.xp >= s.level * int(data.level_step):
		s.xp -= s.level * int(data.level_step)
		s.level += 1
		s.points += 1
		up = true
	return up


func hurt(n: int) -> bool:
	# damagePlayer() in game.js. True when no heart is left
	s.health = maxf(0.0, s.health - n)
	return s.health <= 0.0


func pick_tuft(i: int) -> Dictionary:
	# What a moss creature had collected (zombie loot of 0.6: cloth 2, bone 1). All of it, or it stays there: nothing gets lost
	var items: Dictionary = s.tufts[i].items
	var old := _keep()
	for id in items:
		if not add(id, int(items[id])):
			_undo(old)
			return {"ok": false, "why": "full"}
	s.tufts.remove_at(i)
	return {"ok": true, "items": items}


func food_in_bag() -> String:
	for k in ["stew", "cookedFish", "roast", "bakedPotato", "carrot", "banana", "berries"]:
		if in_bag(k) > 0: return k
	return ""


func eat(id := "") -> Dictionary:
	var f := id if id != "" else food_in_bag()
	if f == "" or in_bag(f) <= 0 or not data.foods.has(f): return {"ok": false, "why": "no_food"}
	if s.food >= 100.0 and s.health >= max_health(): return {"ok": false, "why": "not_hungry"}
	_pay({f: 1})
	s.food = minf(100.0, s.food + data.foods[f][0])
	s.health = minf(max_health(), s.health + data.foods[f][1])
	return {"ok": true, "id": f}


func advance(dt: float) -> bool:
	# Time while the player is awake. A dawn that comes in this way gives 20 XP (game.js:508), sleeping gives none.
	# Returns true when that fills a level.
	var up := false
	s.time += dt
	s.age += dt
	s.food = maxf(0.0, s.food - dt * data.hunger_per_second)
	while s.time >= data.day_length:
		s.time -= data.day_length
		s.day += 1
		up = gain(20) or up
	return up


func sky() -> Dictionary:
	# Day, then the last 45 seconds of light as a sinking sun, then night. The game itself has day and night only.
	if s.time >= data.night_from: return {"sky": "night", "left": 0.0}
	if s.time >= data.night_from - 45.0: return {"sky": "dusk", "left": (data.night_from - s.time) / 45.0}
	return {"sky": "day", "left": 1.0}


func rest() -> Dictionary:
	# sleepUntilMorning in game.js: next day, full health, at least 25 food, and the plants get the hours that were slept.
	# PROPOSAL: the morning tells what changed: ripe or grown plants, gifts from friends, and what grew back.
	var made: Array = s.made_today.duplicate()
	var before := {}
	for i in beds(): before[i] = progress(i)
	s.age += data.day_length - s.time
	s.day += 1
	s.time = 0.0
	s.health = float(max_health())
	s.food = maxf(25.0, s.food)
	s.made_today = []
	s.done["rest"] = true
	var news := []
	for i in beds():
		if s.placed[i].get("crop", "") == "" or before[i] >= 1.0: continue
		news.append({"pic": s.placed[i].crop, "kind": "ripe" if progress(i) >= 1.0 else "grew"})
	for id in s.friends:
		var f: Dictionary = s.friends[id]
		var g: Dictionary = friends[id].gift
		if int(f.helped) != s.day - 1: continue
		for k in g:
			if add(k, int(g[k])): news.append({"pic": k, "n": int(g[k]), "kind": "gift", "who": id})
	if s.gone.values().any(func(d): return int(d) == s.day): news.append({"pic": "leaf", "kind": "back"})
	return {"day": s.day, "made": made, "news": news}


# ---------------------------------------------------------------- goals
func goal_id() -> String:
	for g in GOALS:
		if s.helped.get("ranger", false) and g in ["garden", "leina"]: continue
		if g == "leina": return g
		if g == "garden" and beds().is_empty() and s.carry.get("id", "") != "garden": return g      # taken apart again
		elif not s.done.get(g, false) and not (by_id.has(g) and s.tools.has(g)): return g
	return ""


func raw_need(id: String) -> Array:
	# The goal in things that can be picked up: fibre is shown as the herb it comes from.
	var out := []
	for n in need(id):
		var way: Dictionary = by_id.get(n.pic, {})
		if n.pic == "fiber" and n.have < n.need and not way.is_empty():
			var times := ceili(float(n.need - n.have) / quantity("fiber"))
			out.append({"pic": "herbs", "have": have("herbs"), "need": times})
		else: out.append(n)
	return out


func goal() -> Dictionary:
	var g := goal_id()
	match g:
		"": return _friend_goal()
		"rest": return {"id": g, "pic": "bed", "text": say("g_rest"), "need": []}
		"leina":
			# the last goal has steps of its own, so the words and the picture follow the plant
			var need_l := []
			for k in person("ranger").request: need_l.append({"pic": k, "have": have(k), "need": int(person("ranger").request[k])})
			var step := carrots()
			return {"id": g, "pic": "face_leina" if step == "bring" else "garden", "text": say("g_" + step), "need": need_l, "step": step}
	return {"id": g, "pic": g, "text": say("g_" + g), "need": raw_need(g)}


func _friend_goal() -> Dictionary:
	# After the first goals every day has a small one: hear what a friend wishes, then bring it. Nothing is lost by leaving it.
	for id in ["ranger", "miner"]:
		var w := wish(id)
		if int(friend(id).day) != s.day or w.get("kind", "") != "small": continue
		return {"id": "wish", "who": id, "pic": FACE[id], "text": say("g_wish_" + id), "need": w.need.keys().map(func(k): return {"pic": k, "have": have(k), "need": int(w.need[k])})}
	for id in ["ranger", "miner"]:
		if int(friend(id).day) != s.day: return {"id": "talk", "who": id, "pic": FACE[id], "text": say("g_talk_" + id), "need": []}
	return {}


func carrots() -> String:
	# What the three carrots need now: a bed with carrots, time, a harvest, or the walk to Leina
	if can_give("ranger"): return "bring"
	var state := "plant"
	for i in beds():
		if s.placed[i].get("crop", "") != "carrot": continue
		if progress(i) >= 1.0: return "pick"
		state = "grow"
	return state


func wanted() -> Dictionary:
	# What should glow in the world: materials the goal still needs, and the place to go when all is there.
	var out := {}
	var g := goal()
	if g.is_empty(): return out
	if g.id == "leina": return {{"bring": "leina", "grow": "tent"}.get(g.step, "garden"): true}
	for n in g.need:
		if n.have < n.need: out[n.pic] = true
	if out.is_empty():
		if g.has("who"): out[{"ranger": "leina", "miner": "bronkings"}[g.who]] = true
		elif g.id == "rest": out["tent"] = true
		elif not by_id[g.id].get("build", false): out["bench"] = true
	return out


# ---------------------------------------------------------------- people and skills
func person(id: String) -> Dictionary:
	for p in data.people:
		if p.id == id: return p
	return {}


func can_give(id: String) -> bool:
	if s.helped.get(id, false): return false
	var q: Dictionary = person(id).request
	for k in q:
		if have(k) < int(q[k]): return false
	return true


func give(id: String) -> Dictionary:
	if not can_give(id): return {"ok": false, "why": "given" if s.helped.get(id, false) else "missing"}
	var p := person(id)
	var old := _keep()
	_pay(p.request)
	for k in p.reward:
		if not add(k, int(p.reward[k])):
			_undo(old)
			return {"ok": false, "why": "full"}
	s.helped[id] = true
	_petal(id, 2.0)
	s.friends[id].helped = s.day
	return {"ok": true, "reward": p.reward, "level_up": gain(35)}


# ---------------------------------------------------------------- PROPOSAL: friends (data/friends.json)
# A flower with five petals per person. It only ever grows: nothing is lost by staying away or by ignoring a wish.
# Days are the days of the game, never the real calendar.
const STRANGER := {"petals": 0.0, "met": 0, "day": 0, "wish": 0, "helped": 0}

func friend(id: String) -> Dictionary:
	# A question: it stores nothing. What it returns for somebody whom Simm has not met is read only.
	return s.friends.get(id, STRANGER)


func _friend(id: String) -> Dictionary:
	# the stored entry, for greet(), grant() and _petal(), which change it
	if not s.friends.has(id): s.friends[id] = STRANGER.duplicate()
	return s.friends[id]


func _petal(id: String, n: float) -> void:
	_friend(id).petals = minf(float(friends.petals), _friend(id).petals + n)


func greet(id: String) -> Dictionary:
	# Talking. The first time on each day makes the flower grow a little.
	var f := _friend(id)
	var first: bool = int(f.day) != s.day
	if first:
		if int(f.met) == 0: f.met = s.day
		f.day = s.day
		_petal(id, 0.5)
	return {"first": first, "line": line(id)}


func line(id: String) -> String:
	# The person's own line from 0.6 on the first day, then a new one each day
	var f := friend(id)
	var n: int = s.day - int(f.met)
	if n <= 0: return ""
	var l: Array = friends[id].lines
	return l[(n - 1) % l.size()][lang]


func wish(id: String) -> Dictionary:
	# One wish at a time: today's small one from the second day on, else the big one, else none.
	# When the big one can be handed over right now, it comes first.
	var f := friend(id)
	var p := person(id)
	var big := {"kind": "big", "need": p.request, "give": p.reward, "text": say("leina_1" if id == "ranger" else "bronkings_1")}
	if can_give(id): return big
	var n: int = s.day - int(f.met)
	if int(f.met) > 0 and n > 0 and int(f.wish) != s.day:
		var w: Dictionary = friends[id].wishes[(n - 1) % friends[id].wishes.size()]
		return {"kind": "small", "need": w.need, "give": w.give, "text": w.text[lang]}
	return {} if s.helped.get(id, false) else big


func can_grant(id: String) -> bool:
	var w := wish(id)
	if w.is_empty(): return false
	for k in w.need:
		if have(k) < int(w.need[k]): return false
	return true


func grant(id: String) -> Dictionary:
	var w := wish(id)
	if not can_grant(id): return {"ok": false, "why": "nothing" if w.is_empty() else "missing"}
	if w.kind == "big":
		var r := give(id)
		if r.ok: r["kind"] = "big"
		return r
	var old := _keep()
	_pay(w.need)
	for k in w.give:
		if not add(k, int(w.give[k])):
			_undo(old)
			return {"ok": false, "why": "full"}
	_friend(id).wish = s.day
	_friend(id).helped = s.day
	_petal(id, 1.0)
	return {"ok": true, "kind": "small", "reward": w.give, "level_up": gain(10)}


# ---------------------------------------------------------------- Nups
func nups_comes() -> bool:
	# game.js:509: after 55 seconds of the first day, or on any later day
	if s.nups.come or not (s.time > 55.0 or s.day > 1): return false
	s.nups.come = true
	return true


func greet_nups() -> Dictionary:
	# game.js:391: six star metal and 35 XP for the first hello
	if not s.nups.come or s.nups.friend: return {"ok": false, "why": "given" if s.nups.friend else "gone"}
	if not add("star", 6): return {"ok": false, "why": "full"}
	s.nups.friend = true
	return {"ok": true, "id": "star", "n": 6, "level_up": gain(35)}


func pet() -> int:
	# PROPOSAL: petting works as often as the player likes. Returns how many times so far.
	if not s.nups.friend: return 0
	s.nups.pets += 1
	return s.nups.pets


func skill(id: String) -> Dictionary:
	for k in data.skills:
		if k.id == id: return k
	return {}


func can_learn(id: String) -> String:
	var k := skill(id)
	if int(s.skills.get(id, 0)) >= int(k.max): return "learned"
	if k.requires != null and int(s.skills.get(k.requires, 0)) <= 0: return "learn_first"
	return "" if s.points > 0 else "need_point"


func learn(id: String) -> bool:
	if can_learn(id) != "": return false
	var before := max_health()
	s.points -= 1
	s.skills[id] = int(s.skills.get(id, 0)) + 1
	s.health += max_health() - before
	return true
