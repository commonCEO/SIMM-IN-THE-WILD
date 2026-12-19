## GAME-006: browser 0.6 region encounters and objectives as portable Godot 4 GDScript.
##
## Static functions over the same world Dictionary `w` that combat_rules.gd uses
## (a verbatim copy of GAME-004D's module sits next to this file). This module
## adds what 0.6 does around a fight in the regions: where the region creatures
## live, the eight journal objectives and the HUD lines, the NPC dialog and its
## one-time hand-in, picking up dropped loot, the whale game at sea and the
## rainbow (when and where it appears, and its gold), and stepping out of the
## boat. Each function copies one browser function; the line it copies is named
## above it. Numbers and the order of checks follow 0.6.
##
## Two opt-in switches are not 0.6, and both are off by default: the family
## placeholders (apply_family_placeholders) and a full-bag whale pearl kept in
## the boat (set_pearl_recovery). Every number they use is a Fable proposal,
## marked PROPOSED.
##
## Events go to w.log as strings, as in combat_rules.gd ("notify:<text>",
## "menu:<kind>", "save", "sound:<id>", "jump").
extends RefCounted

const Combat := preload("res://combat_rules.gd")

const TILE := 32
const NPC_RANGE := 44.0       # game.js:368
const DROP_RANGE := 40.0      # game.js:365
const RAINBOW_RANGE := 45.0   # game.js:372, model.js:232
const WHALE_RANGE := 240.0    # game.js:362
const WHALE := {"x": 183 * 32, "y": 64 * 32}   # model.js:1 WORLD.whale
const QUEST_XP := 35          # model.js:179
const WHALE_XP := 20          # game.js:611
const RAINBOW_XP := 25        # model.js:232
const RAINBOW_GOLD := 3       # model.js:232
const CHEST_RADIUS := 120.0   # model.js:129 nearbyChests

## game.js:97: five hostiles at tile corners, health set on the line itself.
const PLACED_HOSTILES := [["wolf", 24, 22], ["wolf", 40, 32], ["bear", 39, 12], ["skeleton", 49, 12], ["skeleton", 52, 8]]
## game.js:100: the region wildlife, at tile centres, health from creatureHealth.
const REGION_WILDLIFE := [["fox", 42, 45], ["fox", 58, 48], ["snowHare", 66, 18], ["snowHare", 77, 12],
	["arcticFox", 86, 18], ["polarBear", 84, 10], ["ibex", 62, 12], ["ibex", 93, 13], ["troll", 72, 20],
	["troll", 90, 9], ["jaguar", 43, 77], ["fox", 15, 68]]

## model.js:171-178
const NPCS := [
	{"id": "ranger", "name": "LEINA", "role": "Aednik", "age": 13, "x": 928, "y": 864,
		"request": {"carrot": 3}, "reward": {"herbs": 4, "wood": 8},
		"line": "TERE! SEEMNEST V\u00d5IB KASVADA SUUR IDEE.",
		"task": "KASVATA JA TOO KOLM PORGANDIT."},
	{"id": "miner", "name": "BRONKINGS", "role": "Sepp", "age": 22, "x": 1120, "y": 960,
		"request": {"iron": 2}, "reward": {"crystal": 2, "copper": 3},
		"line": "HEA T\u00d6\u00d6 ALGAB AUSAST KAUBAST.",
		"task": "TOO KAKS RAUAKANGI. AITAN SUL SEPANA EDASI J\u00d5UDA."},
	{"id": "trader", "name": "SALTY", "role": "Kalamees", "age": 27, "x": 4992, "y": 2048,
		"request": {"fish": 3}, "reward": {"iron": 3, "water": 5},
		"line": "MERI JUTUSTAB LUGUSID. VAALAD ON MEIE S\u00d5BRAD!",
		"task": "TOO KOLM KALA. IDAS OOTAB S\u00d5BRALIK VAAL."},
	{"id": "karjon", "name": "KARJON", "role": "R\u00e4ndur", "age": 165, "x": 1280, "y": 832,
		"request": {"bone": 3}, "reward": {"frostShard": 2, "wood": 10},
		"line": "165 AASTAT JA IKKA UUDISHIMULIK! KOOBAS PEIDAB END KAUGEL IDAS, M\u00c4GEDE L\u00d5UNASERVAS.",
		"task": "TOO KOLM LUUD LUUKEREDELT. KOOPA JAOKS VAJAD KIRKAT JA T\u00d5RVIKUT."},
	{"id": "anyo", "name": "ANYO", "role": "V\u00f5lur", "age": 36, "x": 1792, "y": 896,
		"request": {"crystal": 2}, "reward": {"star": 4, "magicFlower": 3},
		"line": "MA H\u00d5LJUN, SEST \u00d5PPIMINE EI PEA MAA K\u00dcLJES KINNI OLEMA.",
		"task": "TOO KAKS KRISTALLI. TASUKS T\u00c4HEMETALL JA V\u00d5LULILLED."},
	{"id": "diego", "name": "DIEGO", "role": "D\u017eunglipoiss", "age": 7, "x": 800, "y": 2880,
		"request": {"berries": 5}, "reward": {"banana": 5, "fiber": 6},
		"line": "PSST! MINU ROTT TUNNEB SIIN IGA PUUD. M\u00c4NGIME!",
		"task": "TOO VIIS MARJA MULLE JA MU ROTILE."},
]

