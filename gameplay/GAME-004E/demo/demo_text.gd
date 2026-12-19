extends RefCounted
## DEMO ONLY. English beside the browser's Estonian toasts, the preset names and the help
## lines. The toasts themselves come from nups_rules.gd, not from here.

const Rules := preload("res://nups_rules.gd")

const TOAST_EN := {
	Rules.MSG_METEOR: "A shooting star in the east! A small visitor is arriving there.",
	Rules.MSG_FRIEND: "Nups is your friend! B / T tells it to wait or to come along.",
	Rules.MSG_FIND_FIRST: "First find Nups, who came with the meteorite.",
	Rules.MSG_WAIT: "Nups waits here. Go to it and press B / T to call it along.",
	Rules.MSG_COME: "Nups comes with you and slows enemies down.",
	Rules.MSG_TOO_FAR: "Nups waits where you left it. Call it from close by.",
	Rules.MSG_NEST: "Nups brought berries to the base!",
	Rules.MSG_CAVE: "Explore the cave halls. The exit is by the arch of light.",
	Rules.MSG_HOUSE: "Your home. Rest in bed or furnish the room.",
	Rules.MSG_MORNING: "A new morning. Everything you carry is still there.",
	Rules.MSG_WELCOME_BACK: "Welcome back, Simm!",
	Rules.MSG_FIRST_START: "Karjon knows where the cave is hidden. A / E talks or jumps. View / I opens the menu.",
	Rules.MSG_PICKED_UP: "You picked your things up.",
	Rules.MSG_BAG_FULL_SHORT: "The backpack is full.",
	Rules.MSG_CRYSTAL: "Forest crystal found! Your first big adventure is done.",
	Rules.MSG_NEED_TOOLS: "You need a pickaxe and a torch to go into the cave.",
}
## model.js:171-177 names, for the demo labels.
const NPC_NAMES := {"ranger": "Leina", "miner": "Bronkings", "trader": "Salty", "karjon": "Karjon", "anyo": "Anyo", "diego": "Diego"}
const BAG_FULL_EN := "%s dropped: the backpack is full."

const PRESETS := [
	["Meteor", "Day 1 at 50 s, the meteor has not landed. Walk east to the greeting point and press E."],
	["Following", "Nups follows 28 px behind the aim. Walk round the pond; T or pad B makes it wait."],
	["Nest", "Nups waits 108 px from a nest. Star rank 3 and Usin abiline: 4 berries every 14 s."],
	["Boat", "Simm in a boat on the sea strip, Nups following on the shore. Nups cannot walk on water."],
	["Bronkings", "Bronkings and a tree in reach, Nups following. T and pad B still command Nups; E talks to Bronkings."],
	["Full bag", "Nups waits by the nest and the bag is full: the berries fall on the ground. Delete frees a slot, E picks them up."],
]

const HELP := [
	"BROWSER 0.6 KEYS: WASD / arrows move · E acts on the ringed target (greets Nups) · T wait or come · B build menu · Esc close or pause",
	"BROWSER 0.6 PAD: left stick move · right stick aim · A as E · B close a menu, leave build mode, else wait or come · Y build · View bag · Menu pause",
	"DEMO ONLY: F1 to F4, F11, F12 presets · F5 save · F9 load · F6 forest cave · F7 volcano cave · F8 house · F10 lose all hearts · Tab build mode · Delete frees a bag slot",
]
