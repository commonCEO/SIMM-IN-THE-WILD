extends RefCounted
## GAME-007 third slice: the HUD and its toasts as browser 0.6 shows them.
##
## Pure rules, no scene and no nodes. The caller gives the game's values (the
## hearts, the food, the clock, the effects, where Simm is) and gets back the
## texts and marks 0.6 puts on its HUD (src/game.js:478-490, :208-216), in
## Estonian and English. One `Hud` object per page load holds what 0.6 keeps
## between frames: the toast and its 4 s (:123, :492), the damage flash and the
## protection counting down (:492), the controller line (:545-546) and the
## tracker's cache (:587).
##
## What is not here: the E / A prompt and its target (GAME-004B), the build
## panel (GAME-005C), the area name (GAME-006 fifth slice), the tracker's text
## and order (GAME-006), the text of each toast (the package that raises it),
## the tool art.

const Options := preload("res://options_rules.gd")

const TOAST_SECONDS := 4.0
const NIGHT_AT := 300.0
const DAY_ENDS := 360.0
const FLASH_FULL := 55.0 / 100.0
const STACK_SIZE := 20
const ERUPTION_CYCLE := 240.0
const WARNING_AT := 215.0
const ERUPTING_AT := 225.0
const TOOLS := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]

const HEART := "\u2665"
const HEART_EMPTY := "\u2661"
const SUN := "\u2600"
const MOON := "\u263e"

const TEXT := {
	"et": {
		"night": "\u00d6\u00f6", "day": "P\u00e4ev",
		"speed": "\u27a4 KIIRUS ", "peace": "\u2767 LOOMAS\u00d5BER ",
		"warning": "VULKAAN M\u00dcRISEB \u2014 HOIA EEMALE!", "erupting": "VULKAAN PURSKAB!",
		"heat": "\u2600 KUUMUS ", "water": "% \u00b7 VESI ",
		"protected": "Ajutine kaitse", "health": "Elupunktid", "protection": "\u25c8 Ajutine kaitse \u00b7 ",
		"points": " OSKUSPUNKTI", "level": "Tase ", "level_keys": " \u00b7 I / View",
		"continues": "Sinu seiklus j\u00e4tkub", "journal": " \u00b7 Seiklusp\u00e4evik \u2191",
		"keyboard": "KLAVIATUUR + HIIR", "pad": "XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST",
		"craft_first": "Meisterda k\u00f5igepealt see t\u00f6\u00f6riist.",
		"tools": ["K\u00e4si", "Kirves", "Kirka", "Vibu", "T\u00f5rvik", "\u00d5ng"],
	},
	"en": {
		"night": "Night", "day": "Day",
		"speed": "\u27a4 SPEED ", "peace": "\u2767 ANIMAL FRIEND ",
		"warning": "THE VOLCANO RUMBLES \u2014 STAY BACK!", "erupting": "VOLCANO ERUPTING!",
		"heat": "\u2600 HEAT ", "water": "% \u00b7 WATER ",
		"protected": "Temporary protection", "health": "Health", "protection": "\u25c8 Temporary protection \u00b7 ",
		"points": " SKILL POINTS", "level": "Level ", "level_keys": " \u00b7 I / View",
		"continues": "Your adventure continues", "journal": " \u00b7 Adventure journal \u2191",
		"keyboard": "KEYBOARD + MOUSE", "pad": "XBOX \u00b7 VIEW BAG \u00b7 Y BUILD \u00b7 RT TOOL",
		"craft_first": "Craft this tool first.",
		"tools": ["Hand", "Axe", "Pickaxe", "Bow", "Torch", "Fishing rod"],
	},
}

## The text index.html starts the controller line with (src/index.html).
const PAGE_CONTROLLER := "KLAVIATUUR + HIIR"


# ---------- The hearts ----------

## model.js:79.
static func max_health(combat: int, charm: bool, guardian: bool) -> int:
	return 5 + combat + (1 if charm else 0) + (3 if guardian else 0)


## :479. A heart is full while its index is below the health, so 2.5 shows three.
static func hearts_text(health: float, maximum: int) -> String:
	var parts: PackedStringArray = []
	for i in range(maximum):
		parts.append(HEART if float(i) < health else HEART_EMPTY)
	return " ".join(parts)