## model.js:92-99, titles and texts; step 7 is built in quest_steps().
const QUEST_TITLES := ["Esimesed varud", "T\u00f6\u00f6riistad seikluseks", "Valgus pimeduses", "Metsa saladus",
	"S\u00f5ber t\u00e4htedelt", "Oma paik maailmas", "Kolm t\u00e4histaevast", "T\u00e4hemajakas"]
const QUEST_TEXTS := [
	"Korja maast oksi v\u00f5i raiu kirvega puud. Kogu viis puitu.",
	"Kivikirka vajab 3 puitu, 3 v\u00e4ikest kivi ja 1 taimekiudu. Kiud saad maitsetaimest; kirka valmista laual.",
	"Meisterda t\u00f5rvik: 2 puitu ja 1 taimekiud tahiks.",
	"K\u00fcsi Karjonilt vihjet. Koobas peitub kaugel idas, m\u00e4gede l\u00f5unaservas.",
	"Leia ida poolt meteoriit ja \u00fctle Nupsile tere.",
	"Vii Bronkingsile maja materjalid. Kolme p\u00e4eva p\u00e4rast astu oma koju.",
	"Ela \u00fcle kolm \u00f6\u00f6d. Seni \u00fcle elatud: %d/3.",
	"Sulata metallid ja ehita kristallist t\u00e4hemajakas \u2014 sinu baasi s\u00e4rav s\u00fcda.",
]
## model.js:203-207 firstPickaxeStep
const PICKAXE_DONE_TITLE := "Kivikirka valmis!"
const PICKAXE_DONE_TEXT := "J\u00e4rgmiseks meisterda t\u00f5rvik ja uuri koobast."
const PICKAXE_TITLE := "Sinu esimene kivikirka"
const PICKAXE_TEXT := "Korja oksi ja v\u00e4ikseid kive. Puit %d/3 \u00b7 Kivi %d/3 \u00b7 Maitsetaim %d/1 \u2192 Taimekiud %d/1. Tee maitsetaimest men\u00fc\u00fcs taimekiud; meisterda kirka laagri laual."

const MSG_ADVENTURE_GOES_ON := "Sinu seiklus j\u00e4tkub"          # game.js:215, :584
const MSG_JOURNAL_HINT := " \u00b7 Seiklusp\u00e4evik \u2191"       # game.js:215
const MSG_EXPLORE := "Avasta ja ehita oma maailma."                 # game.js:584
const MSG_NPC_THANKS := "AIT\u00c4H, SIMM! SA OLED TORE S\u00d5BER."  # game.js:605
const MSG_NPC_BYE := "HEAD SEIKLEMIST!"                             # game.js:605
const MSG_NPC_DONE_BUTTON := "\u00dcLESANNE TEHTUD"                 # game.js:605
const MSG_NPC_GIVE_BUTTON := "ANNA ASJAD JA V\u00d5TA TASU"          # game.js:605
const MSG_NPC_BAG_ROOM := "TEE SELJAKOTIS RUUMI."                   # game.js:605
const MSG_PICKED_UP := "Korjasid oma asjad \u00fcles."               # game.js:384
const MSG_BAG_IS_FULL := "Seljakott on t\u00e4is."                   # game.js:382, :384
const MSG_RAINBOW := "Leidsid vikerkaare l\u00f5pust kulda!"          # game.js:382
const MSG_WHALE_LABEL := "S\u00f5bralik vaalap\u00fc\u00fck"         # game.js:362
const MSG_WHALE_HELLO := "TERE, MERES\u00d5BER!"                     # game.js:609
const MSG_WHALE_HOLD := "HOIA M\u00c4RKI KULDSES ALAS"               # game.js:610
const MSG_WHALE_CAUGHT := "SAID HAKKAMA! VAAL OOTAB VABASTAMIST."    # game.js:616
const MSG_WHALE_RELEASE_HINT := "Vajuta A / Enter, et s\u00f5ber vabastada."  # game.js:616
const MSG_WHALE_THANKS := "VAAL LEHVITAB! LEIDSID MEREP\u00c4RLI."    # game.js:611
const MSG_WHALE_ESCAPED := "VAAL UJUS EDASI. PROOVI J\u00c4LLE!"      # game.js:617
const WHALE_ESCAPE_TIME := 35.0                                     # model.js:180
const MSG_RAINBOW_APPEARS := "Haruldane vikerkaar! Selle l\u00f5pus peitub kuld."   # game.js:506
const MSG_RAINBOW_LABEL := "Otsi vikerkaare l\u00f5pust kulda"      # game.js:372
const MSG_SHORE_TOO_FAR := "V\u00e4ljumiseks aeruta ranna l\u00e4hedale."   # game.js:636
const RAINBOW_CHECK_TIME := 90.0   # model.js:226, seconds into the 360 s day
const RAINBOW_DISTANCE := 320.0    # model.js:227
const RAINBOW_LIFE := 120.0        # model.js:229, seconds of worldAge
const SEA_X_TILES := 164           # model.js:1 WORLD.seaX
const WORLD_H_TILES := 144         # model.js:1 WORLD.height

