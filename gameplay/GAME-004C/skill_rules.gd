extends RefCounted
## GAME-004C: browser 0.6 skill progression and the skill menu rules, as static functions.
##
## A progression is a plain Dictionary:
##   {level: int, xp: int, points: int, health: int, skills: {id: rank}}
## Every function returns a new Dictionary and never changes the one it was given.
## Nothing here reads files, the clock, input or a scene. The caller owns saving.
##
## Copied from browser 0.6 (src/model.js and src/game.js, sha256 in fixtures/browser_rules.json):
## - XP and levels: gainXP, model.js:78. A level needs level × 35 XP; the rest carries over,
##   through as many levels as it covers; each level gives 1 point.
## - The 13 skills: model.js:61-75, in this order. canUpgrade and upgrade: model.js:80-81.
## - Max health: model.js:79. Learning adds the change in max health to current health.
## - Menu: the panel text (game.js:192-197), the node marks (game.js:304), focus moves
##   (game.js:173-188), the pad repeat (game.js:553-561) and the focus kept per tab
##   (game.js:132, :284, :338).

const XP_STEP := 35

## Browser order (model.js:61-75). The menu lists them per branch in this order.
const SKILLS := [
	{"id": "combat", "branch": "combat", "requires": "", "max": 3},
	{"id": "quickdraw", "branch": "combat", "requires": "combat", "max": 1},
	{"id": "guardian", "branch": "combat", "requires": "combat", "max": 1},
	{"id": "craft", "branch": "craft", "requires": "", "max": 3},
	{"id": "mason", "branch": "craft", "requires": "craft", "max": 1},
	{"id": "smelter", "branch": "craft", "requires": "craft", "max": 1},
	{"id": "gather", "branch": "gather", "requires": "", "max": 3},
	{"id": "logger", "branch": "gather", "requires": "gather", "max": 1},
	{"id": "angler", "branch": "gather", "requires": "gather", "max": 1},
	{"id": "star", "branch": "star", "requires": "", "max": 3},
	{"id": "frost", "branch": "star", "requires": "star", "max": 1},
	{"id": "leap", "branch": "gather", "requires": "gather", "max": 2},
	{"id": "helper", "branch": "star", "requires": "star", "max": 1},
]
const BRANCHES := ["combat", "craft", "gather", "star"]
const ROOTS := ["combat", "craft", "gather", "star"]

## Every gainXP call in browser 0.6 with its amount. names_point: the same statement says
## "Uus oskuspunkt!" when the level goes up. Only felling a resource does (game.js:352).
const XP_SOURCES := [
	{"file": "src/game.js", "line": 269, "amount": 8, "names_point": false, "what": "craft_station"},
	{"file": "src/game.js", "line": 319, "amount": 8, "names_point": false, "what": "smelt"},
	{"file": "src/game.js", "line": 333, "amount": 8, "names_point": false, "what": "craft_item"},
	{"file": "src/game.js", "line": 333, "amount": 12, "names_point": false, "what": "craft_tool"},
	{"file": "src/game.js", "line": 350, "amount": 4, "names_point": false, "what": "stump"},
	{"file": "src/game.js", "line": 352, "amount": 10, "names_point": true, "what": "fell"},
	{"file": "src/game.js", "line": 386, "amount": 55, "names_point": false, "what": "crystal"},
	{"file": "src/game.js", "line": 391, "amount": 35, "names_point": false, "what": "nups"},
	{"file": "src/game.js", "line": 417, "amount": 8, "names_point": false, "what": "defeat"},
	{"file": "src/game.js", "line": 454, "amount": 5, "names_point": false, "what": "build"},
	{"file": "src/game.js", "line": 508, "amount": 20, "names_point": false, "what": "night"},
	{"file": "src/game.js", "line": 511, "amount": 8, "names_point": false, "what": "fish"},
	{"file": "src/game.js", "line": 516, "amount": 35, "names_point": false, "what": "shelter"},
	{"file": "src/game.js", "line": 611, "amount": 20, "names_point": false, "what": "whale"},
	{"file": "src/model.js", "line": 146, "amount": 10, "names_point": false, "what": "harvest"},
	{"file": "src/model.js", "line": 179, "amount": 35, "names_point": false, "what": "npc_request"},
	{"file": "src/model.js", "line": 198, "amount": 2, "names_point": false, "what": "loose_item"},
	{"file": "src/model.js", "line": 232, "amount": 25, "names_point": false, "what": "rainbow"},
]

