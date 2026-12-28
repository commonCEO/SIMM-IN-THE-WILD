## GAME-006: browser 0.6 region encounters and objectives as portable Godot 4 GDScript.
##
## Static functions over the same world Dictionary `w` that combat_rules.gd uses
## (a verbatim copy of GAME-004D's module sits next to this file). This module
## adds what 0.6 does around a fight in the regions: where the region creatures
## live, the eight journal objectives and the HUD lines, the NPC dialog and its
## one-time hand-in, picking up dropped loot, the whale game at sea and the
## rainbow (when and where it appears, and its gold), and stepping out of the
## boat. The second slice adds travel: placing the rowing boat, boarding it,
## going ashore, entering and leaving the cave and the volcano, and the choice
## of what A does, through GAME-004B's target_policy.gd (a verbatim copy next
## to this file). The third slice adds fishing (casting at a shore, the wait,
## moving away, putting the rod away, the catch) and the HUD line that goes
## with it; the cave discovery itself is in combat_rules.gd. Each function
## copies one browser function; the line it copies is named above it. Numbers
## and the order of checks follow 0.6.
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
const Policy := preload("res://target_policy.gd")

const TILE := 32
const RAINBOW_RANGE := 45.0   # game.js:372, model.js:232 (the claim; the A ranges are Policy.RANGE)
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
const WORLD_W_TILES := 192         # model.js:1 WORLD.width

## Travel (second slice).
const BASE := {"x": 31 * 32, "y": 29 * 32}            # game.js:27
const CAVE := {"x": 65 * 32, "y": 29 * 32}            # model.js:1 WORLD.cave
const VOLCANO := {"x": 132 * 32, "y": 112 * 32}       # model.js:1 WORLD.volcano
const METEOR := {"x": 45 * 32, "y": 27 * 32}          # game.js:27
const DUNGEON_SPAWN := {"x": 32 * 32, "y": 29 * 32}   # model.js:245
const DUNGEON_CRYSTAL := {"x": 56 * 32, "y": 12 * 32} # model.js:246
const BOAT_RECIPE := {"id": "boat", "name": "S\u00f5udepaat", "cost": {"wood": 25, "iron": 2, "fiber": 4}}   # model.js:50
const BEACON_RECIPE := {"id": "beacon", "name": "T\u00e4hemajakas", "cost": {"wood": 10, "star": 4, "crystal": 2, "iron": 2, "copper": 2}}   # model.js:41
const BUILD_REACH := 145.0                            # game.js:434
const PLACE_XP := 5                                   # game.js:454
const NOT_TREE := ["berries", "herbs", "branch", "pebble", "sand"]   # game.js:443 and model.js:185 forageDefs
const MSG_BOARD := "Aeruta vasaku kangi v\u00f5i WASD-ga. A kaldal v\u00e4ljub."           # game.js:635
const MSG_CAVE_TOOLS := "Koopasse minekuks vajad kirkat ja t\u00f5rvikut."                  # game.js:389
const MSG_CAVE_ENTER := "Uuri koopasaale. V\u00e4ljap\u00e4\u00e4s on valguskaare juures."  # game.js:389
const MSG_ROOM_AREA := "V\u00e4ljaspool toa ehitusala."                                     # game.js:435
const MSG_OUTDOOR_ONLY := "See osa sobib ainult \u00f5ue."                                  # game.js:436
const MSG_BUILD_CAVE := "Koopas ei saa ehitada."                                            # game.js:433
const MSG_BUILD_FAR := "Liiga kaugel \u2014 liigu l\u00e4hemale."                          # game.js:434
const MSG_BUILD_EDGE := "V\u00e4ljaspool ehitusala."                                        # game.js:438
const MSG_BUILD_PLOT := "J\u00e4ta maja ehitusplats ja ukseesine vabaks."                   # game.js:439
const MSG_BOAT_SEA := "Paat vajab merevett."                                                # game.js:441
const MSG_WATER := "Siin on vesi."                                                          # game.js:441
const MSG_BEACON := "T\u00e4hemajakas s\u00e4rab!"                                          # game.js:454
const MSG_BUILD_PATH := "J\u00e4ta k\u00e4igutee vabaks."                                   # game.js:442
const MSG_BUILD_TREE := "Eemalda esmalt puu, k\u00e4nd v\u00f5i kivi."                      # game.js:443
const MSG_BUILD_TAKEN := "See ruut on juba h\u00f5ivatud."                                  # game.js:445
const MSG_BUILD_MISSING := "Puudu: "                                                        # game.js:448
const MSG_PLACED := " paigaldatud. Vali j\u00e4rgmine ruut."                               # game.js:454
const MSG_BUILD_HOUSE := "Valmis maja on ees."                                              # game.js:440