## Not 0.6. Opt-in placeholders for the family notes on Codex's branch
## (docs/MATTIAS-NEW-IDEAS.md and docs/MATTIAS-BOSS-CONCEPTS.md). Positions,
## health and the reward are PROPOSED by Fable so the demo can be played; the
## notes leave all of them undefined.
const FAMILY_PENGUIN := {"placeholder": "penguin", "x": 70 * 32 + 16, "y": 15 * 32 + 16}   # PROPOSED: snow region
const FAMILY_BOSS := {"placeholder": "boss", "type": "troll", "x": 132 * 32 + 16, "y": 100 * 32 + 16,
	"hp": 12, "reward": {"crystal": 2}}   # PROPOSED: a 0.6 troll with 12 health on the volcano's north side (0.6 biomeAt: volcano, height 2)
const MSG_BOSS_REWARD := "PROPOSED: one-time reward for the boss stand-in."

## Not 0.6. Opt-in, PROPOSED by Fable for finding 4: with the switch on, a
## pearl that does not fit waits in the boat (state.pearlsInBoat, saved) and
## comes ashore with Simm. The 20 XP are paid once, at the release, as in 0.6.
const MSG_PEARL_IN_BOAT := "PROPOSED: the pearl waits in the boat until Simm steps ashore."


# ---------------------------------------------------------------- the region

## game.js:97 and :100 as entity records, homes included.
static func placed_creatures() -> Array:
	var out := []
	for e in PLACED_HOSTILES:
		var hp := 7 if e[0] == "bear" else 4
		out.append({"type": e[0], "tx": e[1], "ty": e[2], "x": e[1] * TILE, "y": e[2] * TILE,
			"homeX": e[1] * TILE, "homeY": e[2] * TILE, "hp": hp, "dir": 0, "timer": 1, "step": 0})
	for e in REGION_WILDLIFE:
		var x: int = e[1] * TILE + 16
		var y: int = e[2] * TILE + 16
		out.append({"type": e[0], "tx": e[1], "ty": e[2], "x": x, "y": y, "homeX": x, "homeY": y,
			"hp": Combat.creature_health(e[0]), "dir": 0, "timer": 1, "step": 0})
	return out


static func npc(id: String) -> Dictionary:
	for n in NPCS:
		if n.id == id:
			return n
	return {}


# --------------------------------------------------------------- objectives

## model.js:76
static func can_pay(st: Dictionary, cost: Dictionary) -> bool:
	for k in cost:
		var v = cost[k]
		if not (v is int or v is float) or v < 0 or st.inventory.get(k, 0) < v:
			return false
	return true


## model.js:77
static func pay(st: Dictionary, cost: Dictionary) -> bool:
	if not can_pay(st, cost):
		return false
	for k in cost:
		st.inventory[k] = st.inventory[k] - cost[k]
	return true


## model.js:129-130: chests within 120 px in the current scene add to the counts.
static func available_inventory(st: Dictionary) -> Dictionary:
	var inv: Dictionary = st.inventory.duplicate()
	var p: Dictionary = st.player
	var list: Array = st.roomItems if st.get("interior", null) != null else st.buildings
	for b in list:
		if b.get("type", "") != "chest":
			continue
		if st.get("interior", null) != null and (b.get("room", null) != st.interior.get("id", null) or b.get("level", 0) != st.interior.get("level", 0)):
			continue
		if Combat.hypot((b.x + 0.5) * 32 - p.x, (b.y + 0.5) * 32 - p.y) > CHEST_RADIUS:
			continue
		for k in b.get("items", {}):
			inv[k] = inv.get(k, 0) + b.items[k]
	return inv


## model.js:91-100
static func quest_steps(st: Dictionary) -> Array:
	var nights := int(st.get("nightsSurvived", 0))
	var done := [
		st.gathered.get("wood", 0) >= 5,
		st.tools.has("pickaxe"),
		st.tools.has("torch"),
		bool(st.get("crystalFound", false)),
		bool(st.get("alienFriend", false)),
		bool(st.get("shelterFound", false)),
		nights >= 3,
		bool(st.get("beaconBuilt", false)),
	]
	var out := []
	for i in 8:
		var text: String = QUEST_TEXTS[i] % nights if i == 6 else QUEST_TEXTS[i]
		out.append({"title": QUEST_TITLES[i], "text": text, "done": done[i]})
	return out