## :487. The health is printed as JavaScript prints a number.
static func hearts_label(health: float, maximum: int, invulnerable: float, lang: String) -> String:
	return "%s / %d \u00b7 %s" % [Options.js_number_text(health), maximum, TEXT[lang]["protected"] if invulnerable > 0.0 else TEXT[lang]["health"]]


# ---------- Food, clock, effects ----------

## :479. The bar's width is the raw value; the text is rounded up.
static func food(hunger: float) -> Dictionary:
	return {"width": Options.js_number_text(hunger) + "%", "text": "%d%%" % int(ceil(hunger))}


## :480. Day until 300 s, then night until 360 s; the clock counts down to the
## next change, rounded up to the second.
static func clock(time: float, day: int, lang: String) -> Dictionary:
	var night := time >= NIGHT_AT
	var left := int(ceil((DAY_ENDS if night else NIGHT_AT) - time))
	var label: String = ("%d. p\u00e4ev" % day) if lang == "et" else ("Day %d" % day)
	var clock_text := "%s \u00b7 %d:%02d" % [TEXT[lang]["night"] if night else TEXT[lang]["day"], int(floor(left / 60.0)), left % 60]
	return {"sun": MOON if night else SUN, "day": label, "time": clock_text}


## model.js:250.
static func eruption_phase(age: float) -> String:
	var t := fmod(age, ERUPTION_CYCLE)
	if t >= ERUPTING_AT:
		return "erupting"
	if t >= WARNING_AT:
		return "warning"
	return "quiet"


## :480. One line each for speed, the animal friend, the volcano (outdoors in
## the volcano, not quiet) and the desert (outdoors in the desert).
static func effect_lines(speed: float, peace: float, outside: bool, biome: String, world_age: float, heat: float, thirst: float, lang: String) -> String:
	var t: Dictionary = TEXT[lang]
	var lines: PackedStringArray = []
	if speed > 0.0:
		lines.append("%s%d s" % [t["speed"], int(ceil(speed))])
	if peace > 0.0:
		lines.append("%s%d s" % [t["peace"], int(ceil(peace))])
	if outside and biome == "volcano" and eruption_phase(world_age) != "quiet":
		lines.append(t["warning"] if eruption_phase(world_age) == "warning" else t["erupting"])
	if outside and biome == "desert":
		lines.append("%s%d%s%d%%" % [t["heat"], int(ceil(heat)), t["water"], int(ceil(thirst))])
	return "\n".join(lines)


## :488.
static func protection_line(invulnerable: float, lang: String) -> String:
	if invulnerable <= 0.0:
		return ""
	return "%s%d s" % [TEXT[lang]["protection"], int(ceil(invulnerable))]


## :490. Full at a flash of 0.55 s and more than full above it.
static func overlay_opacity(damage_flash: float) -> String:
	return Options.js_number_text(maxf(0.0, damage_flash / FLASH_FULL))


## Everything updateHUD writes that this slice covers, for one frame.
## `s` keys: health, max_health, hunger, time, day, speed, peace, outside,
## biome, world_age, heat, thirst, invulnerable, damage_flash, paused, down.
static func hud(s: Dictionary, lang: String) -> Dictionary:
	var f := food(s.hunger)
	var c := clock(s.time, int(s.day), lang)
	return {
		"hearts": hearts_text(s.health, int(s.max_health)), "hearts_hurt": s.damage_flash > 0.0, "hearts_protected": s.invulnerable > 0.0,
		"hearts_label": hearts_label(s.health, int(s.max_health), s.invulnerable, lang),
		"food_width": f.width, "food_text": f.text, "sun": c.sun, "day": c.day, "time": c.time,
		"effects": effect_lines(s.speed, s.peace, s.outside, s.biome, s.world_age, s.heat, s.thirst, lang),
		"protection": protection_line(s.invulnerable, lang), "overlay": overlay_opacity(s.damage_flash),
		# :483. The prompt is never empty in 0.6 (its last choice is the jump
		# prompt), so the line hides only in a menu and while Simm is down.
		# 0.6 draws the HUD with a menu open only when the language changes
		# (:23); otherwise the line keeps the last frame's state (:882), so a
		# caller passes `paused` true only for such a redraw.
		"interaction_hidden": bool(s.paused) or bool(s.down),
	}


