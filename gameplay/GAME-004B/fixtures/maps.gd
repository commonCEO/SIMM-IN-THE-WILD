extends RefCounted
## DEMO ONLY. Six small placeholder worlds in the case-world format that
## case_world.gd reads (the same format as fixtures/browser_golden.json).
## Positions are browser pixels, 32 per tile. Nothing here is a level design.

const ORDER := ["camp", "nups_rock", "lock", "ledge", "cave", "x_order"]

const TITLE := {
	"et": {
		"camp": "Laager: suhtlus võidab ressursi",
		"nups_rock": "Nups ja kivi: kirka käes, viip näitab Nupsi",
		"lock": "Lukk: hoitav sihtmärk võib olla kuni 2 punkti halvem",
		"ledge": "Aste: teise taseme põõsas ei loe",
		"cave": "Koobas: tasemeid ei kontrollita",
		"x_order": "X järjekord: sein, loom, alles siis ressurss",
	},
	"en": {
		"camp": "Camp: an interaction beats a resource",
		"nups_rock": "Nups and the rock: pickaxe in hand, the prompt shows Nups",
		"lock": "Lock: the held target may score up to 2 points worse",
		"ledge": "Ledge: a bush on another level does not count",
		"cave": "Cave: levels are not checked",
		"x_order": "X order: wall, creature, only then the resource",
	},
}

const TRY := {
	"et": {
		"camp": "Alguses võidab LEINA: põõsas on lähemal, aga saab +8, kui mõni suhtlus on ulatuses. Puidukuhi +8 ei saa.",
		"nups_rock": "Vaata kivi poole ja vajuta X: kirka lööb tühja, kivi ei kaevandata. A / E tervitab Nupsi.",
		"lock": "Pööra sihti J / K või parema kangiga. Lukk peab kuni 2 punkti vahe.",
		"ledge": "Põõsas on lähemal, aga kõrgemal astmel. Viip näitab puud.",
		"cave": "Kristall, väljapääs ja maak on koos. Nahkhiir on X jaoks.",
		"x_order": "X lööb kõigepealt seina, siis rebast, alles siis puud. A / E raiub puud kohe.",
	},
	"en": {
		"camp": "At the start LEINA wins: the bush is closer but gets +8 while an interaction is in range. The wood drop does not get +8.",
		"nups_rock": "Face the rock and press X: the pickaxe swings at nothing, the rock is not mined. A / E greets Nups.",
		"lock": "Turn the aim with J / K or the right stick. The lock holds up to a 2 point gap.",
		"ledge": "The bush is closer but on a higher level. The prompt shows the tree.",
		"cave": "Crystal, exit and ore are close together. The bat is there for X.",
		"x_order": "X hits the wall first, then the fox, only then the tree. A / E chops the tree at once.",
	},
}


static func _ui() -> Dictionary:
	return {"started": true, "paused": false, "death": false, "cooldown": 0.0, "build": false, "pad": false,
		"fishing": false, "charge_time": -1.0, "rod_shore": false, "cliff_hint": false}


static func _res(id: String, type: String, x: float, y: float, extra := {}) -> Dictionary:
	var s := {"kind": "resource", "id": id, "type": type, "x": x, "y": y, "alive": true, "removed": false}
	s.merge(extra, true)
	return s


static func _base(place: String, player: Array, aim: Array, tool: String, owned: Array) -> Dictionary:
	return {"place": place, "cave_kind": "forest", "boat": false, "tool": tool, "owned_tools": owned,
		"world_age": 100.0, "player": player, "aim": aim, "levels": [], "sources": [], "walls": [],
		"creatures": [], "ui": _ui(), "meteor_arrived": false, "alien_friend": false, "crystal_found": false}


static func world(id: String) -> Dictionary:
	var all_tools := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]
	var w: Dictionary
	match id:
		"camp":
			w = _base("outside", [640.0, 650.0], [0.0, 1.0], "hand", all_tools)
			w.base = [640.0, 560.0]
			w.sources = [
				_res("bush_camp", "berries", 640.0, 676.0),
				_res("tree_camp", "wood", 700.0, 690.0),
				{"kind": "drop", "id": "drop_wood", "item": "wood", "amount": 3, "x": 668.0, "y": 640.0, "room": ""},
				{"kind": "npc", "id": "npc_leina", "name": "LEINA", "x": 616.0, "y": 650.0},
			]
		"nups_rock":
			w = _base("outside", [1484.0, 894.0], [1.0, 0.0], "pickaxe", all_tools)
			w.meteor = [1440.0, 864.0]
			w.meteor_arrived = true
			w.sources = [_res("rock_meteor", "stone", 1500.0, 894.0)]
		"lock":
			w = _base("outside", [640.0, 640.0], [0.0, 1.0], "hand", all_tools)
			w.sources = [
				_res("bush_south", "berries", 640.0, 660.0),
				_res("bush_north", "berries", 640.0, 620.0),
			]
		"ledge":
			w = _base("outside", [660.0, 640.0], [0.0, -1.0], "axe", all_tools)
			w.levels = [{"x0": 600.0, "y0": 560.0, "x1": 760.0, "y1": 620.0, "level": 1}]
			w.sources = [
				_res("bush_ledge", "berries", 670.0, 610.0),
				_res("tree_ledge", "wood", 640.0, 676.0),
			]
		"cave":
			w = _base("cave", [1770.0, 420.0], [1.0, 0.0], "pickaxe", all_tools)
			w.crystal = [1800.0, 400.0]
			w.exit = [1740.0, 440.0]
			w.sources = [_res("ore_cave", "ironOre", 1772.0, 380.0, {"in_cave": true, "cave_kind": "forest"})]
			w.creatures = [{"id": "bat", "x": 1700.0, "y": 420.0, "in_cave": true, "cave_kind": "forest", "hp": 3}]
		"x_order":
			w = _base("outside", [640.0, 640.0], [1.0, 0.0], "axe", all_tools)
			w.sources = [
				_res("tree_x", "wood", 680.0, 640.0),
				_res("bush_x", "berries", 640.0, 690.0),
			]
			w.walls = [{"id": "wall_x", "x": 640.0, "y": 590.0}]
			w.creatures = [{"id": "fox", "x": 595.0, "y": 640.0, "in_cave": false, "cave_kind": "forest", "hp": 3}]
		_:
			push_error("unknown map " + id)
			w = _base("outside", [0.0, 0.0], [1.0, 0.0], "hand", ["hand"])
	return w