## Pad menu input (game.js:555-560): D-pad or left stick past 0.40 on its larger axis.
## The first move is at once, the next after 260 ms, then every 85 ms while held.
const STICK_THRESHOLD := 0.40
const REPEAT_FIRST_MS := 260
const REPEAT_NEXT_MS := 85

## Node rectangles at 1920 × 1080 as Chromium drew browser 0.6 (fixtures/browser_menu.json).
## Focus moves left and right by these centres; up and down by the tree (game.js:176-180).
## A caller with its own layout passes one with the same keys.
const LAYOUT_1920 := {
	"combat": {"cx": 232, "cy": 453, "w": 306, "h": 123},
	"quickdraw": {"cx": 232, "cy": 602, "w": 306, "h": 123},
	"guardian": {"cx": 232, "cy": 735, "w": 306, "h": 123},
	"craft": {"cx": 552, "cy": 453, "w": 306, "h": 123},
	"mason": {"cx": 552, "cy": 602, "w": 306, "h": 123},
	"smelter": {"cx": 552, "cy": 735, "w": 306, "h": 123},
	"gather": {"cx": 872, "cy": 453, "w": 306, "h": 123},
	"logger": {"cx": 872, "cy": 602, "w": 306, "h": 123},
	"angler": {"cx": 872, "cy": 735, "w": 306, "h": 123},
	"leap": {"cx": 872, "cy": 869, "w": 306, "h": 123},
	"star": {"cx": 1192, "cy": 453, "w": 306, "h": 123},
	"frost": {"cx": 1192, "cy": 602, "w": 306, "h": 123},
	"helper": {"cx": 1192, "cy": 735, "w": 306, "h": 123},
}

## Text as browser 0.6 shows it (game.js:192-197, :287-288, :295, :304; i18n.js for English).
const TEXT := {
	"et": {
		"names": {"combat": "Vapper seikleja", "quickdraw": "Täpsuslask", "guardian": "Kindel süda", "craft": "Nutikas meister", "mason": "Kivimeister", "smelter": "Ahjumeister", "gather": "Metsa sõber", "logger": "Puuraidur", "angler": "Kalameister", "star": "Täheleiutaja", "frost": "Täheudu", "leap": "Kõrge hüpe", "helper": "Usin abiline"},
		"descriptions": {
			"combat": "+1 löögijõudu ja üks lisasüda igal astmel.",
			"quickdraw": "Vibu laeb 35% kiiremini ning laetud nool teeb rohkem kahju.",
			"guardian": "Kolm lisasüdant. Pikem puutumatus pärast pihta saamist.",
			"craft": "Meisterdamine ja ehitamine maksab iga astmega 10% vähem.",
			"mason": "Sulatusahjust saad kaks korda rohkem kiviplaate.",
			"smelter": "Puit põleb ahjus ja lõkkes kaks korda kauem.",
			"gather": "Korjad rohkem materjale ning tööriistad töötavad kiiremini.",
			"logger": "Igast puust saad veel kaks puitu. Kännud annavad kolm puitu.",
			"angler": "Iga õnnestunud püügiga saad kaks kala.",
			"star": "Nups aeglustab lähedasi vastaseid tugevamalt ja töötab kiiremini.",
			"frost": "Nupsi aeglustav aura ulatub kaugemale.",
			"leap": "Iga aste lubab hüpata ühe maapinna astme võrra kõrgemale.",
			"helper": "Baasi jäetud Nups toob kaks korda rohkem marju.",
		},
		"branches": {"combat": "VÕITLUS", "craft": "MEISTERDAMINE", "gather": "KORJAMINE", "star": "TÄHELEIUTAMINE"},
		"title": "Vali oma rada", "level": "TASE %d", "points_line": "✦ %d oskuspunkti", "rank": "Aste %d / %d",
		"locked": "Kõigepealt õpi: %s", "full": "See oskus on täielikult õpitud.", "no_points": "Järgmise tasemega teenid uue oskuspunkti.",
		"can": "Sul on %d oskuspunkti. Õpi, et oma seiklust muuta.",
		"button_locked": "Esmalt põhioskus", "button_full": "Õpitud", "button_no_points": "Vajad oskuspunkti", "button_can": "A / Enter · Õpi (1 punkt)",
		"learned": "Õppisid uue oskuse!", "new_point": " · Uus oskuspunkt!",
	},
	"en": {
		"names": {"combat": "Brave adventurer", "quickdraw": "Quick draw", "guardian": "Steady heart", "craft": "Clever crafter", "mason": "Stoneworker", "smelter": "Fire keeper", "gather": "Forest friend", "logger": "Woodcutter", "angler": "Master angler", "star": "Star inventor", "frost": "Star mist", "leap": "High jump", "helper": "Eager helper"},
		"descriptions": {
			"combat": "+1 attack power and one extra heart per rank.",
			"quickdraw": "Your bow charges 35% faster and charged arrows deal more damage.",
			"guardian": "Three extra hearts. Longer protection after taking damage.",
			"craft": "Crafting and building cost 10% less per rank.",
			"mason": "Smelt twice as many stone slabs.",
			"smelter": "Wood burns twice as long in furnaces and campfires.",
			"gather": "Gather more materials and use tools faster.",
			"logger": "Get two extra wood per tree. Stumps yield three wood.",
			"angler": "Every successful catch yields two fish.",
			"star": "Nups slows nearby enemies more and works faster.",
			"frost": "Nups's slowing aura reaches farther.",
			"leap": "Each rank lets you jump one terrain level higher.",
			"helper": "Nups brings twice as many berries when left at camp.",
		},
		"branches": {"combat": "COMBAT", "craft": "CRAFTING", "gather": "GATHERING", "star": "STAR INVENTION"},
		"title": "Choose your path", "level": "LEVEL %d", "points_line": "✦ %d skill points", "rank": "Rank %d / %d",
		"locked": "Learn first: %s", "full": "This skill is fully learned.", "no_points": "Reach the next level to earn a skill point.",
		"can": "You have %d skill points. Learn a skill to shape your adventure.",
		"button_locked": "Learn the base skill first", "button_full": "Learned", "button_no_points": "Needs a skill point", "button_can": "A / Enter · Learn (1 point)",
		"learned": "You learned a new skill!", "new_point": " · New skill point!",
	},
}