# ---------- refresh: the hotbar, the bag, the points, the level, the journal ----------

## :210. One slot per tool in 0.6's order; the selected one is active, the
## ones not owned are locked. `key` is the number on the slot.
static func hotbar(owned: Array, tool: int, lang: String) -> Array:
	var out := []
	for i in range(TOOLS.size()):
		var cls := "tool-slot"
		if tool == i:
			cls += " active"
		if not (TOOLS[i] in owned):
			cls += " locked"
		var name: String = TEXT[lang]["tools"][i]
		out.append({"cls": cls, "title": name, "label": name, "pressed": "true" if tool == i else "false", "key": i + 1, "tool": TOOLS[i]})
	return out


## :211, model.js:83. Each item takes one slot per 20, rounded up.
static func bag_count(inventory: Dictionary, bag_slots: int) -> String:
	var used := 0
	for v in inventory.values():
		used += int(ceil(float(v) / STACK_SIZE))
	return "%d/%d" % [used, bag_slots]


## :212-215.
static func refresh(owned: Array, tool: int, inventory: Dictionary, bag_slots: int, points: int, level: int, journal_title, lang: String) -> Dictionary:
	var t: Dictionary = TEXT[lang]
	return {
		"hotbar": hotbar(owned, tool, lang), "bag": bag_count(inventory, bag_slots),
		"points": "%d%s" % [points, t["points"]], "has_points": points > 0,
		"level": "%s%d%s" % [t["level"], level, t["level_keys"]],
		"journal": (journal_title if journal_title != null and journal_title != "" else t["continues"]) + t["journal"],
	}


## :342. Steps the given way, skipping tools not owned; with none owned in that
## direction it comes round to where it started.
static func cycle_tool(owned: Array, tool: int, d: int) -> int:
	var n := TOOLS.size()
	for i in range(n):
		tool = (tool + d + n) % n
		if TOOLS[tool] in owned:
			break
	return tool


## :341. A tool not owned is refused with a toast and the selection stays.
static func select_tool(owned: Array, tool: int, i: int) -> Dictionary:
	if i >= 0 and i < TOOLS.size() and TOOLS[i] in owned:
		return {"tool": i, "refused": false}
	return {"tool": tool, "refused": true}


# ---------- What 0.6 keeps between frames ----------

class Hud:
	var toast_text := ""
	var toast_hidden := true
	var toast_time := 0.0
	var damage_flash := 0.0
	var invulnerable := 0.0
	var controller_text := PAGE_CONTROLLER
	var controller_writes := 0
	var tracker_cache := ""
	var tracker_text := ""
	var tracker_writes := 0

	## :123. The newest toast replaces the last and gets the full 4 s. The text
	## comes in the player's language from the package that raises it.
	func notify(text: String) -> void:
		toast_text = text
		toast_hidden = false
		toast_time = TOAST_SECONDS

	## :492. Runs at the start of every frame the game updates: only with the
	## game started, no menu open and the art loaded (:882). In a menu nothing
	## here counts down.
	func frame(dt: float) -> void:
		toast_time -= dt
		if toast_time <= 0.0:
			toast_hidden = true
		damage_flash = maxf(0.0, damage_flash - dt)
		invulnerable = maxf(0.0, invulnerable - dt)

	## :545-546. Written only when the text changes.
	func controller(pad: bool, lang: String) -> void:
		var want: String = TEXT[lang]["pad"] if pad else TEXT[lang]["keyboard"]
		if controller_text != want:
			controller_text = want
			controller_writes += 1

	## :587. Written only when the tracked text changes; changeLanguage (:23)
	## clears the cache.
	func track(title: String, text: String) -> void:
		var t := title + " \u00b7 " + text
		if t == tracker_cache:
			return
		tracker_cache = t
		tracker_text = t
		tracker_writes += 1

	func language_changed() -> void:
		tracker_cache = ""
