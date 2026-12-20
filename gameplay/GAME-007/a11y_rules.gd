## GAME-007 fifth slice: the accessibility attributes browser 0.6 writes, the
## focus outline its style sheet gives, and its one reduced-motion rule, as
## rules a Godot port can check its own menus against.
##
## Read from src/game.js, src/index.html and src/style.css, and checked against
## the page in headless Chromium (fixtures/a11y_route.json):
## - the page language: src/index.html says lang="et"; applyStaticLanguage
##   (game.js:22) sets it to the game's language once the page has loaded;
## - the static copy (game.js:17-21): every text node of the body outside
##   script, style and canvas, every aria-label and title attribute, and the
##   page title, each kept as its Estonian source and run through tr() at each
##   language change;
## - the menu tabs (game.js:59): role tab, aria-selected, tabIndex 0 on the
##   open tab and -1 on the others, drawn only for the six main menus;
## - the tool slots (game.js:210): title and aria-label are the tool's name,
##   aria-pressed is whether it is the tool in hand;
## - the bag slots (game.js:69): aria-label is the item's name and the count of
##   that stack, at most 20, one slot per stack in the inventory's order;
## - the recipes (game.js:278): aria-disabled and data-available from the
##   recipe's blocking reason; the filters (game.js:275): aria-pressed;
## - the skills (game.js:304): aria-label is the skill's name; the language
##   rows (game.js:289) and the title's language buttons (game.js:22):
##   aria-pressed;
## - the hearts (game.js:486): their aria-label is hud_rules.gd's
##   hearts_label (third slice), checked here against the page;
## - the live regions: role status on #protectionStatus and #toast
##   (index.html), on the bag's feedback line with aria-live polite (game.js:65)
##   and on the recipe's state line (game.js:259);
## - icons: item icons are canvases or svgs with aria-hidden (game.js:231),
##   as are the title portrait and the menu dioramas.
##
## The seventh slice adds, from game.js and checked against
## fixtures/menus_route.json:
## - the pad focus scroll (game.js:170): the box that holds the pad-focused
##   button scrolls only when the button is less than 8 px inside it, and then
##   so that it ends 12 px inside; moveMenu calls it only when it finds a
##   button in that direction (game.js:187), and openModal calls it for every
##   menu but help and the journal (game.js:338);
## - the map's label (game.js:591), Estonian in both languages;
## - the menus with no pad-focusable button, where the focus goes to Close
##   (game.js:165), and the menus whose buttons carry no aria attribute.
##
## The eighth slice adds, from game.js and checked against
## fixtures/scroll_route.json:
## - the right stick in a paused menu (game.js:553): past 0.25 it moves one
##   panel by 12 px times the stick at each pad read, and readPad runs once per
##   frame (game.js:882). The panel is #modalDetail in skills, #recipeDetail in
##   the four workbench kinds and #modalContent in every other menu. The
##   browser keeps whole pixels: the nearest one, between 0 and the end;
## - the d-pad or the left stick past 0.40 in a menu with no pad button
##   (game.js:556 to 559): #modalContent moves 110 px per step, once on the
##   press, again 260 ms later and then every 85 ms while it is held, each on
##   the first frame at or after that time;
## - a menu opened again (game.js:132, 284 and 338): it starts from the scroll
##   it was left at, then focuses the button with the saved data-key, else the
##   first ready recipe, else the first button, and the pad focus scroll above
##   runs from there. The pause menu's buttons have no data-key (game.js:290).
##
## Plain GDScript on RefCounted; no scene, no autoload.

const I18n := preload("res://i18n_rules.gd")

const HTML_LANG := "et"
const MAIN_TABS := ["bag", "journal", "craft", "build", "skills", "map"]
const TAB_NAMES := ["SELJAKOTT", "\u00dcLESANDED", "MEISTERDAMINE", "EHITAMINE", "OSKUSED", "KAART"]
const STACK_SIZE := 20

## The elements with role status, and the one with aria-live.
const STATUS_IDS := ["protectionStatus", "toast", "bagFeedback"]
const STATUS_CLASSES := ["recipe-state"]
const LIVE_POLITE := ["bagFeedback"]

## The focus outline as Chromium computes it at 1280 x 720
## [style, width, colour, offset]:
## - a focused button: style.css:2 `button:focus-visible,.pad-focused`
##   {outline:3px solid #f7d678 !important; outline-offset:3px};
## - a focused recipe: the same colour, offset 0 from style.css:61, whose own
##   colour #ffe6a1 has no !important and so never shows;
## - the pause menu's own colour #f6d58b (style.css:7) never shows either;
## - an element that keeps the pad-focused class without the focus (the menu is
##   closed and the element hidden) gets style.css:7's `.pad-focused`
##   {outline:3px solid #f2d787 !important; outline-offset:2px};
## - the play area (canvas#game, tabindex 0) has `canvas{outline:none}`, so a
##   keyboard focus there shows no outline.
const FOCUS_BUTTON := ["solid", "3px", "rgb(247, 214, 120)", "3px"]
const FOCUS_RECIPE := ["solid", "3px", "rgb(247, 214, 120)", "0px"]
const PAD_FOCUSED_UNFOCUSED := ["solid", "3px", "rgb(242, 215, 135)", "2px"]
const PAD_FOCUSED_UNFOCUSED_RECIPE := ["solid", "3px", "rgb(242, 215, 135)", "0px"]
const CANVAS_OUTLINE_STYLE := "none"
const UNSHOWN_COLOURS := ["#ffe6a1", "#f6d58b"]