# ---------------------------------------------------------------- progression

static func fresh() -> Dictionary:
	return {"level": 1, "xp": 0, "points": 0, "health": 5, "skills": {"combat": 0, "craft": 0, "gather": 0, "star": 0}}


static func xp_to_next(level: int) -> int:
	return level * XP_STEP


static func total_xp_to_reach(level: int) -> int:
	return XP_STEP * level * (level - 1) / 2


## gainXP (model.js:78): add, then level up while the XP covers the next step.
static func gain_xp(p: Dictionary, amount: int) -> Dictionary:
	var q := p.duplicate(true)
	q.xp = int(q.xp) + amount
	while int(q.xp) >= int(q.level) * XP_STEP:
		q.xp = int(q.xp) - int(q.level) * XP_STEP
		q.level = int(q.level) + 1
		q.points = int(q.points) + 1
	return q


static func node(id: String) -> Dictionary:
	for s in SKILLS:
		if s.id == id:
			return s
	return {}


static func rank(p: Dictionary, id: String) -> int:
	return int(p.get("skills", {}).get(id, 0))


## canUpgrade (model.js:80).
static func can_learn(p: Dictionary, id: String) -> bool:
	var n := node(id)
	if n.is_empty() or int(p.points) <= 0 or rank(p, id) >= int(n.max):
		return false
	return n.requires == "" or rank(p, n.requires) > 0


## Why the menu refuses, in the order the panel checks it (game.js:194-195):
## locked first, then full, then no points. "" when learning is allowed.
static func refusal(p: Dictionary, id: String) -> String:
	var n := node(id)
	if n.is_empty():
		return "unknown"
	if n.requires != "" and rank(p, n.requires) == 0:
		return "locked"
	if rank(p, id) >= int(n.max):
		return "full"
	if int(p.points) <= 0:
		return "no_points"
	return ""


## model.js:79. charm is the hunter's charm gear (+1 heart).
static func max_health(skills: Dictionary, charm := false) -> int:
	return 5 + int(skills.get("combat", 0)) + (1 if charm else 0) + (3 if int(skills.get("guardian", 0)) > 0 else 0)


