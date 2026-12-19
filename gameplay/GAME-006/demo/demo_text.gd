extends RefCounted
## DEMO ONLY. English beside the browser's Estonian toasts, the preset notes and the help
## lines. The toasts themselves come from combat_rules.gd and region_rules.gd, not from here.

const Rules := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")

const TOAST_EN := {
	Rules.MSG_LOOT: "Loot dropped: pick it up with A / E.",
	Rules.MSG_MORNING: "A new morning. Everything you carry is still there.",
	Rules.MSG_WELCOME_BACK: "Welcome back, Simm!",
	Region.MSG_PICKED_UP: "You picked your things up.",
	Region.MSG_BAG_IS_FULL: "The backpack is full.",
	Region.MSG_NPC_BAG_ROOM: "MAKE ROOM IN YOUR BACKPACK.",
	Region.MSG_WHALE_THANKS: "THE WHALE WAVES! YOU FOUND A SEA PEARL.",
	Region.MSG_WHALE_ESCAPED: "THE WHALE SWAM ON. TRY AGAIN!",
	Region.MSG_RAINBOW: "You found gold at the end of the rainbow!",
	Region.MSG_BOSS_REWARD: "PROPOSED: one-time reward for the boss stand-in.",
	Region.MSG_RAINBOW_APPEARS: "A rare rainbow! Gold waits at its end.",
	Region.MSG_SHORE_TOO_FAR: "Paddle closer to the shore to step out.",
	Region.MSG_PEARL_IN_BOAT: "PROPOSED: the pearl waits in the boat until Simm steps ashore.",
	Region.MSG_BOARD: "Paddle with the left stick or WASD. A on the shore steps out.",
	Region.MSG_CAVE_TOOLS: "You need a pickaxe and a torch to go into the cave.",
	Region.MSG_CAVE_ENTER: "Explore the cave hall. The way out is at the arch of light.",
	Region.MSG_BOAT_SEA: "The boat needs sea water.",
	Region.BOAT_RECIPE.name + Region.MSG_PLACED: "Rowing boat placed. Choose the next tile.",
	Region.MSG_CAST: "Line in the water. Wait a moment and keep still.",
	Region.MSG_ROD_AWAY: "The rod is put away.",
	Region.MSG_NO_SHORE: "Go to the shore of a water body to fish.",
	Region.MSG_MOVED: "You moved away: the catch is lost.",
	Region.MSG_CATCH: "Got a fish! Cook it at a campfire.",
	Rules.MSG_CAVE_FOUND: "You found a hidden cave!",
}
const BAG_FULL_EN := "%s dropped: the backpack is full."

const PRESET_NOTES := [
	"Prepared state: pickaxe and torch made, Karjon's quest open. Karjon is north-east, the two skeletons beyond him.",
	"Prepared state: one heart, the nearer skeleton 136 px away. Lose here to see the defeat and the return.",
	"Prepared state: four bones and two iron ore in the bag, standing at Karjon. Press A twice.",
	"Prepared state: in a boat 208 px from the whale. A opens the game, A starts it, hold RT.",
	"OPT-IN, not 0.6: a 12-health troll as the boss stand-in and a penguin marker. Numbers are proposals. F10 switches them.",
	"Day 10 is a rainbow day. At 90 s the rainbow appears about 320 px away for 120 s. Walk to its end, press A.",
	"OPT-IN, not 0.6: a full bag. Catch the whale, paddle west to the coast, A to step out, then pick the pearl up.",
	"Prepared state: boat materials in the bag on Salty's beach. P places the boat east of Simm (stands in for Y, boat row, A). A boards, A ashore.",
	"Prepared state: pickaxe and torch made, at the hidden cave mouth. A enters, step down, A at the arch leaves.",
	"Prepared state: rod made and in hand, on the camp lake's east shore. X, RT or Space casts; keep still 3 s for a fish.",
	"Prepared state: the cave not yet found, 272 px south of it. Walk north: within 160 px the next whole second finds it.",
]

const HELP := [
	"BROWSER 0.6 KEYS: WASD / arrows move \u00b7 Space hold and release: swing \u00b7 E talk, pick up \u00b7 Enter / Space press the menu button \u00b7 Esc close",
	"BROWSER 0.6 PAD: left stick move \u00b7 right stick aim \u00b7 X or RT swing \u00b7 A talk, pick up, press the menu button \u00b7 RT hold in the whale game \u00b7 B close",
	"DEMO ONLY: F1 to F4, F7, F11, F12, G, H presets \u00b7 F6, F8 opt-in presets \u00b7 F10 family placeholders on/off \u00b7 P place the boat \u00b7 F5 save \u00b7 F9 load",
]