## The map (game.js:591) is a canvas with aria-label "Maailmakaart" inside the
## text extraMenu passes to tr(). The label stays Estonian in English for two
## reasons: tr() keeps every piece that is a tag (i18n_rules.gd split_tags),
## and the table has no entry for the word; its "Maailm" (i18n.js:516) does not
## match inside a longer word (the no-letter-after test, i18n.js:526).
const MAP_LABEL := "Maailmakaart"
const MAP_SOURCE := "<canvas id=\"worldMap\" width=\"1536\" height=\"1152\" aria-label=\"Maailmakaart\"></canvas>"

## Canvases with aria-hidden besides the item icons: the title portrait and the
## NPC portrait (game.js:605).
const HIDDEN_CANVAS_IDS := ["titlePortrait", "npcPortrait"]

## Menus that open with no pad-focusable button: focusMenu puts the keyboard
## focus on Close (game.js:165).
const NO_BUTTON_MENUS := ["journal", "map", "help"]

## Menus whose buttons carry none of role, aria-label, aria-pressed,
## aria-selected, aria-disabled, aria-hidden, aria-live, tabindex or title.
## In the bag only the drop button is like this.
const PLAIN_BUTTON_MENUS := ["pause", "newgame", "npc", "chest", "whale"]
const PLAIN_BAG_BUTTONS := ["bagDrop"]

## The pad focus scroll (game.js:170).
const SCROLL_INSIDE := 8.0
const SCROLL_MARGIN := 12.0
const NO_SCROLL_ON_OPEN := ["help", "journal"]

## The pad's scroll in a paused menu (game.js:553 to 559).
const STICK_DEAD := 0.25
const STICK_STEP := 12.0
const PAGE_STEP := 110.0
const LEFT_STICK_MOVE := 0.40
const REPEAT_FIRST_MS := 260.0
const REPEAT_NEXT_MS := 85.0
const WORKBENCH_KINDS := ["craft", "build", "fire", "furnace"]
## Menus whose buttons the source gives no data-key, so opening one again
## cannot find the button it was left on.
const UNKEYED_MENUS := ["pause"]

## The one reduced-motion rule (style.css:16): the title art's float animation
## stops. game.js does not read the setting.
const TITLE_ART_ANIMATION := "title-float"


## The page's lang attribute: index.html's before applyStaticLanguage runs, the
## game's language after.
static func page_lang(language: String, applied: bool) -> String:
	return language if applied else HTML_LANG


## The menu tabs for an open menu: none unless it is one of the six main menus.
static func tabs(menu_kind, table, lang: String) -> Array:
	var out: Array = []
	if not MAIN_TABS.has(menu_kind):
		return out
	for i in MAIN_TABS.size():
		var open: bool = MAIN_TABS[i] == menu_kind
		out.append({"role": "tab", "selected": "true" if open else "false", "tabindex": "0" if open else "-1",
			"text": table.tr_text(TAB_NAMES[i], lang)})
	return out


## The hotbar: one slot per tool, in the tools' order. `tool_names` are the
## names in the language shown; `owned` the tool ids in the save.
static func tool_slots(tool_ids: Array, tool_names: Array, owned: Array, tool: int) -> Array:
	var out: Array = []
	for i in tool_ids.size():
		var cls := "tool-slot" + (" active" if tool == i else "") + ("" if owned.has(tool_ids[i]) else " locked")
		out.append({"cls": cls, "label": tool_names[i], "title": tool_names[i], "pressed": "true" if tool == i else "false"})
	return out


## The bag's slots: for each item with a count above 0, in the inventory's order,
## one slot per stack of up to 20.
static func bag_labels(inventory: Dictionary, names: Dictionary) -> Array:
	var out: Array = []
	for k in inventory:
		var n := int(inventory[k])
		while n > 0:
			out.append("%s %d" % [names.get(k, k), mini(n, STACK_SIZE)])
			n -= STACK_SIZE
	return out


## A recipe button's attributes from its blocking reason ("" when it can be made).
static func recipe_attrs(reason: String) -> Dictionary:
	return {"aria_disabled": "true" if reason != "" else "false", "available": "true" if reason == "" else "false"}


## A filter button: pressed when it is the filter in use.
static func filter_pressed(id: String, filter: String) -> String:
	return "true" if id == filter else "false"


## The language buttons: pressed is the language in use.
static func language_pressed(language: String) -> Dictionary:
	return {"en": "true" if language == "en" else "false", "et": "true" if language == "et" else "false"}