## upgrade (model.js:81): spend 1 point, add 1 rank, add the change in max health to health.
## Refused: the progression comes back unchanged.
static func learn(p: Dictionary, id: String, charm := false) -> Dictionary:
	if not can_learn(p, id):
		return {"ok": false, "reason": refusal(p, id), "progression": p.duplicate(true)}
	var q := p.duplicate(true)
	var before := max_health(q.skills, charm)
	q.points = int(q.points) - 1
	q.skills[id] = rank(q, id) + 1
	q.health = int(q.health) + max_health(q.skills, charm) - before
	return {"ok": true, "reason": "", "progression": q}


## Ranks with every skill present, missing ones as 0. For comparing, not for saving.
static func ranks(p: Dictionary) -> Dictionary:
	var r := {}
	for s in SKILLS:
		r[s.id] = rank(p, s.id)
	return r


static func points_spent(p: Dictionary) -> int:
	var n := 0
	for s in SKILLS:
		n += rank(p, s.id)
	return n


static func total_ranks() -> int:
	var n := 0
	for s in SKILLS:
		n += int(s.max)
	return n


## A new game (game.js:199, model.js:9) starts here; death keeps the progression and sets
## health to the maximum (game.js:472).
static func after_death(p: Dictionary, charm := false) -> Dictionary:
	var q := p.duplicate(true)
	q.health = max_health(q.skills, charm)
	return q


# ---------------------------------------------------------------- checkpoint

const CHECKPOINT_FORMAT := "game004c-progression-1"


## A plain Dictionary that survives JSON. Skills keep the keys they have, as the browser
## save does (fresh roots plus every skill learned).
static func to_checkpoint(p: Dictionary) -> Dictionary:
	return {"format": CHECKPOINT_FORMAT, "level": int(p.level), "xp": int(p.xp), "points": int(p.points), "health": int(p.health), "skills": p.skills.duplicate()}


## Loading as game.js:36-38 does: the saved fields, and skills = fresh roots merged with the
## saved skills. Numbers come back as int even after JSON made them floats.
static func from_checkpoint(d: Dictionary) -> Dictionary:
	var p := fresh()
	for k in ["level", "xp", "points", "health"]:
		if d.has(k):
			p[k] = int(d[k])
	var saved: Dictionary = d.get("skills", {})
	for k in saved:
		p.skills[String(k)] = int(saved[k])
	return p


## Not a browser rule: values the browser would load without complaint but that no play
## could reach. For the PC to log, not to repair.
static func problems(p: Dictionary) -> Array:
	var out := []
	if int(p.level) < 1:
		out.append("level below 1")
	if int(p.xp) < 0 or int(p.xp) >= xp_to_next(int(p.level)):
		out.append("xp outside 0 to %d" % (xp_to_next(int(p.level)) - 1))
	if int(p.points) < 0:
		out.append("negative points")
	for s in SKILLS:
		var r := rank(p, s.id)
		if r < 0 or r > int(s.max):
			out.append("%s rank %d outside 0 to %d" % [s.id, r, s.max])
		if r > 0 and s.requires != "" and rank(p, s.requires) == 0:
			out.append("%s learned without %s" % [s.id, s.requires])
	if points_spent(p) + int(p.points) > int(p.level) - 1:
		out.append("more points than levels")
	return out


# ---------------------------------------------------------------- menu

static func node_mark(p: Dictionary, id: String) -> String:
	var n := node(id)
	if n.requires != "" and rank(p, n.requires) == 0:
		return "🔒"
	if rank(p, id) >= int(n.max):
		return "✓"
	if can_learn(p, id):
		return "+"
	return ""


## The node label as the browser renders it, trimmed: "1/3 · +", "0/1 · 🔒", "3/3 · ✓", "1/3".
static func node_rank_text(p: Dictionary, id: String) -> String:
	var n := node(id)
	var mark := node_mark(p, id)
	return "%d/%d" % [rank(p, id), int(n.max)] + ("" if mark == "" else " · " + mark)


## The node's CSS classes (game.js:302): owned with any rank, available when it can be
## learned, locked while its root has no rank. The PC can map these to its own styles.
static func node_class(p: Dictionary, id: String) -> String:
	var n := node(id)
	var locked: bool = n.requires != "" and rank(p, n.requires) == 0
	return "skill-node" + (" owned" if rank(p, id) > 0 else "") + (" available" if can_learn(p, id) else "") + (" locked" if locked else "")


