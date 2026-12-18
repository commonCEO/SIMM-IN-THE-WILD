extends RefCounted
## DEMO ONLY. Journal focus, a mock dialog and the demo shortcuts, on top of
## journal.gd and the fixture world. Focus is held by id. Only confirm()
## inside an open dialog can reach world.complete(); moving, inspecting,
## opening and closing never do.

const Journal := preload("res://journal.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")

## Dialog strings from browser 0.6 (src/game.js:605, src/i18n.js:252 to 256).
## "ANDSIN SULLE: " is DESIGN-005's past-tense receipt. DEMO lines are Fable's.
const TEXT := {
	"et": {
		"button": "ANNA ASJAD JA VÕTA TASU",
		"thanks": "AITÄH, SIMM! SA OLED TORE SÕBER.",
		"bye": "HEAD SEIKLEMIST!",
		"gave_you": "ANDSIN SULLE: ",
		"selected": "VALITUD: %s. Päevik ei maksa ega vali sinu eest.",
		"demo_gathered": "DEMO: korjasid 1 %s.",
		"demo_nothing": "DEMO: %s ei vaja rohkem.",
		"demo_full": "DEMO: kotis pole ruumi.",
		"demo_moved": "DEMO: %d %s läks kirstu.",
		"demo_found": "DEMO: leidsid 20 kivi.",
		"demo_empty": "DEMO: kott on tühi.",
		"scenario": "Stsenaarium: %s",
	},
	"en": {
		"button": "DELIVER ITEMS AND CLAIM REWARD",
		"thanks": "THANK YOU, SIMM! YOU ARE A GREAT FRIEND.",
		"bye": "HAPPY ADVENTURING!",
		"gave_you": "I GAVE YOU: ",
		"selected": "SELECTED: %s. The journal does not pay or choose for you.",
		"demo_gathered": "DEMO: gathered 1 %s.",
		"demo_nothing": "DEMO: %s needs nothing more.",
		"demo_full": "DEMO: no room in the bag.",
		"demo_moved": "DEMO: moved %d %s to the chest.",
		"demo_found": "DEMO: found 20 stone.",
		"demo_empty": "DEMO: the bag is empty.",
		"scenario": "Scenario: %s",
	},
}

var world
var lang := "et"
var scenario := ""
var journal_open := true
var focus_id := ""
var dialog_id := ""
var message := ""
var records: Array = []
var ids: Array = []


func _init(w) -> void:
	world = w
	refresh()


func t(key: String) -> String:
	return str(TEXT.get(lang, TEXT["et"]).get(key, key))


## Rebuilds records from the world. Focus stays on the same id.
func refresh() -> void:
	records = world.records(lang)
	ids = Journal.ordered_ids(records)
	focus_id = Journal.keep_focus(ids, focus_id)


func names() -> Dictionary:
	return world.names(lang)


func rows() -> Array:
	return Journal.rows(records, names(), lang)


func summary() -> Dictionary:
	return Journal.summary(records, lang)


func focused() -> Dictionary:
	return Journal.details(Journal.find(records, focus_id), names(), lang)


func dialog() -> Dictionary:
	if dialog_id == "":
		return {}
	return Journal.details(Journal.find(records, dialog_id), names(), lang)


## True when the mock dialog would enable its button: browser 0.6 enables it
## when the trade is not done and the items are in the bag.
func button_enabled() -> bool:
	if dialog_id == "":
		return false
	var st := Journal.state_of(Journal.find(records, dialog_id))
	return st == Journal.READY or st == Journal.SPACE_BLOCKED


func index() -> int:
	return ids.find(focus_id)


func move(delta: int) -> bool:
	if not journal_open or dialog_id != "":
		return false
	var before := focus_id
	focus_id = Journal.move_focus(ids, focus_id, delta)
	return focus_id != before


func set_focus(id: String) -> void:
	if journal_open and dialog_id == "" and ids.has(id):
		focus_id = id
		message = ""


func toggle_journal() -> void:
	if dialog_id != "":
		return
	journal_open = not journal_open
	refresh()


## B: close the dialog back to the journal, else close the journal.
func back() -> void:
	if dialog_id != "":
		dialog_id = ""
		message = ""
		refresh()
	elif journal_open:
		journal_open = false


## DEMO: stands in for walking up to the focused friend and talking.
func talk() -> void:
	if focus_id == "":
		return
	refresh()
	dialog_id = focus_id
	message = ""


## A. In the journal: inspect only. In the dialog: one hand-in attempt.
func confirm() -> void:
	if dialog_id == "":
		if journal_open and focus_id != "":
			message = t("selected") % focused()["name"]
		return
	refresh()
	var d := dialog()
	if d["state"] == Journal.COMPLETED:
		message = t("bye")
		return
	if d["state"] == Journal.MISSING:
		message = d["action"]
		return
	var ok: bool = world.complete(dialog_id)
	refresh()
	if ok:
		message = t("thanks")
	else:
		# The game refused: say why, from the refreshed record.
		message = dialog()["action"]


func set_language(next: String) -> void:
	lang = next
	refresh()
	message = t("scenario") % scenario


func toggle_language() -> void:
	set_language("en" if lang == "et" else "et")


func load_scenario(name: String) -> void:
	Scenarios.apply(world, name)
	scenario = name
	dialog_id = ""
	refresh()
	message = t("scenario") % name


## DEMO: gather one item the focused friend still needs.
func gather() -> void:
	var d := focused()
	if d.is_empty():
		return
	var remaining: Dictionary = d["remaining"]
	if remaining.is_empty():
		message = t("demo_nothing") % d["name"]
		return
	var item: String = remaining.keys()[0]
	if world.add(item, 1):
		message = t("demo_gathered") % Journal.item_name(names(), item)
	else:
		message = t("demo_full")
	refresh()


## DEMO: move 20 of the biggest stack to a chest.
func free_room() -> void:
	var item: String = world.biggest_item()
	if item == "":
		message = t("demo_empty")
		return
	var n: int = world.move_to_chest(item, 20)
	message = t("demo_moved") % [n, Journal.item_name(names(), item)]
	refresh()


## DEMO: find 20 stone, to fill the bag again.
func find_stone() -> void:
	message = t("demo_found") if world.add("stone", 20) else t("demo_full")
	refresh()
