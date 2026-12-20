extends SceneTree
## GAME-006 headless tests. From gameplay/GAME-006 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Worlds := preload("res://fixtures/worlds.gd")
const DemoScene := preload("res://demo/region_demo.tscn")
const RecordedTerrain := preload("res://fixtures/recorded_terrain.gd")
const RealTerrain := preload("res://fixtures/real_terrain.gd")
const Policy := preload("res://target_policy.gd")

const TESTS := [
	"test_golden_present",
	"test_region_table_matches_browser",
	"test_npc_table_matches_browser",
	"test_objectives_match_browser",
	"test_hand_ins_match_browser",
	"test_whale_matches_browser",
	"test_rainbow_matches_browser",
	"test_rainbow_placement_matches_browser",
	"test_rainbow_route_by_pad",
	"test_rainbow_expires_and_day_gates",
	"test_karjon_loop_by_pad",
	"test_dialog_close_focus_and_bronkings",
	"test_failed_attempt_keeps_damage",
	"test_defeat_and_return",
	"test_one_time_reward_survives_reload",
	"test_full_bag_hand_in_and_pickup",
	"test_bones_expire_and_skeletons_return",
	"test_whale_by_pad",
	"test_whale_escape_close_and_repeat",
	"test_whale_keyboard_without_pad",
	"test_whale_full_bag_pearl_at_sea",
	"test_leave_boat",
	"test_pearl_kept_in_boat_opt_in",
	"test_family_placeholders_off_by_default",
	"test_family_boss_opt_in",
	"test_family_switch_twice_off_reload_and_win",
	"test_direct_edges",
	"test_real_terrain_matches_model",
	"test_rims_match_browser",
	"test_aim_and_level_reach_the_policy",
	"test_coast_landings_match_browser",
	"test_blocked_landings_match_browser",
	"test_recorded_targets_match_browser",
	"test_boat_route_by_pad",
	"test_boat_defeat_at_sea",
	"test_boat_placement_reasons",
	"test_volcano_entry_and_exit",
	"test_shore_recovery_on_reload",
	"test_events_golden_present",
	"test_shore_points_match_browser",
	"test_fishing_timelines_match_browser",
	"test_cave_discovery_matches_browser",
	"test_fishing_by_pad",
	"test_fishing_same_read_and_interruptions",
	"test_cave_discovery_by_play",
	"test_events_route_by_pad",
	"test_endgame_route_by_pad",
	"test_areas_match_browser",
	"test_steps_match_browser",
	"test_jumps_match_browser",
	"test_areas_route_by_pad",
	"test_targets_golden_present",
	"test_cave_chests_match_browser",
	"test_targets_match_browser",
	"test_garden_labels_match_browser",
	"test_room_furniture_matches_browser",
	"test_finished_house_placement_matches_browser",
	"test_targets_route_by_pad",
	"test_scene_pad_route",
	"test_scene_keyboard_route",
	"test_scene_presets_and_checkpoint",
	"test_scene_travel_presets",
	"test_scene_event_presets",
]

var _checks := 0
var _failures := 0
var _current := ""
var golden: Dictionary
var travel: Dictionary
var route: Dictionary
var events: Dictionary
var eroute: Dictionary
var groute: Dictionary
var areas: Dictionary
var aroute: Dictionary
var targets: Dictionary
var troute: Dictionary