## The remaining A targets (sixth slice).
## game.js:812 ensureDungeonChests: the two chests of each cave kind. Any kind
## but "volcano" gets the forest pair; a cave with no kind counts as "forest".
const DUNGEON_CHESTS := {
	"volcano": [{"type": "chest", "x": 23, "y": 50, "items": {"gold": 2, "ironOre": 4}},
		{"type": "chest", "x": 61, "y": 12, "items": {"star": 2, "crystal": 2}}],
	"forest": [{"type": "chest", "x": 23, "y": 50, "items": {"water": 3, "cloth": 2}},
		{"type": "chest", "x": 61, "y": 12, "items": {"ironOre": 4, "crystal": 1}}],
}
## model.js:143 crops, copied from GAME-005B/production_rules.gd (CROPS) with
## the English names of src/i18n.js:286, :300, :301, :383 and :384 added.
const CROPS := {
	"carrot": {"name": "Porgand", "name_en": "Carrot", "duration": 180, "yield": 3},
	"potato": {"name": "Kartul", "name_en": "Potato", "duration": 240, "yield": 4},
	"berries": {"name": "Marjad", "name_en": "Berries", "duration": 210, "yield": 3},
	"herbs": {"name": "Ravimtaimed", "name_en": "Medicinal herbs", "duration": 180, "yield": 3},
	"magicFlower": {"name": "V\u00f5lulilled", "name_en": "Magic flowers", "duration": 300, "yield": 2},
}
## game.js:580, with src/i18n.js:235-239 for English.
const TXT_STAGE := {
	"et": ["Saagik\u00fcps", "Valmimas", "Kasvab", "V\u00f5rsed"],
	"en": ["Ready to harvest", "Ripening", "Growing", "Sprouting"],
}
const TXT_TIME_LEFT := {"et": " \u00b7 Saagini ~%d min", "en": " \u00b7 Harvest in ~%d min"}

## Fishing (third slice).
const SHORE_RADII := [20, 30, 40, 50, 60, 70]   # game.js:421: radius 20 to 75 in steps of 10
const FISH_WAIT := 3.0                          # game.js:511
const FISH_MOVE := 12.0                         # game.js:511, strictly more ends the cast
const FISH_XP := 8                              # game.js:511
const MSG_ROD_AWAY := "\u00d5ng on kokku pandud."                              # game.js:422
const MSG_NO_SHORE := "Kalap\u00fc\u00fcgiks mine veekogu kaldale."            # game.js:422
const MSG_CAST := "\u00d5ng vees\u2026 oota natuke ja hoia paigal."            # game.js:422
const MSG_MOVED := "Liikusid eemale \u2014 p\u00fc\u00fck katkes."              # game.js:511
const MSG_CATCH := "Kala k\u00e4es! L\u00f5kkel saad selle k\u00fcpsetada."    # game.js:511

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

## game.js:360-378 getTarget and :354-358 chooseTarget, through GAME-004B's
## target_policy.gd: every candidate kind this package has data for, with its
## 0.6 range, the height test, the aim, the tool bonus and the lock. The lock
## (w.target_lock, the browser's targetLock) changes on every call, as in 0.6
## where the prompt asks getTarget each frame. In the boat 0.6 returns before
## chooseTarget: the whale below 240 px, else going ashore, and land things are
## never candidates. The sixth slice adds the cave chests (made here on first
## use, as getTarget does through ensureDungeonChests), the home door (prefab)
## and a planted bed's crop label. Not modelled here: targets inside a room
## (empty answer; interiorTarget is GAME-005C's).
static func get_target(w: Dictionary) -> Dictionary:
	var st: Dictionary = w.state
	if st.get("interior", null) != null:
		return {}
	var refs := {}
	var snap := target_snapshot(w, refs)
	var r := Policy.resolve(snap, w.get("target_lock", null), Callable(w.terrain, "height_at"))
	w.target_lock = r.lock
	var t = r.target
	if t == null:
		return {}
	var out := {"kind": t.kind, "id": t.id, "x": t.x, "y": t.y, "label": t.label_et, "label_en": t.label_en}
	if t.has("d"):
		out.d = t.d
	if refs.has(t.id):
		out.ref = refs[t.id]
	return out


