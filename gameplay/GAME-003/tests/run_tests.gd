extends SceneTree
## GAME-003 headless tests. From gameplay/GAME-003 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Claim := preload("res://crystal_claim.gd")
const MockCave := preload("res://fixtures/mock_cave.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Controller := preload("res://demo/crystal_controller.gd")
const DemoScene := preload("res://demo/crystal_demo.tscn")

const SNAPSHOT_KEYS := ["bag", "chest", "drops", "flags", "slots", "world_age", "xp"]
const BLOCKED := ["full_18", "full_none", "volcano_18"]

const TESTS := [
	"test_module_contract",
	"test_change_set_carries_items_flag_and_xp",
	"test_expected_states_per_scenario",
	"test_last_stack_17_versus_18",
	"test_blocked_keeps_both_sources_xp_bag_and_flag",
	"test_retry_after_making_room",
	"test_both_cave_orders",
	"test_stale_preview",
	"test_reload_before_and_after_claim",
	"test_interrupted_payment",
	"test_waiting_gem_survives_time",
	"test_browser_baseline_add_or_drop",
	"test_trial_and_baseline_same_presses",
	"test_old_and_hand_drops_untouched",
	"test_no_spending_or_chest_transfer",
	"test_take_leaves_floor_drops",
	"test_exactly_once_random_sequences",
	"test_preview_never_pays",
	"test_transaction_answers_are_trusted",
	"test_view_contents",
	"test_no_new_save_fields",
	"test_strings_et_en",
	"test_scene_press_and_hold",
	"test_scene_keyboard_path",
	"test_scene_pad_path",
	"test_scene_checkpoints",
]

var _checks := 0
var _failures := 0
var _current := ""


func _initialize() -> void:
	# Start on the first frame so added scenes get _ready like in the game.
	process_frame.connect(_run, CONNECT_ONE_SHOT)


## A GDScript runtime error stops a test function without raising. Every test
## returns true as its last line, so a stopped test is counted as a failure.
func _run() -> void:
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-003: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		printerr("  FAIL %s: %s" % [_current, what])


func same(a, b) -> bool:
	return JSON.stringify(a, "", true) == JSON.stringify(b, "", true)


func world(id: String):
	var w = MockCave.new()
	Scenarios.apply(w, id)
	return w


func claim(w) -> Dictionary:
	return Claim.claim(w, w.grant, w.grant_xp)


func pre(w) -> Dictionary:
	return Claim.preview(w, w.grant, w.grant_xp)


func gems(w) -> Array:
	var p := pre(w)
	return [Claim.gem_visible(p, "forest"), Claim.gem_visible(p, "volcano")]


func untouched(w, before: Dictionary, what: String) -> void:
	check(same(w.snapshot(), before), what + ": bag, chest, drops, flag, XP and time unchanged")
	check(w.payments == 0, what + ": nothing paid")
	check(same(gems(w), [true, true]), what + ": the gem shows in both caves")


# ------------------------------------------------------------ module contract

func test_module_contract() -> bool:
	var full := FileAccess.get_file_as_string("res://crystal_claim.gd")
	check(full != "", "module source is readable")
	# Comments may name what the module does not do; only code lines count.
	var code := PackedStringArray()
	for line in full.split("\n"):
		code.append(line.split("#")[0])
	var src := "\n".join(code)
	for banned in [
		"class_name", "load(", "FileAccess", "ResourceSaver", "ConfigFile", "used_slots", "ceil(",
		"STACK", "drops", "chest", "expires", "600", "advance", "eat_one", "restore", "snapshot",
		".bag", ".xp", ".flags", "add(", "take(",
	]:
		check(not src.contains(banned), "module does not contain " + banned)
	for line in src.split("\n"):
		if line.begins_with("func "):
			check(false, "every function is static: " + line)
		if line.begins_with("var "):
			check(false, "no state in the module: " + line)
	check(src.count(".apply(") == 1, "one place in the module can change the game")
	return true


func test_change_set_carries_items_flag_and_xp() -> bool:
	var grant := {"crystal": 3}
	var c := Claim.change_set(grant, 55)
	check(same(c, {"add": {"crystal": 3}, "require_false": "crystal_found", "set_true": "crystal_found", "xp": 55}), "items, flag and XP in one change set")
	c["add"]["crystal"] = 99
	check(grant["crystal"] == 3, "the change set is a copy of the grant")
	check(Claim.FLAG == "crystal_found", "the existing shared flag name")
	return true


func test_expected_states_per_scenario() -> bool:
	for id in Scenarios.ORDER:
		var w = world(id)
		var p := pre(w)
		var e: Array = Scenarios.EXPECTED[id]
		check(Claim.state_of(p) == e[0], "%s state %s" % [id, e[0]])
		check(int(p["slots_short"]) == e[1], "%s slots to free %d" % [id, e[1]])
		check(w.payments == 0 and w.apply_calls == 0, "%s preview pays nothing" % id)
	return true


func test_last_stack_17_versus_18() -> bool:
	var w = world("full_17")
	check(MockCave.used_slots(w.bag) == 20, "17: the bag is full before the take")
	var r := claim(w)
	check(r["result"] == Claim.R_TAKEN, "17: three crystal fill the last stack to 20")
	check(int(w.bag["crystal"]) == 20 and MockCave.used_slots(w.bag) == 20, "17: crystal 20, still 20 of 20 slots")
	check(w.xp == 95 and w.is_flag_set("crystal_found"), "17: 55 XP and the flag in the same step")
	check(same(gems(w), [false, false]), "17: both gems hide")

	w = world("full_18")
	var before: Dictionary = w.snapshot()
	r = claim(w)
	check(r["result"] == Claim.R_WAITING and int(r["slots_short"]) == 1, "18: 21 crystal need a second stack, one slot short")
	untouched(w, before, "18")
	check(Claim.message(r, "et") == "Kristall ootab siin. Vabasta veel 1 koht.", "18: Estonian message")
	check(Claim.message(r, "en") == "The crystal waits here. Free 1 more slot.", "18: English message")
	check(w.drops.is_empty(), "18: no drop is made")
	return true


func test_blocked_keeps_both_sources_xp_bag_and_flag() -> bool:
	for id in BLOCKED:
		var w = world(id)
		var before: Dictionary = w.snapshot()
		for i in 10:
			var r := claim(w)
			check(r["result"] == Claim.R_WAITING, "%s press %d waits" % [id, i + 1])
		untouched(w, before, id + " after ten presses")
		check(w.apply_calls == 10, id + ": each press asks the transaction once")
		check(Claim.view(pre(w), w.cave, w.grant, w.grant_xp, MockCave.names("et"), "et")["journal"] == "Metsa saladus: avatud", id + ": journal step stays open")
	return true


func test_retry_after_making_room() -> bool:
	var w = world("full_18")
	claim(w)
	check(w.eat_one() == "berries", "the player eats the berries by choice")
	check(Claim.state_of(pre(w)) == Claim.READY, "one free slot is enough")
	var r := claim(w)
	check(r["result"] == Claim.R_TAKEN, "the retry takes the crystal")
	check(int(w.bag["crystal"]) == 21 and MockCave.used_slots(w.bag) == 20, "21 crystal in two stacks, 20 of 20 slots")
	check(w.xp == 95 and w.payments == 1, "55 XP once")
	var calls: int = w.apply_calls
	for i in 5:
		check(claim(w)["result"] == Claim.R_ALREADY, "press %d after the take changes nothing" % (i + 1))
	check(w.apply_calls == calls and w.payments == 1 and w.xp == 95, "later presses never reach the transaction")
	check(same(gems(w), [false, false]), "both gems hide")
	check(Claim.view(pre(w), "forest", w.grant, w.grant_xp, MockCave.names("et"), "et")["journal"] == "Metsa saladus: tehtud", "journal step done")
	return true


func test_both_cave_orders() -> bool:
	# Forest first, refused; then the volcano, refused; room; take in the volcano.
	var w = world("full_18")
	claim(w)
	w.cave = "volcano"
	check(gems(w)[1], "the volcano gem still shows after a refusal in the forest")
	claim(w)
	w.eat_one()
	check(claim(w)["result"] == Claim.R_TAKEN, "taken in the volcano")
	w.cave = "forest"
	check(not gems(w)[0], "the forest gem is gone")
	check(claim(w)["result"] == Claim.R_ALREADY and w.payments == 1, "the forest gives nothing more")

	# Volcano first with room, then the forest.
	w = world("room")
	w.cave = "volcano"
	check(claim(w)["result"] == Claim.R_TAKEN, "taken in the volcano with room")
	w.cave = "forest"
	check(claim(w)["result"] == Claim.R_ALREADY and int(w.bag["crystal"]) == 3, "forest second: still 3 crystal")

	# Forest first with room, then the volcano.
	w = world("room")
	check(claim(w)["result"] == Claim.R_TAKEN, "taken in the forest")
	w.cave = "volcano"
	check(claim(w)["result"] == Claim.R_ALREADY and int(w.bag["crystal"]) == 3 and w.xp == 95, "volcano second: still 3 crystal and 55 XP")

	# The volcano scenario: waiting there, taken in the forest.
	w = world("volcano_18")
	claim(w)
	w.cave = "forest"
	w.eat_one()
	check(claim(w)["result"] == Claim.R_TAKEN and w.payments == 1, "waiting in the volcano, taken in the forest")
	return true


func test_stale_preview() -> bool:
	# The prompt said it fits, then the bag filled before A.
	var ctl = Controller.new()
	ctl.load_scenario("room")
	check(Claim.state_of(ctl.check) == Claim.READY, "preview: fits")
	check(ctl.trial.add("sand", 20 * 14), "14 stacks of sand fill the bag, no refresh")
	check(Claim.state_of(ctl.check) == Claim.READY, "the cached preview is stale on purpose")
	var before: Dictionary = ctl.trial.snapshot()
	ctl.take()
	check(ctl.trial_message == "Kristall ootab siin. Vabasta veel 1 koht.", "the take checks again and waits")
	check(same(ctl.trial.snapshot(), before) and ctl.trial.payments == 0, "nothing paid on a stale yes")
	check(Claim.state_of(ctl.check) == Claim.WAITING, "the preview refreshes after the press")

	# The prompt said wait, then a slot was freed before A.
	ctl.load_scenario("full_18")
	check(Claim.state_of(ctl.check) == Claim.WAITING, "preview: waits")
	ctl.trial.eat_one()
	check(Claim.state_of(ctl.check) == Claim.WAITING, "the cached preview still says wait")
	ctl.take()
	check(ctl.trial.payments == 1 and int(ctl.trial.bag["crystal"]) == 21, "a stale no does not block the take")
	return true


func test_reload_before_and_after_claim() -> bool:
	var w = world("full_18")
	var waiting: Dictionary = w.snapshot()
	claim(w)
	w.advance(5000)
	w.restore(waiting)
	check(same(w.snapshot(), waiting) and same(gems(w), [true, true]), "reload while waiting: the gem is there, nothing lost")
	w.eat_one()
	var before_take: Dictionary = w.snapshot()
	check(claim(w)["result"] == Claim.R_TAKEN, "taken")
	var after_take: Dictionary = w.snapshot()
	w.restore(before_take)
	check(not w.is_flag_set("crystal_found") and int(w.bag["crystal"]) == 18 and w.xp == 40, "reload before the take: flag, crystal and XP as saved")
	check(same(gems(w), [true, true]), "reload before the take: both gems back")
	check(claim(w)["result"] == Claim.R_TAKEN and w.xp == 95, "taking again from the earlier save gives 55 XP, not 110")
	w.restore(after_take)
	check(claim(w)["result"] == Claim.R_ALREADY, "reload after the take: nothing more")
	check(int(w.bag["crystal"]) == 21 and w.xp == 95 and same(gems(w), [false, false]), "reload after the take: crystal 21, XP 95, gems hidden")
	return true


func test_interrupted_payment() -> bool:
	for point in ["after_items", "after_flag", "after_xp"]:
		var w = world("room")
		var before: Dictionary = w.snapshot()
		w.interrupt = point
		var r := claim(w)
		check(r["result"] == Claim.R_FAILED, point + ": the claim reports a stop")
		check(Claim.message(r, "et") == "Ei õnnestunud. Midagi ei muutunud.", point + ": Estonian message")
		check(Claim.message(r, "en") == "That did not work. Nothing changed.", point + ": English message")
		untouched(w, before, point)
		check(claim(w)["result"] == Claim.R_TAKEN, point + ": the next press takes it")
		check(w.payments == 1 and w.xp == 95 and int(w.bag["crystal"]) == 3, point + ": paid once in total")
	return true


func test_waiting_gem_survives_time() -> bool:
	var w = world("full_18")
	claim(w)
	var total: int = w.crystal_total()
	for i in 4:
		w.advance(600)
		check(same(gems(w), [true, true]) and w.crystal_total() == total, "after %d s the gem still waits" % ((i + 1) * 600))
	w.eat_one()
	check(claim(w)["result"] == Claim.R_TAKEN and w.crystal_total() == total + 3, "taken after 2400 s, nothing lost")
	return true


func test_browser_baseline_add_or_drop() -> bool:
	var w = world("room")
	check(w.browser_press() == "found" and int(w.bag["crystal"]) == 3 and w.xp == 95, "baseline with room: 3 crystal and 55 XP")

	w = world("full_18")
	var bag: Dictionary = w.bag.duplicate()
	check(w.browser_press() == "dropped", "baseline full bag: dropped")
	check(w.is_flag_set("crystal_found") and w.xp == 95, "baseline: flag and 55 XP given before the crystal is held")
	check(same(w.bag, bag), "baseline: bag unchanged")
	check(w.drops.size() == 1 and w.drop_seconds_left(w.drops[0]) == 600 and w.drops[0]["cave"] == "forest", "baseline: one drop in the forest with 600 s")
	check(same(gems(w), [false, false]), "baseline: both gems hide")
	check(w.browser_press() == "bag_full" and w.drops.size() == 1, "baseline second press: bag full, drop stays")
	w.advance(599)
	check(w.drops.size() == 1, "baseline: drop still there at 599 s")
	w.advance(1)
	check(w.drops.is_empty() and w.crystal_total() == 18, "baseline: at 600 s the 3 crystal are gone")
	w.eat_one()
	check(w.browser_press() == "" and w.xp == 95, "baseline after expiry: nothing to take, no XP")

	w = world("volcano_18")
	w.browser_press()
	w.cave = "forest"
	w.eat_one()
	check(w.browser_press() == "", "baseline: the volcano drop is not in the forest")
	w.cave = "volcano"
	check(w.browser_press() == "picked_up" and int(w.bag["crystal"]) == 21 and w.xp == 95, "baseline: picked up in time, no extra XP")
	return true


func test_trial_and_baseline_same_presses() -> bool:
	var ctl = Controller.new()
	ctl.load_scenario("full_18")
	ctl.take()
	ctl.take()
	ctl.pass_time()
	ctl.pass_time()
	ctl.eat()
	ctl.take()
	check(ctl.trial.payments == 1 and int(ctl.trial.bag["crystal"]) == 21 and ctl.trial.xp == 95, "trial: 21 crystal, 55 XP once")
	check(ctl.base.xp == 95 and int(ctl.base.bag["crystal"]) == 18 and ctl.base.drops.is_empty(), "baseline: 55 XP, crystal still 18, drop expired")
	check(ctl.trial.crystal_total() - ctl.base.crystal_total() == 3, "the baseline lost exactly the 3 crystal")
	check(ctl.trial_message == "Metsakristall leitud! Sinu esimene suur seiklus on tehtud.", "trial message on the take")
	check(ctl.base_message == "", "baseline has nothing left to take")
	return true


func test_old_and_hand_drops_untouched() -> bool:
	var w = world("old_drop")
	var before: Dictionary = w.snapshot()
	for i in 3:
		check(claim(w)["result"] == Claim.R_ALREADY, "old drop: the claim sees the shared flag")
	check(same(w.snapshot(), before) and w.apply_calls == 0, "old drop: drop, expiry, bag and XP untouched")
	w.advance(119)
	check(w.drops.size() == 1, "old drop: keeps its own countdown")
	w.advance(1)
	check(w.drops.is_empty() and w.crystal_total() == 0, "old drop: expires as before; no recovery")
	check(claim(w)["result"] == Claim.R_ALREADY and w.crystal_total() == 0, "old drop: no grant after expiry")

	w = world("old_lost")
	before = w.snapshot()
	check(claim(w)["result"] == Claim.R_ALREADY and same(w.snapshot(), before), "old loss: no top-up, no change")

	w = world("hand_drop")
	var drop: Dictionary = w.drops[0].duplicate()
	check(claim(w)["result"] == Claim.R_TAKEN and int(w.bag["crystal"]) == 3, "hand drop: the gem still gives 3")
	check(w.drops.size() == 1 and same(w.drops[0], drop), "hand drop: the 1 crystal on the floor keeps its fields")
	w.advance(300)
	check(w.drops.is_empty() and int(w.bag["crystal"]) == 3, "hand drop: expires on its own timer as before")
	return true


func test_no_spending_or_chest_transfer() -> bool:
	for id in ["room", "full_17", "full_18", "hand_drop"]:
		var w = world(id)
		var others: Dictionary = w.bag.duplicate()
		others.erase("crystal")
		var chest: Dictionary = w.chest.duplicate()
		var drops: Array = w.drops.duplicate(true)
		claim(w)
		var now: Dictionary = w.bag.duplicate()
		now.erase("crystal")
		check(same(now, others), id + ": no other item spent")
		check(same(w.chest, chest), id + ": chest untouched")
		check(same(w.drops, drops), id + ": no drop added or changed")
	return true


func test_take_leaves_floor_drops() -> bool:
	var ctl = Controller.new()
	ctl.load_scenario("hand_drop")
	var drop: Dictionary = ctl.trial.drops[0].duplicate()
	ctl.take()
	check(int(ctl.trial.bag["crystal"]) == 3 and ctl.trial.payments == 1, "A at the gem takes the gem")
	check(ctl.trial.drops.size() == 1 and same(ctl.trial.drops[0], drop), "the crystal dropped by hand stays on the floor with its timer")
	ctl.take()
	check(ctl.trial.drops.is_empty() and int(ctl.trial.bag["crystal"]) == 4, "the next A picks it up with the existing rule")
	check(ctl.trial.xp == 95 and ctl.trial.payments == 1, "the pickup gives no XP")
	check(ctl.trial_message == "Korjasid oma asjad üles.", "the existing pickup message")
	return true


func test_exactly_once_random_sequences() -> bool:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3003
	var steps := 0
	for run in 200:
		var id: String = Scenarios.ORDER[rng.randi_range(0, Scenarios.ORDER.size() - 1)]
		var w = world(id)
		var start_xp: int = w.xp
		var start_found: bool = w.is_flag_set("crystal_found")
		var start_crystal: int = int(w.bag.get("crystal", 0))
		var saved: Dictionary = w.snapshot()
		var saved_paid := 0
		var paid := 0
		for i in 30:
			steps += 1
			match rng.randi_range(0, 7):
				0, 1, 2:
					var before_payments: int = w.payments
					claim(w)
					paid += w.payments - before_payments
				3:
					w.eat_one()
				4:
					w.add("stone", rng.randi_range(1, 25))
				5:
					w.cave = "volcano" if w.cave == "forest" else "forest"
				6:
					w.advance(rng.randf_range(0.0, 700.0))
				7:
					if rng.randf() < 0.5:
						saved = w.snapshot()
						saved_paid = paid
					else:
						w.restore(saved)
						paid = saved_paid
			var found: bool = w.is_flag_set("crystal_found")
			if start_found:
				check(paid == 0 and w.xp == start_xp, "%s run %d: an old take is never paid again" % [id, run])
			else:
				check(paid <= 1, "%s run %d: paid at most once" % [id, run])
				check(found == (paid == 1), "%s run %d: flag set exactly when paid" % [id, run])
				check(w.xp == start_xp + 55 * paid, "%s run %d: XP only with the take" % [id, run])
			check(Claim.gem_visible(pre(w), w.cave) == (not found), "%s run %d: gem shows exactly while the flag is false" % [id, run])
			if not start_found and paid == 0:
				check(int(w.bag.get("crystal", 0)) == start_crystal, "%s run %d: no crystal before the take" % [id, run])
	check(steps == 6000, "6,000 random steps ran")
	return true


func test_preview_never_pays() -> bool:
	for id in Scenarios.ORDER:
		var w = world(id)
		var before: Dictionary = w.snapshot()
		for i in 20:
			pre(w)
			Claim.view(pre(w), w.cave, w.grant, w.grant_xp, MockCave.names("et"), "et")
		check(same(w.snapshot(), before) and w.apply_calls == 0, id + ": 40 previews pay nothing")
	return true


class FakeTx:
	extends RefCounted
	var flag := false
	var answer := {}
	var applied := 0

	func is_flag_set(_name: String) -> bool:
		return flag

	func preview(_changes: Dictionary) -> Dictionary:
		return answer

	func apply(_changes: Dictionary) -> Dictionary:
		applied += 1
		return answer


func test_transaction_answers_are_trusted() -> bool:
	var tx := FakeTx.new()
	tx.answer = {"fits": false, "ok": false, "reason": "no_room", "slots_short": 2}
	var p := Claim.preview(tx, {"crystal": 3}, 55)
	check(Claim.view(p, "forest", {"crystal": 3}, 55, MockCave.names("et"), "et")["space"] == "Vabasta veel 2 kohta.", "two slots short, Estonian")
	check(Claim.view(p, "forest", {"crystal": 3}, 55, MockCave.names("en"), "en")["space"] == "Free 2 more slots.", "two slots short, English")
	check(Claim.claim(tx, {"crystal": 3}, 55)["slots_short"] == 2, "the claim passes the count on")
	tx.answer = {"fits": false, "ok": false, "reason": "no_room"}
	p = Claim.preview(tx, {"crystal": 3}, 55)
	check(Claim.view(p, "forest", {"crystal": 3}, 55, MockCave.names("et"), "et")["space"] == "Tee kotis ruumi.", "no count given: a plain line, no number")
	tx.answer = {"ok": false, "reason": "flag_set"}
	check(Claim.claim(tx, {"crystal": 3}, 55)["result"] == Claim.R_ALREADY, "flag set between preview and apply: already taken")
	tx.answer = {"ok": false}
	check(Claim.claim(tx, {"crystal": 3}, 55)["result"] == Claim.R_FAILED, "an unknown refusal is a stop, not a take")
	tx.flag = true
	var n := tx.applied
	check(Claim.claim(tx, {"crystal": 3}, 55)["result"] == Claim.R_ALREADY and tx.applied == n, "flag already set: apply is not called")
	check(not Claim.gem_visible({"found": false}, "camp"), "no gem outside the two caves")
	return true


func test_view_contents() -> bool:
	var names: Dictionary = MockCave.names("et")
	var w = world("full_18")
	var v := Claim.view(pre(w), "forest", w.grant, w.grant_xp, names, "et")
	check(v["label"] == "OOTAB" and v["prompt"] == "Võta metsakristall" and v["space"] == "Vabasta veel 1 koht.", "waiting: label, prompt and space line")
	check(v["reward"] == "TASU: Kristall ×3, 55 XP", "waiting: the reward stays apart from the space line")
	check(v["cave"] == "Metsakoobas", "forest cave name")
	w = world("full_17")
	v = Claim.view(pre(w), "volcano", w.grant, w.grant_xp, MockCave.names("en"), "en")
	check(v["label"] == "FITS IN THE BAG" and v["space"] == "" and v["prompt"] == "Collect forest crystal", "ready in English")
	check(v["cave"] == "Volcano cave" and v["reward"] == "REWARD: Crystal ×3, 55 XP", "volcano and reward in English")
	check(v["journal"] == "Forest secret: open", "ready: the journal step stays open until the take")
	w = world("taken")
	v = Claim.view(pre(w), "forest", w.grant, w.grant_xp, names, "et")
	check(v["label"] == "VÕETUD" and v["prompt"] == "" and v["reward"] == "" and not v["gem_visible"], "taken: no prompt, no gem")
	check(v["journal"] == "Metsa saladus: tehtud", "taken: journal done")
	return true


func test_no_new_save_fields() -> bool:
	var w = world("full_18")
	claim(w)
	w.eat_one()
	claim(w)
	var keys: Array = w.snapshot().keys()
	keys.sort()
	check(same(keys, SNAPSHOT_KEYS), "the checkpoint has the same keys before and after")
	check(same(w.flags.keys(), ["crystal_found"]), "only the existing shared flag")
	var c := Claim.change_set(w.grant, w.grant_xp)
	check(same(c.keys(), ["require_false", "add", "set_true", "xp"]), "the change set has no drop, chest, timer or pending field")
	return true


func _scan_dashes(dir: String, bad: Array) -> void:
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd") or f.ends_with(".tscn") or f.ends_with(".godot") or f.ends_with(".md"):
			var s := FileAccess.get_file_as_string(dir.path_join(f))
			if s.contains(String.chr(0x2014)) or s.contains(String.chr(0x2013)):
				bad.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with("."):
			_scan_dashes(dir.path_join(d), bad)


func test_strings_et_en() -> bool:
	for key in Claim.TEXT["et"]:
		check(Claim.TEXT["en"].has(key) and str(Claim.TEXT["en"][key]) != "", "English has " + key)
		check(str(Claim.TEXT["et"][key]) != "", "Estonian has " + key)
	check(Claim.TEXT["et"].size() == Claim.TEXT["en"].size(), "same keys in both languages")
	var all := JSON.stringify(Claim.TEXT)
	for bad in ["Kott on täis", "KOTT ON TÄIS", "Bag full", "BAG FULL"]:
		check(not all.contains(bad), "module copy avoids " + bad)
	check(Claim.space_line(1, "et") == "Vabasta veel 1 koht." and Claim.space_line(3, "et") == "Vabasta veel 3 kohta.", "Estonian counts")
	check(Claim.space_line(1, "en") == "Free 1 more slot." and Claim.space_line(3, "en") == "Free 3 more slots.", "English counts")
	for id in Scenarios.ORDER:
		check(Scenarios.title(id, "et") != Scenarios.title(id, "en"), id + ": scenario name differs by language")
	var bad: Array = []
	_scan_dashes("res://", bad)
	check(bad.is_empty(), "no long dashes in any source file: " + ", ".join(bad))
	return true


# ------------------------------------------------------------ scene input

func _key(code: Key, pressed := true, echo := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.pressed = pressed
	e.echo = echo
	return e


func _button(b: JoyButton, pressed := true) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = pressed
	return e


func _axis(axis: JoyAxis, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	return e


func tap_key(scene, code: Key) -> void:
	scene.handle_event(_key(code))
	scene.handle_event(_key(code, false))


func tap_pad(scene, b: JoyButton) -> void:
	scene.handle_event(_button(b))
	scene.handle_event(_button(b, false))


func _scene():
	var scene = DemoScene.instantiate()
	root.add_child(scene)
	return scene


func _drop(scene) -> void:
	root.remove_child(scene)
	scene.free()


func test_scene_press_and_hold() -> bool:
	var scene = _scene()
	scene.load_scenario("full_17")
	var t = scene.ctl.trial
	scene.handle_event(_button(JOY_BUTTON_A))
	scene.handle_event(_button(JOY_BUTTON_A))
	scene.handle_event(_button(JOY_BUTTON_A))
	check(t.payments == 1 and t.apply_calls == 1 and scene.press_count == 1, "held A takes once")
	scene.handle_event(_button(JOY_BUTTON_A, false))
	tap_pad(scene, JOY_BUTTON_A)
	check(t.payments == 1 and t.xp == 95, "a new press after the take pays nothing")

	scene.load_scenario("full_18")
	t = scene.ctl.trial
	scene.handle_event(_key(KEY_ENTER))
	scene.handle_event(_key(KEY_ENTER, true, true))
	scene.handle_event(_key(KEY_ENTER, true, true))
	check(t.apply_calls == 1 and t.payments == 0, "Enter with key repeat asks once and waits")
	scene.handle_event(_button(JOY_BUTTON_A))
	check(t.apply_calls == 1, "pad A while Enter is held is the same press")
	tap_pad(scene, JOY_BUTTON_X)
	check(MockCave.used_slots(t.bag) == 19, "X frees a slot while A is held")
	check(t.payments == 0, "holding A does not take when room appears")
	scene.handle_event(_key(KEY_ENTER, false))
	scene.handle_event(_button(JOY_BUTTON_A, false))
	tap_pad(scene, JOY_BUTTON_A)
	check(t.payments == 1 and int(t.bag["crystal"]) == 21, "a fresh press after release takes it")
	var b = scene.ctl.base
	check(b.payments == 1 and b.xp == 95, "the baseline paid 55 XP once, on the first press")
	check(b.drops.is_empty() and int(b.bag["crystal"]) == 21, "the baseline picked its drop up in time on the second press")
	_drop(scene)
	return true


func test_scene_keyboard_path() -> bool:
	var scene = _scene()
	tap_key(scene, KEY_2)
	check(scene.ctl.scenario == "full_18", "key 2 loads the full bag with 18 crystal")
	tap_key(scene, KEY_E)
	check(scene.ctl.trial_message == "Kristall ootab siin. Vabasta veel 1 koht.", "E: the crystal waits")
	check(scene._cols["trial"]["space"].text == "Vabasta veel 1 koht.", "the space line is on screen before and after the press")
	check(scene._cols["trial"]["gem"].visible and not scene._cols["base"]["gem"].visible, "trial gem shows, baseline gem is gone")
	tap_key(scene, KEY_X)
	tap_key(scene, KEY_SPACE)
	check(scene.ctl.trial.payments == 1 and not scene._cols["trial"]["gem"].visible, "X then Space: taken, gem hidden")
	tap_key(scene, KEY_C)
	check(scene.ctl.trial.cave == "volcano" and not scene._cols["trial"]["gem"].visible, "C: the volcano gem is hidden too")
	tap_key(scene, KEY_L)
	check(scene.ctl.lang == "en" and scene._scenario.text.begins_with("Full bag, 18 crystal"), "L: English, scenario name in English")
	check(scene._cols["trial"]["state"].text.contains("Forest secret: done"), "English journal line")
	tap_key(scene, KEY_TAB)
	check(scene.ctl.scenario == "full_none", "Tab: next scenario")
	tap_key(scene, KEY_PAGEUP)
	check(scene.ctl.scenario == "full_18", "PgUp: previous scenario")
	_drop(scene)
	return true


func test_scene_pad_path() -> bool:
	var scene = _scene()
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.39))
	check(scene.ctl.scenario == "room", "RT under 0.40 does nothing")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.6))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.9))
	check(scene.ctl.scenario == "full_17", "RT past 0.40 steps once")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	check(scene.ctl.scenario == "full_18", "a second RT steps again")
	tap_pad(scene, JOY_BUTTON_LEFT_SHOULDER)
	check(scene.ctl.trial.cave == "volcano", "LB: other cave")
	tap_pad(scene, JOY_BUTTON_A)
	check(scene.ctl.trial.payments == 0 and scene.ctl.base.drops[0]["cave"] == "volcano", "A in the volcano: trial waits, baseline drops there")
	tap_pad(scene, JOY_BUTTON_RIGHT_SHOULDER)
	tap_pad(scene, JOY_BUTTON_RIGHT_SHOULDER)
	check(scene.ctl.base.drops.is_empty() and scene._cols["trial"]["gem"].visible, "RB twice: 600 s, the baseline drop is gone, the trial gem waits")
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	check(scene.ctl.trial.payments == 1 and scene.ctl.trial.crystal_total() - scene.ctl.base.crystal_total() == 3, "X, A: trial took it; baseline is 3 short")
	tap_pad(scene, JOY_BUTTON_START)
	check(scene.ctl.lang == "en" and scene._help.text.begins_with("A / Enter"), "Start: English help")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_LEFT, 0.8))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_LEFT, 0.0))
	check(scene.ctl.scenario == "full_17", "LT: previous scenario")
	_drop(scene)
	return true