func _initialize() -> void:
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	golden = _load("res://fixtures/browser_region.json")
	travel = _load("res://fixtures/browser_travel.json")
	route = _load("res://fixtures/boat_route.json")
	events = _load("res://fixtures/browser_events.json")
	eroute = _load("res://fixtures/events_route.json")
	groute = _load("res://fixtures/endgame_route.json")
	areas = _load("res://fixtures/browser_areas.json")
	aroute = _load("res://fixtures/areas_route.json")
	targets = _load("res://fixtures/browser_targets.json")
	troute = _load("res://fixtures/targets_route.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-006: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func _load(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {}
	var d = JSON.parse_string(f.get_as_text())
	return d if d is Dictionary else {}


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		if _failures < 80:
			printerr("  FAIL %s: %s" % [_current, what])


func near(a, b, tol := 1e-9) -> bool:
	if a == null or b == null:
		return a == b
	return absf(float(a) - float(b)) < tol


func same_value(a, b) -> bool:
	if (a is float or a is int) and (b is float or b is int):
		return near(a, b)
	if a is Array and b is Array:
		if a.size() != b.size():
			return false
		for i in a.size():
			if not same_value(a[i], b[i]):
				return false
		return true
	if a is Dictionary and b is Dictionary:
		if a.size() != b.size():
			return false
		for k in a:
			if not b.has(k) or not same_value(a[k], b[k]):
				return false
		return true
	return a == b


func nonzero(inv: Dictionary) -> Dictionary:
	var out := {}
	for k in inv:
		if inv[k]:
			out[k] = inv[k]
	return out


# ---------------------------------------------------------------- helpers for play

func world(i: int) -> Dictionary:
	var w := Worlds.preset(i)
	w.test_now = 0.0
	return w


func pad(buttons := [], axes := [0.0, 0.0, 0.0, 0.0]) -> Dictionary:
	return {"buttons": buttons, "axes": axes}


func step(w: Dictionary, frames: int, p = null, fps := 60.0) -> void:
	for i in frames:
		w.test_now = w.get("test_now", 0.0) + 1000.0 / fps
		Region.frame(w, 1.0 / fps, p, w.test_now)


func press(w: Dictionary, b: int) -> void:
	step(w, 1, pad([b]))
	step(w, 1, pad())


func dist(w: Dictionary, x: float, y: float) -> float:
	return Combat.hypot(w.state.player.x - x, w.state.player.y - y)


## Steers the left stick straight at (x, y) until Simm is within reach.
func walk_to(w: Dictionary, x: float, y: float, reach := 20.0, limit := 4000) -> bool:
	for i in limit:
		var p: Dictionary = w.state.player
		var d := dist(w, x, y)
		if d <= reach:
			step(w, 1, pad())
			return true
		step(w, 1, pad([], [(x - p.x) / d, (y - p.y) / d, 0.0, 0.0]))
	return false


## Steps until the 0.35 s swing cooldown is over: game.js:380 ignores A before that.
func settle(w: Dictionary) -> void:
	var i := 0
	while w.action_cooldown > 0 and i < 120:
		step(w, 1, pad())
		i += 1


## Walks at a creature and presses X whenever the swing cooldown is over, until it dies.
func fight(w: Dictionary, e: Dictionary, limit := 3000) -> bool:
	for i in limit:
		if not w.animals.has(e):
			step(w, 1, pad())
			return true
		if w.death != null:
			return false
		var p: Dictionary = w.state.player
		var d := Combat.hypot(e.x - p.x, e.y - p.y)
		if d > 40:
			step(w, 1, pad([], [(e.x - p.x) / d, (e.y - p.y) / d, 0.0, 0.0]))
		elif w.action_cooldown <= 0 and not w.pad_previous.get(2, false):
			step(w, 1, pad([2]))
		else:
			step(w, 1, pad())
	return false


func skeletons(w: Dictionary) -> Array:
	var out := []
	for a in w.animals:
		if a.type == "skeleton":
			out.append(a)
	return out


func drops_of(w: Dictionary, id: String) -> Array:
	var out := []
	for d in w.state.drops:
		if d.id == id:
			out.append(d)
	return out


func xp_total(st: Dictionary) -> float:
	return st.xp + (st.level - 1) * 35


## A opens the whale game, A starts it, RT follows the gold band until caught.
func catch_whale(w: Dictionary) -> bool:
	press(w, 0)
	press(w, 0)
	var n := 0
	while w.whale_game != null and w.whale_game.status == "playing" and n < 3000:
		var g: Dictionary = w.whale_game
		step(w, 1, pad([7]) if g.marker < g.target else pad())
		n += 1
	return w.whale_game != null and w.whale_game.status == "caught"


func saved_state(w: Dictionary) -> Dictionary:
	var d = JSON.parse_string(str(w.stored))
	return d.state if d is Dictionary else {}


func toasts(w: Dictionary) -> Array:
	var out := []
	for e in w.log:
		if str(e).begins_with("notify:"):
			out.append(str(e).substr(7))
	return out


# ---------------------------------------------------------------- goldens

func test_golden_present() -> bool:
	check(golden.has("region") and golden.region.size() == 17, "17 placed creatures recorded")
	check(golden.has("objectives") and golden.objectives.size() == 24, "24 objective states recorded")
	check(golden.has("hand_ins") and golden.hand_ins.size() == 16, "16 hand-ins recorded")
	check(golden.has("whale") and golden.whale.size() == 6, "6 whale runs recorded")
	check(golden.get("rainbow", {}).get("claims", []).size() == 12, "12 rainbow claims recorded")
	check(golden.get("source_sha256", {}).get("src/model.js", "").length() == 64, "model.js hash recorded")
	check(golden.get("source_sha256", {}).get("src/game.js", "").length() == 64, "game.js hash recorded")
	check(golden.names.has("pearl") and golden.names.has("bone") and golden.names.has("frostShard"), "item names include pearl, bone and frost shard")
	check(same_value(golden.hostile_types, Combat.HOSTILE_TYPES), "hostile types match the combat module")
	return true


func test_region_table_matches_browser() -> bool:
	var mine := Region.placed_creatures()
	check(mine.size() == golden.region.size(), "same number of placed creatures")
	for i in mine.size():
		var g: Dictionary = golden.region[i]
		var m: Dictionary = mine[i]
		var what := "%s at %d,%d" % [g.type, g.tx, g.ty]
		check(m.type == g.type and m.tx == g.tx and m.ty == g.ty, what + ": type and tile")
		check(near(m.x, g.x) and near(m.y, g.y) and near(m.homeX, g.x) and near(m.homeY, g.y), what + ": position and home")
		check(m.hp == g.hp, what + ": health %s against %s" % [m.hp, g.hp])
		check(Combat.creature_health(g.type) == g.health_table, what + ": creatureHealth")
		check(same_value(Combat.creature_loot(g.type), g.loot), what + ": loot")
		check(Combat.HOSTILE_TYPES.has(g.type) == g.hostile, what + ": hostile flag")
	var snow := 0
	for g in golden.region:
		if g.biome == "snow":
			snow += 1
	check(snow == 10, "10 of 17 placed creatures live on snow, both skeletons among them")
	check(golden.region[3].biome == "snow" and golden.region[4].biome == "snow", "the skeletons' homes are snow")
	return true


func test_npc_table_matches_browser() -> bool:
	check(Region.NPCS.size() == golden.npcs.size(), "six NPCs")
	for i in Region.NPCS.size():
		var g: Dictionary = golden.npcs[i]
		var m: Dictionary = Region.NPCS[i]
		for k in ["id", "name", "role", "age", "x", "y", "line", "task"]:
			check(same_value(m[k], g[k]), "%s.%s" % [g.id, k])
		check(same_value(m.request, g.request) and same_value(m.reward, g.reward), g.id + ": request and reward")
		check(m.request.keys() == g.request.keys() and m.reward.keys() == g.reward.keys(), g.id + ": key order")
	return true


func test_objectives_match_browser() -> bool:
	for o in golden.objectives:
		var st := Combat.fresh_state(golden.item_ids)
		st.player = {"x": 992.0, "y": 928.0}
		st.inventory.wood = int(o.inventory.wood)
		st.inventory.herbs = int(o.inventory.herbs)
		st.inventory.bone = int(o.inventory.bone)
		st.gathered.wood = int(o.gathered_wood)
		st.tools = o.tools.duplicate()
		for k in o.npcQuests:
			st.npcQuests[k] = o.npcQuests[k]
		for c in o.chests:
			st.buildings.append({"type": "chest", "x": int(c.x), "y": int(c.y), "items": c.items.duplicate()})
		for k in o.flags:
			st[k] = o.flags[k]
		var steps := Region.quest_steps(st)
		for i in 8:
			check(steps[i].title == o.steps[i].title, "%s: step %d title" % [o.label, i + 1])
			check(steps[i].text == o.steps[i].text, "%s: step %d text" % [o.label, i + 1])
			check(steps[i].done == o.steps[i].done, "%s: step %d done" % [o.label, i + 1])
		var tq := Region.tracked_quest(st, golden.names)
		check(tq.title == o.tracked.title and tq.text == o.tracked.text, "%s: tracker '%s'" % [o.label, tq.title])
		# game.js:215, read as text: the first open recorded step's title, else the adventure line.
		var hud := Region.MSG_ADVENTURE_GOES_ON + Region.MSG_JOURNAL_HINT
		for q in o.steps:
			if not q.done:
				hud = q.title + Region.MSG_JOURNAL_HINT
				break
		check(Region.hud_objective(st) == hud, "%s: HUD line" % o.label)
	var last: Dictionary = golden.objectives[golden.objectives.size() - 1]
	check(last.steps[0].done == false and last.steps[2].done == true, "objectives are computed live: a done step can read as open again")
	return true


func test_hand_ins_match_browser() -> bool:
	for h in golden.hand_ins:
		var st := Combat.fresh_state(golden.item_ids)
		st.player = {"x": 992.0, "y": 928.0}
		for k in h.before.inventory:
			st.inventory[k] = int(h.before.inventory[k])
		st.xp = h.before.xp
		for id in h.setup.done:
			st.npcQuests[id] = true
		if h.setup.chest != null:
			st.buildings.append({"type": "chest", "x": 31, "y": 30, "items": h.setup.chest.duplicate()})
		check(Region.can_pay(st, Region.npc(h.npc).request) == h.can_pay, h.label + ": can pay")
		var r := Region.finish_npc_quest(st, Region.npc(h.npc))
		check(r == h.result, h.label + ": result %s" % r)
		check(same_value(nonzero(st.inventory), h.after.inventory), h.label + ": bag after")
		check(near(st.xp, h.after.xp) and st.level == h.after.level and st.points == h.after.points, h.label + ": XP, level, points")
		check(same_value(st.npcQuests, h.after.npcQuests), h.label + ": done flags")
		check(Combat.used_slots(st) == h.after.used, h.label + ": slots used")
	return true


func whale_held(policy: String, g: Dictionary) -> bool:
	match policy:
		"never":
			return false
		"always":
			return true
		"follow":
			return g.marker < g.target
		"follow_late":
			return g.time >= 10 and g.marker < g.target
		"pulse":
			return int(floor(g.time * 2)) % 2 == 0
		"follow_then_drop":
			return g.time < 2 and g.marker < g.target
	return false


func test_whale_matches_browser() -> bool:
	for run in golden.whale:
		var g := {"time": 0.0, "marker": 0.5, "target": 0.5, "progress": 0.0, "status": "playing"}
		# The recorder used 1/60. Godot's JSON reader can land one unit in the last
		# place away from it, which moves the pulse policy's switch by one frame.
		var dt := 1.0 / roundf(1.0 / float(run.dt))
		var result := "playing"
		var frame := 0
		var k := 0
		var worst := 0.0
		while result == "playing" and frame < 6000:
			var h := whale_held(run.policy, g)
			result = Region.whale_step(g, dt, h)
			frame += 1
			if k < run.frames.size() and run.frames[k].frame == frame:
				var f: Dictionary = run.frames[k]
				check(f.held == h and f.result == result, "%s frame %d: held and result" % [run.policy, frame])
				for key in ["time", "marker", "target", "progress"]:
					worst = maxf(worst, absf(float(f[key]) - float(g[key])))
				k += 1
		check(frame == run.end_frame and result == run.result, "%s: %s at frame %d (browser %s at %d)" % [run.policy, result, frame, run.result, run.end_frame])
		check(k == run.frames.size(), "%s: every recorded frame compared" % run.policy)
		check(worst < 1e-9, "%s: largest difference %s" % [run.policy, str(worst)])
	return true


func test_rainbow_matches_browser() -> bool:
	var days := []
	for d in range(1, 401):
		if Region.rainbow_eligible(d):
			days.append(d)
	check(same_value(days, golden.rainbow.eligible_days_1_to_400), "rainbow days 1 to 400: %d days" % days.size())
	var fillers := []
	for k in ["stone", "herbs", "meat", "fur", "fang", "cloth", "sand", "banana", "salve", "roast", "stew", "copperOre", "slab", "glass", "trollMoss", "magicFlower", "fiber", "water", "healPotion", "speedPotion", "peacePotion"]:
		if golden.names.has(k):
			fillers.append(k)
	for c in golden.rainbow.claims:
		var st := Combat.fresh_state(golden.item_ids)
		st.player = {"x": 992.0, "y": 928.0}
		st.worldAge = 50
		st.rainbow = {"day": 2, "x": 992.0 + c.setup.dist, "y": 928.0, "until": c.setup.until, "claimed": c.setup.claimed}
		if c.setup.inCave:
			st.inCave = true
		if c.setup.interior:
			st.interior = {"id": "prefab-home", "level": 0}
		var n: int = int(c.setup.fill) - (1 if c.setup.gold else 0)
		for i in n:
			st.inventory[fillers[i]] = 20
		if c.setup.gold:
			st.inventory.gold = int(c.setup.gold)
		var first := Region.claim_rainbow(st)
		check(first == c.first, c.label + ": first claim")
		if c.second != null:
			check(Region.claim_rainbow(st) == c.second, c.label + ": second claim")
		check(st.inventory.gold == c.gold and near(st.xp, c.xp) and st.rainbow.claimed == c.claimed, c.label + ": gold, XP, claimed")
	return true


# ---------------------------------------------------------------- the encounter (isolated)

## model.js:224-229 replayed on the browser's own terrain answers.
func test_rainbow_placement_matches_browser() -> bool:
	var g := _load("res://fixtures/browser_rainbow.json")
	var cases: Array = g.get("cases", [])
	check(cases.size() == 27, "27 recorded cases")
	check(int(g.get("world", {}).get("seaX", 0)) == Region.SEA_X_TILES and int(g.world.height) == Region.WORLD_H_TILES, "WORLD.seaX and WORLD.height")
	check(str(g.get("source_sha256", {}).get("src/model.js", "")).begins_with("65bcd567") and str(g.source_sha256["src/game.js"]).begins_with("99a1b7ae"), "recorded from the 0.6 sources")
	var placed := 0
	for c in cases:
		var w := Worlds.make_world({"player": [c.player.x, c.player.y], "animals": "none", "day": int(c.day), "time": float(c.time)})
		var terrain := RecordedTerrain.new(c)
		w.terrain = terrain
		var st: Dictionary = w.state
		st.worldAge = float(c.worldAge)
		st.rainbowCheckedDay = int(c.checkedDay)
		st.inCave = c.get("inCave", false)
		st.interior = c.get("interior", null)
		st.rainbow = c.rainbow.duplicate(true) if c.get("rainbow", null) != null else null
		check(Region.rainbow_eligible(int(c.day)) == c.eligible, "%s: eligible" % c.name)
		if c.candidates.size() > 0:
			var mine := Region.rainbow_candidates(st)
			var same := true
			for k in 24:
				same = same and mine[k].x == float(c.candidates[k].x) and mine[k].y == float(c.candidates[k].y)
			check(same, "%s: the 24 candidate points" % c.name)
		var ret := Region.tick_rainbow(w)
		check(ret == c.returned, "%s: returned %s" % [c.name, c.returned])
		check(int(st.rainbowCheckedDay) == int(c.after.checkedDay), "%s: checked day %d" % [c.name, int(c.after.checkedDay)])
		var want = c.after.rainbow
		var got = st.get("rainbow", null)
		if want == null:
			check(got == null, "%s: no rainbow" % c.name)
		else:
			check(got != null and got.x == float(want.x) and got.y == float(want.y) and near(got.until, want.until) and got.claimed == want.claimed and int(got.day) == int(want.day),
				"%s: rainbow at (%s, %s)" % [c.name, want.x, want.y])
			if ret:
				placed += 1
		check(terrain.misses.is_empty(), "%s: every point asked was a recorded point %s" % [c.name, str(terrain.misses)])
	check(placed == 17, "17 cases place a rainbow (%d)" % placed)
	return true


## The route on the arena by pad: the check at 90 s, the rainbow about 320 px
## away, the walk, the target and A. Camp day 10 gives the browser's own point
## because the first candidate is open ground in both.
func test_rainbow_route_by_pad() -> bool:
	var g := _load("res://fixtures/browser_rainbow.json")
	var w := world(5)
	var st: Dictionary = w.state
	var frames := 0
	while st.get("rainbow", null) == null and frames < 60 * 4:
		step(w, 1, pad())
		frames += 1
	var r = st.get("rainbow", null)
	check(r != null and st.time >= 90 and st.rainbowCheckedDay == 10, "it appears at the first world second after 90 s (%d frames)" % frames)
	check(toasts(w).has(Region.MSG_RAINBOW_APPEARS) and saved_state(w).get("rainbow", null) != null, "announced and saved")
	var browser: Dictionary = g.cases[0].after.rainbow
	check(r != null and r.x == float(browser.x) and r.y == float(browser.y), "at the browser's camp day 10 point (%s, %s)" % [browser.x, browser.y])
	var d0 := dist(w, r.x, r.y)
	check(d0 > 300 and d0 < 340 and Region.get_target(w).get("kind", "") != "rainbow", "about 320 px away (%.1f) and not yet a target" % d0)
	var t0: float = st.worldAge
	check(walk_to(w, r.x, r.y, 40.0, 60 * 20), "walked to it by stick")
	var walked: float = st.worldAge - t0
	check(walked < Region.RAINBOW_LIFE, "in %.1f s of its 120 s" % walked)
	var t := Region.get_target(w)
	check(t.get("kind", "") == "rainbow" and t.get("label", "") == Region.MSG_RAINBOW_LABEL, "A now points at the rainbow with the 0.6 label")
	settle(w)
	w.log.clear()
	var xp0 := xp_total(st)
	var gold0: int = st.inventory.gold
	press(w, 0)
	check(st.inventory.gold == gold0 + 3 and near(xp_total(st) - xp0, 25) and st.rainbow.claimed, "A: 3 gold and 25 XP")
	check(toasts(w).has(Region.MSG_RAINBOW) and saved_state(w).rainbow.claimed, "toast and save")
	settle(w)
	press(w, 0)
	check(st.inventory.gold == gold0 + 3, "A again pays nothing")
	step(w, 60 * 3, pad())
	check(st.rainbow != null and st.rainbow.claimed and int(st.rainbowCheckedDay) == 10, "no second rainbow that day")
	return true


func test_rainbow_expires_and_day_gates() -> bool:
	var w := world(5)
	var st: Dictionary = w.state
	step(w, 60 * 2, pad())
	var r = st.get("rainbow", null)
	check(r != null, "the rainbow appeared")
	var until: float = r.until
	while st.worldAge < until - 0.5:
		step(w, 30, pad())
	check(st.rainbow != null and Region.claim_rainbow(st) == false, "still there just before it ends, out of reach from camp")
	step(w, 60 * 2, pad())
	check(st.get("rainbow", null) == null, "cleared at the first world second after 120 s")
	# A cave or a house at the check spends the day (model.js:226 sets the day before the indoor test).
	var w2 := world(5)
	var st2: Dictionary = w2.state
	st2.inCave = true
	st2.time = 90.0
	check(Region.tick_rainbow(w2) == false and int(st2.rainbowCheckedDay) == 10, "in a cave at 90 s: no rainbow, day 10 checked")
	st2.inCave = false
	check(Region.tick_rainbow(w2) == false and st2.get("rainbow", null) == null, "back outside the same day: still none")
	st2.day = 11
	check(Region.tick_rainbow(w2) == false and int(st2.rainbowCheckedDay) == 11, "day 11 is checked and not eligible")
	st2.day = 23
	check(Region.tick_rainbow(w2) == true and st2.rainbow.day == 23, "day 23 at 90 s: a rainbow")
	# The check runs on world seconds (game.js:506), not every frame.
	var w3 := Worlds.make_world({"player": [992, 992], "tool": "axe", "day": 10, "time": 89.5})
	w3.test_now = 0.0
	step(w3, 45, pad())
	check(w3.state.time >= 90 and w3.state.get("rainbow", null) == null, "at 90.25 s, before the next world second: none yet")
	step(w3, 16, pad())
	check(w3.state.get("rainbow", null) != null, "at the world second: there")
	# Finding 14: from the boat A never reaches a rainbow (game.js:362 returns first).
	var w4 := Worlds.make_world({"player": [5260, 2600], "tool": "hand", "boat": true, "animals": "none"})
	var st4: Dictionary = w4.state
	st4.rainbow = {"day": 10, "x": 5230.0, "y": 2600.0, "until": st4.worldAge + 100, "claimed": false}
	check(Region.get_target(w4).kind == "boatExit" and Region.claim_rainbow(st4) == true, "a rainbow on land 30 px from the boat: the target is the way out, though claimRainbow itself would pay")
	return true


func test_karjon_loop_by_pad() -> bool:
	var w := world(0)
	var st: Dictionary = w.state
	var karjon := Region.npc("karjon")
	check(Region.tracked_quest(st, w.names).title == "LEINA", "0.6 tracks Leina first: NPCs are tracked in list order")
	check(walk_to(w, karjon.x - 24, karjon.y + 14, 4.0), "walked from camp to Karjon")
	check(Region.get_target(w).get("kind", "") == "npc", "Karjon is the target")
	press(w, 0)
	check(w.paused and w.menu_kind == "npc" and w.npc_open.id == "karjon", "A opens Karjon's dialog")
	var d := Region.npc_dialog(st, karjon, w.names)
	check(d.goods.size() == 1 and d.goods[0].have == 0 and d.goods[0].need == 3, "the dialog asks for bones 0/3")
	check(not d.button_enabled and w.menu_buttons.is_empty() and w.close_focused, "the button is disabled and Close has focus")
	press(w, 0)
	check(not w.paused, "A with Close focused closes the dialog")
	var xp_before: float = st.xp + (st.level - 1) * 35
	var sk := skeletons(w)
	check(sk.size() == 2, "two skeletons")
	var first: Dictionary = sk[0]
	check(walk_to(w, first.x - 150, first.y + 40, 8.0), "walked to the first skeleton")
	check(fight(w, first), "the first skeleton fell")
	check(drops_of(w, "bone").size() == 1 and drops_of(w, "bone")[0].amount == 2 and drops_of(w, "ironOre").size() == 1, "it left 2 bones and 1 iron ore on the ground")
	check(st.health >= 3, "Simm kept at least 3 hearts (%d)" % st.health)
	var first_bone: Dictionary = drops_of(w, "bone")[0]
	walk_to(w, first_bone.x, first_bone.y, 6.0)
	if w.action_cooldown > 0:
		press(w, 0)
		check(drops_of(w, "bone").size() == 1, "A inside the swing cooldown does nothing (game.js:380)")
	for i in 2:
		var bone_drop = drops_of(w, "bone")[0] if drops_of(w, "bone").size() > 0 else null
		if bone_drop != null:
			walk_to(w, bone_drop.x, bone_drop.y, 6.0)
			settle(w)
			press(w, 0)
		var ore = drops_of(w, "ironOre")[0] if drops_of(w, "ironOre").size() > 0 else null
		if ore != null:
			walk_to(w, ore.x, ore.y, 6.0)
			settle(w)
			press(w, 0)
		if i == 0:
			check(st.inventory.bone == 2 and st.inventory.ironOre == 1, "A picked up both drops: bone 2, iron ore 1")
			var second: Dictionary = skeletons(w)[0]
			check(fight(w, second), "the second skeleton fell")
	check(st.inventory.bone == 4 and st.inventory.ironOre == 2, "four bones and two iron ore in the bag")
	check(walk_to(w, karjon.x - 24, karjon.y + 14, 4.0), "walked back to Karjon")
	press(w, 0)
	check(w.menu_kind == "npc" and w.menu_buttons == ["quest"], "the dialog now has the button with focus")
	var wood_before: int = st.inventory.wood
	press(w, 0)
	check(st.npcQuests.get("karjon", false), "A handed the bones in")
	check(st.inventory.bone == 1 and st.inventory.frostShard == 2 and st.inventory.wood == wood_before + 10, "bone 4 to 1, frost shard 2, wood +10")
	var xp_after: float = st.xp + (st.level - 1) * 35
	check(near(xp_after - xp_before, 16 + 35), "XP: 8 per skeleton and 35 for the request")
	check(w.paused and w.menu_kind == "npc" and w.close_focused, "the dialog stays open on the thanks text with Close focused")
	press(w, 0)
	press(w, 0)
	check(w.paused and w.menu_kind == "npc", "talking again opens the done dialog")
	var again := Region.npc_dialog(st, karjon, w.names)
	check(again.done and again.headline == Region.MSG_NPC_THANKS and again.button_label == Region.MSG_NPC_DONE_BUTTON, "the done dialog thanks Simm")
	press(w, 0)
	check(st.inventory.frostShard == 2 and st.inventory.bone == 1, "no second reward")
	check(Region.tracked_quest(st, w.names).title == "LEINA", "the tracker still shows Leina, the first open NPC")
	return true


func test_dialog_close_focus_and_bronkings() -> bool:
	var w := world(0)
	var miner := Region.npc("miner")
	w.state.player.x = miner.x - 20
	w.state.player.y = miner.y
	press(w, 0)
	check(w.menu_kind == "npc" and w.npc_open.id == "miner", "Bronkings' dialog")
	check(w.menu_buttons == ["housing"] and not w.close_focused, "without iron the house button has focus")
	press(w, 0)
	check(w.menu_kind == "build", "A on the house button opens the build menu")
	press(w, 1)
	check(not w.paused, "B closes")
	w.state.inventory.iron = 2
	press(w, 0)
	check(w.menu_buttons == ["quest", "housing"], "with two iron the quest button comes first")
	press(w, 0)
	check(w.state.npcQuests.get("miner", false) and w.state.inventory.crystal == 2 and w.state.inventory.copper == 3, "Bronkings pays two crystals and three copper")
	return true


func test_failed_attempt_keeps_damage() -> bool:
	var w := world(0)
	var e: Dictionary = skeletons(w)[0]
	w.state.player.x = e.x - 30
	w.state.player.y = e.y
	w.aim = {"x": 1.0, "y": 0.0}
	press(w, 2)
	step(w, 25, pad())
	press(w, 2)
	check(e.hp == 2, "two swings: health 4 to 2")
	check(walk_to(w, e.homeX - 520, e.homeY + 300, 10.0), "Simm ran away")
	step(w, 60 * 40, pad())
	check(Combat.hypot(e.x - e.homeX, e.y - e.homeY) <= 10.5, "the skeleton walked back home")
	check(e.hp == 2 and not e.get("chasing", false), "and still has 2 health: 0.6 never heals a hostile")
	return true


func test_defeat_and_return() -> bool:
	var w := world(1)
	var st: Dictionary = w.state
	st.inventory.bone = 2
	st.drops.append({"id": "bone", "amount": 2, "x": 1500.0, "y": 420.0, "inCave": false, "expires": st.worldAge + 600})
	var e: Dictionary = skeletons(w)[0]
	e.hp = 3
	var frames := 0
	while w.death == null and frames < 60 * 20:
		step(w, 1, pad())
		frames += 1
	check(w.death != null and w.region.defeats == 1, "one bite at one heart starts the defeat (frame %d)" % frames)
	check(near(frames / 60.0, (136.0 - 25.0) / 29.0, 0.5), "the skeleton walked 136 px at 29 px/s first")
	step(w, 60, pad())
	check(w.death.restored, "restored after 1 s")
	check(near(st.player.x, 992) and near(st.player.y, 992), "back at camp")
	check(st.health == 5 and st.day == 2 and near(st.time, 0, 0.05), "five hearts, day 2, morning")
	check(near(e.x, e.homeX) and near(e.y, e.homeY) and e.hp == 3, "the skeleton is home with its damage kept")
	check(near(e.calmUntil, st.worldAge, 12.1) and e.calmUntil > st.worldAge, "and calm for 12 s")
	check(st.inventory.bone == 2 and drops_of(w, "bone").size() == 1, "the bag and the ground keep their bones")
	step(w, 60 * 2, pad())
	check(w.death == null, "the overlay ends at 2.7 s")
	check(walk_to(w, e.x - 120, e.y + 30, 8.0), "Simm walked back")
	check(fight(w, e), "and beat the skeleton on the return")
	check(drops_of(w, "bone").size() == 2, "a second bone drop lies beside the first")
	return true


func test_one_time_reward_survives_reload() -> bool:
	var w := world(2)
	var st: Dictionary = w.state
	press(w, 0)
	press(w, 0)
	check(st.npcQuests.get("karjon", false) and st.inventory.frostShard == 2, "handed in")
	press(w, 1)
	Combat.save(w)
	Region.reload_world(w)
	st = w.state
	check(st.npcQuests.get("karjon", false) and st.inventory.frostShard == 2 and st.inventory.bone == 1, "the done flag and the reward are in the save")
	check(w.started and not w.paused, "the reload started the game again")
	st.player.x = 1252.0
	st.player.y = 846.0
	st.inventory.bone = 3
	press(w, 0)
	check(w.menu_kind == "npc" and w.close_focused, "after the reload the dialog is done")
	press(w, 0)
	check(st.inventory.bone == 3 and st.inventory.frostShard == 2, "three new bones buy nothing")
	return true


func test_full_bag_hand_in_and_pickup() -> bool:
	var w := Worlds.make_world({"player": [1252, 846], "tool": "axe", "inventory": {"bone": 3}, "fill": 19})
	w.test_now = 0.0
	var st: Dictionary = w.state
	press(w, 0)
	check(w.menu_buttons == ["quest"], "the button is enabled: the bones are there")
	w.log.clear()
	press(w, 0)
	check(not st.npcQuests.get("karjon", false) and st.inventory.bone == 3 and st.inventory.frostShard == 0, "two rewards need two slots: nothing changes")
	check(toasts(w).has(Region.MSG_NPC_BAG_ROOM), "toast: make room in the bag")
	press(w, 1)
	st.inventory.bone = 0
	st.inventory.stone = 20
	st.inventory.wood = 20
	st.drops.append({"id": "bone", "amount": 2, "x": st.player.x + 10, "y": st.player.y, "inCave": false, "expires": st.worldAge + 600})
	w.log.clear()
	press(w, 0)
	check(drops_of(w, "bone").size() == 1 and st.inventory.bone == 0, "a full bag leaves the bones on the ground")
	check(toasts(w).has(Region.MSG_BAG_IS_FULL), "toast: the bag is full")
	st.inventory.stone = 0
	w.log.clear()
	press(w, 0)
	check(drops_of(w, "bone").is_empty() and st.inventory.bone == 2 and toasts(w).has(Region.MSG_PICKED_UP), "with a free slot A picks them up")
	return true


func test_bones_expire_and_skeletons_return() -> bool:
	var w := world(0)
	var st: Dictionary = w.state
	var e: Dictionary = skeletons(w)[0]
	st.player.x = e.x - 30
	st.player.y = e.y
	check(fight(w, e), "killed")
	var t0: float = st.worldAge
	check(drops_of(w, "bone").size() == 1 and near(drops_of(w, "bone")[0].expires, t0 + 600, 0.05), "the bones expire 600 s after the kill")
	st.player.x = 992.0
	st.player.y = 992.0
	step(w, 20, pad(), 2.0)
	while st.worldAge < t0 + 599:
		step(w, 1, pad(), 20.0)
	check(drops_of(w, "bone").size() == 1, "still there at 599 s")
	step(w, 40, pad(), 20.0)
	check(drops_of(w, "bone").is_empty(), "gone after 600 s")
	check(skeletons(w).size() == 1, "one skeleton while the other is away")
	while st.worldAge < t0 + 722:
		step(w, 1, pad(), 20.0)
	check(skeletons(w).size() == 2, "the skeleton is back after 720 s")
	var back: Dictionary = skeletons(w)[1]
	check(back.hp == 4 and near(back.x, back.homeX, 40) and near(back.y, back.homeY, 40), "with full health near its home")
	return true


# ---------------------------------------------------------------- the whale

func test_whale_by_pad() -> bool:
	var w := world(3)
	var st: Dictionary = w.state
	check(Region.get_target(w).get("kind", "") == "whale", "in the boat 208 px away the whale is the target")
	press(w, 0)
	check(w.menu_kind == "whale" and w.whale_game.status == "ready" and w.menu_buttons == ["whaleStart"], "A opens the whale game, start focused")
	var ticks := 0
	step(w, 1, pad([0]))
	ticks += 1
	check(w.whale_game.status == "playing", "A starts it")
	while w.whale_game != null and w.whale_game.status == "playing" and ticks < 3000:
		var g: Dictionary = w.whale_game
		step(w, 1, pad([0, 7]) if g.marker < g.target else pad([0]))
		ticks += 1
	check(w.whale_game != null and w.whale_game.status == "caught", "following the gold band with RT catches it")
	check(ticks == 188, "on the same frame as the browser run 'follow' (%d)" % ticks)
	check(w.menu_buttons == ["whaleRelease"], "release has focus")
	check(st.inventory.pearl == 0, "held A during play did not release")
	step(w, 1, pad())
	w.log.clear()
	var xp_before: float = st.xp + (st.level - 1) * 35
	press(w, 0)
	check(st.inventory.pearl == 1 and st.whalesReleased == 1, "A releases: one pearl")
	check(near(st.xp + (st.level - 1) * 35 - xp_before, 20), "and 20 XP")
	check(not w.paused and w.whale_game == null and toasts(w).has(Region.MSG_WHALE_THANKS), "the menu closes with the thanks toast")
	return true


func test_whale_escape_close_and_repeat() -> bool:
	var w := world(3)
	var st: Dictionary = w.state
	press(w, 0)
	press(w, 0)
	w.log.clear()
	step(w, 60 * 35 + 5, pad())
	check(not w.paused and w.whale_game == null, "without RT the whale swims off after 35 s")
	check(toasts(w).has(Region.MSG_WHALE_ESCAPED) and st.inventory.pearl == 0, "toast, no pearl")
	press(w, 0)
	press(w, 0)
	step(w, 60, pad([7]))
	var t: float = w.whale_game.time
	press(w, 1)
	check(not w.paused and w.whale_game != null, "B closes mid-game and the game is kept in memory")
	press(w, 0)
	check(w.whale_game.status == "ready" and w.whale_game.time == 0.0 and t > 0.9, "but A at the whale starts a fresh one")
	for round in 3:
		if round > 0:
			press(w, 0)   # A at the whale opens the game again
		press(w, 0)       # A starts it
		while w.whale_game != null and w.whale_game.status == "playing":
			var g: Dictionary = w.whale_game
			step(w, 1, pad([7]) if g.marker < g.target else pad())
		press(w, 0)
	check(st.inventory.pearl == 3 and st.whalesReleased == 3, "three games, three pearls: 0.6 has no limit")
	return true


func test_whale_keyboard_without_pad() -> bool:
	var w := world(3)
	Region.key_down(w, "KeyE")
	check(w.menu_kind == "whale", "E opens the whale game")
	Region.key_down(w, "Space")
	check(w.whale_game.status == "playing" and not w.whale_held, "Space starts it; that press does not hold the marker")
	step(w, 30, null)
	check(not w.whale_held and w.whale_game.marker < 0.5, "with no pad the held Space still counts as up: the marker sank")
	Region.key_up(w, "Space")
	Region.key_down(w, "Space")
	check(w.whale_held, "a new Space press holds")
	var m: float = w.whale_game.marker
	step(w, 30, null)
	check(w.whale_game.marker > m, "and the marker rises")
	Region.key_up(w, "Space")
	check(not w.whale_held, "Space up lets go")
	Region.key_down(w, "Enter")
	check(w.whale_game.status == "playing", "Enter during play presses nothing")
	Region.key_down(w, "Escape")
	check(not w.paused, "Esc closes")
	return true


func test_whale_full_bag_pearl_at_sea() -> bool:
	var w := Worlds.make_world({"player": [5648, 2048], "tool": "hand", "boat": true, "fill": 20})
	w.test_now = 0.0
	var st: Dictionary = w.state
	press(w, 0)
	press(w, 0)
	while w.whale_game != null and w.whale_game.status == "playing":
		var g: Dictionary = w.whale_game
		step(w, 1, pad([7]) if g.marker < g.target else pad())
	w.log.clear()
	var xp_before: float = st.xp + (st.level - 1) * 35
	press(w, 0)
	check(st.inventory.pearl == 0 and st.whalesReleased == 1, "full bag: no pearl in the bag")
	check(near(st.xp + (st.level - 1) * 35 - xp_before, 20), "the 20 XP are paid anyway")
	var pearls := drops_of(w, "pearl")
	check(pearls.size() == 1 and pearls[0].x >= 164 * 32, "the pearl lies on the sea where the boat is")
	check(not toasts(w).has(Region.MSG_WHALE_THANKS) and toasts(w).size() == 1, "only the full-bag toast")
	check(Region.get_target(w).kind == "whale", "in the boat the drop is never a target (game.js:362 returns first)")
	check(int(st.get("pearlsInBoat", 0)) == 0, "with the opt-in switch off nothing waits in the boat")
	check(walk_to(w, 5262, 2048, 4, 3000) and Region.get_target(w).kind == "boatExit", "paddled to the coast")
	settle(w)
	press(w, 0)
	check(st.boatId == null and st.player.x < 164 * 32, "A steps ashore")
	pearls = drops_of(w, "pearl")
	check(pearls.size() == 1 and pearls[0].x >= 164 * 32 and st.inventory.pearl == 0, "0.6 baseline kept: the pearl stays on the sea, none comes ashore")
	return true


## game.js:636. Rings of 24 to 90 px, 16 directions each; the first dry point
## open on foot at height 0. Expected points worked out by hand from that rule.
func test_leave_boat() -> bool:
	var w := Worlds.make_world({"player": [5600, 2400], "tool": "hand", "boat": true, "animals": "none"})
	w.test_now = 0.0
	var st: Dictionary = w.state
	check(Region.get_target(w).kind == "boatExit", "435 px from the whale the target is the way out")
	w.log.clear()
	press(w, 0)
	check(st.boatId != null and st.player.x == 5600 and toasts(w).has(Region.MSG_SHORE_TOO_FAR), "352 px from the coast: the shore message and Simm stays in the boat")
	st.player.x = 5260.0
	w.log.clear()
	settle(w)
	press(w, 0)
	var ex := 5260.0 + cos(6 * PI / 8) * 24
	var ey := 2400.0 + sin(6 * PI / 8) * 24
	check(st.boatId == null, "12 px from the coast A steps out")
	check(near(st.player.x, ex, 1e-6) and near(st.player.y, ey, 1e-6), "onto the first dry point: ring 24 px, direction 6 of 16 (%s, %s)" % [st.player.x, st.player.y])
	var boat: Dictionary = st.buildings[0]
	check(boat.x == 164 and boat.y == 75, "the boat stays on the tile Simm paddled to (164, 75)")
	check(saved_state(w).get("boatId", "x") == null, "the game saved with Simm ashore")
	check(Region.get_target(w).get("kind", "") != "boatExit", "on land the way out is no longer a target")
	# 2 px from the coast the 24 px ring finds land one direction earlier.
	var w2 := Worlds.make_world({"player": [5250, 2400], "tool": "hand", "boat": true, "animals": "none"})
	w2.test_now = 0.0
	press(w2, 0)
	check(w2.state.boatId == null and near(w2.state.player.x, 5250.0 + cos(5 * PI / 8) * 24, 1e-6) and near(w2.state.player.y, 2400.0 + sin(5 * PI / 8) * 24, 1e-6),
		"2 px from the coast: ring 24 px, direction 5 of 16")
	return true


## PROPOSED, opt-in (Codex fdbc512): a full bag at the release keeps the pearl
## in the boat; ashore it goes to the bag or to Simm's feet. One pearl and one
## set of 20 XP per release, through a reload.
func test_pearl_kept_in_boat_opt_in() -> bool:
	var w := world(6)
	var st: Dictionary = w.state
	check(w.region.pearl_recovery and Combat.used_slots(st) == 20, "F8 preset: switch on, all 20 slots used")
	check(catch_whale(w), "the whale is caught")
	w.log.clear()
	var xp0 := xp_total(st)
	press(w, 0)
	check(st.whalesReleased == 1 and near(xp_total(st) - xp0, 20), "released once: 20 XP, as in 0.6")
	check(st.inventory.pearl == 0 and drops_of(w, "pearl").is_empty(), "no pearl in the bag and none on the sea")
	check(int(st.pearlsInBoat) == 1 and toasts(w).has(Region.MSG_PEARL_IN_BOAT) and not toasts(w).has(Region.MSG_WHALE_THANKS), "it waits in the boat")
	check(int(saved_state(w).get("pearlsInBoat", 0)) == 1, "the release saved it")
	Region.reload_world(w)
	st = w.state
	check(int(st.pearlsInBoat) == 1 and near(xp_total(st) - xp0, 20) and st.boatId != null and w.region.pearl_recovery, "after a reload: still one pearl waiting, XP unchanged, switch still on")
	check(walk_to(w, 5262, 2048, 4, 3000) and Region.get_target(w).kind == "boatExit", "paddled west to the coast")
	settle(w)
	w.log.clear()
	press(w, 0)
	var pearls := drops_of(w, "pearl")
	check(st.boatId == null and st.player.x < 164 * 32, "ashore")
	check(int(st.pearlsInBoat) == 0 and pearls.size() == 1 and pearls[0].amount == 1 and pearls[0].x < 164 * 32, "the pearl lies at Simm's feet on land (the bag is still full)")
	check(near(xp_total(st) - xp0, 20), "no XP for coming ashore")
	var ashore := saved_state(w)
	check(int(ashore.get("pearlsInBoat", -1)) == 0 and ashore.drops.any(func(d): return d.id == "pearl"), "the save written ashore has the pearl on the ground and none in the boat")
	settle(w)
	w.log.clear()
	press(w, 0)
	check(drops_of(w, "pearl").size() == 1 and toasts(w).has(Region.MSG_BAG_IS_FULL), "A with a full bag: the 0.6 full-bag message, the pearl stays")
	st.inventory.stone = 0   # test shortcut for making room: one stack gone
	settle(w)
	press(w, 0)
	check(st.inventory.pearl == 1 and drops_of(w, "pearl").is_empty(), "with a free slot A picks it up")
	check(st.whalesReleased == 1 and near(xp_total(st) - xp0, 20) and int(st.pearlsInBoat) == 0, "one release, one pearl, 20 XP in total")
	Region.reload_world(w)
	st = w.state
	check(st.inventory.pearl == 1 and drops_of(w, "pearl").is_empty() and int(st.get("pearlsInBoat", 0)) == 0, "a reload brings back no second pearl")
	# With room in the bag the switch changes nothing.
	var w2 := Worlds.make_world({"player": [5648, 2048], "tool": "hand", "boat": true, "pearl_recovery": true, "animals": "none"})
	w2.test_now = 0.0
	check(catch_whale(w2), "a second world with room in the bag")
	w2.log.clear()
	press(w2, 0)
	check(w2.state.inventory.pearl == 1 and int(w2.state.get("pearlsInBoat", 0)) == 0 and toasts(w2).has(Region.MSG_WHALE_THANKS), "with room the pearl goes to the bag with the thanks toast, as in 0.6")
	# A pearl waiting while the switch is turned off stays in the boat.
	var w3 := world(6)
	check(catch_whale(w3), "a third world, full bag")
	press(w3, 0)
	Region.set_pearl_recovery(w3, false)
	check(walk_to(w3, 5262, 2048, 4, 3000), "paddled to the coast with the switch off")
	settle(w3)
	press(w3, 0)
	check(w3.state.boatId == null and int(w3.state.pearlsInBoat) == 1 and drops_of(w3, "pearl").is_empty(), "switch off: the pearl keeps waiting in the boat and nothing comes ashore")
	return true


# ---------------------------------------------------------------- family placeholders

func test_family_placeholders_off_by_default() -> bool:
	for i in [0, 1, 2, 3, 5, 6]:
		var w := world(i)
		check(not w.region.family_opt_in and w.region.penguin == null, "preset %d: opt-in off, no penguin" % (i + 1))
		check(Region.boss_entity(w) == null, "preset %d: no boss stand-in" % (i + 1))
		check(w.region.pearl_recovery == (i == 6), "preset %d: pearl switch only on the F8 preset" % (i + 1))
	var w2 := Worlds.make_world({"player": [992, 992]})
	check(not w2.region.family_opt_in and Region.boss_entity(w2) == null, "a setup without opt_in has none")
	return true


func test_family_boss_opt_in() -> bool:
	var w := world(4)
	var st: Dictionary = w.state
	var b = Region.boss_entity(w)
	check(w.region.family_opt_in and w.region.penguin != null, "F6 preset: opt-in on, penguin marker present")
	check(b != null and b.type == "troll" and b.hp == 12, "boss stand-in: a troll with 12 health (PROPOSED)")
	check(not Combat.HOSTILE_TYPES.has("penguin") and not w.animals.any(func(a): return a.get("placeholder", "") == "penguin"), "the penguin is no creature: it cannot be hit")
	check(Combat.hypot(st.player.x - b.x, st.player.y - b.y) > 210, "the preset starts Simm outside the 210 px walk-in range")
	b.hp = 5
	st.health = 1
	st.player.x = b.x - 100
	st.player.y = b.y
	var frames := 0
	while w.death == null and frames < 60 * 30:
		step(w, 1, pad())
		frames += 1
	check(w.death != null, "the stand-in walked in and won")
	step(w, 70, pad())
	check(b.hp == 12, "PROPOSED: back to full health after Simm's defeat")
	step(w, 60 * 3, pad())
	st.player.x = b.x - 30
	st.player.y = b.y
	st.health = 5
	check(fight(w, b, 6000), "beaten on the return")
	check(st.get("familyBossDefeated", false) and st.inventory.crystal == 2, "PROPOSED one-time reward: two crystals")
	var back := false
	for r in st.wildlifeReturns:
		if r.animal.get("placeholder", "") == "boss":
			back = true
	check(not back, "no return queued for the stand-in")
	Combat.save(w)
	Region.reload_world(w)
	check(Region.boss_entity(w) == null and w.state.familyBossDefeated and w.state.inventory.crystal == 2, "after a reload it stays beaten and paid once")
	return true


## Codex fdbc512: enable twice, disable, reload and a prior victory.
func test_family_switch_twice_off_reload_and_win() -> bool:
	var w := Worlds.make_world({"player": [4240, 3480], "tool": "axe", "animals": "none"})
	w.test_now = 0.0
	var st: Dictionary = w.state
	Region.apply_family_placeholders(w, true)
	Region.apply_family_placeholders(w, true)
	check(Region.boss_count(w) == 1 and w.region.penguin != null, "on twice: one stand-in, one penguin")
	var b = Region.boss_entity(w)
	b.hp = 5
	b.x += 40.0
	Region.apply_family_placeholders(w, true)
	check(Region.boss_entity(w) == b and b.hp == 5 and Region.boss_count(w) == 1, "on again mid-fight: the same stand-in keeps its health and place")
	Region.apply_family_placeholders(w, false)
	check(Region.boss_count(w) == 0 and w.region.penguin == null and not w.region.family_opt_in, "off: no stand-in and no penguin")
	Region.apply_family_placeholders(w, false)
	check(Region.boss_count(w) == 0, "off twice: still none")
	Region.apply_family_placeholders(w, true)
	var waiting: Dictionary = Region.boss_entity(w)
	w.animals.erase(waiting)
	st.wildlifeReturns.append({"at": st.worldAge + 720, "animal": waiting})
	Region.apply_family_placeholders(w, true)
	check(Region.boss_count(w) == 0, "on while a stand-in waits to return: no second one")
	Region.apply_family_placeholders(w, false)
	check(not st.wildlifeReturns.any(func(r): return r.animal.get("placeholder", "") == "boss"), "off also clears a stand-in waiting to return")
	# Saves and reloads.
	Region.apply_family_placeholders(w, true)
	Combat.save(w)
	Region.apply_family_placeholders(w, false)
	Region.reload_world(w)
	check(Region.boss_count(w) == 0 and w.region.penguin == null, "a save made with the switch on, loaded with it off: none")
	Combat.save(w)
	Region.apply_family_placeholders(w, true)
	Region.reload_world(w)
	check(Region.boss_count(w) == 1 and Region.boss_entity(w).hp == 12, "a save made with it off, loaded with it on: one at full health")
	Region.boss_entity(w).hp = 7
	Combat.save(w)
	Region.reload_world(w)
	check(Region.boss_count(w) == 1 and Region.boss_entity(w).hp == 7, "saved and loaded with it on: one, its damage kept as 0.6 keeps a hostile's")
	var extra: Dictionary = Region.boss_entity(w).duplicate(true)
	w.animals.append(extra)
	Combat.save(w)
	Region.reload_world(w)
	check(Region.boss_count(w) == 1, "a save holding two stand-ins loads as one")
	# A win, then the switch and reloads.
	st = w.state
	var crystals0: int = st.inventory.crystal
	Region.boss_entity(w).hp = 12
	Combat.save(w)
	var before_win: String = w.stored
	b = Region.boss_entity(w)
	b.hp = 1
	st.player.x = b.x - 30
	st.player.y = b.y
	check(fight(w, b, 6000), "the stand-in is beaten")
	check(st.familyBossDefeated and st.inventory.crystal == crystals0 + 2, "PROPOSED reward paid: two crystals")
	for state in [true, false, true]:
		Region.apply_family_placeholders(w, state)
	Region.reload_world(w)
	st = w.state
	check(Region.boss_count(w) == 0 and st.inventory.crystal == crystals0 + 2 and st.familyBossDefeated, "after the win: on, off, on and a reload bring no stand-in and no second reward")
	w.stored = before_win
	Region.reload_world(w)
	st = w.state
	check(Region.boss_count(w) == 1 and not st.get("familyBossDefeated", false) and st.inventory.crystal == crystals0, "loading a save from before the win: the stand-in is back and the reward is gone with that save")
	b = Region.boss_entity(w)
	b.hp = 1
	st.player.x = b.x - 30
	st.player.y = b.y
	check(fight(w, b, 6000) and st.inventory.crystal == crystals0 + 2, "winning again pays once in that timeline: two crystals, never four")
	return true


# ------------------------------------------------------------ direct edges

## Edges the longer routes do not reach: the reach of A, the third night, the
## start button's reset of the held flag, key repeats and the demo's counters.
func test_direct_edges() -> bool:
	var w := world(0)
	var st: Dictionary = w.state
	var karjon := Region.npc("karjon")
	st.player.x = karjon.x - 43.5
	st.player.y = karjon.y
	check(Region.get_target(w).get("kind", "") == "npc", "Karjon is a target at 43.5 px (game.js:368, under 44)")
	st.player.x = karjon.x - 44.5
	check(Region.get_target(w).is_empty(), "and not at 44.5 px")
	st.drops.append({"id": "bone", "amount": 1, "x": 600.0, "y": 600.0, "inCave": false, "caveKind": "forest", "room": null, "level": 0, "expires": 900.0})
	st.player.x = 600.0 - 39.5
	st.player.y = 600.0
	check(Region.get_target(w).get("kind", "") == "drop", "a drop is a target at 39.5 px (game.js:365, under 40)")
	st.player.x = 600.0 - 40.5
	check(Region.get_target(w).is_empty(), "and not at 40.5 px")
	st.nightsSurvived = 2
	check(not Region.quest_steps(st)[6].done, "two nights leave step 7 open")
	st.nightsSurvived = 3
	check(Region.quest_steps(st)[6].done, "three nights close it (model.js:97)")
	# whaleStart clears the held flag (game.js:611): a Space still marked held from
	# an earlier game does not lift the marker in the new one.
	var sea := world(3)
	press(sea, 0)
	sea.whale_held = true
	Region.key_down(sea, "Enter")
	check(sea.whale_game.status == "playing" and not sea.whale_held, "Enter starts the game with the held flag cleared")
	step(sea, 1)
	check(sea.whale_game.marker < 0.5, "the marker falls on the first frame")
	Region.key_down(sea, "Space", true)
	check(not sea.whale_held, "a repeated Space keydown does not hold the marker")
	Region.key_down(sea, "Space")
	check(sea.whale_held, "a fresh Space keydown does")
	# Key repeats do nothing (game.js keydown: if(e.repeat)return).
	var w2 := world(0)
	w2.state.player.x = karjon.x - 20
	w2.state.player.y = karjon.y
	Region.key_down(w2, "KeyE", true)
	check(not w2.paused, "a repeated E does not open the dialog")
	Region.key_down(w2, "KeyE")
	check(w2.paused and w2.menu_kind == "npc", "a fresh E does")
	# The demo's defeat counter survives a reload.
	w2.region.defeats = 2
	Combat.save(w2)
	Region.reload_world(w2)
	check(w2.region.defeats == 2, "the defeat counter survives a reload")
	return true


# ---------------------------------------------------------------- the scene

func _scene() -> Node:
	var s: Node = DemoScene.instantiate()
	root.add_child(s)
	s.auto_frames = false
	return s


func key_event(code: int, pressed: bool) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = pressed
	return e


func button_event(b: int, pressed: bool) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = pressed
	return e


func motion_event(axis: int, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	return e


func tap_key(s: Node, code: int) -> void:
	check(s.handle_event(key_event(code, true)), "the demo takes key %d" % code)
	s.handle_event(key_event(code, false))


func tap_button(s: Node, b: int) -> void:
	check(s.handle_event(button_event(b, true)), "the demo takes pad button %d" % b)
	s.tick(1.0 / 60.0)
	s.handle_event(button_event(b, false))
	s.tick(1.0 / 60.0)


func scene_walk(s: Node, x: float, y: float, reach := 6.0) -> bool:
	for i in 3000:
		var p: Dictionary = s.w.state.player
		var d := Combat.hypot(x - p.x, y - p.y)
		if d <= reach:
			s.handle_event(motion_event(JOY_AXIS_LEFT_X, 0.0))
			s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 0.0))
			s.tick(1.0 / 60.0)
			return true
		s.handle_event(motion_event(JOY_AXIS_LEFT_X, (x - p.x) / d))
		s.handle_event(motion_event(JOY_AXIS_LEFT_Y, (y - p.y) / d))
		s.tick(1.0 / 60.0)
	return false