## The policy's snapshot of this world. `refs` receives id -> the record behind
## it (drop, NPC, building, resource), so A can act on the same object.
static func target_snapshot(w: Dictionary, refs: Dictionary) -> Dictionary:
	var st: Dictionary = w.state
	var p: Dictionary = st.player
	var in_cave: bool = st.get("inCave", false)
	var snap := {"place": Policy.CAVE if in_cave else Policy.OUTSIDE,
		"cave_kind": str(st.caveKind) if st.get("caveKind", null) != null else "forest",
		"in_boat": st.get("boatId", null) != null, "whale_x": WHALE.x, "whale_y": WHALE.y,
		"player_x": float(p.x), "player_y": float(p.y), "aim_x": float(w.aim.x), "aim_y": float(w.aim.y),
		"tool": Combat.tool_id(w), "owned_tools": st.tools, "world_age": float(st.worldAge)}
	var src := []
	for d in st.drops:
		var id := "drop:%s:%d:%s:%s" % [str(d.id), int(d.amount), str(d.x), str(d.y)]
		var s := {"kind": "drop", "id": id, "x": d.x, "y": d.y, "item": str(d.id), "amount": int(d.amount),
			"in_cave": bool(d.get("inCave", false)), "cave_kind": str(d.get("caveKind", "forest"))}
		if d.get("room", null) != null:
			s.room = str(d.room)
		src.append(s)
		refs[id] = d
	for res in w.get("resources", []):
		var id := "resource:" + str(res.get("id", "%s:%s:%s" % [res.type, str(res.x), str(res.y)]))
		src.append({"kind": "resource", "id": id, "x": res.x, "y": res.y, "type": res.type,
			"alive": res.get("alive", true), "removed": res.get("removed", false),
			"in_cave": bool(res.get("inCave", false)), "cave_kind": str(res.get("caveKind", "forest"))})
		refs[id] = res
	if in_cave:
		var kind := _cave_kind(st)
		var chests := ensure_dungeon_chests(st)
		for i in chests.size():
			var c: Dictionary = chests[i]
			var cid := "dchest:%s:%d" % [kind, i]
			src.append({"kind": "chest", "id": cid, "x": (c.x + 0.5) * 32, "y": (c.y + 0.5) * 32, "in_cave": true, "cave_kind": kind})
			refs[cid] = c
		if not st.get("crystalFound", false):
			src.append({"kind": "crystal", "id": "crystal", "x": DUNGEON_CRYSTAL.x, "y": DUNGEON_CRYSTAL.y, "in_cave": true})
		src.append({"kind": "exit", "id": "exit", "x": DUNGEON_SPAWN.x, "y": DUNGEON_SPAWN.y, "in_cave": true})
	else:
		for n in NPCS:
			src.append({"kind": "npc", "id": n.id, "x": n.x, "y": n.y, "name": n.name})
			refs[n.id] = n
		for b in st.get("buildings", []):
			if ["chest", "garden", "boat", "door", "fire", "furnace"].has(b.type):
				var id := str(b.get("id", "%s:%d:%d" % [b.type, int(b.x), int(b.y)]))
				var s := {"kind": b.type, "id": id, "x": (b.x + 0.5) * 32, "y": (b.y + 0.5) * 32}
				if b.type == "garden" and str(b.get("crop", "")) != "" and b.get("crop", null) != null:
					s.crop_label_et = garden_description(st, b, "et")
					s.crop_label_en = garden_description(st, b, "en")
				src.append(s)
				refs[id] = b
		var rb = st.get("rainbow", null)
		if rb != null:
			src.append({"kind": "rainbow", "id": "rainbow:%d" % int(rb.day), "x": rb.x, "y": rb.y,
				"claimed": rb.claimed, "until": rb.until})
		var home = prefab_house(st)
		if home != null:
			src.append({"kind": "prefab", "id": "prefab", "x": (home.door.x + 0.5) * 32, "y": (home.door.y + 1) * 32})
			refs["prefab"] = home
		src.append({"kind": "volcano", "id": "volcano", "x": VOLCANO.x, "y": VOLCANO.y})
		src.append({"kind": "campRest", "id": "campRest", "x": BASE.x - 55, "y": BASE.y + 6})
		src.append({"kind": "bench", "id": "bench", "x": BASE.x + 35, "y": BASE.y})
		src.append({"kind": "cave", "id": "cave", "x": CAVE.x, "y": CAVE.y})
		src.append({"kind": "alien", "id": "alien", "x": METEOR.x + 30, "y": METEOR.y + 30,
			"arrived": st.get("meteorArrived", false), "friend": st.get("alienFriend", false)})
	snap.sources = src
	return snap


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
		"boat":
			board_boat(w, t.ref)
		"cave", "volcano":
			enter_cave(w, t.kind)
		"exit":
			exit_cave(w)
		_:
			# Gathering, the bench, chests, gardens, doors, rest, the crystal and
			# Nups belong to other GAME modules; the log names the winner.
			Combat._log(w, "other_module:" + str(t.kind))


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


# ------------------------------------------------------------------- travel

