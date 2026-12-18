extends RefCounted
## DEMO ONLY. Runs the same player actions on two mock worlds:
## - trial: the crystal waits, through crystal_claim.gd and the mock transaction;
## - base: browser 0.6 add-or-drop, for comparison.
## Only the mocks change stock. No file access, no saves.

const Claim := preload("res://crystal_claim.gd")
const MockCave := preload("res://fixtures/mock_cave.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")

const TIME_STEP := 300.0

const BASE_TEXT := {
	"et": {
		"found": "Metsakristall leitud! Sinu esimene suur seiklus on tehtud.",
		# Browser line with its dash replaced by a comma.
		"dropped": "Kristall jäi maha, seljakott on täis.",
		"picked_up": "Korjasid oma asjad üles.",
		"bag_full": "Seljakott on täis.",
	},
	"en": {
		"found": "Forest crystal found! Your first great adventure is complete.",
		"dropped": "Crystal was left on the ground, backpack full.",
		"picked_up": "You picked up your items.",
		"bag_full": "Backpack full.",
	},
}

const DEMO_TEXT := {
	"et": {
		"ate": "DEMO: sõid ühe: %s.",
		"nothing_to_eat": "DEMO: kotis pole midagi süüa.",
		"gathered": "DEMO: korjasid 1 kivi.",
		"gather_full": "DEMO: kivi ei mahu kotti.",
		"cave": "DEMO: läksid koobast vahetama: %s.",
		"time": "DEMO: +%d s aktiivset mänguaega, kokku %d s.",
		"saved": "DEMO: punkt salvestatud.",
		"loaded": "DEMO: punkt laaditud.",
		"no_point": "DEMO: salvestatud punkti pole.",
		"scenario": "DEMO: %s",
	},
	"en": {
		"ate": "DEMO: you ate one: %s.",
		"nothing_to_eat": "DEMO: nothing to eat in the bag.",
		"gathered": "DEMO: you picked up 1 stone.",
		"gather_full": "DEMO: the stone does not fit.",
		"cave": "DEMO: you walked to the other cave: %s.",
		"time": "DEMO: +%d s of active play, %d s in total.",
		"saved": "DEMO: checkpoint saved.",
		"loaded": "DEMO: checkpoint loaded.",
		"no_point": "DEMO: no checkpoint saved.",
		"scenario": "DEMO: %s",
	},
}

var trial
var base
var lang := "et"
var scenario := "room"
## The last preview. It is only refreshed by refresh(), so it can go stale
## on purpose; take() does not trust it.
var check := {}
var trial_message := ""
var base_message := ""
var demo_message := ""
var checkpoint := {}
var time_passed := 0


func _init(trial_world = null, base_world = null) -> void:
	trial = trial_world if trial_world != null else MockCave.new()
	base = base_world if base_world != null else MockCave.new()


func names() -> Dictionary:
	return MockCave.names(lang)


func load_scenario(id: String) -> void:
	scenario = id
	Scenarios.apply(trial, id)
	Scenarios.apply(base, id)
	checkpoint = {}
	time_passed = 0
	trial_message = ""
	base_message = ""
	demo_message = DEMO_TEXT[lang]["scenario"] % Scenarios.title(id, lang)
	refresh()


func refresh() -> void:
	check = Claim.preview(trial, trial.grant, trial.grant_xp)


func view() -> Dictionary:
	return Claim.view(check, trial.cave, trial.grant, trial.grant_xp, names(), lang)


## The browser view at the same spot: the gem shows while the flag is false.
func base_gem_visible() -> bool:
	return not base.is_flag_set(Claim.FLAG)


## One fresh press of A at the crystal spot.
func take() -> void:
	if Claim.gem_visible({"found": trial.is_flag_set(Claim.FLAG)}, trial.cave):
		var r: Dictionary = Claim.claim(trial, trial.grant, trial.grant_xp)
		trial_message = Claim.message(r, lang)
	else:
		# The existing drop pickup, unchanged by the trial.
		var key: String = trial.pickup_drop()
		trial_message = BASE_TEXT[lang].get(key, "")
	var bkey: String = base.browser_press()
	base_message = BASE_TEXT[lang].get(bkey, "")
	refresh()


func eat() -> void:
	var a: String = trial.eat_one()
	base.eat_one()
	demo_message = DEMO_TEXT[lang]["ate"] % names().get(a, a) if a != "" else DEMO_TEXT[lang]["nothing_to_eat"]
	refresh()


func gather() -> void:
	var ok: bool = trial.add("stone", 1)
	base.add("stone", 1)
	demo_message = DEMO_TEXT[lang]["gathered"] if ok else DEMO_TEXT[lang]["gather_full"]
	refresh()


func switch_cave() -> void:
	var to := "volcano" if trial.cave == "forest" else "forest"
	trial.cave = to
	base.cave = to
	demo_message = DEMO_TEXT[lang]["cave"] % Claim.text(lang, to)
	refresh()


func pass_time() -> void:
	trial.advance(TIME_STEP)
	base.advance(TIME_STEP)
	time_passed += int(TIME_STEP)
	demo_message = DEMO_TEXT[lang]["time"] % [int(TIME_STEP), time_passed]
	refresh()


func save_point() -> void:
	checkpoint = {"trial": trial.snapshot(), "base": base.snapshot(), "cave": trial.cave}
	demo_message = DEMO_TEXT[lang]["saved"]


func load_point() -> void:
	if checkpoint.is_empty():
		demo_message = DEMO_TEXT[lang]["no_point"]
		return
	trial.restore(checkpoint["trial"])
	base.restore(checkpoint["base"])
	trial.cave = checkpoint["cave"]
	base.cave = checkpoint["cave"]
	trial_message = ""
	base_message = ""
	demo_message = DEMO_TEXT[lang]["loaded"]
	refresh()


func toggle_language() -> void:
	lang = "en" if lang == "et" else "et"
	trial_message = ""
	base_message = ""
	demo_message = DEMO_TEXT[lang]["scenario"] % Scenarios.title(scenario, lang)
	refresh()