## model.js:203-207
static func first_pickaxe_step(st: Dictionary) -> Dictionary:
	if st.tools.has("pickaxe"):
		return {"title": PICKAXE_DONE_TITLE, "text": PICKAXE_DONE_TEXT}
	var inv := available_inventory(st)
	var wood := mini(int(inv.get("wood", 0)), 3)
	var stone := mini(int(inv.get("stone", 0)), 3)
	var fiber := mini(int(inv.get("fiber", 0)), 1)
	var herbs := mini(int(inv.get("herbs", 0)), 1)
	return {"title": PICKAXE_TITLE, "text": PICKAXE_TEXT % [wood, stone, herbs, fiber]}


## game.js:581-585, the tracker line under the HUD.
static func tracked_quest(st: Dictionary, names: Dictionary) -> Dictionary:
	if not st.tools.has("pickaxe"):
		return first_pickaxe_step(st)
	for n in NPCS:
		if not st.npcQuests.get(n.id, false):
			var parts := []
			for id in n.request:
				parts.append("%s: %d/%d" % [names.get(id, id), mini(int(st.inventory.get(id, 0)), n.request[id]), n.request[id]])
			return {"title": n.name, "text": " \u00b7 ".join(parts)}
	for q in quest_steps(st):
		if not q.done:
			return {"title": q.title, "text": q.text}
	return {"title": MSG_ADVENTURE_GOES_ON, "text": MSG_EXPLORE}


## game.js:215, the objective line on the HUD.
static func hud_objective(st: Dictionary) -> String:
	for q in quest_steps(st):
		if not q.done:
			return q.title + MSG_JOURNAL_HINT
	return MSG_ADVENTURE_GOES_ON + MSG_JOURNAL_HINT


# ------------------------------------------------------------ NPC hand-ins

## model.js:179. All or nothing: the payment and the rewards go to a copy of the
## bag first, so a reward that does not fit leaves the bag and the flag as they were.
static func finish_npc_quest(st: Dictionary, n: Dictionary) -> bool:
	if st.npcQuests.get(n.id, false) or not can_pay(st, n.request):
		return false
	var next := {"inventory": st.inventory.duplicate(), "bagSlots": st.get("bagSlots", 20)}
	pay(next, n.request)
	for k in n.reward:
		if not Combat.add_item(next, k, n.reward[k]):
			return false
	st.inventory = next.inventory
	st.npcQuests[n.id] = true
	Combat.gain_xp(st, QUEST_XP)
	return true


## game.js:605: what the NPC dialog shows and which buttons can take focus.
static func npc_dialog(st: Dictionary, n: Dictionary, names: Dictionary) -> Dictionary:
	var done: bool = st.npcQuests.get(n.id, false)
	var goods := []
	var reward := []
	if not done:
		for k in n.request:
			goods.append({"id": k, "name": names.get(k, k), "have": mini(int(st.inventory.get(k, 0)), n.request[k]), "need": n.request[k]})
		for k in n.reward:
			reward.append({"id": k, "name": names.get(k, k), "amount": n.reward[k]})
	var enabled := not done and can_pay(st, n.request)
	var buttons := []
	if enabled:
		buttons.append("quest")
	if n.id == "miner":
		buttons.append("housing")
	return {"done": done, "headline": MSG_NPC_THANKS if done else n.line, "text": MSG_NPC_BYE if done else n.task,
		"goods": goods, "reward": reward, "button_label": MSG_NPC_DONE_BUTTON if done else MSG_NPC_GIVE_BUTTON,
		"button_enabled": enabled, "buttons": buttons}


# ------------------------------------------------------------------ targets