func test_scene_pad_route() -> bool:
	var s := _scene()
	s.load_preset(2)
	tap_button(s, JOY_BUTTON_A)
	check(s.w.menu_kind == "npc", "pad A at Karjon opens the dialog")
	tap_button(s, JOY_BUTTON_A)
	check(s.w.state.npcQuests.get("karjon", false), "pad A hands the bones in")
	tap_button(s, JOY_BUTTON_B)
	check(not s.w.paused, "pad B closes")
	check(s.status().karjon_done and s.status().bones == 1, "status line: Karjon done, one bone left")
	s.load_preset(3)
	tap_button(s, JOY_BUTTON_A)
	tap_button(s, JOY_BUTTON_A)
	check(s.w.whale_game.status == "playing", "pad A twice starts the whale game")
	var held := false
	for i in 3000:
		var g = s.w.whale_game
		if g == null or g.status != "playing":
			break
		var want: bool = g.marker < g.target
		if want != held:
			s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 1.0 if want else 0.0))
			held = want
		s.tick(1.0 / 60.0)
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	check(s.w.whale_game != null and s.w.whale_game.status == "caught", "the right trigger caught the whale")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.3))
	check(s.pad_state().buttons.has(7), "RT at 0.3 counts as down (game.js down(): value over .25)")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.2))
	check(not s.pad_state().buttons.has(7), "RT at 0.2 does not")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	tap_button(s, JOY_BUTTON_A)
	check(s.w.state.inventory.pearl == 1, "pad A released it for a pearl")
	s.load_preset(1)
	var frames := 0
	while s.w.death == null and frames < 1200:
		s.tick(1.0 / 60.0)
		frames += 1
	for i in 170:
		s.tick(1.0 / 60.0)
	check(s.status().defeats == 1 and s.w.death == null and near(s.w.state.player.x, 992), "the one-heart preset ends at camp after one defeat")
	s.queue_free()
	return true