## The outline a shown element gets: focused or only pad-focused, recipe or not.
static func outline(focused: bool, recipe: bool) -> Array:
	if focused:
		return FOCUS_RECIPE if recipe else FOCUS_BUTTON
	return PAD_FOCUSED_UNFOCUSED_RECIPE if recipe else PAD_FOCUSED_UNFOCUSED


## The title art's animation with reduced motion on or off.
static func title_art_animation(reduce: bool) -> String:
	return "none" if reduce else TITLE_ART_ANIMATION


## Whether openModal scrolls to the pad-focused button (game.js:338).
static func scrolls_on_open(kind: String) -> bool:
	return not NO_SCROLL_ON_OPEN.has(kind)


## The box's scrollTop after focusMenu with scroll on (game.js:170). `box` and
## `bounds` are [top, bottom] of the button and of the box before the scroll.
## The browser keeps scrollTop between 0 and scroll_height - client_height and,
## at device scale 1, in whole pixels.
static func menu_scroll(scroll_top: float, box: Array, bounds: Array, scroll_height: float, client_height: float) -> int:
	return roundi(menu_scroll_raw(scroll_top, box, bounds, scroll_height, client_height))


## The same before the browser rounds it to a whole pixel.
static func menu_scroll_raw(scroll_top: float, box: Array, bounds: Array, scroll_height: float, client_height: float) -> float:
	var st := scroll_top
	if float(box[0]) < float(bounds[0]) + SCROLL_INSIDE:
		st -= float(bounds[0]) - float(box[0]) + SCROLL_MARGIN
	elif float(box[1]) > float(bounds[1]) - SCROLL_INSIDE:
		st += float(box[1]) - float(bounds[1]) + SCROLL_MARGIN
	return clampf(st, 0.0, maxf(0.0, scroll_height - client_height))


## A d-pad move in a menu: moveMenu calls focusMenu only when it finds a button
## that way (game.js:187); with none, the focus and the scroll stay.
static func pad_move_scroll(scroll_top: float, found: bool, box: Array, bounds: Array, scroll_height: float, client_height: float) -> int:
	if not found:
		return roundi(scroll_top)
	return menu_scroll(scroll_top, box, bounds, scroll_height, client_height)


## The panel the right stick moves in a paused menu (game.js:553).
static func stick_panel(kind: String) -> String:
	if kind == "skills":
		return "modalDetail"
	if WORKBENCH_KINDS.has(kind):
		return "recipeDetail"
	return "modalContent"


## The panel's scrollTop after one pad read with the right stick at ay.
## The browser stores the nearest whole pixel, between 0 and max_scroll.
static func stick_scroll(scroll_top: float, ay: float, max_scroll: float) -> int:
	if absf(ay) <= STICK_DEAD:
		return roundi(scroll_top)
	return int(clampf(floorf(scroll_top + STICK_STEP * ay + 0.5), 0.0, maxf(0.0, max_scroll)))


## The direction of a pad read in a paused menu: the d-pad first (up, down,
## left, right), else the left stick past 0.40 along its larger axis, the
## vertical one on a tie. Returns [] for none.
static func pad_direction(up: bool, down: bool, left: bool, right: bool, lx: float, ly: float) -> Array:
	if up:
		return [0, -1]
	if down:
		return [0, 1]
	if left:
		return [-1, 0]
	if right:
		return [1, 0]
	if maxf(absf(lx), absf(ly)) > LEFT_STICK_MOVE:
		if absf(ly) >= absf(lx):
			return [0, int(signf(ly))]
		return [int(signf(lx)), 0]
	return []


## #modalContent after one page step in a menu with no pad button.
static func page_scroll(scroll_top: float, dir_y: int, max_scroll: float) -> int:
	return int(clampf(roundf(scroll_top + PAGE_STEP * dir_y), 0.0, maxf(0.0, max_scroll)))


## The step timing of a held direction, one call per pad read. state holds
## "key" (the last direction as text, "" for none) and "repeat_at" (ms).
## Returns true when this read moves. openModal resets both (game.js:286).
static func repeat_step(state: Dictionary, direction: Array, now_ms: float) -> bool:
	var key := "" if direction.is_empty() else "%d,%d" % [direction[0], direction[1]]
	var moved := false
	if key != "" and key != str(state.get("key", "")):
		moved = true
		state["repeat_at"] = now_ms + REPEAT_FIRST_MS
	elif key != "" and now_ms >= float(state.get("repeat_at", 0.0)):
		moved = true
		state["repeat_at"] = now_ms + REPEAT_NEXT_MS
	state["key"] = key
	if key == "":
		state["repeat_at"] = 0.0
	return moved


## The button a menu opened again focuses (game.js:338): the saved key's
## button, else the first ready one, else the first. keys holds each pad
## button's data-key ("" for none), ready whether each is data-available true.
static func reopen_index(saved_key: String, keys: Array, ready: Array) -> int:
	if saved_key != "":
		var keep := keys.find(saved_key)
		if keep >= 0:
			return keep
	var first_ready := ready.find(true)
	return first_ready if first_ready >= 0 else 0