## Stand-in for game.js:361-378 and chooseTarget: the candidate kinds this slice
## uses, each with its 0.6 range, and the nearest one wins. GAME-004B holds the
## real choice (aim, lock, group order); the arena is flat, so the height test
## always passes.
static func get_target(w: Dictionary) -> Dictionary:
	var st: Dictionary = w.state
	if st.get("interior", null) != null:
		return {}
	var p: Dictionary = st.player
	if st.get("boatId", null) != null:
		if Combat.hypot(p.x - WHALE.x, p.y - WHALE.y) < WHALE_RANGE:
			return {"kind": "whale", "x": WHALE.x, "y": WHALE.y}
		return {"kind": "boatExit", "x": p.x, "y": p.y}
	var best := {}
	var best_d := INF
	var in_cave: bool = st.get("inCave", false)
	for d in st.drops:
		if bool(d.get("inCave", false)) != in_cave or d.get("room", null) != null:
			continue
		if in_cave and str(d.get("caveKind", "forest")) != str(st.get("caveKind", "forest") if st.get("caveKind", null) != null else "forest"):
			continue
		var dd := Combat.hypot(p.x - d.x, p.y - d.y)
		if dd < DROP_RANGE and dd < best_d:
			best = {"kind": "drop", "x": d.x, "y": d.y, "ref": d}
			best_d = dd
	if not in_cave:
		for n in NPCS:
			var dn := Combat.hypot(p.x - n.x, p.y - n.y)
			if dn < NPC_RANGE and dn < best_d:
				best = {"kind": "npc", "x": n.x, "y": n.y, "ref": n}
				best_d = dn
		var r = st.get("rainbow", null)
		if r != null and not r.claimed and r.until > st.worldAge:
			var dr := Combat.hypot(p.x - r.x, p.y - r.y)
			if dr < RAINBOW_RANGE and dr < best_d:
				best = {"kind": "rainbow", "x": r.x, "y": r.y, "label": MSG_RAINBOW_LABEL}
				best_d = dr
	return best


## game.js:379-384 and the NPC, whale and boat branches of extraInteract (:630-637).
static func interact(w: Dictionary) -> void:
	if not w.started or w.paused or w.death != null or w.action_cooldown > 0:
		return
	if w.build_type != null:
		return
	var t := get_target(w)
	if t.is_empty():
		Combat._log(w, "jump")
		return
	var st: Dictionary = w.state
	match t.kind:
		"rainbow":
			if claim_rainbow(st):
				Combat._sound(w, "crystal")
				Combat._notify(w, MSG_RAINBOW)
				Combat.save(w)
			else:
				Combat._notify(w, MSG_BAG_IS_FULL)
		"drop":
			pickup_drop(w, t.ref)
		"npc":
			w.npc_open = t.ref
			open_menu(w, "npc")
		"whale":
			w.whale_game = null
			open_menu(w, "whale")
		"boatExit":
			leave_boat(w)


## game.js:384
static func pickup_drop(w: Dictionary, d: Dictionary) -> bool:
	var st: Dictionary = w.state
	if Combat.add_item(st, d.id, d.amount):
		st.drops.remove_at(Combat._index_of(st.drops, d))
		Combat._notify(w, MSG_PICKED_UP)
		Combat.save(w)
		return true
	Combat._notify(w, MSG_BAG_IS_FULL)
	return false


# -------------------------------------------------------------------- menus

## openModal for the two menus this slice draws (game.js:283-289, :605-611):
## sets the buttons that can take focus and focuses the first one, else Close.
static func open_menu(w: Dictionary, kind: String) -> void:
	if w.death != null:
		return
	Combat.open_modal(w, kind)
	_render_menu(w)


static func _render_menu(w: Dictionary) -> void:
	var kind = w.menu_kind
	if kind == "npc":
		w.menu_buttons = npc_dialog(w.state, w.npc_open, w.names).buttons
	elif kind == "whale":
		if w.get("whale_game", null) == null:
			w.whale_game = {"time": 0.0, "marker": 0.5, "target": 0.5, "progress": 0.0, "status": "ready"}
		w.menu_buttons = ["whaleStart"] if w.whale_game.status == "ready" else (["whaleRelease"] if w.whale_game.status == "caught" else [])
	else:
		w.menu_buttons = []
	w.menu_index = 0
	w.close_focused = w.menu_buttons.is_empty()


## game.js:189 activateMenu: the focused button, else Close when Close has focus.
static func activate_menu(w: Dictionary) -> void:
	var buttons: Array = w.get("menu_buttons", [])
	if buttons.is_empty():
		if w.get("close_focused", false):
			Combat.close_modal(w)
		return
	var b: String = buttons[clampi(int(w.get("menu_index", 0)), 0, buttons.size() - 1)]
	match b:
		"quest":
			if finish_npc_quest(w.state, w.npc_open):
				Combat._sound(w, "craft")
				Combat.save(w)
				open_menu(w, "npc")
			else:
				Combat._notify(w, MSG_NPC_BAG_ROOM)
		"housing":
			Combat.open_modal(w, "build")
			w.menu_buttons = []
			w.close_focused = false
		"whaleStart":
			w.whale_held = false
			w.whale_game.status = "playing"
			w.menu_buttons = []
			w.close_focused = false
		"whaleRelease":
			whale_release(w)


## Menu keys while paused (game.js:529): Space holds the whale marker while the
## game is playing; Enter and Space otherwise press the focused button. Returns
## true when the key was used here.
static func menu_key_down(w: Dictionary, code: String) -> bool:
	if not w.paused:
		return false
	if w.get("menu_kind", null) == "whale" and w.get("whale_game", null) != null and w.whale_game.status == "playing" and code == "Space":
		w.keys[code] = true
		w.whale_held = true
		return true
	if code == "Enter" or code == "Space":
		w.keys[code] = true
		activate_menu(w)
		return true
	return false