func test_scene_keyboard_route() -> bool:
	var s := _scene()
	s.load_preset(0)
	var karjon := Region.npc("karjon")
	check(scene_walk(s, karjon.x - 24, karjon.y + 14), "pad stick to Karjon")
	tap_key(s, KEY_E)
	check(s.w.menu_kind == "npc", "E opens the dialog")
	tap_key(s, KEY_ENTER)
	check(not s.w.paused, "Enter with Close focused closes it")
	s.w.state.inventory.bone = 3
	tap_key(s, KEY_E)
	tap_key(s, KEY_SPACE)
	check(s.w.state.npcQuests.get("karjon", false), "Space presses the hand-in button")
	tap_key(s, KEY_ESCAPE)
	check(not s.w.paused, "Esc closes")
	s.queue_free()
	return true


func test_scene_presets_and_checkpoint() -> bool:
	var s := _scene()
	for i in 4:
		tap_key(s, KEY_F1 + i)
		check(s.preset == i and not s.status().opt_in, "F%d loads preset %d without placeholders" % [i + 1, i + 1])
	tap_key(s, KEY_F6)
	check(s.preset == 4 and s.status().opt_in and Region.boss_entity(s.w) != null, "F6 loads the opt-in preset")
	s.w.state.player.x += 50
	var echo := key_event(KEY_F6, true)
	echo.echo = true
	s.handle_event(echo)
	s.handle_event(key_event(KEY_F6, false))
	check(s.w.state.player.x == 4290, "a held F6 repeating does not reload the preset")
	tap_key(s, KEY_F3)
	tap_key(s, KEY_F5)
	check(s.w.stored != null, "F5 saves to memory")
	tap_key(s, KEY_E)
	tap_key(s, KEY_ENTER)
	check(s.w.state.npcQuests.get("karjon", false), "handed in after the save")
	tap_key(s, KEY_ESCAPE)
	tap_key(s, KEY_F9)
	check(s.w.state.npcQuests.get("karjon", false) and s.w.state.inventory.bone == 1 and s.w.state.inventory.frostShard == 2, "F9 reloads the save the hand-in wrote itself (game.js:605 calls save()): still done, paid once")
	check(s.toast_english(Region.MSG_WHALE_ESCAPED) != "" and s.toast_english(Combat.MSG_BAG_FULL % "Merep\u00e4rl") != "", "English lines for the toasts")
	check(s.toast_english(Region.MSG_RAINBOW_APPEARS) != "" and s.toast_english(Region.MSG_PEARL_IN_BOAT) != "" and s.toast_english(Region.MSG_SHORE_TOO_FAR) != "", "English lines for the new toasts")
	tap_key(s, KEY_F7)
	check(s.preset == 5 and s.w.state.day == 10 and not s.status().opt_in and not s.w.region.pearl_recovery, "F7 loads the rainbow day, no opt-in")
	tap_key(s, KEY_F8)
	check(s.preset == 6 and s.w.region.pearl_recovery and s.w.state.boatId != null and not s.status().opt_in, "F8 loads the opt-in pearl preset")
	tap_key(s, KEY_F10)
	check(s.status().opt_in and Region.boss_count(s.w) == 1, "F10 switches the family placeholders on in the running world")
	tap_key(s, KEY_F10)
	check(not s.status().opt_in and Region.boss_count(s.w) == 0 and s.w.region.penguin == null, "F10 again switches them off")
	s.queue_free()
	return true


# ---------------------------------------------------------------- travel (second slice)

## A started world on the 0.6 terrain (fixtures/real_terrain.gd), no creatures.
func real_world(s: Dictionary) -> Dictionary:
	var setup := s.duplicate(true)
	setup.terrain = "real"
	if not setup.has("animals"):
		setup.animals = "none"
	if not setup.has("tool"):
		setup.tool = "hand"
	var w := Worlds.make_world(setup)
	w.test_now = 0.0
	return w


## The HUD line for this frame (game.js:481-482 through the policy copy).
func prompt_of(w: Dictionary, build := false) -> String:
	var t := Region.get_target(w)
	var ui := {"build": build, "pad": true}
	var line := Policy.prompt("et", ui, Combat.tool_id(w), null if t.is_empty() else {"label_et": t.label})
	return " ".join(line.split(" ", false))


func lock_text(lock) -> String:
	if lock == null:
		return "null"
	return "%s@%d,%d" % [lock.kind, int(round(float(lock.x))), int(round(float(lock.y)))]


## A recorded lock {kind, x, y} as the policy's lock, with the id of the source
## at that place in this world's snapshot.
func lock_from(w: Dictionary, rec) -> Variant:
	if rec == null:
		return null
	var snap := Region.target_snapshot(w, {})
	for src in snap.sources:
		if src.kind == rec.kind and near(src.x, rec.x, 0.01) and near(src.y, rec.y, 0.01):
			return {"kind": src.kind, "id": src.id, "x": float(src.x), "y": float(src.y)}
	return {"kind": rec.kind, "id": "missing", "x": float(rec.x), "y": float(rec.y)}


## The resources a recorded case saw within 100 px, as world records.
func recorded_resources(c: Dictionary) -> Array:
	var out := []
	for src in c.near.get("sources", []):
		if src.kind == "resource":
			out.append({"id": int(src.id), "type": src.type, "x": float(src.x), "y": float(src.y),
				"alive": src.alive, "removed": src.removed, "inCave": c.in_cave})
	return out


func boat_records(c: Dictionary) -> Array:
	var out := []
	for b in c.boats:
		out.append({"id": b.id, "type": "boat", "x": int(b.x), "y": int(b.y)})
	return out


func boat_of(w: Dictionary) -> Dictionary:
	for b in w.state.buildings:
		if b.type == "boat":
			return b
	return {}


func test_real_terrain_matches_model() -> bool:
	check(not travel.is_empty() and travel.source_sha256["src/model.js"] == "65bcd567ed3c349c293ef8e0749f1d93bcd1d5f00200a17ff877433659699938",
		"browser_travel.json is present and was recorded from model.js 65bcd567")
	var t := RealTerrain.new()
	var bad := 0
	var first := ""
	for s in travel.terrain_samples:
		if t.water(s[0], s[1]) != s[2] or t.biome_at(s[0], s[1]) != s[3] or t.height_at(s[0], s[1]) != int(s[4]):
			bad += 1
			if first == "":
				first = "%s -> %s %s %d" % [str(s), t.water(s[0], s[1]), t.biome_at(s[0], s[1]), t.height_at(s[0], s[1])]
	check(bad == 0, "%d points: water, biome and height as model.js answers them (%d differ %s)" % [travel.terrain_samples.size(), bad, first])
	var edge_bad := 0
	for ty in 144:
		var tx := 0
		while tx < 192 and not (t.water((tx + 0.5) * 32, (ty + 0.5) * 32) and t.biome_at((tx + 0.5) * 32, (ty + 0.5) * 32) == "sea"):
			tx += 1
		if tx != int(travel.sea_edge_tile_per_row[ty]):
			edge_bad += 1
	check(edge_bad == 0, "the first sea tile on each of the 144 rows (164 at row 0, %d at row 65) as model.js (%d differ)" % [int(travel.sea_edge_tile_per_row[65]), edge_bad])
	check(t.water(15 * 32, 19 * 32) and t.biome_at(15 * 32, 19 * 32) != "sea", "the camp lake is water but not sea")
	check(t.water(110 * 32, 65 * 32) and t.biome_at(110 * 32, 65 * 32) == "desert", "the desert pond is water in the desert")
	check(not RealTerrain.dungeon_blocked(1024, 880) and not RealTerrain.dungeon_blocked(1024, 928), "the cave hall is open where 0.6 puts Simm and at the exit")
	check(RealTerrain.dungeon_blocked(1024, 560), "and closed above the hall (tile row 17)")
	return true


## The rims the random points rarely hit, as model.js and game.js:457 answer
## them (browser_travel.mjs section 4b).
func test_rims_match_browser() -> bool:
	var t := RealTerrain.new()
	var bad := []
	for s in travel.rim_samples:
		if t.water(s[0], s[1]) != s[2] or t.biome_at(s[0], s[1]) != s[3] or t.height_at(s[0], s[1]) != int(s[4]):
			bad.append(s)
	check(travel.rim_samples.size() == 1999 and bad.is_empty(), "%d tile centres on the beach strip and around both lakes and the pond (%d differ %s)" % [travel.rim_samples.size(), bad.size(), str(bad.slice(0, 2))])
	bad = []
	for s in travel.cave_wall_samples:
		if RealTerrain.dungeon_blocked(s[0], s[1]) != s[2]:
			bad.append(s)
	check(travel.cave_wall_samples.size() == 3000 and bad.is_empty(), "%d points within 10 px of the cave walls (%d differ %s)" % [travel.cave_wall_samples.size(), bad.size(), str(bad.slice(0, 2))])
	var layout := []
	for b in travel.solid_layout:
		var c: Dictionary = b.duplicate()
		c.x = int(c.x)
		c.y = int(c.y)
		layout.append(c)
	bad = []
	for s in travel.solid_samples:
		if RealTerrain.solid_building(layout, s[0], s[1]) != s[2]:
			bad.append(s)
	check(travel.solid_samples.size() == 3400 and bad.is_empty(), "%d points around walls, doors, a window, a chest, a table and beds, 400 of them at the bed ends (%d differ %s)" % [travel.solid_samples.size(), bad.size(), str(bad.slice(0, 2))])
	var w := {"state": {"boatId": "b1", "interior": null, "buildings": [], "home": {"level": 0, "x": 24, "y": 33}}}
	bad = []
	for s in travel.boat_blocked_samples:
		if t.blocked(w, s[0], s[1], false, false) != s[2]:
			bad.append(s)
	check(travel.boat_blocked_samples.size() == 4208 and bad.is_empty(), "%d answers for Simm in a boat on lakes, the pond, the coast and the top edge (%d differ %s)" % [travel.boat_blocked_samples.size(), bad.size(), str(bad.slice(0, 2))])
	return true


## The aim and the level reach the policy copy (target_policy.gd, recorded
## against the browser in GAME-004B): two stones 30 px either side of Simm, the
## aim picks one; a stone on another level is no target (game.js:476).
func test_aim_and_level_reach_the_policy() -> bool:
	for side in [1.0, -1.0]:
		var w := real_world({"player": [4000, 2096]})
		w.resources = [{"id": 1, "type": "stone", "x": 3970.0, "y": 2096.0}, {"id": 2, "type": "stone", "x": 4030.0, "y": 2096.0}]
		w.aim = {"x": side, "y": 0.0}
		check(Region.get_target(w).get("x", 0.0) == 4000.0 + 30.0 * side, "aim %s: the stone on that side" % ("east" if side > 0 else "west"))
	var t := RealTerrain.new()
	var simm := Vector2.ZERO
	var stone := Vector2.ZERO
	for ty in range(4, 15):
		for tx in range(15, 28):
			var p := Vector2((tx + 0.5) * 32, (ty + 0.5) * 32)
			for a in 32:
				var q := p + Vector2(cos(a * TAU / 32), sin(a * TAU / 32)) * 30
				if stone == Vector2.ZERO and not t.water(q.x, q.y) and t.height_at(q.x, q.y) != t.height_at(p.x, p.y):
					simm = p
					stone = q
	check(stone != Vector2.ZERO, "on the hill at tile (21, 9): Simm on level %d, a point 30 px away on level %d" % [t.height_at(simm.x, simm.y), t.height_at(stone.x, stone.y)])
	var w2 := real_world({"player": [simm.x, simm.y]})
	w2.resources = [{"id": 3, "type": "stone", "x": stone.x, "y": stone.y}]
	w2.aim = {"x": (stone.x - simm.x) / 30.0, "y": (stone.y - simm.y) / 30.0}
	check(Region.get_target(w2).is_empty(), "a stone 30 px away on another level is no target")
	return true


## 355 landings from browser_travel.json, each from a boat at one point of the
## whole coast, replayed through leave_boat on the 0.6 terrain.
func test_coast_landings_match_browser() -> bool:
	var bad := 0
	var landed := 0
	var first := ""
	for c in travel.coast_landings:
		var r := _landing(c)
		if not r.ok:
			bad += 1
			if first == "":
				first = r.why
		if c.boat_id == null:
			landed += 1
	check(travel.coast_landings.size() == 355 and landed == 285, "355 recorded cases, 285 landed in 0.6 and 70 refused")
	check(bad == 0, "every case lands on the same point to 0.001 px, or is refused, as in 0.6 (%d differ %s)" % [bad, first])
	return true


func _landing(c: Dictionary) -> Dictionary:
	var bx := floori(c.x / 32)
	var by := floori(c.y / 32)
	var w := real_world({"player": [c.x, c.y], "boat": true, "boat_at": [bx, by], "buildings": c.buildings})
	var st: Dictionary = w.state
	w.log.clear()
	Region.leave_boat(w)
	var b := boat_of(w)
	var ok: bool
	if c.boat_id == null:
		ok = st.boatId == null and near(st.player.x, c.player.x, 6e-4) and near(st.player.y, c.player.y, 6e-4) \
			and b.x == int(c.boat.x) and b.y == int(c.boat.y) and w.log.has("save") and toasts(w).is_empty()
	else:
		ok = st.boatId != null and st.player.x == c.x and st.player.y == c.y and toasts(w) == [Region.MSG_SHORE_TOO_FAR] \
			and not w.log.has("save")
	return {"ok": ok, "why": "(%s, %s): %s at (%.3f, %.3f), boat (%d, %d)" % [c.x, c.y, "ashore" if st.boatId == null else "in the boat", st.player.x, st.player.y, b.x, b.y]}


## Furniture on Salty's beach and the map edges: the 96 points of each search
## answered as game.js:457 blocked() and model.js answer them, then the landing.
func test_blocked_landings_match_browser() -> bool:
	for c in travel.building_cases + travel.edge_cases:
		var w := real_world({"player": [c.x, c.y], "boat": true, "boat_at": [floori(c.x / 32), floori(c.y / 32)], "buildings": c.buildings})
		var t = w.terrain
		var bad := 0
		for a in c.answers:
			var x: float = c.x + cos(a[1] * PI / 8) * a[0]
			var y: float = c.y + sin(a[1] * PI / 8) * a[0]
			if t.water(x, y) != a[2] or t.blocked(w, x, y, true, false) != a[3] or t.height_at(x, y) != int(a[4]):
				bad += 1
		check(bad == 0, "%s: all 96 searched points answer as in 0.6 (%d differ)" % [c.name, bad])
		var r := _landing(c)
		check(r.ok, "%s: %s" % [c.name, "refused, as in 0.6" if c.boat_id != null else "lands at (%.3f, %.3f), as in 0.6" % [c.player.x, c.player.y]] + ("" if r.ok else " but " + r.why))
	return true


## The 32 recorded moments of boat_route.json (headless Chromium, synthetic pad):
## the same prompt and the same target lock from the same position, aim, tool,
## resources, boats and scene.
func test_recorded_targets_match_browser() -> bool:
	check(route.get("page_errors", ["x"]).is_empty() and route.cases.size() == 32, "boat_route.json: 32 cases, no page errors")
	var i := 0
	for c in route.cases:
		var step: Dictionary = route.steps[i]
		var w := real_world({"player": [c.x, c.y], "tools": step.tools, "buildings": boat_records(c), "resources": recorded_resources(c)})
		var st: Dictionary = w.state
		st.inCave = c.in_cave
		st.caveKind = "forest" if c.in_cave else null
		st.boatId = c.boat_id
		w.aim = {"x": float(c.near.aim.x), "y": float(c.near.aim.y)}
		w.target_lock = lock_from(w, c.near.lock)
		var build: bool = str(c.prompt).begins_with("Parem kang")
		var line := prompt_of(w, build)
		check(line == c.prompt, "case %d (%s): prompt '%s' (0.6 '%s')" % [i, c.label.left(48), line, c.prompt])
		var want = c.near.lock
		var got = w.target_lock
		check(lock_text(got) == lock_text(want), "case %d: the lock afterwards %s (0.6 %s)" % [i, lock_text(got), lock_text(want)])
		i += 1
	return true


