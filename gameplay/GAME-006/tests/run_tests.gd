extends SceneTree
## GAME-006 headless tests. From gameplay/GAME-006 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Worlds := preload("res://fixtures/worlds.gd")
const DemoScene := preload("res://demo/region_demo.tscn")
const RecordedTerrain := preload("res://fixtures/recorded_terrain.gd")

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
	"test_scene_pad_route",
	"test_scene_keyboard_route",
	"test_scene_presets_and_checkpoint",
]

var _checks := 0
var _failures := 0
var _current := ""
var golden: Dictionary


func _initialize() -> void:
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	golden = _load("res://fixtures/browser_region.json")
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
