extends RefCounted
## DEMO ONLY. English beside the browser's Estonian toasts, the preset names and the help
## lines. The toasts themselves come from survival_rules.gd, not from here.

const Rules := preload("res://survival_rules.gd")

const TOAST_EN := {
	Rules.MSG_LOOT: "Loot dropped: pick it up with A / E.",
	Rules.MSG_MORNING: "A new morning. Everything you carry is still there.",
	Rules.MSG_NIGHT: "Night has come. A campfire, a torch and home protect you.",
	Rules.MSG_DAWN: "A new day begins! You survived the night.",
	Rules.MSG_CAVE: "Explore the cave halls. The exit is by the arch of light.",
	Rules.MSG_HOUSE: "Your home. Rest in bed or furnish the room.",
	Rules.MSG_WELCOME_BACK: "Welcome back, Simm!",
	Rules.MSG_STARVE: "Your stomach is empty! Eat berries.",
	Rules.MSG_HEAT: "HOT! DRINK WATER OR FIND AN OASIS.",
	Rules.MSG_LAVA: "Lava burns! Step on the dark stone and keep away from the crater.",
	Rules.MSG_NO_FOOD: "Pick berries or cook food at the campfire.",
	Rules.MSG_GOOD_MORNING: "GOOD MORNING!",
	Rules.MSG_HOUSE_READY: "Your house is ready! The door waits south-west of the camp.",
}

const PRESETS := [
	["Camp at dusk", "Day 1 at 290 s beside the camp rest spot. Hunger 30, thirst 60, 3 hearts, a house ordered for day 2. Berries, stew and water in the bag."],
	["Desert", "480 px north of the oasis. Thirst 10, one water in the bag. Heat rises, thirst falls."],
	["Oasis edge", "64 px from the oasis: thirst comes back faster than the desert takes it."],
	["Lava line", "Dark stone 55 px south of a lava line. Walk north (W) to step on it."],
	["Crater", "Dark stone 110 px from the crater at world age 214: the warning, then the eruption."],
	["Volcano cave", "60 px from a lava pool with 2 hearts. Nups waits in the cave."],
	["One heart, starving", "1 heart, just hurt (2 s protection), hunger 0, starving timer 13.5. Wait, or press F5 then F9 at once."],
]

const HELP := [
	"BROWSER 0.6 KEYS: WASD / arrows move · E act (rest at the camp spot) · R eat · Space swing · 1 to 6 tools · Esc pause · I / C / K / J bag",
	"BROWSER 0.6 PAD: left stick move · A act · LT eat · X swing · LB / RB tools · View bag · Menu pause · B close",
	"DEMO ONLY: F1 to F4, F6 to F8 presets · F5 save to memory · F9 load from memory · F10 enter / leave the volcano cave · F11 refill food and water · F12 drink (bag Use) · Tab shelter",
]