## The route of boat_route.json by pad on the 0.6 terrain: the cave without and
## with tools, the boat refused on land and placed on the sea, boarding, a trip
## to the whale and back, a refused landing, the pause menu, a reload in the
## boat, a landing and boarding again. Positions where Simm walked between the
## recorded moments are set from the recording; walking routes are not replayed.
func test_boat_route_by_pad() -> bool:
	var cases: Array = route.cases
	var w := real_world({"player": [2068, 962], "tools": ["hand", "axe"]})
	var st: Dictionary = w.state
	w.aim = {"x": float(cases[1].near.aim.x), "y": float(cases[1].near.aim.y)}
	check(prompt_of(w) == cases[1].prompt, "at the cave mouth: %s" % cases[1].prompt)
	w.log.clear()
	press(w, 0)
	check(toasts(w) == [cases[2].toast] and not st.inCave and st.player.x == 2068.0, "A without pickaxe and torch: only the hint, as in 0.6")
	# Part B: the tools and the boat materials added to the save, as prepared in 0.6.
	st.tools.append_array(["pickaxe", "torch"])
	st.inventory.wood = 25
	st.inventory.iron = 2
	st.inventory.fiber = 4
	w.log.clear()
	press(w, 0)
	check(st.inCave and st.caveKind == "forest" and st.player.x == 1024.0 and st.player.y == 880.0 and toasts(w) == [cases[4].toast],
		"A enters: Simm at (1024, 880) and the toast, as in 0.6")
	check(saved_state(w).get("inCave", false) == true, "the game saved inside the cave")
	check(prompt_of(w) == "A / E \u00b7 H\u00fcppa", "the exit is exactly 48 px away and its range is under 48: A jumps (0.6 the same)")
	step(w, 1, pad([], [0.0, 1.0, 0.0, 0.0]))
	check(st.player.y > 880.0 and prompt_of(w) == cases[5].prompt, "one frame of stick down and the exit is the target")
	w.log.clear()
	settle(w)
	press(w, 0)
	check(not st.inCave and st.caveKind == null and st.player.x == 2080.0 and st.player.y == 976.0 and toasts(w).is_empty(),
		"A at the exit: back at (2080, 976), no toast, as in 0.6")
	w.aim = {"x": 0.0, "y": 1.0}
	check(prompt_of(w) == cases[6].prompt, "48 px below the mouth the cave is the target again (range 58): A would go straight back in")
	# Salty's beach, where 0.6 stopped on the last land tile.
	var c8: Dictionary = cases[8]
	st.player.x = float(c8.x)
	st.player.y = float(c8.y)
	w.resources = recorded_resources(c8)
	w.aim = {"x": 1.0, "y": 0.0}
	w.target_lock = null
	check(prompt_of(w) == c8.prompt, "on the beach with the hand: the tree 34 px away is the target (%s)" % c8.prompt)
	w.log.clear()
	check(not Region.place_boat(w, 157, 65) and toasts(w) == [cases[11].toast] and st.inventory.wood == 25,
		"the boat on the beach tile (157, 65): '%s', nothing paid" % cases[11].toast)
	st.worldAge = 82.34660000000129
	w.log.clear()
	check(Region.place_boat(w, 158, 65) and toasts(w) == [cases[13].toast], "on the first sea tile (158, 65): '%s'" % cases[13].toast)
	var boat := boat_of(w)
	check(boat.get("id", "") == cases[13].boats[0].id, "the boat's id is 0.6's own: %s" % boat.get("id", ""))
	check(nonzero({"wood": st.inventory.wood, "iron": st.inventory.iron, "fiber": st.inventory.fiber}).is_empty() and st.xp == 5,
		"25 wood, 2 iron and 4 fibre paid and 5 XP, as in 0.6")
	check(prompt_of(w) == cases[14].prompt and lock_text(w.target_lock) == lock_text(cases[14].near.lock),
		"the boat 17.5 px away beats the tree 34 px away: %s" % cases[14].prompt)
	w.log.clear()
	settle(w)
	press(w, 0)
	check(st.boatId == boat.id and st.player.x == 5072.0 and st.player.y == 2096.0 and toasts(w) == [cases[15].toast],
		"A boards: Simm at (5072, 2096) with the paddling hint, as in 0.6")
	check(prompt_of(w) == cases[15].prompt, "in the boat the only target is going ashore (the tree 45 px away is not a candidate)")
	step(w, 120, pad([], [1.0, 0.0, 0.0, 0.0]))
	check(near(st.player.x, cases[16].x, 1.0) and st.player.y == 2096.0, "2 s east at 85 px/s: x %.1f (0.6 %d)" % [st.player.x, int(cases[16].x)])
	check(walk_to(w, 5650, 2096, 1.5, 600) and prompt_of(w) == cases[17].prompt, "211 px from the whale the whale is the target")
	check(walk_to(w, 5340, 2096, 1.5, 600), "paddled back towards land")
	w.log.clear()
	settle(w)
	press(w, 0)
	check(st.boatId != null and toasts(w) == [cases[18].toast], "about 270 px from land: '%s'" % cases[18].toast)
	var x0: float = st.player.x
	var time0: float = st.time
	press(w, 9)
	check(w.paused and w.menu_kind == "pause", "Menu opens the pause menu")
	step(w, 60, pad([], [1.0, 0.0, 0.0, 0.0]))
	check(st.player.x == x0 and st.time == time0, "1 s of stick with the menu open: the boat and the clock stand still, as in 0.6")
	press(w, 1)
	check(not w.paused, "B closes it")
	Combat.save(w)
	Region.reload_world(w)
	st = w.state
	check(st.boatId == boat.id and st.player.x == x0 and st.player.y == 2096.0 and w.target_lock == null, "after a reload Simm is still in the boat at the same spot, as in 0.6")
	check(boat_of(w).x == 158 and boat_of(w).y == 65, "the boat record still says (158, 65): it moves only when Simm steps ashore")
	# Paddle to the shore north-west and push west into it.
	check(walk_to(w, 5200, 1765, 1.5, 1200), "paddled north-west")
	step(w, 90, pad([], [-1.0, 0.0, 0.0, 0.0]))
	check(st.player.x >= 5152.0 and st.player.x < 5153.5 and st.boatId != null, "west into the shore the boat stops at x %.2f, the edge of tile 161 (0.6 %d)" % [st.player.x, int(cases[24].x)])
	st.player.y = 1765.0
	w.log.clear()
	settle(w)
	press(w, 0)
	check(st.boatId == null and Combat.hypot(st.player.x - cases[25].x, st.player.y - cases[25].y) < 2.0 and toasts(w).is_empty(),
		"A beside the shore: ashore at (%.1f, %.1f), 0.6 (%d, %d), no toast" % [st.player.x, st.player.y, int(cases[25].x), int(cases[25].y)])
	check(boat_of(w).x == 161 and boat_of(w).y == 55, "the boat record moves to the tile Simm left it on, (161, 55), as in 0.6")
	w.resources = recorded_resources(cases[25])
	w.aim = {"x": -1.0, "y": 0.0}
	check(prompt_of(w) == cases[25].prompt, "beside it the boat (28 px) beats the tree (41 px): %s" % cases[25].prompt)
	w.log.clear()
	settle(w)
	press(w, 0)
	check(st.boatId == boat.id and st.player.x == 5168.0 and st.player.y == 1776.0, "A boards again at (5168, 1776), as in 0.6")
	return true


## Part C of boat_route.json: one heart and an empty stomach in the boat. After
## 15 s of hunger Simm loses the heart, wakes at camp on day 2 out of the boat,
## and the boat stays at sea where Simm last boarded it.
func test_boat_defeat_at_sea() -> bool:
	var cases: Array = route.cases
	var w := real_world({"player": [5322, 1776], "boat": true, "boat_at": [161, 55], "health": 1, "time": 127})
	var st: Dictionary = w.state
	st.hunger = 0.0
	step(w, 990)
	check(st.player.x == 992.0 and st.player.y == 992.0 and st.day == 2 and st.boatId == null and st.health == 5,
		"16.5 s later: at camp (992, 992), day 2, out of the boat, five hearts, as in 0.6 (time %.1f, 0.6 %.1f)" % [st.time, cases[30].time])
	check(boat_of(w).x == 161 and boat_of(w).y == 55, "the boat is still at sea on (161, 55), as in 0.6")
	check(saved_state(w).get("boatId", "x") == null, "the game saved the morning")
	w.resources = recorded_resources(cases[30])
	check(prompt_of(w) == cases[30].prompt, "at camp A jumps, as in 0.6")
	return true


func test_boat_placement_reasons() -> bool:
	var w := real_world({"player": [5055, 2097], "inventory": {"wood": 25, "iron": 2, "fiber": 4}})
	var st: Dictionary = w.state
	check(Region.boat_placement(w, 158, 65).valid, "the first sea tile at Salty's beach is valid")
	check(Region.boat_placement(w, 157, 65).reason == Region.MSG_BOAT_SEA, "a beach tile: the boat needs sea water")
	check(Region.boat_placement(w, 163, 65).reason == Region.MSG_BUILD_FAR, "a tile 145 px or more away: too far (game.js:434)")
	check(Region.boat_placement(w, 162, 65).reason == Region.MSG_BUILD_FAR and Region.boat_placement(w, 161, 65).valid, "145.003 px to the centre of (162, 65) is too far, 113 px to (161, 65) is not")
	st.player = {"x": 6050.0, "y": 2097.0, "face": 1, "walk": 0}
	check(Region.boat_placement(w, 190, 65).reason == Region.MSG_BUILD_EDGE and Region.boat_placement(w, 189, 65).valid, "column 190 (width 192 minus 2) is outside the build area, 189 is not")
	st.player = {"x": 15 * 32.0, "y": 17 * 32.0, "face": 1, "walk": 0}
	check(Region.boat_placement(w, 15, 19).reason == Region.MSG_BOAT_SEA, "the camp lake is water but not sea: refused")
	st.player = {"x": 24 * 32.0, "y": 33 * 32.0, "face": 1, "walk": 0}
	check(Region.boat_placement(w, 24, 33).reason == Region.MSG_BUILD_PLOT, "the home plot is checked before the water")
	st.player = {"x": 5300.0, "y": 100.0, "face": 1, "walk": 0}
	check(Region.boat_placement(w, 166, 1).reason == Region.MSG_BUILD_EDGE, "the top sea row is outside the build area")
	st.player = {"x": 5055.0, "y": 2097.0, "face": 1, "walk": 0}
	w.resources = [{"id": 1, "type": "stone", "x": 5072.0, "y": 2090.0, "alive": true, "removed": false}]
	check(Region.boat_placement(w, 158, 65).reason == Region.MSG_BUILD_TREE, "a stone 6 px from the tile centre blocks it")
	w.resources = [{"id": 2, "type": "branch", "x": 5072.0, "y": 2090.0, "alive": true, "removed": false}]
	check(Region.boat_placement(w, 158, 65).valid, "a loose branch does not")
	w.resources = []
	st.inCave = true
	check(Region.boat_placement(w, 158, 65).reason == Region.MSG_BUILD_CAVE, "in a cave nothing is built")
	st.inCave = false
	st.inventory.wood = 20
	st.inventory.fiber = 0
	check(Region.boat_placement(w, 158, 65).reason == Region.MSG_BUILD_MISSING + "5 Puit, 4 Taimekiud", "missing materials in 0.6 words: %s" % Region.boat_placement(w, 158, 65).reason)
	st.skills.craft = 1
	check(Region.boat_cost(st) == {"wood": 23, "iron": 2, "fiber": 4}, "one craft rank: 23 wood, 2 iron, 4 fibre (game.js:217)")
	st.skills.craft = 0
	st.inventory.wood = 10
	st.inventory.fiber = 4
	st.buildings.append({"id": "c1", "type": "chest", "x": 156, "y": 66, "items": {"wood": 15}})
	check(Region.place_boat(w, 158, 65) and st.inventory.wood == 0 and st.buildings[0].items.wood == 0, "10 wood from the bag and 15 from a chest 80 px away")
	check(Region.boat_placement(w, 158, 65).reason == Region.MSG_BUILD_TAKEN, "a second boat on the same tile: taken")
	Region.board_boat(w, boat_of(w))
	var saved: Dictionary = saved_state(w)
	check(saved.boatId == boat_of(w).id and saved.player.x == 158 * 32 + 16, "boarding saves the game with Simm in the boat")
	return true


## Not recorded in the browser: the volcano entrance works like the cave
## (game.js:388-390) and leads to the same hall, as a volcano cave.
func test_volcano_entry_and_exit() -> bool:
	var w := real_world({"player": [4224, 3632]})
	var st: Dictionary = w.state
	w.aim = {"x": 0.0, "y": -1.0}
	st.tools.erase("torch")
	press(w, 0)
	check(not st.inCave and toasts(w).has(Region.MSG_CAVE_TOOLS), "with the pickaxe but no torch: only the hint")
	st.tools.append("torch")
	settle(w)
	check(prompt_of(w) == "A / E \u00b7 Sisene vulkaani", "48 px below the volcano it is the target (range 60)")
	press(w, 0)
	check(st.inCave and st.caveKind == "volcano" and st.player.x == 1024.0 and st.player.y == 880.0, "A enters the volcano hall")
	st.player.y = 900.0
	settle(w)
	press(w, 0)
	check(not st.inCave and st.caveKind == null and st.player.x == 4224.0 and st.player.y == 3632.0, "the exit leads back to the volcano")
	return true


func test_shore_recovery_on_reload() -> bool:
	var w := real_world({"player": [5200, 2096]})
	var st: Dictionary = w.state
	check(w.terrain.water(5200, 2096), "Simm stands in the sea without a boat (a prepared state)")
	Combat.save(w)
	Region.reload_world(w)
	st = w.state
	check(not w.terrain.water(st.player.x, st.player.y) and not Combat.blocked(w, st.player.x, st.player.y), "after a reload Simm stands on land (%.0f, %.0f)" % [st.player.x, st.player.y])
	check(st.player.x == 157 * 32 + 16 and st.player.y == 65 * 32 + 16, "on the nearest open tile centre (157, 65), as game.js:464 picks it")
	var w2 := real_world({"player": [5340, 2096], "boat": true, "boat_at": [166, 65]})
	Combat.save(w2)
	Region.reload_world(w2)
	check(w2.state.player.x == 5340.0 and w2.state.boatId != null, "in the boat nothing moves")
	return true


## The demo's travel presets by pad: F11 at Salty's beach, P places the boat
## (a demo stand-in for Y, the boat row and A), A boards, the stick paddles, A
## steps ashore; F12 at the cave mouth, A enters, the stick steps down, A leaves.
func test_scene_travel_presets() -> bool:
	var s := _scene()
	tap_key(s, KEY_F11)
	check(s.preset == 7 and s.w.terrain is RealTerrain and s.w.state.player.x == 5055.0, "F11 loads Salty's beach on the 0.6 terrain")
	tap_key(s, KEY_P)
	var boat := boat_of(s.w)
	check(boat.get("x", 0) == 158 and boat.get("y", 0) == 65 and s.w.state.xp == 5, "P places the boat on (158, 65), east of Simm, and pays")
	tap_button(s, JOY_BUTTON_A)
	check(s.w.state.boatId == boat.id and s.w.state.player.x == 5072.0, "pad A boards it (the boat beats the tree 34 px away)")
	check(scene_walk(s, 5300, 2096, 4.0), "the left stick paddles east")
	check(scene_walk(s, 5090, 2096, 4.0), "and back towards the beach")
	tap_button(s, JOY_BUTTON_A)
	check(s.w.state.boatId == null and not s.w.terrain.water(s.w.state.player.x, s.w.state.player.y), "pad A steps ashore")
	tap_key(s, KEY_F12)
	check(s.preset == 8 and s.w.state.player.x == 2068.0, "F12 loads the cave mouth")
	tap_button(s, JOY_BUTTON_A)
	check(s.w.state.inCave and s.w.state.player.y == 880.0, "pad A enters the hall")
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 1.0))
	for i in 6:
		s.tick(1.0 / 60.0)
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 0.0))
	s.tick(1.0 / 60.0)
	tap_button(s, JOY_BUTTON_A)
	check(not s.w.state.inCave and s.w.state.player.y == 976.0, "a step down and pad A leaves by the arch")
	s.queue_free()
	return true


# ------------------------------------------------- fishing and the cave (third slice)

const ALL_TOOLS := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]
const LAKE_SHORE := [720, 608]


## A world like the one browser_events.mjs builds: the 0.6 terrain, Simm on the
## camp lake's east shore with all six tools, world age 1000, an empty bag, plus
## the case's own fields.
func event_world(over: Dictionary) -> Dictionary:
	var w := real_world({"player": LAKE_SHORE, "tool": over.get("startTool", "rod"), "tools": ALL_TOOLS})
	var st: Dictionary = w.state
	for k in st.inventory:
		st.inventory[k] = 0
	st.worldAge = 1000.0
	st.inCave = false
	st.interior = null
	for k in over:
		if k == "inventory":
			for id in over.inventory:
				st.inventory[id] = int(over.inventory[id])
		elif k == "skills":
			for id in over.skills:
				st.skills[id] = over.skills[id]
		elif k != "startTool" and k != "set":
			st[k] = over[k].duplicate(true) if (over[k] is Dictionary or over[k] is Array) else over[k]
	w.log.clear()
	return w


## The log lines a recorded step can show: toasts, saves and the fish sound.
func event_log(lines: Array) -> Array:
	var out := []
	for l in lines:
		var t := str(l)
		if t.begins_with("notify:") or t == "save" or t == "sound:fish":
			out.append(t)
	return out


func browser_log(entries: Array) -> Array:
	var out := []
	for e in entries:
		if e[0] == "notify":
			out.append("notify:" + e[1])
		elif e[0] == "save":
			out.append("save")
		elif e[0] == "sound":
			out.append("sound:" + e[1])
	return out


## One recorded step through the module. Returns the frames run.
func event_step(w: Dictionary, op: Array) -> int:
	var frames := 0
	match op[0]:
		"cast":
			Region.begin_fishing(w)
		"action":
			Region.key_down(w, "Space")
			Region.key_up(w, "Space")
		"select":
			Region.key_down(w, "Digit%d" % (int(op[1]) + 1))
		"cycle":
			Combat.cycle_tool(w, int(op[1]))
		"move":
			w.state.player.x += float(op[1])
			w.state.player.y += float(op[2])
		"set":
			for k in op[1]:
				w.state[k] = op[1][k].duplicate(true) if op[1][k] is Dictionary else op[1][k]
		"tick":
			Region.tick_fishing(w, float(op[1]))
			frames = 1
		"ticks":
			while frames < int(op[1]) and w.fishing != null:
				Region.tick_fishing(w, float(op[2]))
				frames += 1
	return frames


func test_events_golden_present() -> bool:
	check(events.get("source_sha256", {}).get("src/game.js", "") == "99a1b7ae3d4ccb9e713461506b50e56051e3b417babc5f1abcae3e8433ee46ad",
		"browser_events.json was recorded from game.js 99a1b7ae (Codex tip 878a7bf)")
	check(events.get("source_sha256", {}).get("src/model.js", "").begins_with("65bcd567"), "and model.js 65bcd567")
	var lines := {}
	for k in events.get("copied", {}):
		lines[k] = int(events.copied[k].line)
	check(same_value(lines, {"selectTool": 341, "cycleTool": 342, "showPickup": 344, "addOrDrop": 345, "beginAction": 400,
		"shorePoint": 421, "beginFishing": 422, "caveDiscovery": 506, "fishingTick": 511}), "the nine copied pieces sit on the expected lines")
	check(events.get("shore_points", []).size() == 4702 and events.get("timelines", []).size() == 23 and events.get("cave_discovery", []).size() == 655,
		"4,702 shore points, 23 fishing timelines and 655 discovery cases recorded")
	check(same_value(events.get("tools", []), Combat.TOOLS), "the tool order is the combat module's")
	return true


## shorePoint (game.js:421) at 4,700 places: rings around both lakes and the
## desert pond, the coast, a spread over the map, a cave and a room.
func test_shore_points_match_browser() -> bool:
	var w := event_world({})
	var st: Dictionary = w.state
	var bad := 0
	var found := 0
	var exact := 0
	var worst := 0.0
	var radii := {}
	for s in events.shore_points:
		if s[0] is String:
			st.inCave = s[0] == "inCave"
			st.interior = {"id": "room", "level": 0} if s[0] == "interior" else null
			st.player.x = float(s[1])
			st.player.y = float(s[2])
			check(Region.shore_point(w) == null and s[3] == null, "no shore point %s, as in 0.6" % ("in the cave" if st.inCave else "in a room"))
			continue
		st.inCave = false
		st.interior = null
		st.player.x = float(s[0])
		st.player.y = float(s[1])
		var a = Region.shore_point(w)
		var ok: bool = (a == null and s[2] == null) or (a != null and s[2] != null and near(a.x, s[2]) and near(a.y, s[3]))
		if not ok:
			bad += 1
			if bad < 6:
				check(false, "shore point from (%s, %s): %s against %s" % [s[0], s[1], str(a), str([s[2], s[3]])])
		if a != null:
			found += 1
			if a.x == float(s[2]) and a.y == float(s[3]):
				exact += 1
			worst = maxf(worst, maxf(absf(a.x - float(s[2])), absf(a.y - float(s[3]))))
			var r := int(round(Combat.hypot(a.x - st.player.x, a.y - st.player.y)))
			radii[r] = radii.get(r, 0) + 1
	check(bad == 0, "all 4,700 shore answers match the browser (%d differ)" % bad)
	check(found == 3473, "3,473 have water within reach (%d)" % found)
	print("    shore points equal to the last bit: %d of %d; largest difference %s px (cos and sin of V8 against the C library)" % [exact, found, str(worst)])
	check(worst < 1e-11, "the float positions differ by less than 1e-11 px (%s)" % str(worst))
	check(radii.keys().max() == 70, "the farthest water the rod finds is 70 px away: the 20 to 75 loop stops at 70")
	return true