static func panel(p: Dictionary, id: String, lang := "et") -> Dictionary:
	var t: Dictionary = TEXT[lang]
	var n := node(id)
	var why := refusal(p, id)
	var status := ""
	var button := ""
	match why:
		"locked":
			status = t.locked % t.names[n.requires]
			button = t.button_locked
		"full":
			status = t.full
			button = t.button_full
		"no_points":
			status = t.no_points
			button = t.button_no_points
		_:
			status = t.can % int(p.points)
			button = t.button_can
	return {
		"eyebrow": t.level % int(p.level), "title": t.title, "points_line": t.points_line % int(p.points),
		"branch": t.branches[n.branch], "name": t.names[id], "description": t.descriptions[id],
		"rank": t.rank % [rank(p, id), int(n.max)], "status": status, "button": button,
		"button_disabled": not can_learn(p, id), "node_rank": node_rank_text(p, id), "card": node_class(p, id),
	}


## The order the menu lists nodes: per branch, the root and then its children (game.js:297-307).
static func menu_order() -> Array:
	var out := []
	for b in BRANCHES:
		for s in SKILLS:
			if s.branch == b and s.requires == "":
				out.append(s.id)
		for s in SKILLS:
			if s.branch == b and s.requires != "":
				out.append(s.id)
	return out


## Focus when the tab opens: the node focused when the tab was last left, else the first
## node (game.js:338; skill nodes carry no data-available, so "first ready" never applies).
static func first_focus(remembered := "") -> String:
	if node(remembered).is_empty():
		return menu_order()[0]
	return remembered


## moveMenu (game.js:173-188) for the skills tab. dy: down from a root goes to its first
## child in SKILLS order; from a child, up or down goes to the nearest sibling more than 8 px
## that way by top edges, else up goes to the root; nothing else moves. dx: the node ahead
## with the lowest forward + 2.8 × sideways distance between centres, forward above 2 px.
static func move_focus(focus: String, dx: int, dy: int, layout: Dictionary = LAYOUT_1920) -> String:
	var order := menu_order()
	var n := node(focus)
	if n.is_empty() or not layout.has(focus):
		return focus
	var a: Dictionary = layout[focus]
	if dy != 0:
		var target := ""
		if dy > 0 and n.requires == "":
			for s in SKILLS:
				if s.requires == focus:
					target = s.id
					break
		elif n.requires != "":
			var best := ""
			var best_score := INF
			for id in order:
				var m := node(id)
				if m.requires != n.requires or not layout.has(id):
					continue
				var z: Dictionary = layout[id]
				if dy * (_top(z) - _top(a)) <= 8:
					continue
				var score: float = abs(_left(z) - _left(a)) * 3.0 + abs(_top(z) - _top(a))
				if score < best_score:
					best_score = score
					best = id
			target = best if best != "" else (n.requires if dy < 0 else "")
		return target if target != "" else focus
	var pick := focus
	var value := INF
	for id in order:
		if id == focus or not layout.has(id):
			continue
		var b: Dictionary = layout[id]
		var vx: float = float(b.cx) - float(a.cx)
		var vy: float = float(b.cy) - float(a.cy)
		var forward: float = dx * vx
		var side: float = abs(vy)
		if forward <= 2.0:
			continue
		var v := forward + side * 2.8
		if v < value:
			value = v
			pick = id
	return pick


static func _top(r: Dictionary) -> float:
	return float(r.cy) - float(r.h) / 2.0


static func _left(r: Dictionary) -> float:
	return float(r.cx) - float(r.w) / 2.0


## Moves a held direction makes in held_ms: at 0, then 260, then every 85 ms.
static func repeat_count(held_ms: int) -> int:
	if held_ms < 0:
		return 0
	if held_ms < REPEAT_FIRST_MS:
		return 1
	return 2 + (held_ms - REPEAT_FIRST_MS) / REPEAT_NEXT_MS


## Left stick to a menu direction (game.js:556): the larger axis past 0.40; ties go vertical.
static func stick_direction(x: float, y: float) -> Vector2i:
	if max(abs(x), abs(y)) <= STICK_THRESHOLD:
		return Vector2i.ZERO
	if abs(y) >= abs(x):
		return Vector2i(0, int(sign(y)))
	return Vector2i(int(sign(x)), 0)