func test_scene_checkpoints() -> bool:
	var scene = _scene()
	scene.load_scenario("full_18")
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_DPAD_UP)
	var base_left: int = scene.ctl.base.drop_seconds_left(scene.ctl.base.drops[0])
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	check(scene.ctl.trial.payments == 1, "taken after saving")
	tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	var t = scene.ctl.trial
	check(not t.is_flag_set("crystal_found") and int(t.bag["crystal"]) == 18 and t.xp == 40, "load before the take: waiting again")
	check(scene._cols["trial"]["gem"].visible, "load before the take: gem back on screen")
	check(scene.ctl.base.drops.size() == 1 and scene.ctl.base.drop_seconds_left(scene.ctl.base.drops[0]) == base_left, "baseline drop back with the same seconds left")
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_DPAD_UP)
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	check(t.is_flag_set("crystal_found") and t.xp == 95 and int(t.bag["crystal"]) == 21, "load after the take: taken once, 55 XP")
	tap_pad(scene, JOY_BUTTON_A)
	check(t.xp == 95 and int(t.bag["crystal"]) == 21, "A after loading the taken save pays nothing")
	scene.load_scenario("room")
	tap_key(scene, KEY_O)
	check(scene.ctl.demo_message == "DEMO: salvestatud punkti pole.", "a new scenario clears the checkpoint")
	_drop(scene)
	return true