## 23 fishing timelines played from the browser's own beginAction, beginFishing,
## shorePoint, addOrDrop and the :511 statement, step by step.
func test_fishing_timelines_match_browser() -> bool:
	for t in events.timelines:
		var w := event_world(t.over)
		for i in t.steps.size():
			var rec: Dictionary = t.steps[i]
			var n0: int = w.log.size()
			var frames := event_step(w, rec.step)
			var what := "%s, step %d (%s)" % [t.name, i + 1, rec.step[0]]
			var a: Dictionary = rec.after
			check(frames == int(rec.frames), what + ": %d frames against %d" % [frames, rec.frames])
			check(same_value(event_log(w.log.slice(n0)), browser_log(rec.log)), what + ": toasts, sound and saves %s against %s" % [str(event_log(w.log.slice(n0))), str(browser_log(rec.log))])
			check(same_value(w.fishing, a.fishing), what + ": the cast %s against %s" % [str(w.fishing), str(a.fishing)])
			check(Combat.tool_id(w) == a.tool, what + ": tool")
			check(near(w.state.inventory.fish, a.fish) and near(w.state.xp, a.xp) and near(w.state.level, a.level) and near(w.state.points, a.points),
				what + ": fish %s, XP %s, level %s" % [w.state.inventory.fish, w.state.xp, w.state.level])
			check(same_value(w.state.drops, a.drops), what + ": drops %s against %s" % [str(w.state.drops), str(a.drops)])
			check(same_value(w.pickups, a.pickups), what + ": pickups")
	return true


## The world-second statement of game.js:506 in combat_rules.gd's update, at
## 655 places: 16 directions at 159.99, 160 and 160.01 px, a spread within
## 220 px, a cave, a room and a cave already found.
func test_cave_discovery_matches_browser() -> bool:
	var w := event_world({})
	var st: Dictionary = w.state
	var bad := 0
	var toasts := 0
	var still := {"x": 0.0, "y": 0.0, "aimed": false}
	for d in events.cave_discovery:
		st.caveDiscovered = d[2] == "found"
		st.inCave = d[2] == "inCave"
		st.interior = {"id": "room", "level": 0, "outside": {"x": 992, "y": 992}} if d[2] == "interior" else null
		st.player.x = float(d[0])
		st.player.y = float(d[1])
		w.world_tick = 0.99
		w.log.clear()
		Combat.update(w, 0.02, still)
		var at: int = w.log.find("notify:" + Combat.MSG_CAVE_FOUND)
		var want: bool = d[4].size() > 0
		var ok: bool = st.caveDiscovered == d[3] and (at >= 0) == want and (not want or (at + 1 < w.log.size() and w.log[at + 1] == "save"))
		if want:
			toasts += 1
		if not ok:
			bad += 1
			if bad < 6:
				check(false, "discovery at (%s, %s) %s: found %s, log %s, against %s" % [d[0], d[1], d[2], st.caveDiscovered, str(w.log), str(d)])
	check(bad == 0, "all 655 discovery answers match the browser (%d differ)" % bad)
	check(toasts == 272, "272 of them find the cave, each with the toast and a save (%d)" % toasts)
	return true


func last_toast(w: Dictionary) -> String:
	for i in range(w.log.size() - 1, -1, -1):
		if str(w.log[i]).begins_with("notify:"):
			return str(w.log[i]).substr(7)
	return ""


func toasts_of(w: Dictionary) -> Array:
	var out := []
	for l in w.log:
		if str(l).begins_with("notify:"):
			out.append(str(l).substr(7))
	return out


## Fishing by pad through region_rules.frame, at 60 frames a second.
func test_fishing_by_pad() -> bool:
	var w := event_world({})
	var jump: String = Policy.PROMPT.et.jump
	check(Region.get_target(w).is_empty(), "nothing to press A on at the lake shore")
	check(Region.hud_prompt(w) == Policy.PROMPT.et.rod, "with the rod at the shore the HUD line reads RT / t\u00fchik \u00b7 P\u00fc\u00fca kala")
	step(w, 1, pad([2]))
	check(w.fishing != null and w.fishing.x == 670.0 and w.fishing.y == 608.0 and last_toast(w) == Region.MSG_CAST,
		"X casts: the float 50 px west, the first ring with water (20 to 40 px find none)")
	check(Region.hud_prompt(w) == Policy.PROMPT.et.fishing, "and the HUD line becomes \u00d5ng vees\u2026 kala n\u00e4kkab varsti")
	var frames := 1
	while w.fishing != null and frames < 400:
		step(w, 1, pad())
		frames += 1
	check(frames == 181, "the catch comes on frame 181 at 60 frames a second, as recorded (%d)" % frames)
	check(w.state.inventory.fish == 1 and w.state.xp == 8 and last_toast(w) == Region.MSG_CATCH and w.log.has("sound:fish"),
		"one fish, 8 XP, the fish sound and Kala k\u00e4es!")
	check(w.log[-1] == "save", "and a save")
	w.log.clear()
	step(w, 1, pad([7]))
	check(w.fishing != null and last_toast(w) == Region.MSG_CAST, "RT casts too")
	step(w, 1, pad())
	check(w.fishing != null, "releasing RT keeps the cast (endAction only shoots the bow)")
	step(w, 1, pad([2]))
	check(w.fishing == null and last_toast(w) == Region.MSG_ROD_AWAY, "X again puts the rod away")
	step(w, 1, pad())
	step(w, 1, pad([2]))
	var moved := 0
	while w.fishing != null and moved < 60:
		step(w, 1, pad([], [0.0, 1.0, 0.0, 0.0]))
		moved += 1
	check(w.fishing == null and last_toast(w) == Region.MSG_MOVED and w.state.inventory.fish == 1,
		"walking south ends the cast once Simm is more than 12 px away (%d frames), no fish" % moved)
	check(Combat.hypot(w.state.player.x - 720, w.state.player.y - 608) > 12.0, "Simm is past 12 px when it ends")
	var tree := event_world({})
	tree.resources = [{"id": 1, "type": "wood", "x": 727.265955939889, "y": 608.2935526371002, "alive": true, "removed": false, "inCave": false}]
	check(Region.hud_prompt(tree) == Policy.PROMPT.et.target % "Raiu puud", "with the tree the browser route found 6 px away, its A line wins over the rod line")
	step(tree, 1, pad([2]))
	check(tree.fishing != null and Region.hud_prompt(tree) == Policy.PROMPT.et.fishing, "X still casts, and the cast line wins over the tree")
	Combat.damage_player(tree)
	check(tree.fishing != null and tree.state.health == 4, "a hit does not end the cast (the route: a wolf took three hearts during one)")
	var w2 := event_world({"startTool": "axe"})
	check(Region.hud_prompt(w2) == jump, "with the axe at the shore the HUD line is the jump line")
	w2.state.player.x = 992.0
	w2.state.player.y = 992.0
	Combat.select_tool(w2, 5)
	check(Region.hud_prompt(w2) == jump, "with the rod at camp, no water within 70 px: the jump line")
	step(w2, 1, pad([2]))
	check(w2.fishing == null and last_toast(w2) == Region.MSG_NO_SHORE, "and X says Kalap\u00fc\u00fcgiks mine veekogu kaldale.")
	var full := event_world({"inventory": events.full_bag})
	step(full, 1, pad([2]))
	while full.fishing != null:
		step(full, 1, pad())
	check(full.state.inventory.fish == 0 and full.state.drops.size() == 1 and full.state.drops[0].id == "fish"
		and full.state.drops[0].x == 720.0 and near(full.state.drops[0].expires, full.state.worldAge + 600.0),
		"a full bag: the fish drops at Simm's feet for 600 s of world time")
	check(not toasts_of(full).has(Region.MSG_CATCH) and toasts_of(full).has(Combat.MSG_BAG_FULL % "Kala") and full.state.xp == 8,
		"with the bag-full toast, no catch toast, and the 8 XP anyway")
	var boat := event_world({})
	boat.state.player = {"x": 5300.0, "y": 2096.0, "face": 1, "walk": 0}
	boat.state.boatId = "boat:165:65"
	boat.state.buildings.append({"type": "boat", "x": 165, "y": 65})
	step(boat, 1, pad([2]))
	check(boat.fishing != null and boat.fishing.x == 5320.0, "from the boat at sea the float lands 20 px east, on the sea")
	step(boat, 185, pad())
	check(boat.state.inventory.fish == 1, "and the catch comes as on land")
	return true


## Inputs in one pad read, tool changes, menus and a defeat.
func test_fishing_same_read_and_interruptions() -> bool:
	var w := event_world({})
	step(w, 1, pad([2, 3]))
	check(w.paused and w.menu_kind == "build" and w.fishing == null and last_toast(w) == Region.MSG_CAST,
		"X and Y in one read: 0.6 casts (the toast shows), then the build menu clears the cast")
	w.log.clear()
	step(w, 1, pad([1]))
	step(w, 200, pad())
	check(w.state.inventory.fish == 0, "after closing the menu no fish comes")
	step(w, 1, pad([2]))
	check(w.fishing != null, "cast again")
	step(w, 1, pad())
	w.log.clear()
	step(w, 1, pad([2, 9]))
	check(w.paused and w.menu_kind == "pause" and w.fishing == null and last_toast(w) == Region.MSG_ROD_AWAY,
		"X and Menu in one read while fishing: the rod goes away first, as in 0.6")
	step(w, 1, pad([1]))
	step(w, 1, pad())
	var c := event_world({})
	c.state.player.x = 948.0
	c.state.player.y = 864.0
	check(Region.get_target(c).get("kind", "") == "npc", "Leina 20 px west is the A target")
	step(c, 1, pad([0, 2]))
	check(c.paused and c.menu_kind == "npc" and c.fishing == null and not toasts_of(c).has(Region.MSG_CAST) and not toasts_of(c).has(Region.MSG_NO_SHORE),
		"A on Leina and X in one read: the dialog opens first and paused stops the rod, as in 0.6")
	var k := event_world({})
	step(k, 1, pad([2]))
	step(k, 1, pad([5]))
	check(k.fishing != null and Combat.tool_id(k) == "hand", "RB changes the tool to the hand and keeps the cast (cycleTool, game.js:342)")
	step(k, 30, pad())
	step(k, 1, pad([2]))
	check(k.fishing != null, "X with the hand swings and the cast stays")
	var more := 0
	while k.fishing != null and more < 400:
		step(k, 1, pad())
		more += 1
	check(k.state.inventory.fish == 1 and toasts_of(k).has(Region.MSG_CATCH), "the fish comes with the hand in use")
	var d := event_world({})
	step(d, 1, pad([2]))
	Region.key_down(d, "Digit2")
	check(d.fishing == null and Combat.tool_id(d) == "axe" and last_toast(d) == Region.MSG_CAST, "key 2 ends the cast without a toast (selectTool, game.js:341)")
	var e := event_world({})
	Region.key_down(e, "Space")
	check(e.fishing != null, "Space casts")
	Region.key_down(e, "Space", true)
	check(e.fishing != null, "a held Space repeating does not put it away")
	Region.key_up(e, "Space")
	Region.key_down(e, "Escape")
	check(e.paused and e.fishing == null, "Esc opens the pause menu and ends the cast")
	check(Region.hud_prompt(e) == "", "the prompt line is hidden while paused (game.js:483)")
	var f := event_world({})
	step(f, 1, pad([2]))
	Combat.begin_death(f)
	check(f.fishing == null, "a defeat ends the cast (beginDeath, game.js:471)")
	check(Region.hud_prompt(f) == "", "and the prompt line is hidden while defeated (game.js:483)")
	step(f, 400, pad())
	check(f.state.inventory.fish == 0, "and no fish comes")
	var g := event_world({})
	step(g, 1, pad([2]))
	Combat.save(g)
	Region.reload_world(g)
	check(g.fishing == null, "a reload ends the cast: fishing is a page variable (game.js:48), not saved")
	return true


## The fishing route played in browser 0.6 by synthetic pad (fixtures/events_route.json),
## replayed by pad from the recorded positions: the toasts, the HUD line, the bag and the
## XP after each step. Walks are not replayed; Simm is put where 0.6 stopped.
func test_events_route_by_pad() -> bool:
	var cases: Array = eroute.cases
	check(cases.size() == 22 and eroute.page_errors.is_empty(), "the route file: 22 steps, no page errors")
	# Part A: the module finds the cave from the last spot 0.6 had not yet found it at.
	var last_out := {}
	for smp in eroute.discovery_samples:
		if smp.found:
			break
		last_out = smp
	check(not last_out.is_empty() and float(last_out.d) < 160.0, "0.6 walked to %.1f px before its next world second found the cave" % float(last_out.d))
	var a := real_world({"player": [last_out.x, last_out.y]})
	a.state.caveDiscovered = false
	a.log.clear()
	step(a, 61, pad())
	check(a.state.caveDiscovered and toasts(a) == [Combat.MSG_CAVE_FOUND], "the module finds it there within one world second, with the 0.6 toast")
	# Part B: the quiet shore at (465, 880) with the rod just made.
	var w := real_world({"player": [cases[6].x, cases[6].y], "tool": "rod", "tools": ["hand", "axe", "rod"]})
	var st: Dictionary = w.state
	for k in st.inventory:
		st.inventory[k] = 0
	st.xp = int(cases[6].xp)
	w.resources = []
	check(Region.hud_prompt(w) == cases[6].prompt, "on the quiet shore with the rod: '%s'" % cases[6].prompt)
	w.log.clear()
	press(w, 2)
	check(toasts(w) == [cases[7].toast] and Region.hud_prompt(w) == cases[7].prompt, "X casts: the 0.6 toast and the waiting line")
	step(w, 210, pad())
	check(st.inventory.fish == 1 and st.xp == int(cases[8].xp) and last_toast(w) == cases[8].toast and Region.hud_prompt(w) == cases[8].prompt,
		"3.5 s keeping still: one fish, %d XP, the catch toast, the rod line again" % int(cases[8].xp))
	press(w, 2)
	check(w.fishing != null and last_toast(w) == cases[9].toast, "X: a new cast")
	press(w, 2)
	check(w.fishing == null and last_toast(w) == cases[10].toast and Region.hud_prompt(w) == cases[10].prompt, "X again puts the rod away")
	press(w, 2)
	step(w, 24, pad([], [0.0, 1.0, 0.0, 0.0]))
	check(w.fishing == null and last_toast(w) == cases[11].toast and near(st.player.y, float(cases[11].y), 4.0),
		"a cast, then 0.4 s of stick south: the cast ends, Simm at y %.1f (0.6 %d)" % [st.player.y, int(cases[11].y)])
	step(w, 1, pad())
	st.player.x = float(cases[12].x)
	st.player.y = float(cases[12].y)
	press(w, 2)
	press(w, 5)
	check(w.fishing != null and Combat.tool_id(w) == cases[12].tool and Region.hud_prompt(w) == cases[12].prompt,
		"back on the shore, X, then RB to the hand: the cast stays")
	step(w, 210, pad())
	check(st.inventory.fish == 2 and st.xp == int(cases[13].xp) and last_toast(w) == cases[13].toast and Region.hud_prompt(w) == cases[13].prompt,
		"3.5 s with the hand in use: the second fish, and the jump line")
	press(w, 5)
	press(w, 5)
	press(w, 2)
	press(w, 9)
	check(Combat.tool_id(w) == cases[14].tool and w.paused and w.menu_kind == "pause" and w.fishing == null and last_toast(w) == cases[14].toast,
		"RB back to the rod, X, then Menu: the pause menu ends the cast")
	press(w, 1)
	step(w, 210, pad())
	check(not w.paused and st.inventory.fish == 2 and Region.hud_prompt(w) == cases[15].prompt, "B closes the menu; 3.5 s later still two fish")
	st.player.x = float(cases[16].x)
	st.player.y = float(cases[16].y)
	w.log.clear()
	press(w, 2)
	check(toasts(w) == [cases[16].toast] and Region.hud_prompt(w) == cases[16].prompt, "at camp, away from water, X: '%s'" % cases[16].toast)
	# Part C: the part B save loaded; the east shore with its tree and a wolf's bites.
	Combat.save(w)
	Region.reload_world(w)
	var c: Dictionary = w.state
	check(c.tools.has("rod") and c.inventory.fish == 2 and Combat.tool_id(w) == cases[17].tool, "after loading: the rod and two fish kept, the hand in use")
	Combat.select_tool(w, 5)
	c.player.x = float(cases[18].x)
	c.player.y = float(cases[18].y)
	w.resources = [{"id": 1, "type": "wood", "x": 727.265955939889, "y": 608.2935526371002, "alive": true, "removed": false, "inCave": false}]
	c.health = 3
	check(Region.hud_prompt(w) == cases[18].prompt, "at the east shore the tree's line: '%s'" % cases[18].prompt)
	press(w, 2)
	check(w.fishing != null and last_toast(w) == cases[19].toast and Region.hud_prompt(w) == cases[19].prompt, "X casts beside the tree")
	Combat.damage_player(w)
	step(w, 125, pad())
	Combat.damage_player(w)
	check(w.fishing != null and c.health == 1, "two bites while waiting: health 3 to 1, the cast stays")
	step(w, 60, pad())
	check(c.inventory.fish == 3 and c.xp == int(cases[21].xp) and last_toast(w) == cases[21].toast and Region.hud_prompt(w) == cases[21].prompt,
		"the third fish at one heart, and the tree's line again")
	return true


# ------------------------------------------- fifth slice: heights and areas

## A world on the 0.6 terrain with Simm at (x, y), outside, no jump.
func area_world(x: float, y: float) -> Dictionary:
	var w := real_world({"player": [x, y]})
	w.state.inCave = false
	w.state.interior = null
	w.state.boatId = null
	w.state.jump = 0.0
	w.state.erase("jumpOrigin")
	return w


## browser_areas.json part 1 and 2: the area name over the map (every third
## tile) and in the boat, the cave, the home floors and a ring of walls, in
## Estonian and English (game.js:480).
func test_areas_match_browser() -> bool:
	var grid: Array = areas.area_grid
	check(grid.size() == 3072, "the golden grid has 3,072 points")
	var w := area_world(992, 928)
	var bad := 0
	var first := ""
	for r in grid:
		w.state.player.x = float(r[0])
		w.state.player.y = float(r[1])
		var got := Region.area_name(w)
		var ok: bool = got == r[4] and w.terrain.biome_at(r[0], r[1]) == r[2] and w.terrain.height_at(r[0], r[1]) == int(r[3])
		if not ok:
			bad += 1
			if first == "":
				first = "%s: %s against %s" % [str(r), got, r[4]]
		w.terrain.sheltered = false
	check(bad == 0, "area name, biome and height at all 3,072 grid points as 0.6 (first difference: %s)" % first)
	var states: Array = areas.area_states
	check(states.size() == 28, "28 recorded states")
	for c in states:
		var v := area_world(float(c.x), float(c.y))
		if c.boat:
			v.state.boatId = "b1"
		v.state.inCave = bool(c.in_cave)
		v.state.interior = null if c.interior == null else c.interior.duplicate(true)
		v.terrain.sheltered = bool(c.sheltered) and c.interior == null and not c.in_cave
		check(Region.area_name(v, c.lang) == c.area, "%s, %s: %s" % [c.lang, c.label, c.area])
	return true


