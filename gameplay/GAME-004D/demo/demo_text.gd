extends RefCounted
## DEMO ONLY. English beside the browser's Estonian toasts, the preset names and the help
## lines. The toasts themselves come from combat_rules.gd, not from here.

const Rules := preload("res://combat_rules.gd")

const TOAST_EN := {
	Rules.MSG_LOOT: "Loot dropped: pick it up with A / E.",
	Rules.MSG_MORNING: "A new morning. Everything you carry is still there.",
	Rules.MSG_NIGHT: "Night has come. A campfire, a torch and home protect you.",
	Rules.MSG_DAWN: "A new day begins! You survived the night.",
	Rules.MSG_CAVE: "Explore the cave halls. The exit is by the arch of light.",
	Rules.MSG_HOUSE: "Your home. Rest in bed or furnish the room.",
	Rules.MSG_NO_TOOL: "Craft that tool first.",
	Rules.MSG_WELCOME_BACK: "Welcome back, Simm!",
	Rules.MSG_STARVE: "Your stomach is empty! Eat berries.",
	Rules.MSG_NEST: "Nups brought berries to the base!",
}
const BAG_FULL_EN := "%s dropped: the backpack is full."

const PRESETS := [
	["Meadow wolf", "Early wolf at its home, a rabbit, Nups following. Bow, axe, torch in the bag."],
	["Cave bats", "Forest cave: three near bats with 1 health, deep bats with 2. Bow and torch."],
	["Night zombies", "Dusk in 0.1 s: four zombies 260 px around Simm, a campfire to the north-east."],
	["One heart", "1 heart, just bitten, 2 s of protection, the wolf beside Simm. Try F5 then F9."],
]

const HELP := [
	"BROWSER 0.6 KEYS: WASD / arrows move · Space hold and release: swing or bow · 1 to 6 tools · Esc pause · I / C / K / J bag · B build",
	"BROWSER 0.6 PAD: left stick move · right stick aim · RT hold and release · X swing or instant arrow · LB / RB tools · View bag · Menu pause · B close",
	"DEMO ONLY: F1 to F4 presets · F5 save to memory · F9 load from memory · Tab shelter on / off",
]