## game.js:464-467, run by start() on a page load: Simm outdoors, not in the
## boat and standing in water moves to the nearest open tile centre within 5
## tiles (ties keep row-by-row order). Here it runs right after the reload's
## start(), so it comes after the welcome toast instead of before it.
static func recover_shore_position(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var p: Dictionary = st.player
	if not Combat.is_outside(w) or st.get("boatId", null) != null or not w.terrain.water(p.x, p.y):
		return
	var best = null
	var best_d := INF
	for dy in range(-5, 6):
		for dx in range(-5, 6):
			var x := (floorf(p.x / 32) + dx + 0.5) * 32
			var y := (floorf(p.y / 32) + dy + 0.5) * 32
			if Combat.blocked(w, x, y):
				continue
			var d := Combat.hypot(x - p.x, y - p.y)
			if d < best_d:
				best = {"x": x, "y": y}
				best_d = d
	if best != null:
		p.x = best.x
		p.y = best.y


## game.js:635, the boat branch of extraInteract: Simm sits in the middle of the
## boat's tile and the game saves. The boat record does not move.
static func board_boat(w: Dictionary, b: Dictionary) -> void:
	var st: Dictionary = w.state
	st.boatId = str(b.get("id", "boat:%d:%d" % [int(b.x), int(b.y)]))
	st.player.x = (b.x + 0.5) * 32
	st.player.y = (b.y + 0.5) * 32
	Combat._notify(w, MSG_BOARD)
	Combat.save(w)


## game.js:388-389. Without both the pickaxe and the torch only the hint. Else
## Simm stands 48 px above the hall's exit, the bow charge and arrows clear and
## the game saves. Not modelled: the cave chests (ensureDungeonChests) and Nups
## following into the cave (moveAlienScene, GAME-004E).
static func enter_cave(w: Dictionary, kind: String) -> bool:
	var st: Dictionary = w.state
	if not st.tools.has("pickaxe") or not st.tools.has("torch"):
		Combat._notify(w, MSG_CAVE_TOOLS)
		return false
	st.caveDiscovered = true
	st.inCave = true
	st.caveKind = "volcano" if kind == "volcano" else "forest"
	st.player.x = float(DUNGEON_SPAWN.x)
	st.player.y = float(DUNGEON_SPAWN.y - 48)
	w.charge = null
	w.arrows.clear()
	ensure_dungeon_chests(st)
	Combat._notify(w, MSG_CAVE_ENTER)
	Combat.save(w)
	return true


## game.js:390: back outside 48 px below the cave or the volcano that was used.
static func exit_cave(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.inCave = false
	var out: Dictionary = VOLCANO if st.get("caveKind", null) == "volcano" else CAVE
	st.caveKind = null
	st.player.x = float(out.x)
	st.player.y = float(out.y + 48)
	w.charge = null
	w.arrows.clear()
	Combat.save(w)


# ------------------------------------------------- sixth slice: A targets

## The cave kind 0.6 reads for the chests and the scene filter
## (state.caveKind||'forest').
static func _cave_kind(st: Dictionary) -> String:
	var k = st.get("caveKind", null)
	return str(k) if k != null and str(k) != "" else "forest"


## game.js:812 ensureDungeonChests: the chest pair of this cave kind, made the
## first time it is asked for and kept in st.dungeonChests (saved) after that.
## 0.6 asks on entering a cave (:389), in getTarget (:366) and when drawing.
static func ensure_dungeon_chests(st: Dictionary) -> Array:
	if st.get("dungeonChests", null) == null:
		st.dungeonChests = {}
	var kind := _cave_kind(st)
	if st.dungeonChests.get(kind, null) == null:
		st.dungeonChests[kind] = (DUNGEON_CHESTS.volcano if kind == "volcano" else DUNGEON_CHESTS.forest).duplicate(true)
	return st.dungeonChests[kind]


## model.js:262 prefabHouse: the bought home as a house record, or null while
## the home is at level 0. 0.6 builds a new record on every call.
static func prefab_house(st: Dictionary):
	if st.get("home", null) == null:
		st.home = {"level": 0, "x": 24, "y": 33, "order": null}
	var h: Dictionary = st.home
	if int(h.get("level", 0)) == 0:
		return null
	return {"id": "prefab-home", "minX": h.x - 2, "maxX": h.x + 2, "minY": h.y - 3, "maxY": h.y,
		"door": {"x": h.x, "y": h.y}, "tiles": [], "prefab": true, "level": h.level}


## model.js:145 cropProgress, copied from GAME-005B/production_rules.gd.
static func crop_progress(st: Dictionary, bed: Dictionary) -> float:
	if bed.get("crop", null) == null:
		return 0.0
	return minf(1.0, maxf(0.0, (float(st.worldAge) - float(bed.planted)) / float(CROPS[bed.crop].duration)))


## game.js:580 gardenDescription, copied from GAME-005B/production_rules.gd
## with the English text added: the prompt over a planted bed.
static func garden_description(st: Dictionary, bed: Dictionary, lang := "et") -> String:
	var crop: Dictionary = CROPS[bed.crop]
	var progress := crop_progress(st, bed)
	var left := ceilf(maxf(0.0, float(crop.duration) - (float(st.worldAge) - float(bed.planted))))
	var stages: Array = TXT_STAGE["en" if lang == "en" else "et"]
	var stage: String = stages[0] if progress >= 1.0 else stages[1] if progress >= 0.66 else stages[2] if progress >= 0.33 else stages[3]
	var text := "%s \u00b7 %s \u00b7 %d%%" % [crop.name_en if lang == "en" else crop.name, stage, int(floor(progress * 100.0))]
	if left != 0.0:
		text += TXT_TIME_LEFT["en" if lang == "en" else "et"] % int(ceil(left / 60.0))
	return text


static func _house_at(buildings: Array, x: int, y: int, types: Array):
	for n in buildings:
		if int(n.x) == x and int(n.y) == y and types.has(n.type):
			return n
	return null


## model.js:160 findHouses, copied from GAME-005C/house_rules.gd (find_houses):
## a full rectangle of floor tiles, walls, doors or windows round its edge, a
## door, a roof on every tile and an inside.
static func find_houses(buildings: Array) -> Array:
	var tiles := {}
	var floors := []
	for b in buildings:
		if b.type == "floor" or b.type == "stoneFloor":
			floors.append(b)
			tiles["%d,%d" % [int(b.x), int(b.y)]] = b
	var seen := {}
	var houses := []
	for f in floors:
		if seen.has("%d,%d" % [int(f.x), int(f.y)]):
			continue
		var group := []
		var stack := [f]
		while not stack.is_empty():
			var b = stack.pop_back()
			var k := "%d,%d" % [int(b.x), int(b.y)]
			if seen.has(k):
				continue
			seen[k] = true
			group.append(b)
			for o in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				var nk := "%d,%d" % [int(b.x) + o[0], int(b.y) + o[1]]
				if tiles.has(nk) and not seen.has(nk):
					stack.append(tiles[nk])
		var xs := []
		var ys := []
		for b in group:
			xs.append(int(b.x))
			ys.append(int(b.y))
		var min_x: int = xs.min()
		var min_y: int = ys.min()
		if group.size() != (int(xs.max()) - min_x + 1) * (int(ys.max()) - min_y + 1):
			continue
		var keys := {}
		for b in group:
			keys["%d,%d" % [int(b.x), int(b.y)]] = true
		var boundary := []
		for b in group:
			for o in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				if not keys.has("%d,%d" % [int(b.x) + o[0], int(b.y) + o[1]]):
					boundary.append(b)
					break
		var door = null
		for b in boundary:
			door = _house_at(buildings, int(b.x), int(b.y), ["door"])
			if door != null:
				break
		var walled := true
		for b in boundary:
			if _house_at(buildings, int(b.x), int(b.y), ["wall", "door", "window"]) == null:
				walled = false
		var roofed := true
		for b in group:
			if _house_at(buildings, int(b.x), int(b.y), ["roof"]) == null:
				roofed = false
		if group.size() > boundary.size() and door != null and walled and roofed:
			houses.append({"id": "house:%d:%d" % [min_x, min_y], "tiles": group, "door": door, "minX": min_x, "minY": min_y,
				"maxX": int(xs.max()), "maxY": int(ys.max())})
	return houses


## game.js:440: is (gx, gy) a tile of a finished house?
static func _finished_house_tile(buildings: Array, gx: int, gy: int) -> bool:
	for h in find_houses(buildings):
		for t in h.tiles:
			if int(t.x) == gx and int(t.y) == gy:
				return true
	return false


## game.js:217 costFor: 10% less per craft rank, at least 1 of each.
static func recipe_cost(st: Dictionary, recipe: Dictionary) -> Dictionary:
	var out := {}
	var craft := int(st.get("skills", {}).get("craft", 0))
	for k in recipe.cost:
		out[k] = maxi(1, ceili(float(recipe.cost[k]) * (1.0 - 0.1 * craft)))
	return out


static func boat_cost(st: Dictionary) -> Dictionary:
	return recipe_cost(st, BOAT_RECIPE)


static func boat_placement(w: Dictionary, gx: int, gy: int) -> Dictionary:
	return build_placement(w, BOAT_RECIPE, gx, gy)


## game.js:428-449 placement, the checks the boat and the star beacon meet
## outdoors, in 0.6 order. GAME-005C has placement for every build type; this is
## its subset for the two this package places. The sixth slice adds the tiles of
## a finished house (:440, findHouses).
static func build_placement(w: Dictionary, recipe: Dictionary, gx: int, gy: int) -> Dictionary:
	var st: Dictionary = w.state
	var cx := (gx + 0.5) * 32
	var cy := (gy + 0.5) * 32
	var p: Dictionary = st.player
	var reason := ""
	var home: Dictionary = st.get("home", {"x": 24, "y": 33})
	if st.get("inCave", false):
		reason = MSG_BUILD_CAVE
	elif Combat.hypot(cx - p.x, cy - p.y) >= BUILD_REACH:
		reason = MSG_BUILD_FAR
	elif st.get("interior", null) != null:
		reason = MSG_ROOM_AREA if gx < 2 or gx > 9 or gy < 2 or gy > 7 else MSG_OUTDOOR_ONLY
	elif gx < 2 or gy < 2 or gx >= WORLD_W_TILES - 2 or gy >= WORLD_H_TILES - 2:
		reason = MSG_BUILD_EDGE
	elif gx >= home.x - 2 and gx <= home.x + 2 and gy >= home.y - 3 and gy <= home.y + 1:
		reason = MSG_BUILD_PLOT
	elif _finished_house_tile(st.get("buildings", []), gx, gy):
		reason = MSG_BUILD_HOUSE
	elif recipe.id == "boat" and not (w.terrain.water(cx, cy) and w.terrain.biome_at(cx, cy) == "sea"):
		reason = MSG_BOAT_SEA
	elif recipe.id != "boat" and w.terrain.water(cx, cy):
		reason = MSG_WATER
	else:
		var path: bool = Combat.hypot(cx - CAVE.x, cy - CAVE.y) <= 75 or Combat.hypot(cx - (BASE.x + 35), cy - BASE.y) <= 32
		for n in NPCS:
			if Combat.hypot(cx - n.x, cy - n.y) < 30:
				path = true
		if path:
			reason = MSG_BUILD_PATH
		else:
			for res in w.get("resources", []):
				if not res.get("inCave", false) and (res.get("alive", true) or (res.type == "wood" and not res.get("removed", false))) \
						and not NOT_TREE.has(res.type) and Combat.hypot(res.x - cx, res.y - cy) < 25:
					reason = MSG_BUILD_TREE
					break
	if reason == "":
		for b in st.get("buildings", []):
			if int(b.x) == gx and int(b.y) == gy and not ["floor", "stoneFloor", "roof", "ceiling", "deskLamp", "wallLamp"].has(b.type):
				reason = MSG_BUILD_TAKEN
				break
	if reason == "":
		var inv := available_inventory(st)
		var parts := []
		var cost := recipe_cost(st, recipe)
		for k in cost:
			if int(inv.get(k, 0)) < int(cost[k]):
				parts.append("%d %s" % [int(cost[k]) - int(inv.get(k, 0)), w.names.get(k, k)])
		if not parts.is_empty():
			reason = MSG_BUILD_MISSING + ", ".join(parts)
	return {"gx": gx, "gy": gy, "cx": cx, "cy": cy, "valid": reason == "", "reason": reason}


static func place_boat(w: Dictionary, gx: int, gy: int) -> bool:
	return place_build(w, BOAT_RECIPE, gx, gy)


## game.js:451-455 place, for the boat and the star beacon: pays from the bag,
## then from chests within 120 px (model.js:131), adds the building with its 0.6
## id, takes berries, herbs and loose forage within 25 px of the tile (they
## regrow 360 s later), sets beaconBuilt for the beacon with the crystal sound
## and its toast, 5 XP, saves and names it. The second toast is written in the
## same call as the beacon's, so in 0.6 only the second is ever on screen
## (README finding 35); the log keeps both, in order.
static func place_build(w: Dictionary, recipe: Dictionary, gx: int, gy: int) -> bool:
	var st: Dictionary = w.state
	var loc := build_placement(w, recipe, gx, gy)
	if not loc.valid:
		Combat._notify(w, loc.reason)
		return false
	var cost := recipe_cost(st, recipe)
	for k in cost:
		var left: int = int(cost[k])
		var own: int = mini(left, int(st.inventory.get(k, 0)))
		st.inventory[k] = int(st.inventory.get(k, 0)) - own
		left -= own
		for b in _nearby_chests(st):
			var have: int = int(b.get("items", {}).get(k, 0))
			var n := mini(left, have)
			if n != 0:
				b.items[k] = have - n
				left -= n
	st.buildings.append({"id": "b%s:%d:%d" % [_js_number(st.worldAge), gx, gy], "x": gx, "y": gy, "type": recipe.id,
		"paidWood": int(cost.get("wood", 0))})
	for res in w.get("resources", []):
		if not res.get("inCave", false) and NOT_TREE.has(res.type) and Combat.hypot(res.x - loc.cx, res.y - loc.cy) < 25:
			res.alive = false
			st.regrowth[_js_number(float(res.id)) if (res.id is int or res.id is float) else str(res.id)] = st.worldAge + 360
	if recipe.id == "beacon":
		st.beaconBuilt = true
		Combat._sound(w, "crystal")
		Combat._notify(w, MSG_BEACON)
	Combat.gain_xp(st, PLACE_XP)
	Combat._sound(w, "build")
	Combat.save(w)
	Combat._notify(w, recipe.name + MSG_PLACED)
	return true


## model.js:129 nearbyChests, outdoors.
static func _nearby_chests(st: Dictionary) -> Array:
	var out := []
	for b in st.get("buildings", []):
		if b.get("type", "") == "chest" and Combat.hypot((b.x + 0.5) * 32 - st.player.x, (b.y + 0.5) * 32 - st.player.y) <= CHEST_RADIUS:
			out.append(b)
	return out


## A number as JavaScript's String() writes it, for whole numbers and for
## fractions up to 17 significant digits (the 0.6 building id holds worldAge).
static func _js_number(v: float) -> String:
	if v == floorf(v) and absf(v) < 1e15:
		return str(int(v))
	for digits in range(1, 18):
		var s := String.num(v, digits)
		if float(s) == v:
			return s
	return String.num(v, 17)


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


# ------------------------------------------------------------------ fishing

## game.js:421. The first water point on rings of 20 to 70 px around Simm,
## 16 directions each, east first and then clockwise on screen. None in a cave
## or a room. Water is inWater (game.js:50), so the sea, both lakes and the
## desert pond count, and so does the sea under the boat.
static func shore_point(w: Dictionary):
	var st: Dictionary = w.state
	if st.get("inCave", false) or st.get("interior", null) != null:
		return null
	var p: Dictionary = st.player
	for radius in SHORE_RADII:
		for a in 16:
			var angle: float = a * PI / 8
			var x: float = p.x + cos(angle) * radius
			var y: float = p.y + sin(angle) * radius
			if w.terrain.water(x, y):
				return {"x": x, "y": y}
	return null


## game.js:422. A second press puts the rod away.
static func begin_fishing(w: Dictionary) -> void:
	if w.fishing != null:
		w.fishing = null
		Combat._notify(w, MSG_ROD_AWAY)
		return
	var shore = shore_point(w)
	if shore == null:
		Combat._notify(w, MSG_NO_SHORE)
		return
	w.fishing = {"x": shore.x, "y": shore.y, "time": 0.0, "origin": {"x": w.state.player.x, "y": w.state.player.y}}
	Combat._notify(w, MSG_CAST)


## game.js:511, once per frame of play. Simm more than 12 px from where the cast
## began ends it; otherwise after 3 s the catch: 1 fish (2 with Kalameister)
## through addOrDrop, so a full bag drops it at Simm's feet; 8 XP and the fish
## sound either way; the catch toast only when the fish went into the bag.
static func tick_fishing(w: Dictionary, dt: float) -> void:
	if w.fishing == null:
		return
	var st: Dictionary = w.state
	var p: Dictionary = st.player
	w.fishing.time += dt
	if Combat.hypot(p.x - w.fishing.origin.x, p.y - w.fishing.origin.y) > FISH_MOVE:
		w.fishing = null
		Combat._notify(w, MSG_MOVED)
	elif w.fishing.time >= FISH_WAIT:
		var added := Combat.add_or_drop(w, "fish", 2 if st.skills.get("angler", 0) else 1)
		Combat.gain_xp(st, FISH_XP)
		Combat._sound(w, "fish")
		if added:
			Combat._notify(w, MSG_CATCH)
		w.fishing = null
		Combat.save(w)


## The rod's part of beginAction (game.js:400). combat_rules.gd logs "fishing"
## where 0.6 calls beginFishing; this runs it. `menu_after` is true when the
## same pad read opened a menu after the press (Y, View, Menu or up, which
## game.js:566-567 read after X): 0.6 casts first and openModal then clears the
## cast, so the press runs on the cast as it was before the read. `menu_before`
## is true when an earlier A in the same read (run here first) opened a menu:
## paused stops beginAction, so nothing happens.
static func _run_fishing(w: Dictionary, menu_before: bool, menu_after: bool, fishing_before) -> void:
	if menu_before:
		return
	if menu_after:
		w.fishing = fishing_before
		begin_fishing(w)
		w.fishing = null
		return
	if not w.started or w.paused or w.death != null:
		return
	begin_fishing(w)


## game.js:480, the area name under the minimap (fifth slice). The home's
## floor first, then the biome under Simm when outside, then the boat, the
## cave, a closed ring of walls (the terrain's is_sheltered) and the forest.
## The sea has no name of its own: in the boat it reads as the boat.
const AREA := {
	"et": {"home": "Sinu kodu \u00b7 %d. korrus", "volcano": "Tuham\u00e4e vulkaan", "snow": "Lumem\u00e4ed",
		"jungle": "D\u017eungel", "desert": "P\u00e4ikeseliiva k\u00f5rb", "boat": "S\u00f5udepaat \u00b7 Idameri",
		"cave": "Metsakristalli salakoobas", "safe": "Sinu turvaline kodu", "forest": "Rohelaane mets"},
	"en": {"home": "Your home \u00b7 %d. floor", "volcano": "Ashpeak volcano", "snow": "Snowy mountains",
		"jungle": "Jungle", "desert": "Sunsand desert", "boat": "Rowboat \u00b7 Eastern sea",
		"cave": "Forest crystal cave", "safe": "Your safe home", "forest": "Greenwood forest"},
}


static func area_name(w: Dictionary, lang := "et") -> String:
	var t: Dictionary = AREA["et" if lang == "et" else "en"]
	var st: Dictionary = w.state
	var inter = st.get("interior", null)
	if inter != null:
		return t.home % (int(inter.get("level", 0)) + 1)
	if Combat.is_outside(w):
		var b: String = w.terrain.biome_at(st.player.x, st.player.y)
		if ["volcano", "snow", "jungle", "desert"].has(b):
			return t[b]
	if st.get("boatId", null) != null:
		return t.boat
	if st.get("inCave", false):
		return t.cave
	if w.terrain.is_sheltered(w):
		return t.safe
	return t.forest


## The HUD line (updateHUD, game.js:481-482) through target_policy.gd's prompt,
## with the cast and the rod's shore test from this file. It asks get_target,
## which holds the A target's lock, as updateHUD does each frame. Empty while
## paused or defeated (game.js:483 hides it).
static func hud_prompt(w: Dictionary, lang := "et") -> String:
	if w.paused or w.death != null:
		return ""
	var tool := Combat.tool_id(w)
	var ui := {"build": w.build_type != null, "pad": w.get("input_mode", "") == "pad",
		"fishing": w.fishing != null,
		"charge_power": Combat.bow_stats(w.state, w.charge.time).power if w.charge != null else -1.0,
		"rod_shore": tool == "rod" and shore_point(w) != null,
		"cliff_hint": float(w.get("cliff_hint_until", 0.0)) > float(w.get("elapsed", 0.0))}
	var t := get_target(w)
	var target = null if t.is_empty() else {"label_et": t.label, "label_en": t.label_en}
	return Policy.prompt(lang, ui, tool, target)


# --------------------------------------------------------------- the frame

## game.js:882 frame() with this slice's parts in browser order: read the pad
## (its A press, an interact or a menu button), tick the whale, then update.
static func frame(w: Dictionary, dt: float, pad, now_ms: float) -> void:
	var a_pressed := false
	if pad != null and w.assets_ready:
		a_pressed = pad.get("buttons", []).has(0) and not w.pad_previous.get(0, false)
	var was_paused: bool = w.paused
	var n0: int = w.log.size()
	var fishing_before = w.fishing
	var stick := Combat.read_pad(w, pad, now_ms)
	_run_interacts(w, n0, fishing_before)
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
		# game.js:511 runs inside update() after hunger and before the meteor,
		# Nups and the creatures; here after all of update (README, finding 27).
		if w.death == null:
			tick_fishing(w, dt)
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
	var fishing_before = w.fishing
	Combat.key_down(w, code, repeat)
	_run_interacts(w, n0, fishing_before)


static func key_up(w: Dictionary, code: String) -> void:
	Combat.key_up(w, code)


static func _has_menu(w: Dictionary, from: int, to: int) -> bool:
	for j in range(from, to):
		if str(w.log[j]).begins_with("menu:"):
			return true
	return false


static func _run_interacts(w: Dictionary, from: int, fishing_before = null) -> void:
	var read_end: int = w.log.size()
	var i := from
	while i < w.log.size():
		if w.log[i] == "interact":
			w.log[i] = "interact:run"
			interact(w)
		elif w.log[i] == "jump":
			# Fifth slice: game.js:61 jump(), for F and for A with no target.
			w.log[i] = "jump:run"
			Combat.jump(w)
		elif w.log[i] == "fishing":
			w.log[i] = "fishing:run"
			_run_fishing(w, _has_menu(w, read_end, w.log.size()), _has_menu(w, i + 1, read_end), fishing_before)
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
	w.target_lock = null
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
	# game.js:122: a save with Nups as a friend but no position for it (a save
	# from before the meeting was written, or one edited by hand) puts Nups
	# next to Simm.
	var st: Dictionary = w.state
	if st.get("alienFriend", false) and st.get("alien", null) == null:
		st.alien = {"x": st.player.x + 35, "y": st.player.y + 25, "inCave": st.get("inCave", false)}
	recover_shore_position(w)
	add_region_fields(w)
	w.region.defeats = defeats
	w.region.pearl_recovery = pearls
	apply_family_placeholders(w, opt_in)