## browser_areas.json part 3: step() from 1,076 recorded start points on the
## edges where the height changes, in the snow, the desert, the volcano and
## the forest hills, each to eight neighbours 6 px away: walking, jumping from
## here, a jump that took off one level lower, no stored take-off level, and
## Leap 1 and 2. In the cave and in a room no height is asked; the cave
## start steps north onto a higher tile.
func test_steps_match_browser() -> bool:
	var steps: Array = areas.steps
	check(steps.size() == 1076, "1,076 recorded starts")
	var answers := 0
	var bad := 0
	var hint_bad := 0
	var first := ""
	for c in steps:
		var w := area_world(float(c.x), float(c.y))
		w.elapsed = 10.0
		w.cliff_hint_until = 0.0
		w.state.jump = float(c.jump)
		if c.jump_origin != null:
			w.state.jumpOrigin = int(c.jump_origin)
		w.state.skills.leap = int(c.leap)
		if c.variant == "in the cave":
			w.state.inCave = true
		elif c.variant == "in a room":
			w.state.interior = {"id": "h", "level": 0}
		if not Combat.is_outside(w):
			var all_ok := true
			var same := true
			var higher := false
			for a in c.answers:
				var nx: float = float(c.x) + float(a[0])
				var ny: float = float(c.y) + float(a[1])
				all_ok = all_ok and int(a[3]) == 1
				same = same and Combat._step_ok(w, nx, ny) == (int(a[3]) == 1) and w.terrain.height_at(nx, ny) == int(a[2])
				higher = higher or int(a[2]) > int(c.h)
			check(all_ok and c.hint_until == 0, "%s: 0.6 asks no height, every step is allowed" % c.variant)
			if c.variant == "in the cave":
				check(higher and same and float(w.cliff_hint_until) == 0.0,
					"in the cave: the module allows the same steps, one onto a higher tile, with no ledge hint")
			else:
				check(not higher and same and float(w.cliff_hint_until) == 0.0,
					"in a room: the module allows the same steps; every room point is height 0 in 0.6")
			continue
		var any_refused := false
		var any_blocked := false
		for a in c.answers:
			var nx: float = float(c.x) + float(a[0])
			var ny: float = float(c.y) + float(a[1])
			answers += 1
			var cs := Combat.can_step(w, nx, ny)
			if cs != (int(a[3]) == 1) or w.terrain.height_at(nx, ny) != int(a[2]):
				bad += 1
				if first == "":
					first = "%s %s (%d, %d)" % [c.variant, str([c.x, c.y]), int(a[0]), int(a[1])]
			if int(a[3]) == 0:
				any_refused = true
			if Combat.blocked(w, nx, ny):
				any_blocked = true
			Combat._step_ok(w, nx, ny)
		if not any_blocked:
			var want := 11.2 if any_refused else 0.0
			if absf(float(w.cliff_hint_until) - want) > 1e-9 or absf(float(c.hint_until) - want) > 1e-9:
				hint_bad += 1
	check(bad == 0, "can_step equals 0.6 step() at all %d answers (first difference: %s)" % [answers, first])
	check(hint_bad == 0, "a refused step starts the 1.2 s ledge hint as 0.6 does, and an allowed one does not")
	return true


## areas_route.json: each walk of the browser route replayed by pad on the
## 0.6 terrain from the recorded start, with the stick held the same way and A
## pressed on the first frame where the browser pressed it. The resources the
## browser had within 70 px are placed; creatures are not. A walk that stopped
## in 0.6 must stop here within 2.5 px on the same axis, at the same height,
## with the same HUD line and area name and the same jump count. A walk that
## ran out of time runs here until it passes the browser's end point, and must
## see the same heights and area names in the same order, each name change
## between the two 50 ms samples where 0.6 saw it.
func test_areas_route_by_pad() -> bool:
	check(aroute.page_errors.is_empty(), "the route file: no page errors")
	var n := 0
	for wk in aroute.walks:
		if not wk.has("stick"):
			continue
		n += 1
		var s0: Dictionary = wk.start
		var e: Dictionary = wk.end
		var w := area_world(float(s0.x), float(s0.y))
		w.state.jump = float(s0.jump)
		if s0.jump_origin != null:
			w.state.jumpOrigin = int(s0.jump_origin)
		w.state.jumps = int(s0.jumps)
		w.resources = []
		var ids := {}
		for r in s0.resources_near + e.resources_near:
			if not ids.has(str(r.id)):
				ids[str(r.id)] = true
				w.resources.append({"id": r.id, "type": r.type, "x": float(r.x), "y": float(r.y), "hp": r.hp, "alive": true, "removed": false})
		var axis := 0 if absf(float(wk.stick[0])) > 0.0 else 1
		var sign := signf(float(wk.stick[axis]))
		var axes := [float(wk.stick[0]), float(wk.stick[1]), 0.0, 0.0]
		var p: Dictionary = w.state.player
		var areas_seen := [{"at": float(s0.x if axis == 0 else s0.y), "area": Region.area_name(w)}]
		var heights := [w.terrain.height_at(p.x, p.y)]
		var still := 0
		var stopped := false
		var last := Vector2(p.x, p.y)
		var target_end: float = float(e.x if axis == 0 else e.y)
		w.log.clear()
		for i in 1200:
			step(w, 1, pad([0] if (wk.a_pressed and i == 0) else [], axes))
			var at: float = float(p.x if axis == 0 else p.y)
			var a := Region.area_name(w)
			if a != areas_seen[areas_seen.size() - 1].area:
				areas_seen.append({"at": at, "area": a})
			var h: int = w.terrain.height_at(p.x, p.y)
			if h != heights[heights.size() - 1]:
				heights.append(h)
			still = still + 1 if Vector2(p.x, p.y).distance_to(last) < 0.01 else 0
			last = Vector2(p.x, p.y)
			if still >= 18:
				stopped = true
				break
			if not wk.stopped and (at - target_end) * sign >= 0.0:
				break
		var at_end: float = float(p.x if axis == 0 else p.y)
		var label := "%s %s" % [wk.part, wk.label]
		var want_h: Array = []
		for h in wk.heights_seen:
			want_h.append(int(h))
		var want_areas: Array = []
		for c in wk.area_changes:
			want_areas.append(c.area)
		var got_areas: Array = []
		var change_ok := true
		for j in areas_seen.size():
			got_areas.append(areas_seen[j].area)
			if j > 0 and j < wk.area_changes.size():
				# 0.6 was sampled every 50 ms: the change lies between the sample
				# before it and the sample that saw it.
				var c: Dictionary = wk.area_changes[j]
				var seen_at: float = float(c.x if axis == 0 else c.y)
				var before: float = float(s0.x if axis == 0 else s0.y)
				for tp in wk.trail_every_50ms:
					var v: float = float(tp[axis])
					if (v - seen_at) * sign >= -0.05:
						break
					before = v
				var got: float = areas_seen[j].at
				change_ok = change_ok and (got - before) * sign >= -0.05 and (seen_at - got) * sign >= -0.05
		if wk.stopped:
			var pr := " ".join(Region.hud_prompt(w).split(" ", false))
			var want_pr := " ".join(str(e.prompt).split(" ", false))
			check(stopped and absf(at_end - target_end) <= 2.5 and heights[heights.size() - 1] == int(e.h) and pr == want_pr
				and Region.area_name(w) == e.area and int(w.state.get("jumps", 0)) == int(e.jumps),
				"%s: stops at %.1f (0.6: %.1f), height %d, \"%s\", %s, %d jumps" % [label, at_end, target_end, int(e.h), want_pr, e.area, int(e.jumps)])
		else:
			check(not stopped and heights == want_h and got_areas == want_areas and change_ok and int(w.state.get("jumps", 0)) == int(e.jumps),
				"%s: heights %s, areas %s, each change where 0.6 saw it, %d jumps" % [label, str(want_h), str(want_areas), int(e.jumps)])
		if wk.stopped:
			check(heights == want_h and got_areas == want_areas and change_ok, "%s: heights %s and areas %s on the way" % [label, str(want_h), str(want_areas)])
		if wk.a_pressed and e.toast != null and e.toast != s0.toast and e.toast == "Vali kirves.":
			# The toast comes from gathering (GAME-005B); here A reaches the resource and does not jump.
			check(w.log.has("other_module:resource") and not w.log.has("jump:run") and int(w.state.get("jumps", 0)) == int(s0.jumps),
				"%s: A went to the tree (0.6 toast \"Vali kirves.\"), no jump" % label)
	check(n == 16, "16 walks replayed")
	return true


## browser_areas.json part 4: jump() at height 0, on a snow slope, while a
## jump runs, in the boat and right after one ended.
func test_jumps_match_browser() -> bool:
	var jumps: Array = areas.jumps
	check(jumps.size() == 5, "five recorded presses")
	for c in jumps:
		var w := area_world(float(c.x), float(c.y))
		if c.boat:
			w.state.boatId = "b1"
		w.state.jump = float(c.before.jump)
		if c.before.jump_origin != null:
			w.state.jumpOrigin = int(c.before.jump_origin)
		w.state.jumps = int(c.before.jumps)
		w.log.clear()
		Combat.jump(w)
		var origin = w.state.get("jumpOrigin", null)
		var sounds: Array = []
		for e in w.log:
			if str(e).begins_with("sound:"):
				sounds.append(str(e).substr(6))
		var want_sounds: Array = []
		for e in c.log:
			want_sounds.append(e[1])
		check(absf(float(w.state.jump) - float(c.after.jump)) < 1e-9 and (origin == null) == (c.after.jump_origin == null)
			and (origin == null or int(origin) == int(c.after.jump_origin)) and int(w.state.jumps) == int(c.after.jumps)
			and sounds == want_sounds, "%s: jump %s, take-off %s, jumps %d, sounds %s" % [c.label, str(c.after.jump),
			str(c.after.jump_origin), int(c.after.jumps), str(want_sounds)])
	return true


## Walking from the H preset's start towards the hidden cave.
## The HUD line and the tracker as 0.6 writes them (game.js:215, :587).
func hud_lines(w: Dictionary) -> Array:
	var q := Region.tracked_quest(w.state, w.names)
	return [Region.hud_objective(w.state), q.title + " \u00b7 " + q.text]


## The journal rows as 0.6 draws them (game.js:289): the eight steps, then the six NPCs.
## An NPC row never gets the "complete" class, even with its tick (finding 36).
func journal_rows(st: Dictionary) -> Array:
	var rows := []
	var steps := Region.quest_steps(st)
	var active := -1
	for i in steps.size():
		if not steps[i].done:
			active = i
			break
	for i in steps.size():
		rows.append({"mark": "\u2713" if steps[i].done else "%02d" % (i + 1), "title": steps[i].title, "complete": steps[i].done, "active": i == active})
	for n in Region.NPCS:
		rows.append({"mark": "\u2713" if st.npcQuests.get(n.id, false) else "!", "title": n.name, "complete": false, "active": false})
	return rows


func same_rows(rows: Array, recorded: Array) -> bool:
	if rows.size() != recorded.size():
		return false
	for i in rows.size():
		for k in ["mark", "title", "complete", "active"]:
			if not same_value(rows[i][k], recorded[i][k]):
				return false
	return true


## What 0.6 shows in the NPC dialog (game.js:605), as the route read it.
func dialog_matches(w: Dictionary, rec: Dictionary) -> bool:
	var d := Region.npc_dialog(w.state, w.npc_open, w.names)
	var goods := []
	for g in d.goods:
		goods.append("%s %d/%d" % [g.name, g.have, g.need])
	var reward := []
	for r in d.reward:
		reward.append("%s \u00d7%d" % [r.name, r.amount])
	var lines := [" ".join(goods), ("TASU: " + " ".join(reward)) if not reward.is_empty() else ""]
	return d.headline == rec.headline and d.text == rec.text and d.button_label == rec.button and d.button_enabled == not rec.button_disabled \
		and lines == rec.goods and w.close_focused == (rec.active_element == "closeModal")


func tile_of(build_info: String) -> Vector2i:
	var i := build_info.find("Ruut: ")
	var parts := build_info.substr(i + 6).split(" ", false)
	return Vector2i(int(parts[0].trim_suffix(",")), int(parts[1]))


func test_endgame_route_by_pad() -> bool:
	var cases: Array = groute.cases
	check(cases.size() == 15 and groute.page_errors.is_empty(), "the route file: 15 steps, no page errors")
	# Part A: a new game at camp.
	var a := real_world({"player": [cases[0].x, cases[0].y], "tools": ["hand", "axe"]})
	a.state.gathered.wood = 0
	a.state.meteorArrived = false
	check(hud_lines(a) == [cases[0].hud, cases[0].tracker], "a new game: the HUD line and the tracker are 0.6's ('%s')" % cases[0].hud)
	check(same_rows(journal_rows(a.state), cases[1].journal), "the journal at the start: steps 01 to 08, step 1 active, six NPC rows marked !")
	# Part B: the prepared late game, as listed in the route file.
	var w := real_world({"player": [cases[3].x, cases[3].y], "tools": ["hand", "axe", "pickaxe", "torch"],
		"npcQuests": ["miner", "trader", "karjon", "anyo", "diego"],
		"inventory": {"carrot": 3, "wood": 10, "star": 4, "crystal": 2, "iron": 2, "copper": 2}})
	var st: Dictionary = w.state
	st.crystalFound = true
	st.alienFriend = true
	st.shelterFound = true
	st.nightsSurvived = 3
	check(st.alien == null, "the prepared save has Nups as a friend without a position, as the browser's did")
	Combat.save(w)
	Region.reload_world(w)
	st = w.state
	check(st.alien is Dictionary and st.alien.x == st.player.x + 35 and st.alien.y == st.player.y + 25, "loading it puts Nups next to Simm, as game.js:122 does")
	check(hud_lines(w) == [cases[2].hud, cases[2].tracker], "prepared: the HUD names step 8, the tracker names Leina with 3 of 3 carrots")
	w.aim = {"x": 0.0, "y": -1.0}
	check(Region.hud_prompt(w) == cases[3].prompt, "36 px south of Leina: '%s'" % cases[3].prompt)
	w.log.clear()
	settle(w)
	press(w, 0)
	check(w.menu_kind == "npc" and w.npc_open.id == "ranger" and dialog_matches(w, cases[4].npc) and w.menu_buttons == ["quest"],
		"A opens Leina's dialog: her line, the task, 'Porgand 3/3', the reward, the give button in focus")
	press(w, 0)
	check(st.npcQuests.get("ranger", false) and st.level == int(cases[5].level) and st.xp == int(cases[5].xp) and toasts(w).is_empty() and cases[5].toasts_written.is_empty(),
		"A hands in: 35 XP takes Simm to level 2 with 0 XP left, and neither 0.6 nor the module writes a toast")
	check(same_value(nonzero(st.inventory), cases[5].inventory), "the bag after the hand-in is 0.6's: %s" % str(nonzero(st.inventory)))
	check(w.menu_kind == "npc" and dialog_matches(w, cases[5].npc), "the dialog redraws as done, the disabled button, Close in focus")
	press(w, 1)
	check(not w.paused and hud_lines(w) == [cases[6].hud, cases[6].tracker], "B: the tracker moves from Leina to step 8, the HUD line stays")
	# The beacon through the placement rules, on the three tiles the pad cursor visited in 0.6.
	var placed_id: String = cases[10].beacons[0].id
	st.worldAge = float(placed_id.substr(1).split(":")[0])
	for i in [8, 9, 10]:
		var t := tile_of(str(cases[i].build_info))
		w.log.clear()
		var ok := Region.place_build(w, Region.BEACON_RECIPE, t.x, t.y)
		check(ok == (i == 10) and toasts(w) == cases[i].toasts_written, "tile (%d, %d): %s" % [t.x, t.y, "placed, both toasts" if i == 10 else "'%s'" % cases[i].toast])
	var beacon := {}
	for b in st.buildings:
		if b.type == "beacon":
			beacon = b
	check(beacon.get("id", "") == placed_id and int(beacon.get("paidWood", -1)) == int(cases[10].beacons[0].paidWood), "the beacon's id is 0.6's own: %s" % placed_id)
	check(st.beaconBuilt and st.xp == int(cases[10].xp) and same_value(nonzero(st.inventory), cases[10].inventory), "beaconBuilt, 5 XP, the cost paid")
	check(w.log.find("sound:crystal") >= 0 and w.log.find("sound:crystal") < w.log.find("sound:build"), "the crystal sound comes before the build sound")
	check(last_toast(w) == cases[10].toast and cases[10].toast == str(cases[10].toasts_written[1]), "the toast left on screen is the second one, as in 0.6")
	check(hud_lines(w) == [cases[11].hud, cases[11].tracker], "after the beacon: '%s' on the HUD and the tracker's last line" % cases[11].hud)
	check(same_rows(journal_rows(st), cases[12].journal), "the journal: eight ticked steps, none active; six ticked NPC rows without the complete class")
	w.log.clear()
	settle(w)
	press(w, 0)
	check(w.menu_kind == "npc" and dialog_matches(w, cases[13].npc) and toasts(w).is_empty(), "A at Leina again: the thanks, 'HEAD SEIKLEMIST!', nothing to give")
	press(w, 1)
	# Part C: the reload.
	Combat.save(w)
	Region.reload_world(w)
	st = w.state
	var back := 0
	for b in st.buildings:
		if b.type == "beacon" and b.id == placed_id:
			back += 1
	check(back == 1 and st.beaconBuilt and st.npcQuests.size() == 6 and hud_lines(w) == [cases[14].hud, cases[14].tracker],
		"after a reload: the beacon, the flag, six done requests and the same two lines")
	# Not on the route, from the 0.6 source: a lake tile refuses the beacon (game.js:441),
	# and a berry bush on the beacon's tile is taken and regrows 360 s later (game.js:453).
	var lake := real_world({"player": [720, 608], "inventory": Region.BEACON_RECIPE.cost})
	lake.resources = []
	var wet := Vector2i(-1, -1)
	for gx in range(16, 23):
		for gy in range(16, 22):
			var cx := (gx + 0.5) * 32
			var cy := (gy + 0.5) * 32
			if wet.x < 0 and lake.terrain.water(cx, cy) and Combat.hypot(cx - 720, cy - 608) < Region.BUILD_REACH:
				wet = Vector2i(gx, gy)
	check(wet.x >= 0 and Region.build_placement(lake, Region.BEACON_RECIPE, wet.x, wet.y).reason == Region.MSG_WATER,
		"the beacon on lake tile (%d, %d): '%s'" % [wet.x, wet.y, Region.MSG_WATER])
	lake.resources = [{"id": 99001, "type": "berries", "x": 730.0, "y": 624.0, "alive": true}]
	lake.state.worldAge = 40.5
	check(Region.place_build(lake, Region.BEACON_RECIPE, 22, 19) and not lake.resources[0].alive and lake.state.regrowth.get("99001", 0.0) == 400.5,
		"the beacon on Simm's own tile takes the berry bush 10 px away; it regrows at world second 400.5")
	return true