# -------------------------------------------------------------------- whale

## model.js:180
static func whale_step(game: Dictionary, dt: float, held: bool) -> String:
	game.time = game.time + dt
	var target := 0.5 + sin(game.time * 2) * 0.28
	game.marker = maxf(0.0, minf(1.0, game.marker + (0.72 if held else -0.48) * dt))
	game.target = target
	game.progress = maxf(0.0, minf(1.0, game.progress + (0.32 if absf(game.marker - target) < 0.2 else -0.08) * dt))
	if game.progress >= 1:
		return "caught"
	return "escaped" if game.time >= WHALE_ESCAPE_TIME else "playing"


## game.js:615-617, run once per frame after the pad is read.
static func tick_whale(w: Dictionary, dt: float) -> void:
	if w.get("menu_kind", null) != "whale" or w.get("whale_game", null) == null or w.whale_game.status != "playing":
		return
	var result := whale_step(w.whale_game, dt, w.whale_held)
	if result == "caught":
		w.whale_game.status = "caught"
		w.menu_buttons = ["whaleRelease"]
		w.menu_index = 0
		w.close_focused = false
	elif result == "escaped":
		w.whale_game = null
		Combat.close_modal(w)
		Combat._notify(w, MSG_WHALE_ESCAPED)


## game.js:611. A full bag drops the pearl where Simm sits in the boat. With
## the opt-in pearl switch on, the pearl that does not fit waits in the boat.
static func whale_release(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.whalesReleased = int(st.get("whalesReleased", 0)) + 1
	var added: bool
	if w.region.get("pearl_recovery", false):
		added = Combat.add_item(st, "pearl", 1)
		if added:
			w.pickups.append({"id": "pearl", "n": 1, "x": st.player.x, "y": st.player.y, "life": 1.5})
		else:
			st.pearlsInBoat = int(st.get("pearlsInBoat", 0)) + 1
			Combat._notify(w, MSG_PEARL_IN_BOAT)
	else:
		added = Combat.add_or_drop(w, "pearl", 1)
	Combat.gain_xp(st, WHALE_XP)
	w.whale_game = null
	Combat.close_modal(w)
	Combat.save(w)
	if added:
		Combat._notify(w, MSG_WHALE_THANKS)


## game.js:636, the boatExit branch of extraInteract: the first point on rings
## of 24 to 90 px (16 directions each) that is dry, open on foot and at height
## 0. The boat stays on the tile Simm paddled to; the game saves.
static func leave_boat(w: Dictionary) -> bool:
	var st: Dictionary = w.state
	var p: Dictionary = st.player
	var shore = null
	var r := 24
	while r <= 90 and shore == null:
		for i in 16:
			var x: float = p.x + cos(i * PI / 8) * r
			var y: float = p.y + sin(i * PI / 8) * r
			if not w.terrain.water(x, y) and not w.terrain.blocked(w, x, y, true, st.get("inCave", false)) and w.terrain.height_at(x, y) == 0:
				shore = {"x": x, "y": y}
				break
		r += 12
	if shore == null:
		Combat._notify(w, MSG_SHORE_TOO_FAR)
		return false
	for b in st.get("buildings", []):
		if str(b.get("id", "boat:%d:%d" % [int(b.x), int(b.y)])) == str(st.boatId):
			b.x = floori(p.x / 32)
			b.y = floori(p.y / 32)
			break
	st.boatId = null
	p.x = shore.x
	p.y = shore.y
	_pearls_ashore(w)
	Combat.save(w)
	return true


## PROPOSED, opt-in: pearls kept in the boat go to the bag, or onto the ground
## at Simm's feet when the bag is still full (an ordinary drop, picked up with A).
static func _pearls_ashore(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var n := int(st.get("pearlsInBoat", 0))
	if not w.region.get("pearl_recovery", false) or n <= 0:
		return
	st.pearlsInBoat = 0
	Combat.add_or_drop(w, "pearl", n)


static func set_pearl_recovery(w: Dictionary, on: bool) -> void:
	w.region.pearl_recovery = on


# ------------------------------------------------------------------ rainbow

## model.js:224-229, run once a second of play (game.js:506). An expired
## rainbow is cleared first. From 90 s into the day the day is checked once:
## an eligible day outdoors tries 24 points 320 px from Simm, rounded to tile
## centres, and keeps the first one inside the bounds, dry, at Simm's height
## and clear of solid buildings. The rainbow lasts 120 s.
static func tick_rainbow(w: Dictionary) -> bool:
	var st: Dictionary = w.state
	var old = st.get("rainbow", null)
	if old != null and old.until <= st.worldAge:
		st.rainbow = null
	if st.time < RAINBOW_CHECK_TIME or int(st.get("rainbowCheckedDay", 0)) == int(st.day):
		return false
	st.rainbowCheckedDay = st.day
	if not rainbow_eligible(int(st.day)) or st.get("inCave", false) or st.get("interior", null) != null:
		return false
	var p: Dictionary = st.player
	var here = w.terrain.height_at(p.x, p.y)
	for c in rainbow_candidates(st):
		if c.x < 80 or c.y < 80 or c.x > (SEA_X_TILES - 2) * TILE or c.y > (WORLD_H_TILES - 3) * TILE:
			continue
		if w.terrain.water(c.x, c.y) or w.terrain.height_at(c.x, c.y) != here or w.terrain.solid_building_at(w, c.x, c.y):
			continue
		st.rainbow = {"day": st.day, "x": c.x, "y": c.y, "until": st.worldAge + RAINBOW_LIFE, "claimed": false}
		return true
	return false


## model.js:227. Math.round as floor(v + 0.5).
static func rainbow_candidates(st: Dictionary) -> Array:
	var out := []
	for i in 24:
		var angle: float = (float(st.day) * 0.731 + i) * 2.4
		var x: float = floorf((st.player.x + cos(angle) * RAINBOW_DISTANCE) / 32 + 0.5) * 32 + 16
		var y: float = floorf((st.player.y + sin(angle) * RAINBOW_DISTANCE) / 32 + 0.5) * 32 + 16
		out.append({"i": i, "x": x, "y": y})
	return out


## game.js:506: a new rainbow is announced and saved.
static func _world_second(w: Dictionary) -> void:
	if tick_rainbow(w):
		Combat._notify(w, MSG_RAINBOW_APPEARS)
		Combat.save(w)


## model.js:221. Math.imul and >>> 0 as 32-bit integer steps.
static func rainbow_eligible(day: int) -> bool:
	var v := (((day * 1103515245) & 0xFFFFFFFF) + 12345) & 0xFFFFFFFF
	return day >= 2 and v % 100 < 8


## model.js:232
static func claim_rainbow(st: Dictionary) -> bool:
	var r = st.get("rainbow", null)
	if r == null or r.claimed or r.until <= st.worldAge or st.get("inCave", false) or st.get("interior", null) != null:
		return false
	if Combat.hypot(st.player.x - r.x, st.player.y - r.y) > RAINBOW_RANGE:
		return false
	if not Combat.add_item(st, "gold", RAINBOW_GOLD):
		return false
	r.claimed = true
	Combat.gain_xp(st, RAINBOW_XP)
	return true


# --------------------------------------------------------------- the frame

## game.js:882 frame() with this slice's parts in browser order: read the pad
## (its A press, an interact or a menu button), tick the whale, then update.
static func frame(w: Dictionary, dt: float, pad, now_ms: float) -> void:
	var a_pressed := false
	if pad != null and w.assets_ready:
		a_pressed = pad.get("buttons", []).has(0) and not w.pad_previous.get(0, false)
	var was_paused: bool = w.paused
	var n0: int = w.log.size()
	var stick := Combat.read_pad(w, pad, now_ms)
	_run_interacts(w, n0)
	if was_paused and w.paused and a_pressed:
		var playing: bool = w.get("menu_kind", null) == "whale" and w.get("whale_game", null) != null and w.whale_game.status == "playing"
		if not playing:
			activate_menu(w)
	tick_whale(w, dt)
	var dying_before: bool = w.death != null
	var restored_before: bool = w.death != null and w.death.restored
	var tick_before: float = w.world_tick
	if not w.paused and w.started and w.assets_ready:
		Combat.update(w, dt, stick)
	_after_update(w, dying_before, restored_before)
	if tick_before + dt >= 1.0 and w.world_tick == 0.0:
		_world_second(w)


## The keyboard: menu keys first, then combat_rules.key_down, then any interact it asked for.
static func key_down(w: Dictionary, code: String, repeat := false) -> void:
	if repeat:
		return
	if menu_key_down(w, code):
		return
	var n0: int = w.log.size()
	Combat.key_down(w, code, repeat)
	_run_interacts(w, n0)


static func key_up(w: Dictionary, code: String) -> void:
	Combat.key_up(w, code)


static func _run_interacts(w: Dictionary, from: int) -> void:
	var i := from
	while i < w.log.size():
		if w.log[i] == "interact":
			w.log[i] = "interact:run"
			interact(w)
		i += 1


## Counters for the demo and the tests, plus the opt-in boss rules.
static func _after_update(w: Dictionary, dying_before: bool, restored_before: bool) -> void:
	var reg: Dictionary = w.region
	if not dying_before and w.death != null:
		reg.defeats = reg.defeats + 1
	if w.death != null and w.death.restored and not restored_before:
		_boss_heals_after_defeat(w)
	_boss_reward(w)


# ------------------------------------------- family placeholders (opt-in)

## The switch for the penguin and the boss stand-in. Off by default; safe to
## call on any world, any number of times:
## - on: the penguin marker, and exactly one stand-in unless the save records a
##   win (familyBossDefeated). A stand-in already there keeps its health and
##   place; extra copies (from an older save) are removed.
## - off: no penguin and no stand-in, in the world or waiting to return. A
##   recorded win stays in the save, so switching on again pays nothing.
## The switch itself is a setting outside the save; reload_world() keeps it.
static func apply_family_placeholders(w: Dictionary, opt_in: bool) -> void:
	w.region.family_opt_in = opt_in
	if not opt_in or w.state.get("familyBossDefeated", false):
		_remove_boss_records(w, 0)
		w.region.penguin = FAMILY_PENGUIN.duplicate(true) if opt_in else null
		return
	w.region.penguin = FAMILY_PENGUIN.duplicate(true)
	_remove_boss_records(w, 1)
	if boss_entity(w) != null or _boss_waiting(w):
		return
	w.animals.append({"type": FAMILY_BOSS.type, "placeholder": "boss", "x": float(FAMILY_BOSS.x), "y": float(FAMILY_BOSS.y),
		"homeX": float(FAMILY_BOSS.x), "homeY": float(FAMILY_BOSS.y), "hp": FAMILY_BOSS.hp, "dir": 0, "timer": 1, "step": 0})


## Keeps the first `keep` stand-ins in the world and removes the rest, and
## every stand-in waiting in wildlifeReturns when keep is 0.
static func _remove_boss_records(w: Dictionary, keep: int) -> void:
	var seen := 0
	var kept := []
	for a in w.animals:
		if a.get("placeholder", "") == "boss":
			seen += 1
			if seen > keep:
				continue
		kept.append(a)
	w.animals.clear()
	w.animals.append_array(kept)
	if keep == 0:
		var returns: Array = w.state.wildlifeReturns
		for i in range(returns.size() - 1, -1, -1):
			if returns[i].animal.get("placeholder", "") == "boss":
				returns.remove_at(i)


static func _boss_waiting(w: Dictionary) -> bool:
	for r in w.state.wildlifeReturns:
		if r.animal.get("placeholder", "") == "boss":
			return true
	return false


static func boss_count(w: Dictionary) -> int:
	var n := 0
	for a in w.animals:
		if a.get("placeholder", "") == "boss":
			n += 1
	return n


static func boss_entity(w: Dictionary):
	for a in w.animals:
		if a.get("placeholder", "") == "boss":
			return a
	return null


## PROPOSED: the boss stand-in is back at full health after Simm's defeat, so
## one fight is one attempt. A 0.6 troll keeps its damage.
static func _boss_heals_after_defeat(w: Dictionary) -> void:
	if not w.region.get("family_opt_in", false):
		return
	var b = boss_entity(w)
	if b != null:
		b.hp = FAMILY_BOSS.hp


## PROPOSED: the first win pays a fixed reward once and the stand-in does not
## come back. In 0.6 every hostile returns after 720 s.
static func _boss_reward(w: Dictionary) -> void:
	if not w.region.get("family_opt_in", false) or w.state.get("familyBossDefeated", false):
		return
	if boss_entity(w) != null:
		return
	var returns: Array = w.state.wildlifeReturns
	var found := false
	for i in range(returns.size() - 1, -1, -1):
		if returns[i].animal.get("placeholder", "") == "boss":
			returns.remove_at(i)
			found = true
	if not found:
		return
	w.state.familyBossDefeated = true
	for k in FAMILY_BOSS.reward:
		Combat.add_or_drop(w, k, FAMILY_BOSS.reward[k], FAMILY_BOSS.x, FAMILY_BOSS.y)
	Combat._notify(w, MSG_BOSS_REWARD)
	Combat.save(w)


# --------------------------------------------------------------- the world

## Region fields on a combat world. reload_world() clears the ones that live in the
## browser's module scope (npcOpen, whaleGame).
static func add_region_fields(w: Dictionary) -> void:
	w.npc_open = null
	w.whale_game = null
	w.menu_buttons = []
	w.menu_index = 0
	w.close_focused = false
	w.region = {"defeats": 0, "family_opt_in": false, "penguin": null, "pearl_recovery": false}


## A page load. The two opt-in switches are settings, not save data, so they
## carry over; the placeholders are then made to match the switch, whatever the
## loaded save holds (a stand-in saved while the switch was on is removed when
## it is off, and one is added when it is on and the save has none).
static func reload_world(w: Dictionary) -> void:
	var opt_in: bool = w.region.get("family_opt_in", false)
	var pearls: bool = w.region.get("pearl_recovery", false)
	var defeats: int = w.region.get("defeats", 0)
	Combat.reload_page(w)
	add_region_fields(w)
	w.region.defeats = defeats
	w.region.pearl_recovery = pearls
	apply_family_placeholders(w, opt_in)
