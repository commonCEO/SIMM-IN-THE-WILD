extends RefCounted
## Turns one case world (browser_golden.json or the demo maps) into the snapshot that
## target_policy.gd reads, and applies the case steps to it. Fixture for tests and demo.
##
## The case world uses the browser's own fields: base (camp centre, from which the
## rest spot and the bench follow), volcano, cave_entrance, meteor (Nups stands 30 px
## right and below), home (tile x, y and level), crystal and exit (cave hall).
## They become single sources with fixed ids, as the browser has one of each.

const FAR := -20000.0
const BOW_FULL_SECONDS := 1.2  # src/model.js:87 without quickdraw; the bow itself is G4-23

var w: Dictionary


func _init(world: Dictionary) -> void:
	w = world.duplicate(true)


func height_at(x: float, y: float) -> int:
	var level := 0
	for r in w.get("levels", []):
		if x >= float(r.x0) and x < float(r.x1) and y >= float(r.y0) and y < float(r.y1):
			level = int(r.level)
	return level


func _pair(key: String) -> Array:
	return w[key] if w.has(key) else [FAR, FAR]


func snapshot() -> Dictionary:
	var sources: Array = []
	for s in w.sources:
		sources.append(s.duplicate(true))
	var base := _pair("base")
	sources.append({"kind": "campRest", "id": "camp_rest", "x": float(base[0]) - 55.0, "y": float(base[1]) + 6.0})
	sources.append({"kind": "bench", "id": "bench", "x": float(base[0]) + 35.0, "y": float(base[1])})
	var volcano := _pair("volcano")
	sources.append({"kind": "volcano", "id": "volcano", "x": float(volcano[0]), "y": float(volcano[1])})
	var cave := _pair("cave_entrance")
	sources.append({"kind": "cave", "id": "cave_entrance", "x": float(cave[0]), "y": float(cave[1])})
	var meteor := _pair("meteor")
	sources.append({"kind": "alien", "id": "nups", "x": float(meteor[0]) + 30.0, "y": float(meteor[1]) + 30.0,
		"arrived": bool(w.get("meteor_arrived", false)), "friend": bool(w.get("alien_friend", false))})
	if w.has("home") and int(w.home.level) > 0:
		sources.append({"kind": "prefab", "id": "home_door", "x": (float(w.home.x) + 0.5) * 32.0, "y": (float(w.home.y) + 1.0) * 32.0})
	var crystal := _pair("crystal")
	sources.append({"kind": "crystal", "id": "crystal", "x": float(crystal[0]), "y": float(crystal[1]), "in_cave": true,
		"found": bool(w.get("crystal_found", false))})
	var exit := _pair("exit")
	sources.append({"kind": "exit", "id": "cave_exit", "x": float(exit[0]), "y": float(exit[1]), "in_cave": true})
	var whale := _pair("whale")
	return {
		"place": w.place, "cave_kind": w.get("cave_kind", "forest"), "in_boat": bool(w.get("boat", false)),
		"whale_x": float(whale[0]), "whale_y": float(whale[1]),
		"player_x": float(w.player[0]), "player_y": float(w.player[1]), "aim_x": float(w.aim[0]), "aim_y": float(w.aim[1]),
		"tool": w.tool, "owned_tools": w.get("owned_tools", []), "world_age": float(w.get("world_age", 0.0)),
		"sources": sources, "walls": w.get("walls", []), "creatures": w.get("creatures", []),
	}


func ui() -> Dictionary:
	var u: Dictionary = w.ui.duplicate()
	var t: float = float(u.get("charge_time", -1.0))
	u["charge_power"] = min(1.0, max(0.0, t) / BOW_FULL_SECONDS) if t >= 0.0 else -1.0
	return u


func set_cooldown(value: float) -> void:
	w.ui.cooldown = value


func _source(id: String) -> Dictionary:
	for s in w.sources:
		if s.id == id:
			return s
	push_error("no source " + id)
	return {}


func apply(step: Dictionary) -> void:
	match step.op:
		"set":
			for key in ["player", "aim", "tool", "creatures"]:
				if step.has(key):
					w[key] = step[key]
			if step.has("ui"):
				for k in step.ui:
					w.ui[k] = step.ui[k]
		"update":
			var s := _source(step.id)
			for k in step.fields:
				s[k] = step.fields[k]
		"add":
			w.sources.append(step.source.duplicate(true))
		"remove":
			for i in w.sources.size():
				if w.sources[i].id == step.id:
					w.sources.remove_at(i)
					break
		"world":
			for k in step.fields:
				w[k] = step.fields[k]


func apply_then(then: Dictionary) -> void:
	if then.has("world"):
		apply({"op": "world", "fields": then.world})
	if then.has("update"):
		apply({"op": "update", "id": then.update.id, "fields": then.update.fields})