func test_cave_discovery_by_play() -> bool:
	var w := real_world({"player": [2080, 1200], "tool": "hand"})
	w.state.caveDiscovered = false
	w.log.clear()
	var found_at := -1
	var dist_at := 0.0
	var last_second := 0
	for i in 600:
		var p: Dictionary = w.state.player
		var dd := Combat.hypot(Region.CAVE.x - p.x, Region.CAVE.y - p.y)
		var axes := [0.0, 0.0, 0.0, 0.0] if dd < 60 else [(Region.CAVE.x - p.x) / dd, (Region.CAVE.y - p.y) / dd, 0.0, 0.0]
		var before: bool = w.state.caveDiscovered
		step(w, 1, pad([], axes))
		if not before and w.state.caveDiscovered:
			found_at = i
			dist_at = Combat.hypot(Region.CAVE.x - w.state.player.x, Region.CAVE.y - w.state.player.y)
	var found := toasts_of(w).filter(func(x): return x == Combat.MSG_CAVE_FOUND)
	check(found.size() == 1, "one Leidsid peidetud koopa! on the way, not one per second")
	check(found_at >= 0 and dist_at < 160.0, "found within 160 px (%.2f px, frame %d)" % [dist_at, found_at])
	check(dist_at < 100.0, "the check runs once a second, so Simm walked to %.1f px before it found the cave" % dist_at)
	var at: int = w.log.find("notify:" + Combat.MSG_CAVE_FOUND)
	check(at >= 0 and w.log[at + 1] == "save", "and saved")
	var s := real_world({"player": [2080 + 160.5, 928], "tool": "hand"})
	s.state.caveDiscovered = false
	step(s, 180, pad())
	check(not s.state.caveDiscovered, "standing 160.5 px east for 3 s does not find it")
	var m := Worlds.preset(8)
	m.state.caveDiscovered = false
	m.test_now = 0.0
	m.log.clear()
	press(m, 0)
	check(m.state.inCave and m.state.caveDiscovered, "A at the mouth before the first whole second: entering sets it (game.js:389)")
	step(m, 180, pad())
	check(not toasts_of(m).has(Combat.MSG_CAVE_FOUND), "with no toast, inside or after")
	return true


## The demo's G and H keys.
func test_scene_event_presets() -> bool:
	var s := _scene()
	tap_key(s, KEY_G)
	check(s.preset == 9 and s.w.terrain is RealTerrain and Combat.tool_id(s.w) == "rod", "G loads the camp lake shore with the rod in hand")
	tap_button(s, JOY_BUTTON_X)
	check(s.w.fishing != null and s.toast == Region.MSG_CAST, "pad X casts and the demo shows the toast")
	for i in 185:
		s.tick(1.0 / 60.0)
	check(s.w.state.inventory.fish == 1 and s.toast == Region.MSG_CATCH, "3 s later the fish is in the bag")
	tap_key(s, KEY_H)
	check(s.preset == 10 and not s.w.state.caveDiscovered, "H loads the start south of the cave, not yet found")
	check(scene_walk(s, 2080, 1000, 6.0), "the left stick walks north")
	for i in 60:
		s.tick(1.0 / 60.0)
	check(s.w.state.caveDiscovered and s.toast == Combat.MSG_CAVE_FOUND, "and the cave is found with the toast")
	s.queue_free()
	return true


# ------------------------------------------------ sixth slice: A targets

## A 0.6 terrain world with no resources, no NPC records changed and the
## pickaxe in hand, as browser_targets.mjs sets up its runs.
func target_world(x: float, y: float) -> Dictionary:
	var w := real_world({"player": [x, y], "resources": []})
	w.state.inCave = false
	w.state.caveKind = null
	w.state.interior = null
	w.state.boatId = null
	w.state.drops = []
	w.state.erase("dungeonChests")
	w.tool = Combat.TOOLS.find("pickaxe")
	w.target_lock = null
	w.log.clear()
	return w


## Ids name positions; JavaScript writes 772 where Godot writes 772.0.
func target_view(t: Dictionary) -> Dictionary:
	if t.is_empty():
		return {}
	var id: String = str(t.id).replace(".0:", ":")
	if id.ends_with(".0"):
		id = id.left(id.length() - 2)
	return {"kind": t.kind, "id": id, "x": t.x, "y": t.y}


## browser_targets.json was made from the same 0.6 files as the other goldens.
func test_targets_golden_present() -> bool:
	check(not targets.is_empty(), "browser_targets.json loads")
	var src: Dictionary = targets.get("source", {})
	check(src.get("game_js_sha256", "") == golden.source_sha256["src/game.js"], "same game.js as browser_region.json")
	check(src.get("model_js_sha256", "") == golden.source_sha256["src/model.js"], "same model.js")
	check(targets.chest_runs.size() == 11 and targets.target_runs.size() == 12 and targets.garden_labels.size() == 75
		and targets.rooms.size() == 4 and targets.placements.size() == 6, "11 chest runs, 12 target runs, 75 labels, 4 rooms, 6 placement sets")
	return true


## browser_targets.json part 1: the cave chests are made on entering a cave,
## one pair per cave kind, and kept when Simm leaves and comes back
## (game.js:812, :389, :366).
func test_cave_chests_match_browser() -> bool:
	var runs: Array = targets.chest_runs
	var w := target_world(992, 928)
	var st: Dictionary = w.state
	var n := [0]
	var at := func(x: float, y: float) -> void:
		st.player.x = x
		st.player.y = y
	var compare := func(label: String) -> void:
		var r: Dictionary = runs[n[0]]
		check(r.label == label, "run %d is %s" % [n[0], label])
		check(bool(st.inCave) == bool(r.in_cave) and st.get("caveKind", null) == r.cave_kind, "%s: in the cave %s, kind %s" % [label, str(r.in_cave), str(r.cave_kind)])
		check(near(st.player.x, r.player[0]) and near(st.player.y, r.player[1]), "%s: Simm at %s" % [label, str(r.player)])
		check(same_value(st.get("dungeonChests", null), r.chests), "%s: the chests are %s" % [label, JSON.stringify(r.chests)])
		var notes := []
		for e in r.log:
			if e[0] == "notify":
				notes.append("notify:" + e[1])
		var got := []
		for e in w.log:
			if e.begins_with("notify:"):
				got.append(e)
		check(got == notes, "%s: toasts %s" % [label, str(notes)])
		w.log.clear()
		n[0] += 1
	compare.call("fresh save, outside")
	at.call(Region.CAVE.x, Region.CAVE.y + 30)
	Region.interact(w)
	compare.call("A at the hidden cave")
	at.call(Region.DUNGEON_SPAWN.x, Region.DUNGEON_SPAWN.y)
	Region.interact(w)
	compare.call("A at the exit")
	at.call(Region.VOLCANO.x, Region.VOLCANO.y + 30)
	Region.interact(w)
	compare.call("A at the volcano")
	at.call(Region.DUNGEON_SPAWN.x, Region.DUNGEON_SPAWN.y)
	Region.interact(w)
	compare.call("A at the exit of the volcano")
	st.dungeonChests.forest[0].items = {"cloth": 2}
	st.dungeonChests.forest[1].items.ironOre = 1
	compare.call("the forest chests emptied in part (the chest menu, GAME-005C, stands in)")
	at.call(Region.CAVE.x, Region.CAVE.y + 30)
	Region.interact(w)
	compare.call("A at the hidden cave again")
	at.call(752, 1616 - 30)
	var t := Region.get_target(w)
	check(t.get("ref", null) != null and is_same(t.ref, st.dungeonChests.forest[0]), "A beside the first chest points at the saved chest record itself")
	w.log.clear()
	Region.interact(w)
	check(w.log == ["other_module:chest"], "and the press goes to the chest menu (GAME-005C): %s" % str(w.log))
	w.log.clear()
	compare.call("A beside the first forest chest")
	at.call(Region.DUNGEON_SPAWN.x, Region.DUNGEON_SPAWN.y)
	Region.interact(w)
	compare.call("A at the exit")
	st.tools = ["hand", "axe", "pickaxe"]
	at.call(Region.CAVE.x, Region.CAVE.y + 30)
	Region.interact(w)
	compare.call("A at the hidden cave without the torch")
	# An older save: in a cave with no cave kind, the forest pair is made.
	var o := target_world(752, 1616 - 30)
	o.state.inCave = true
	var r: Dictionary = runs[10]
	var ot := Region.get_target(o)
	check(same_value(target_view(ot), {"kind": r.target.kind, "id": r.target.id, "x": r.target.x, "y": r.target.y}), "no cave kind: %s" % str(target_view(ot)))
	check(same_value(o.state.dungeonChests, r.chests), "and only the forest pair is made")
	return true


## browser_targets.json part 2: twelve runs, 56 steps. Each step is the
## target, its distance, both prompts and the lock after the call, from the
## same position, aim and state as in 0.6; a press on a chest, a bed or the
## home door goes to the module that owns that menu.
func test_targets_match_browser() -> bool:
	var runs: Array = targets.target_runs
	var steps := 0
	for run in runs:
		var su: Dictionary = run.setup
		var w := real_world({"player": [992, 928], "resources": su.resources})
		w.state.inCave = bool(su.in_cave)
		w.state.caveKind = su.cave_kind
		w.state.crystalFound = bool(su.crystal_found)
		w.state.interior = null
		w.state.boatId = null
		w.state.erase("dungeonChests")
		w.state.home = su.home.duplicate(true)
		w.state.worldAge = float(su.world_age)
		w.state.drops = su.drops.duplicate(true)
		w.state.buildings = su.buildings.duplicate(true)
		w.state.meteorArrived = false
		w.tool = Combat.TOOLS.find("pickaxe")
		w.aim = {"x": 1.0, "y": 0.0}
		w.target_lock = null
		for sp in run.steps:
			steps += 1
			if sp.has("aim"):
				w.aim = {"x": float(sp.aim[0]), "y": float(sp.aim[1])}
			if sp.has("set"):
				for k in sp.set:
					w.state[k] = sp.set[k]
			w.state.player.x = float(sp.at[0])
			w.state.player.y = float(sp.at[1])
			var where := "%s, at %s" % [run.label, str(sp.at)]
			check(w.terrain.height_at(sp.at[0], sp.at[1]) == int(sp.h), "%s: height %d" % [where, int(sp.h)])
			var t := Region.get_target(w)
			var e = sp.target
			if e == null:
				check(t.is_empty(), "%s: no target (got %s)" % [where, str(target_view(t))])
			else:
				check(same_value(target_view(t), {"kind": e.kind, "id": e.id, "x": e.x, "y": e.y}), "%s: %s %s (got %s)" % [where, e.kind, e.id, str(target_view(t))])
				check(near(t.get("d", -1.0), e.d, 1e-9), "%s: distance %s" % [where, str(e.d)])
				check(t.get("label", "") == e.label_et and t.get("label_en", "") == e.label_en, "%s: prompt %s / %s (got %s)" % [where, e.label_et, e.label_en, t.get("label", "")])
			var lk = sp.lock
			var got_lock = w.target_lock
			check((lk == null and got_lock == null) or (lk != null and got_lock != null and same_value(target_view(got_lock), lk)), "%s: lock %s" % [where, str(lk)])
			if sp.has("press"):
				w.log.clear()
				Region.interact(w)
				var kind: String = e.kind
				check(w.log == ["other_module:" + kind], "%s: A goes to the %s menu's module (%s)" % [where, kind, str(w.log)])
	check(steps == 56, "56 steps replayed")
	return true


## browser_targets.json part 3: gardenDescription for five crops at fifteen
## ages each, in Estonian and English (game.js:580).
func test_garden_labels_match_browser() -> bool:
	var st := {"worldAge": 0.0}
	var bad := 0
	var first := ""
	for r in targets.garden_labels:
		st.worldAge = float(r.world_age)
		var bed := {"type": "garden", "x": 0, "y": 0, "crop": r.crop, "planted": float(r.planted)}
		var et := Region.garden_description(st, bed, "et")
		var en := Region.garden_description(st, bed, "en")
		if et != r.et or en != r.en or not near(Region.crop_progress(st, bed), r.progress, 1e-12):
			bad += 1
			if first == "":
				first = "%s at %s: %s / %s against %s / %s" % [r.crop, str(r.world_age), et, en, r.et, r.en]
	check(bad == 0, "75 bed labels as 0.6 (first difference: %s)" % first)
	return true


## browser_targets.json part 4: blocked() in a room, every 4 px: the room's
## edge and the bed, chest, table and walls of that room and floor; an open
## door, stairs, a lamp and a fire do not block, and furniture of another
## floor or another house does not count (game.js:458, model.js:127-128, :200-209).
func test_room_furniture_matches_browser() -> bool:
	for room in targets.rooms:
		var w := target_world(192, 160)
		w.state.interior = room.interior.duplicate(true)
		w.state.roomItems = room.items.duplicate(true)
		var bad := 0
		var blocked := 0
		var first := ""
		for j in room.rows.size():
			var row: String = room.rows[j]
			for k in row.length():
				var x: float = room.x0 + k * room.step
				var y: float = room.y0 + j * room.step
				var got: bool = w.terrain.blocked(w, x, y, false, false)
				if got:
					blocked += 1
				if got != (row[k] == "1"):
					bad += 1
					if first == "":
						first = "(%d, %d)" % [x, y]
		check(bad == 0, "%s: %d points, %d blocked, as 0.6 (first difference at %s)" % [room.label, room.rows.size() * room.cols, blocked, first])
	return true


## browser_targets.json part 5: the boat and the star beacon on and around a
## finished 5 by 4 house, a house with one roof missing and one with no door,
## and with an empty bag (game.js:428-449, :440).
func test_finished_house_placement_matches_browser() -> bool:
	for p in targets.placements:
		var w := target_world(float(p.player[0]), float(p.player[1]))
		w.state.buildings = p.buildings.duplicate(true)
		for k in p.inventory:
			w.state.inventory[k] = int(p.inventory[k])
		var ids := []
		for h in Region.find_houses(w.state.buildings):
			ids.append(h.id)
		check(ids == p.houses, "%s: houses %s" % [p.label, str(p.houses)])
		var recipe: Dictionary = Region.BOAT_RECIPE if p.build == "boat" else Region.BEACON_RECIPE
		for a in p.answers:
			var r := Region.build_placement(w, recipe, int(a.gx), int(a.gy))
			check(r.valid == a.valid and r.reason == a.reason_et, "%s, tile (%d, %d): %s (got %s)" % [p.label, a.gx, a.gy, a.reason_et if a.reason_et != "" else "valid", r.reason if r.reason != "" else "valid"])
	return true


## A world at one recorded point of targets_route.json: Simm's position, the
## scene, the home, the cave chests and the resources and drops 0.6 had within
## 70 px. Creatures are not placed.
func route_world(pt: Dictionary) -> Dictionary:
	var w := target_world(float(pt.x), float(pt.y))
	var st: Dictionary = w.state
	st.inCave = bool(pt.in_cave)
	st.caveKind = pt.cave_kind
	st.crystalFound = bool(pt.crystal_found)
	st.home = pt.home.duplicate(true)
	if pt.chests != null:
		st.dungeonChests = pt.chests.duplicate(true)
	if pt.interior != null:
		st.interior = {"id": pt.interior.id, "level": int(pt.interior.level), "outside": {"x": 784.0, "y": 1130.0}}
		st.roomItems = pt.room_items.duplicate(true)
	st.meteorArrived = false
	w.resources = []
	for r in pt.resources_near:
		w.resources.append({"id": r.id, "type": r.type, "x": float(r.x), "y": float(r.y), "hp": r.hp, "alive": r.alive,
			"removed": r.removed, "inCave": r.inCave, "caveKind": r.caveKind})
	st.drops = pt.drops_near.duplicate(true)
	w.tool = Combat.TOOLS.find("hand")
	w.input_mode = "pad"
	return w


## targets_route.json: a new game, then a PREPARED save (pickaxe and torch,
## the home bought at level 1) played by synthetic pad in browser 0.6: into
## the forest cave, A at its first chest, out again, A at the home door, and
## inside the stick held north below the bed and below the chest. Each outdoor
## and cave point: the same HUD line and lock from the same position. Each A:
## the same result from the state before it. Each held stick: Simm stops
## within 2.5 px of where 0.6 stopped.
func test_targets_route_by_pad() -> bool:
	check(not troute.is_empty() and troute.page_errors.is_empty(), "the route file loads, no page errors")
	var prompts := 0
	var presses := 0
	var holds := 0
	for pt in troute.points:
		var label: String = pt.label
		if pt.has("hold"):
			holds += 1
			var w := route_world(pt.start)
			var p: Dictionary = w.state.player
			var axes := [float(pt.hold[0]), float(pt.hold[1]), 0.0, 0.0]
			var still := 0
			var last := Vector2(p.x, p.y)
			for i in 600:
				step(w, 1, pad([], axes))
				still = still + 1 if Vector2(p.x, p.y).distance_to(last) < 0.01 else 0
				last = Vector2(p.x, p.y)
				if still >= 18:
					break
			check(still >= 18 and absf(p.x - float(pt.end.x)) <= 2.5 and absf(p.y - float(pt.end.y)) <= 2.5,
				"%s: stops at (%.2f, %.2f), 0.6 at (%.2f, %.2f)" % [label, p.x, p.y, float(pt.end.x), float(pt.end.y)])
			var room := RealTerrain.scene_items(w.state)
			check(RealTerrain.solid_building(room, p.x, p.y - 2.0) and not w.terrain.blocked(w, p.x, p.y, false, false),
				"%s: the furniture is what stops Simm" % label)
			continue
		if pt.has("before"):
			presses += 1
			var w := route_world(pt.before)
			Region.interact(w)
			var st: Dictionary = w.state
			check(bool(st.inCave) == bool(pt.in_cave) and st.get("caveKind", null) == pt.cave_kind, "%s: in the cave %s, kind %s" % [label, str(pt.in_cave), str(pt.cave_kind)])
			if pt.interior == null:
				check(near(st.player.x, pt.x) and near(st.player.y, pt.y), "%s: Simm at (%.1f, %.1f)" % [label, float(pt.x), float(pt.y)])
				check(same_value(st.get("dungeonChests", null), pt.chests), "%s: the cave chests %s" % [label, JSON.stringify(pt.chests)])
			if pt.menu == "chest":
				check(w.log.has("other_module:chest"), "%s: the press goes to the chest menu's module (GAME-005C)" % label)
			if pt.interior != null:
				check(w.log.has("other_module:prefab"), "%s: the press goes to the home's module (GAME-005C)" % label)
			continue
		if pt.interior != null or pt.prompt == null:
			continue
		prompts += 1
		var w := route_world(pt)
		var got := " ".join(Region.hud_prompt(w).split(" ", false))
		var want := " ".join(str(pt.prompt).split(" ", false))
		var lk = w.target_lock
		var lock_ok: bool = (pt.lock == null and lk == null) or (pt.lock != null and lk != null and lk.kind == pt.lock.kind
			and near(lk.x, pt.lock.x) and near(lk.y, pt.lock.y))
		check(got == want and lock_ok, "%s: \"%s\", lock %s (got \"%s\", %s)" % [label, want, str(pt.lock), got, str(lk)])
	check(prompts == 8 and presses == 4 and holds == 2, "8 prompts, 4 presses and 2 held sticks replayed (%d, %d, %d)" % [prompts, presses, holds])
	return true
