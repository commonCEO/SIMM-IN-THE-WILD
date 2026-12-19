## GAME-005C: browser 0.6 house, building and workbench crafting as portable
## Godot 4 GDScript.
##
## The workbench menus (crafting at the camp bench or by hand, tools, gear and
## the bag upgrade), the build menu indoors and outdoors, the house service
## (Bronkings builds and upgrades the prefab home over three game days), the
## prefab home with its upper floors, build mode with its cursor, placement
## rules and placing, and what interrupts build mode: a menu, a defeat and a
## page reload.
##
## Static functions over one in-memory world Dictionary `w`: the saved `state`
## (src/model.js freshState, only the fields this slice reads or writes), plus
## what the browser keeps in module scope for it (src/game.js:44-53 and
## :221-225): the pause flag, the defeat overlay, the held keys, the pad's
## previous buttons, the open menu, its focus, remembered selections and
## filters, the build type, rotation and cursor, the input mode, the target
## lock, the aim, the autosave timer and the camp resources.
##
## Built from GAME-005B (gameplay/GAME-005B/production_rules.gd at ce0e0d2).
## The garden menu and the garden, crop and harvest rules stay in GAME-005B;
## the fire and furnace menus are kept because renderWorkbench draws them with
## the craft and build menus.
##
## Each function copies one browser function; the line it copies is named
## above it. Numbers, order of checks and frame order follow 0.6 exactly,
## including the behaviour the README lists as browser findings. Nothing here
## reads files, the scene tree or the clock: the caller passes dt, the pad
## state and the time in milliseconds.
##
## The terrain is the caller's: w.terrain answers water() (the sea east of
## sea_x, one pond, the desert oasis) and the cave room for dungeonBlocked, as
## the recorder's stand-in does. Height is not modelled: every place this
## slice uses is within 12 tiles of the camp centre, where model.js heightAt
## returns 0.
##
## Not in this slice: player-built houses from walls, floors, doors, windows
## and roofs. A new 0.6 game has no menu entry for those parts (README,
## finding 1); findHouses is kept because placement asks it.
##
## Events go to w.log as strings: "save", "sound:<id>", "notify:<text>",
## "jump", "alien", "changeTab", "openMain", "collect", "unmodeled:<what>".
extends RefCounted

const TILE := 32
const W := 192                                     # model.js WORLD.width
const H := 144                                     # model.js WORLD.height
const BASE := Vector2(31 * 32, 29 * 32)            # game.js:27
const BENCH := Vector2(31 * 32 + 35, 29 * 32)      # game.js:218, :373
const BENCH_REACH := 46.0
const CAMP_REST := Vector2(31 * 32 - 55, 29 * 32 + 6)  # game.js:373
const CAMP_REST_REACH := 35.0
const CAVE := Vector2(65 * 32, 29 * 32)            # model.js WORLD.cave
const CAVE_REACH := 58.0
const VOLCANO := Vector2(132 * 32, 112 * 32)       # model.js WORLD.volcano
const VOLCANO_REACH := 60.0
const METEOR := Vector2(45 * 32, 27 * 32)          # game.js:27
const ALIEN_REACH := 55.0
const DEFEAT_RETURN := Vector2(31 * 32, 29 * 32 + 64)  # game.js:472
const RESOURCE_REACH := 45.0                       # game.js:365
const NPC_REACH := 44.0                            # game.js:368
const BUILDING_REACH := 42.0                       # game.js:369
const PREFAB_REACH := 55.0                         # game.js:373
const STATION_REACH := 48.0                        # game.js:219, :374
const ROOM_REACH := 45.0                           # game.js:621
const ROOM_EXIT := Vector2(6 * 32, 8 * 32)         # game.js:622
const ROOM_EXIT_REACH := 50.0
const ROOM_SPAWN := Vector2(6 * 32, 7.5 * 32)      # game.js:72
const ROOM_FLOOR_SPAWN := Vector2(6 * 32, 7 * 32)  # game.js:632-633
const BRONKINGS_REACH := 65.0                      # game.js:248
const BUILD_REACH := 145.0                         # game.js:434
const AIM_REACH := 48.0                            # game.js:424, :426
const PATH_CAVE := 75.0                            # game.js:442
const PATH_BENCH := 32.0
const PATH_NPC := 30.0
const TREE_GAP := 25.0                             # game.js:443, :453
const CHEST_RADIUS := 120.0                        # model.js:129 nearbyChests
const STACK_SIZE := 20                             # model.js:3
const FUEL_PER_WOOD := 120.0                       # game.js:277
const COOK_FUEL := 5.0                             # game.js:267
const CRAFT_XP := 8                                # game.js:269
const PLACE_XP := 5                                # game.js:454
const DAWN_XP := 20                                # game.js:508
const ACTION_COOLDOWN := 0.28                      # game.js:383
const REGROW_AFTER := 360.0                        # game.js:453
const AUTOSAVE_AFTER := 10.0                       # game.js:522
const DAY_LENGTH := 360.0                          # model.js:82
const NIGHT_START := 300.0                         # game.js:508
const DEFEAT_RESTORE_AT := 1.0                     # game.js:472
const DEFEAT_END_AT := 2.7                         # game.js:472
const WALK_SPEED := 105.0                          # game.js:498
const PAD_DEADZONE := 0.18                         # game.js:574
const AIM_STICK := 0.2                             # game.js:573
const CURSOR_STICK := 0.5                          # game.js:566
const CURSOR_REPEAT_FIRST := 280.0                 # game.js:566
const CURSOR_REPEAT_NEXT := 140.0
const MENU_STICK := 0.40                           # game.js:556
const MENU_REPEAT_FIRST := 260.0                   # game.js:558
const MENU_REPEAT_NEXT := 85.0                     # game.js:559
const PREFAB_ID := "prefab-home"                   # game.js:72, model.js:262

const WORKBENCH_KINDS := ["craft", "build", "fire", "furnace"]  # game.js:221
const MAIN_TABS := ["bag", "journal", "craft", "build", "skills", "map"]
const STRUCTURES := ["floor", "stoneFloor", "wall", "window", "door", "roof", "ceiling", "stairs"]  # game.js:226, :274
const INTERIOR_BUILD_IDS := ["chest", "bed", "table", "stairs", "ceiling", "deskLamp", "wallLamp", "yardLamp", "crystalLamp",
	"frostLamp", "goldLamp", "fire", "furnace"]   # game.js:271
const BASIC_RECIPE_ORDER := ["house", "fiber", "pickaxe", "torch", "bow", "rod", "axe", "healPotion", "water", "bag", "ironAxe",
	"copperPickaxe", "floor", "wall", "door", "roof", "window", "ceiling", "stairs", "fire", "chest", "garden", "bed", "table",
	"furnace", "stoneFloor", "deskLamp", "wallLamp", "yardLamp", "crystalLamp", "boat", "nest", "beacon"]  # game.js:223
const FORAGE_TYPES := ["berries", "herbs", "branch", "pebble", "sand"]  # game.js:443, :453 with model.js:185 forageDefs
const TOOL_SLOTS := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]  # model.js:7 tools
## game.js:91, the six camp resources as offsets from the camp centre.
const CAMP_RESOURCES := [[500, -95, 60, "wood"], [501, 98, 45, "stone"], [502, -65, 110, "berries"], [503, 130, -35, "wood"],
	[504, -120, -45, "stone"], [505, 65, 150, "herbs"]]
const SOLID_TYPES := ["wall", "window", "door", "chest", "table", "bed"]  # game.js:447

const MSG_MISSING := "Puudu: "                                                 # game.js:248, :254, :448
const TXT_TIMES := " \u00d7"                                                   # game.js:259, :278
const MSG_PICK := "Vali ehitusosa."  # game.js:432
const MSG_CAVE := "Koopas ei saa ehitada."  # game.js:433
const MSG_FAR := "Liiga kaugel \u2014 liigu l\u00e4hemale."  # game.js:434
const MSG_ROOM_AREA := "V\u00e4ljaspool toa ehitusala."  # game.js:435
const MSG_OUTDOOR_ONLY := "See osa sobib ainult \u00f5ue."  # game.js:436
const MSG_EDGE := "V\u00e4ljaspool ehitusala."  # game.js:438
const MSG_PLOT := "J\u00e4ta maja ehitusplats ja ukseesine vabaks."  # game.js:439
const MSG_HOUSE_THERE := "Valmis maja on ees."  # game.js:440
const MSG_BOAT_SEA := "Paat vajab merevett."  # game.js:441
const MSG_WATER := "Siin on vesi."  # game.js:441
const MSG_PATH := "J\u00e4ta k\u00e4igutee vabaks."  # game.js:442
const MSG_TREE := "Eemalda esmalt puu, k\u00e4nd v\u00f5i kivi."  # game.js:443
const MSG_TAKEN := "See ruut on juba h\u00f5ivatud."  # game.js:445
const MSG_FLOOR_FIRST := "Paigalda esmalt p\u00f5rand."  # game.js:446
const MSG_ON_SIMM := "Simm on ees \u2014 astu k\u00f5rvale."  # game.js:447
const MSG_PLACED := " paigaldatud. Vali j\u00e4rgmine ruut."  # game.js:454
const MSG_BEACON := "T\u00e4hemajakas s\u00e4rab!"  # game.js:454
const MSG_WALL_V := "Sein: vertikaalne"  # game.js:423
const MSG_WALL_H := "Sein: horisontaalne"  # game.js:423
const MSG_BUILD_HELP := "Parem kang / ristnupud valivad ruudu. A paigaldab. B l\u00f5petab."  # game.js:266
const MSG_ORDER_READY_DAY := "Ehitus valmib p\u00e4eval"  # game.js:248
const MSG_FULLY := "Kodu on t\u00e4ielikult uuendatud."  # game.js:248
const MSG_PLOT_TAKEN := "Maja platsil on ehitis. Vabasta plats enne tellimist."  # game.js:248
const MSG_TO_BRONKINGS := "Vii materjalid Bronkingsile laagris."  # game.js:248
const MSG_ORDERED := "Bronkings alustas t\u00f6\u00f6d. Valmis kolme p\u00e4eva p\u00e4rast."  # game.js:265
const MSG_HOUSE_DONE := "Sinu maja on valmis! Uks ootab laagrist edelas."  # game.js:808
const MSG_WELCOME_HOME := "Sinu kodu. Puhka voodis v\u00f5i sisusta tuba."  # game.js:72
const MSG_FLOOR_N := "KORRUS "  # game.js:633
const MSG_NEED_CEILINGS := "\u00dcles minekuks t\u00e4ida 8\u00d76 ehitusala vahelagedega."  # game.js:633
const MSG_OWNED := "Juba olemas"  # game.js:249
const MSG_NEED_BENCH := "Vajad meisterdamislauda."  # game.js:250
const MSG_BASE_TOOL := "Meisterda esmalt p\u00f5hit\u00f6\u00f6riist."  # game.js:251
const MSG_SHORE := "Vee v\u00f5tmiseks mine veekogu kaldale."  # game.js:252
const MSG_NO_FUEL := "Lisa jaama k\u00fctust."  # game.js:253
const MSG_BAG_FULL := "Seljakott on t\u00e4is. Tee ruumi v\u00f5i kasuta hoiukasti."  # game.js:267
const MSG_DONE := " valmis!"  # game.js:269
const MSG_DOOR_OPEN := "Uks lahti."  # game.js:631
const MSG_DOOR_CLOSED := "Uks kinni."  # game.js:631
const MSG_CAVE_TOOLS := "Koopasse minekuks vajad kirkat ja t\u00f5rvikut."  # game.js:388
const MSG_GOOD_MORNING := "HEA HOMMIK!"  # game.js:808
const MSG_MORNING := "Uus hommik. K\u00f5ik asjad on alles."  # game.js:472
const MSG_DAWN := "Algab uus p\u00e4ev! Elasid \u00f6\u00f6 \u00fcle."  # game.js:508
const MSG_NIGHT := "\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind."  # game.js:508
const MSG_WELCOME_BACK := "Tere tagasi, Simm!"  # game.js:125
const TXT_AT_BENCH := "Meisterdamislaud l\u00e4hedal"  # game.js:275
const TXT_BY_HAND := "K\u00e4sitsi meisterdamine \u2014 t\u00f6\u00f6riistad vajavad lauda"  # game.js:275
const TXT_BUILD_LOCATION := "Telli maja Bronkingsilt v\u00f5i vali paigutamiseks sisustus."  # game.js:275
const TXT_STATION_LOCATION := "K\u00fctus ja toiduvalmistamine"  # game.js:275
const TXT_EMPTY_FILTER := "Selles kategoorias pole retsepte."  # game.js:279
const TXT_READY := "Valmis meisterdamiseks"  # game.js:259
const TXT_SEE := "Vaata tingimusi"  # game.js:278
const TXT_CHOOSE := "A \u00b7 Vali"  # game.js:259
const TXT_MAKE := "A \u00b7 Valmista"  # game.js:259
const TXT_IN_BAG := "Kotis"  # game.js:65
const TXT_IN_CHEST := "Kastis"  # game.js:259
const TXT_STAYS_ACTIVE := "Valik j\u00e4\u00e4b p\u00e4rast paigaldamist aktiivseks."  # game.js:259
const TXT_DESC_SERVICE := "Bronkings ehitab ja uuendab sinu kodu. T\u00f6\u00f6 kestab kolm m\u00e4ngup\u00e4eva."  # game.js:264
const TXT_DESC_BUILD := "Ehita ja sisusta oma kodu. Eelvaade selgitab sobimatut paigutust."  # game.js:264
const TXT_DESC_GEAR := "T\u00e4iusta oma varustust."  # game.js:264
const TXT_DESC_HAND := "Saad valmistada k\u00e4sitsi."  # game.js:264
const TXT_DESC_DEFAULT := "Valmista see laagri meisterdamislaual."  # game.js:264
const TXT_CRAFT_EYEBROW := "MEISTERDAMISLAUD"  # game.js:287
const TXT_CRAFT_TITLE := "Valmista midagi head"  # game.js:288
const TXT_BUILD_EYEBROW := "OMA KODU, OMA REEGLID"  # game.js:287
const TXT_BUILD_TITLE := "Ehita oma kodu"  # game.js:288
const HINT_WORKBENCH := "Kang / ristnupud \u00b7 Vali   A \u00b7 Valmista v\u00f5i ehita   LT/RT \u00b7 Kategooria   LB/RB \u00b7 Vaheleht   B \u00b7 Tagasi"  # game.js:338
const HINT_OTHER := "Vasak kang / ristnupud: vali \u00b7 A: kinnita \u00b7 B: tagasi"  # game.js:338
const MENU_TEXT := {                                                           # game.js:287-288
	"craft": [TXT_CRAFT_EYEBROW, TXT_CRAFT_TITLE],
	"build": [TXT_BUILD_EYEBROW, TXT_BUILD_TITLE],
	"fire": ["L\u00d5KKE \u00c4\u00c4RES", "Soe tuli, hea toit"],
	"furnace": ["MAAGIST METALLIKS", "Sulatusahi"],
}
const TXT_FUEL_BUTTON := "Lisa 1 puit \u00b7 K\u00fctust: %d s"                          # game.js:277
## model.js names, in model.js order (the bag lists every one).
const NAMES := {
	"bone": "Luu", "cloth": "Kangas", "fang": "Kihv", "fur": "Karusnahk",
	"frostShard": "J\u00e4\u00e4kild", "trollMoss": "Trollisammal", "gold": "Kuld", "banana": "Banaan",
	"salve": "Ravisalv", "wood": "Puit", "stone": "Kivi", "berries": "Marjad",
	"crystal": "Kristall", "star": "T\u00e4hemetall", "herbs": "Maitsetaim", "meat": "Metsloomaliha",
	"roast": "K\u00fcpseliha", "stew": "Metsahautis", "ironOre": "Rauamaak", "copperOre": "Vasemaak",
	"iron": "Rauakang", "copper": "Vasekang", "slab": "Kiviplaat", "fish": "Kala",
	"cookedFish": "K\u00fcpsetatud kala", "carrot": "Porgand", "potato": "Kartul", "magicFlower": "V\u00f5lulill",
	"healPotion": "Tervendav jook", "speedPotion": "Kiirusejook", "peacePotion": "Loomas\u00f5bra jook", "water": "Joogivesi",
	"pearl": "Merep\u00e4rl", "fiber": "Taimekiud", "sand": "Liiv", "glass": "Klaas",
	"bakedPotato": "K\u00fcpsekartul",
}
## model.js:11 recipes in source order, with the flags this slice reads.
const RECIPES := [
	{"id": "boneBow", "name": "Tugevdatud vibu", "cost": {"bone": 3, "fiber": 2, "wood": 2}, "gear": "bow"},
	{"id": "salve", "name": "Ravisalv", "cost": {"trollMoss": 1, "herbs": 1}, "item": true, "hand": true},
	{"id": "fiberFromCloth", "name": "Taimekiud kangast", "cost": {"cloth": 1}, "item": true, "hand": true, "output": "fiber", "quantity": 4},
	{"id": "hunterCharm", "name": "Jahimehe amulett", "cost": {"fang": 2, "fur": 2, "fiber": 1}, "gear": "charm"},
	{"id": "frostLamp", "name": "J\u00e4\u00e4latern", "cost": {"frostShard": 2, "bone": 1, "stone": 2}, "build": true},
	{"id": "goldLamp", "name": "Kuldlatern", "cost": {"gold": 3, "glass": 1, "wood": 2}, "build": true},
	{"id": "fiber", "name": "Taimekiud", "cost": {"herbs": 1}, "item": true, "hand": true, "quantity": 3},
	{"id": "axe", "name": "Kivikirves", "cost": {"wood": 3, "stone": 4, "fiber": 1}},
	{"id": "pickaxe", "name": "Kivikirka", "cost": {"wood": 3, "stone": 3, "fiber": 1}},
	{"id": "torch", "name": "T\u00f5rvik", "cost": {"wood": 2, "fiber": 1}},
	{"id": "bow", "name": "Vibu", "cost": {"wood": 6, "fiber": 3}},
	{"id": "rod", "name": "\u00d5ng", "cost": {"wood": 4, "fiber": 2}},
	{"id": "ironAxe", "name": "Raudkirves", "cost": {"wood": 3, "iron": 2, "fiber": 1}, "gear": "axe"},
	{"id": "copperPickaxe", "name": "Vaskkirka", "cost": {"wood": 3, "copper": 2, "fiber": 1}, "gear": "pickaxe"},
	{"id": "bag", "name": "Suurem seljakott (+5 pesa)", "cost": {"fiber": 12, "herbs": 2}, "upgrade": true},
	{"id": "roast", "name": "K\u00fcpsetatud liha", "cost": {"meat": 1}, "cook": true},
	{"id": "bakedPotato", "name": "K\u00fcpsekartul", "cost": {"potato": 1}, "cook": true},
	{"id": "stew", "name": "Metsahautis", "cost": {"meat": 1, "carrot": 1, "potato": 1, "herbs": 1, "water": 1}, "cook": true},
	{"id": "cookedFish", "name": "K\u00fcpsetatud kala", "cost": {"fish": 1}, "cook": true},
	{"id": "iron", "name": "Rauakang", "cost": {"ironOre": 2}, "smelt": true},
	{"id": "copper", "name": "Vasekang", "cost": {"copperOre": 2}, "smelt": true},
	{"id": "slab", "name": "Kiviplaat", "cost": {"stone": 2}, "smelt": true},
	{"id": "glass", "name": "Klaas", "cost": {"sand": 2}, "smelt": true},
	{"id": "fire", "name": "L\u00f5ke", "cost": {"wood": 5, "stone": 4}, "build": true},
	{"id": "furnace", "name": "Sulatusahi", "cost": {"stone": 12, "wood": 4}, "build": true},
	{"id": "floor", "name": "Puitp\u00f5rand", "cost": {"wood": 1}, "build": true},
	{"id": "wall", "name": "Puitsein", "cost": {"wood": 2}, "build": true},
	{"id": "door", "name": "Uks", "cost": {"wood": 3, "fiber": 1}, "build": true},
	{"id": "stoneFloor", "name": "Kivip\u00f5rand", "cost": {"slab": 1}, "build": true},
	{"id": "beacon", "name": "T\u00e4hemajakas", "cost": {"wood": 10, "star": 4, "crystal": 2, "iron": 2, "copper": 2}, "build": true},
	{"id": "roof", "name": "Katus", "cost": {"wood": 2, "fiber": 1}, "build": true},
	{"id": "window", "name": "Aknaga sein", "cost": {"wood": 2, "glass": 1}, "build": true},
	{"id": "chest", "name": "Hoiukast", "cost": {"wood": 6, "fiber": 2}, "build": true},
	{"id": "bed", "name": "Voodi", "cost": {"wood": 5, "fiber": 6}, "build": true},
	{"id": "table", "name": "Laud", "cost": {"wood": 4}, "build": true},
	{"id": "stairs", "name": "Trepp", "cost": {"wood": 8}, "build": true},
	{"id": "ceiling", "name": "Vahelagi", "cost": {"wood": 1}, "build": true},
	{"id": "garden", "name": "Kastpeenar", "cost": {"wood": 4, "stone": 1}, "build": true},
	{"id": "boat", "name": "S\u00f5udepaat", "cost": {"wood": 25, "iron": 2, "fiber": 4}, "build": true},
	{"id": "deskLamp", "name": "Laualamp", "cost": {"wood": 2, "copper": 1, "glass": 1}, "build": true},
	{"id": "wallLamp", "name": "Seinalatern", "cost": {"iron": 2, "glass": 1}, "build": true},
	{"id": "yardLamp", "name": "\u00d5uelatern", "cost": {"wood": 3, "iron": 1, "glass": 1}, "build": true},
	{"id": "crystalLamp", "name": "Kristalllamp", "cost": {"crystal": 1, "copper": 1, "stone": 2}, "build": true},
	{"id": "healPotion", "name": "Tervendav jook", "cost": {"herbs": 2, "berries": 2, "water": 1}, "item": true},
	{"id": "speedPotion", "name": "Kiirusejook", "cost": {"magicFlower": 1, "carrot": 1, "water": 1}, "item": true},
	{"id": "peacePotion", "name": "Loomas\u00f5bra jook", "cost": {"magicFlower": 1, "herbs": 2, "water": 1}, "item": true},
	{"id": "water", "name": "T\u00e4ida veepudel", "cost": {}, "item": true, "hand": true, "water": true},
	{"id": "nest", "name": "Tulnuka pesa", "cost": {"wood": 8, "star": 2, "fiber": 3}, "build": true},
]
## model.js:252 housePlans
const HOUSE_PLANS := [
	{"level": 1, "name": "Metsamaja", "cost": {"wood": 25, "stone": 15, "fiber": 6}, "days": 3},
	{"level": 2, "name": "Suur metsamaja", "cost": {"wood": 45, "slab": 12, "iron": 4}, "days": 3},
	{"level": 3, "name": "T\u00e4hekodu", "cost": {"wood": 60, "slab": 20, "glass": 8, "crystal": 3}, "days": 3},
]
## model.js:171 npcData, ids and places.
const NPCS := [
	{"id": "ranger", "x": 928, "y": 864},
	{"id": "miner", "x": 1120, "y": 960},
	{"id": "trader", "x": 4992, "y": 2048},
	{"id": "karjon", "x": 1280, "y": 832},
	{"id": "anyo", "x": 1792, "y": 896},
	{"id": "diego", "x": 800, "y": 2880},
]
const DESCRIPTIONS := {  # game.js:263
	"boneBow": "Luud tugevdavad vibu. Laetud nool teeb rohkem kahju.",
	"hunterCharm": "Kihvad ja karusnahk annavad amuletile \u00fche lisas\u00fcdame.",
	"salve": "Trollisammal ja ravimtaim ravivad kuni neli s\u00fcdant.",
	"fiberFromCloth": "Haruta pahalastelt saadud kangas meisterdamiseks kiududeks.",
	"frostLamp": "J\u00e4\u00e4kildudest lamp p\u00f5leb p\u00fcsivalt.",
	"goldLamp": "Vikerkaare kuld valgustab sinu kodu.",
	"floor": "Maja alus. Paigalda j\u00e4rjest mitu p\u00f5randaruudu.",
	"wall": "\u00dchendub naaberseintega. Parem kang valib ehitusruudu.",
	"roof": "Lisa igale maja p\u00f5randaruudule katus.",
	"ceiling": "T\u00e4ida toa lagi, et avada j\u00e4rgmine korrus.",
	"chest": "Hoiab varusid. L\u00e4hedase kasti materjale saab meisterdamisel kasutada.",
	"garden": "Kasvata toitu. Seemned on kaasas ja kastmist pole vaja.",
	"boat": "Ehita idaranna merevette. Aeruta puldi vasaku kangiga.",
}


# ---------- state ----------

## model.js:8 freshState, only the fields this slice uses.
static func fresh_state() -> Dictionary:
	var inventory := {}
	for id in NAMES:
		inventory[id] = 0
	return {"inventory": inventory, "bagSlots": 20, "tools": ["hand", "axe"], "buildings": [],
		"skills": {"combat": 0, "craft": 0, "gather": 0, "star": 0}, "level": 1, "xp": 0, "points": 0, "health": 5,
		"hunger": 100.0, "thirst": 100.0, "day": 1, "time": 0.0, "worldAge": 0.0, "drops": [], "alienFriend": false,
		"shelterFound": false, "nightsSurvived": 0, "beaconBuilt": false, "meteorArrived": false, "inCave": false,
		"stumpsRemoved": [], "regrowth": {}, "camera": 0, "interior": null, "roomItems": [], "boatId": null,
		"home": {"level": 0, "x": 24, "y": 33, "order": null}, "caveDiscovered": false,
		"player": {"x": BASE.x, "y": BASE.y + 64.0, "face": 1, "walk": 0.0}}


## terrain: {"sea_x", "pond": {x0, y0, x1, y1}, "oasis": {x, y, r}, "cave_room": {...}, "pillar": {...}}.
## extra_resources: resources the caller adds after the camp six, as
## {"id", "x", "y", "type"} (the recorder adds one yard tree).
static func new_world(st: Dictionary, terrain: Dictionary, extra_resources: Array = []) -> Dictionary:
	var w := {"state": st, "terrain": terrain, "extra_resources": extra_resources.duplicate(true), "resources": [],
		"started": false, "paused": false, "death": null, "keys": {}, "pad_previous": {},
		"aim": {"x": 1.0, "y": 0.0}, "action_cooldown": 0.0, "autosave": 0.0, "elapsed": 0.0, "log": [],
		"menu_kind": null, "modal_open": false, "content": [], "cache": [], "index": 0, "active": null,
		"selections": {}, "filters": {"craft": "all", "build": "all", "fire": "all", "furnace": "all"},
		"recipe_actions": {}, "detail_view": [], "focused_recipe": null,
		"menu_direction": null, "menu_repeat_at": 0.0, "stored": null, "save_found": false, "input_mode": "mouse",
		"build_type": null, "rotation": "auto", "build_cursor": null, "build_direction": null, "build_repeat_at": 0.0,
		"target_lock": null}
	build_resources(w)
	return w


## game.js:91 plus the caller's extra resources: alive unless the save lists
## the id as depleted, removed when it lists it as a stump.
static func build_resources(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var depleted: Array = st.get("depleted", [])
	var stumps: Array = st.get("stumpsRemoved", [])
	w.resources = []
	var defs := []
	for c in CAMP_RESOURCES:
		defs.append({"id": c[0], "x": BASE.x + c[1], "y": BASE.y + c[2], "type": c[3]})
	defs.append_array(w.extra_resources)
	for d in defs:
		w.resources.append({"id": int(d.id), "x": float(d.x), "y": float(d.y), "type": d.type, "hp": 3,
			"alive": not depleted.has(int(d.id)), "removed": stumps.has(int(d.id)), "inCave": false})


static func _log(w: Dictionary, line: String) -> void:
	w.log.append(line)


static func _notify(w: Dictionary, text: String) -> void:
	_log(w, "notify:" + text)


static func _skill(st: Dictionary, id: String) -> int:
	return int(st.skills.get(id, 0))


## game.js:56 isOutside
static func is_outside(st: Dictionary) -> bool:
	return not st.get("inCave", false) and st.get("interior", null) == null


## model.js:127 sameScene and :128 sceneBuildings (game.js:55 worldItems).
static func scene_buildings(st: Dictionary) -> Array:
	if st.get("interior", null) == null:
		return st.buildings
	var out := []
	for b in st.roomItems:
		if b.get("room", null) == st.interior.id and int(b.get("level", 0)) == int(st.interior.get("level", 0)):
			out.append(b)
	return out


static func _centre(b: Dictionary) -> Vector2:
	return Vector2((float(b.x) + 0.5) * TILE, (float(b.y) + 0.5) * TILE)


static func _player(st: Dictionary) -> Vector2:
	return Vector2(st.player.x, st.player.y)


static func dist(a: Vector2, b: Vector2) -> float:
	return sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y))


static func recipe(id: String) -> Dictionary:
	for r in RECIPES:
		if r.id == id:
			return r
	return {}


# ---------- terrain (the caller's stand-in) ----------

## The recorder's water(): the sea, the pond rectangle and the oasis circle,
## the circle measured from the tile centre.
static func water(w: Dictionary, x: float, y: float) -> bool:
	var t: Dictionary = w.terrain
	if x >= float(t.sea_x):
		return true
	if x >= float(t.pond.x0) and x < float(t.pond.x1) and y >= float(t.pond.y0) and y < float(t.pond.y1):
		return true
	var cx := (floorf(x / 32.0) + 0.5) * 32.0
	var cy := (floorf(y / 32.0) + 0.5) * 32.0
	return sqrt((cx - float(t.oasis.x)) * (cx - float(t.oasis.x)) + (cy - float(t.oasis.y)) * (cy - float(t.oasis.y))) < float(t.oasis.r)


## model.js:103 coastAt and the first rule of :105 biomeAt.
static func is_sea(x: float, y: float) -> bool:
	var coast := 164.0 + sin(y / 32.0 * 0.07) * 4.0 + sin(y / 32.0 * 0.17) * 2.0
	return x / 32.0 >= coast


static func dungeon_blocked(w: Dictionary, x: float, y: float) -> bool:
	var r: Dictionary = w.terrain.cave_room
	var p: Dictionary = w.terrain.pillar
	return x < float(r.x0) or y < float(r.y0) or x > float(r.x1) or y > float(r.y1) or \
		(x >= float(p.x0) and x < float(p.x1) and y >= float(p.y0) and y < float(p.y1))


# ---------- bag, chests, XP ----------

## model.js:78 gainXP
static func gain_xp(st: Dictionary, n: int) -> void:
	st.xp = int(st.xp) + n
	while int(st.xp) >= int(st.level) * 35:
		st.xp = int(st.xp) - int(st.level) * 35
		st.level = int(st.level) + 1
		st.points = int(st.points) + 1


## model.js:79 maxHealth
static func max_health(st: Dictionary) -> int:
	var charm: bool = st.get("gear", {}).get("charm", false)
	return 5 + _skill(st, "combat") + (1 if charm else 0) + (3 if _skill(st, "guardian") > 0 else 0)


## model.js:83 usedSlots
static func used_slots(st: Dictionary) -> int:
	var n := 0
	for k in st.inventory:
		n += int(ceil(float(st.inventory[k]) / STACK_SIZE))
	return n


## model.js:84 addItem: all or nothing.
static func add_item(st: Dictionary, id: String, amount: int) -> bool:
	if not st.inventory.has(id) or amount < 0:
		return false
	var old: int = int(st.inventory[id])
	st.inventory[id] = old + amount
	if used_slots(st) > int(st.get("bagSlots", 20)):
		st.inventory[id] = old
		return false
	return true


## model.js:129 nearbyChests
static func nearby_chests(st: Dictionary) -> Array:
	var out := []
	for b in scene_buildings(st):
		if b.type == "chest" and dist(_centre(b), _player(st)) <= CHEST_RADIUS:
			out.append(b)
	return out


## model.js:130 availableInventory
static func available_inventory(st: Dictionary) -> Dictionary:
	var inv: Dictionary = st.inventory.duplicate()
	for b in nearby_chests(st):
		var items: Dictionary = b.get("items", {})
		for k in items:
			inv[k] = int(inv.get(k, 0)) + int(items[k])
	return inv


## model.js:76 canPay
static func can_pay(inventory: Dictionary, cost: Dictionary) -> bool:
	for k in cost:
		if int(cost[k]) < 0 or int(inventory.get(k, 0)) < int(cost[k]):
			return false
	return true


## model.js:131 payNearby: the bag first, then each nearby chest in order.
static func pay_nearby(st: Dictionary, cost: Dictionary) -> bool:
	if not can_pay(available_inventory(st), cost):
		return false
	for k in cost:
		var left: int = int(cost[k])
		var own: int = mini(left, int(st.inventory.get(k, 0)))
		st.inventory[k] = int(st.inventory.get(k, 0)) - own
		left -= own
		for b in nearby_chests(st):
			var have: int = int(b.get("items", {}).get(k, 0))
			var n := mini(left, have)
			if n != 0:
				b.items[k] = have - n
				left -= n
	return true


## game.js:217 costFor: the house service keeps its price; every other recipe
## loses 10% per craft rank, at least 1 of each.
static func cost_for(st: Dictionary, r: Dictionary) -> Dictionary:
	if r.get("service", false):
		return r.cost
	var out := {}
	for k in r.cost:
		out[k] = maxi(1, int(ceil(float(r.cost[k]) * (1.0 - 0.1 * _skill(st, "craft")))))
	return out


## model.js:137 craftItem: pays from the bag and chests, adds the output, and
## puts every item back if the output does not fit.
static func craft_item(st: Dictionary, r: Dictionary, cost: Dictionary) -> bool:
	if not (r.get("item", false) or r.get("cook", false) or r.get("smelt", false)) or not can_pay(available_inventory(st), cost):
		return false
	var inventory: Dictionary = st.inventory.duplicate()
	var chests := nearby_chests(st)
	var backups := []
	for c in chests:
		backups.append(c.get("items", {}).duplicate())
	pay_nearby(st, cost)
	var amount: int = int(r.get("quantity", 1)) * (2 if r.id == "slab" and _skill(st, "mason") > 0 else 1)
	if add_item(st, r.get("output", r.id), amount):
		return true
	st.inventory = inventory
	for i in chests.size():
		chests[i].items = backups[i]
	return false


## game.js:427 missingMaterials
static func missing_materials(st: Dictionary, cost: Dictionary) -> String:
	var inv := available_inventory(st)
	var parts := []
	for k in cost:
		if int(inv.get(k, 0)) < int(cost[k]):
			parts.append("%d %s" % [int(cost[k]) - int(inv.get(k, 0)), NAMES.get(k, k)])
	return ", ".join(parts)


# ---------- the home: model.js:252-263 ----------

## model.js:257 homeState
static func home_state(st: Dictionary) -> Dictionary:
	if st.get("home", null) == null:
		st.home = {"level": 0, "x": 24, "y": 33, "order": null}
	return st.home


## model.js:258 homePlotTile: five tiles wide, from three rows above the door
## to one row below it.
static func home_plot_tile(st: Dictionary, x: int, y: int) -> bool:
	var h := home_state(st)
	return x >= int(h.x) - 2 and x <= int(h.x) + 2 and y >= int(h.y) - 3 and y <= int(h.y) + 1


## model.js:259 homePlotOccupied: only outdoor buildings count.
static func home_plot_occupied(st: Dictionary) -> bool:
	for b in st.buildings:
		if home_plot_tile(st, int(b.x), int(b.y)):
			return true
	return false


## model.js:260 orderHouse
static func order_house(st: Dictionary) -> bool:
	var h := home_state(st)
	var level := int(h.level)
	if h.order != null or level >= HOUSE_PLANS.size() or home_plot_occupied(st) or not pay_nearby(st, HOUSE_PLANS[level].cost):
		return false
	h.order = {"level": int(HOUSE_PLANS[level].level), "readyDay": int(st.day) + int(HOUSE_PLANS[level].days)}
	return true


## model.js:261 completeHouse
static func complete_house(st: Dictionary) -> bool:
	var h := home_state(st)
	if h.order == null or int(st.day) < int(h.order.readyDay):
		return false
	h.level = int(h.order.level)
	h.order = null
	return true


## model.js:262 prefabHouse
static func prefab_house(st: Dictionary):
	var h := home_state(st)
	if int(h.level) == 0:
		return null
	var x := int(h.x)
	var y := int(h.y)
	return {"id": PREFAB_ID, "minX": x - 2, "maxX": x + 2, "minY": y - 3, "maxY": y, "door": {"x": x, "y": y}, "tiles": [],
		"prefab": true, "level": int(h.level)}


## model.js:263 prefabBlocked
static func prefab_blocked(st: Dictionary, x: float, y: float) -> bool:
	var h := home_state(st)
	var hx := float(h.x)
	var hy := float(h.y)
	return int(h.level) > 0 and x > (hx - 2) * 32 and x < (hx + 3) * 32 and y > (hy - 3) * 32 and y < (hy + 0.4) * 32


## model.js:182 houseExitPoint: 42 px out of the door side.
static func house_exit_point(h: Dictionary) -> Dictionary:
	var d: Dictionary = h.door
	var dx := 0 if int(d.y) == int(h.minY) or int(d.y) == int(h.maxY) else (-1 if int(d.x) == int(h.minX) else 1)
	var dy := -1 if int(d.y) == int(h.minY) else (1 if int(d.y) == int(h.maxY) else 0)
	return {"x": (float(d.x) + 0.5) * 32 + dx * 42, "y": (float(d.y) + 0.5) * 32 + dy * 42}


static func _at(buildings: Array, x: int, y: int, types: Array):
	for n in buildings:
		if int(n.x) == x and int(n.y) == y and types.has(n.type):
			return n
	return null


## model.js:160 findHouses: a full rectangle of floor tiles, walls, doors or
## windows round its edge, a door, a roof on every tile and an inside.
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
			door = _at(buildings, int(b.x), int(b.y), ["door"])
			if door != null:
				break
		var walled := true
		for b in boundary:
			if _at(buildings, int(b.x), int(b.y), ["wall", "door", "window"]) == null:
				walled = false
		var roofed := true
		for b in group:
			if _at(buildings, int(b.x), int(b.y), ["roof"]) == null:
				roofed = false
		if group.size() > boundary.size() and door != null and walled and roofed:
			houses.append({"id": "house:%d:%d" % [min_x, min_y], "tiles": group, "door": door, "minX": min_x, "minY": min_y,
				"maxX": int(xs.max()), "maxY": int(ys.max())})
	return houses


## model.js:170 canAscend: a ceiling on every tile from 2,2 to 9,7 and stairs.
static func can_ascend(st: Dictionary) -> bool:
	if st.get("interior", null) == null:
		return false
	var items := scene_buildings(st)
	var ceilings := {}
	var stairs := false
	for b in items:
		if b.type == "ceiling":
			ceilings["%d,%d" % [int(b.x), int(b.y)]] = true
		if b.type == "stairs":
			stairs = true
	for x in range(2, 10):
		for y in range(2, 8):
			if not ceilings.has("%d,%d" % [x, y]):
				return false
	return stairs


## model.js:89 wallOrientation
static func wall_orientation(b: Dictionary, buildings: Array) -> String:
	if b.get("rotation", null) != null:
		return b.rotation
	for n in buildings:
		if not is_same(n, b) and ["wall", "door", "window"].has(n.type) and int(n.x) == int(b.x) and \
				(int(n.y) == int(b.y) + 1 or int(n.y) == int(b.y) - 1):
			return "v"
	return "h"


## model.js:200 buildingBounds: wall strips, a chest, a table and a bed.
static func building_bounds(b: Dictionary, buildings: Array) -> Array:
	var cx := (float(b.x) + 0.5) * 32
	var cy := (float(b.y) + 0.5) * 32
	var box := func(bw: float, bh: float) -> Dictionary: return {"x": cx - bw / 2, "y": cy - bh / 2, "w": bw, "h": bh}
	if ["wall", "window", "door"].has(b.type):
		if b.type == "door" and b.get("open", false):
			return []
		var vertical := wall_orientation(b, buildings) == "v"
		var horizontal := not vertical
		if not horizontal and b.get("rotation", null) == null:
			for n in buildings:
				if not is_same(n, b) and ["wall", "door", "window"].has(n.type) and int(n.y) == int(b.y) and absi(int(n.x) - int(b.x)) == 1:
					horizontal = true
		var out := []
		if horizontal:
			out.append(box.call(32.0, 10.0))
		if vertical:
			out.append(box.call(10.0, 32.0))
		return out
	match b.type:
		"chest":
			return [box.call(28.0, 16.0)]
		"table":
			return [box.call(32.0, 18.0)]
		"bed":
			return [box.call(26.0, 30.0)]
	return []


## model.js:209 solidBuildingAt: the first building whose body is within 5 px.
static func solid_building_at(buildings: Array, x: float, y: float, radius := 5.0):
	for b in buildings:
		for rect in building_bounds(b, buildings):
			var dx: float = x - maxf(rect.x, minf(x, rect.x + rect.w))
			var dy: float = y - maxf(rect.y, minf(y, rect.y + rect.h))
			if dx * dx + dy * dy < radius * radius:
				return b
	return null


# ---------- the house service and the prefab home (game.js) ----------

## game.js:809 houseServiceRecipe: the next plan, or the last one at level 3.
static func house_service_recipe(st: Dictionary) -> Dictionary:
	var level := int(home_state(st).level)
	var p: Dictionary = HOUSE_PLANS[level] if level < HOUSE_PLANS.size() else HOUSE_PLANS[2]
	return {"id": "house", "name": p.name, "cost": p.cost, "service": true}


## game.js:810 clearHomeSpace: with a house or an order, every camp resource
## in a 7 by 9 tile box round the plot is gone for good.
static func clear_home_space(w: Dictionary) -> void:
	var h := home_state(w.state)
	if int(h.level) == 0 and h.order == null:
		return
	var hx := float(h.x)
	var hy := float(h.y)
	for r in w.resources:
		if not r.inCave and r.x > (hx - 3) * 32 and r.x < (hx + 4) * 32 and r.y > (hy - 4) * 32 and r.y < (hy + 5) * 32:
			r.alive = false
			r.removed = true


## game.js:120 clearNPCSpace: trees within 56 px and other resources within
## 18 px of a person are gone for good.
static func clear_npc_space(w: Dictionary) -> void:
	for r in w.resources:
		if r.inCave:
			continue
		for n in NPCS:
			if dist(Vector2(n.x, n.y), Vector2(r.x, r.y)) < (56.0 if r.type == "wood" else 18.0):
				r.alive = false
				r.removed = true
				break


## game.js:811 finishHouseOrder
static func finish_house_order(w: Dictionary) -> bool:
	if complete_house(w.state):
		clear_home_space(w)
		_log(w, "sound:build")
		_notify(w, MSG_HOUSE_DONE)
		save(w)
		return true
	return false


## game.js:72 enterHouse: the first visit to the prefab home furnishes it with
## a bed and a chest unless the room already has anything in it; each level
## below the top gets stairs.
static func enter_house(w: Dictionary, h: Dictionary) -> void:
	var st: Dictionary = w.state
	if h.get("prefab", false):
		var any := false
		for b in st.roomItems:
			if b.get("room", null) == PREFAB_ID:
				any = true
				break
		if not any:
			st.roomItems.append({"type": "bed", "x": 3, "y": 3, "room": PREFAB_ID, "level": 0})
			st.roomItems.append({"type": "chest", "x": 8, "y": 3, "room": PREFAB_ID, "level": 0, "items": {}})
		for level in range(0, int(h.level) - 1):
			var has := false
			for b in st.roomItems:
				if b.get("room", null) == PREFAB_ID and int(b.get("level", 0)) == level and b.type == "stairs":
					has = true
			if not has:
				st.roomItems.append({"type": "stairs", "x": 9, "y": 6, "room": PREFAB_ID, "level": level})
	st.interior = {"id": h.id, "level": 0, "outside": house_exit_point(h)}
	st.player.x = ROOM_SPAWN.x
	st.player.y = ROOM_SPAWN.y
	st.boatId = null
	st.shelterFound = true
	_notify(w, MSG_WELCOME_HOME)
	finish_house_order(w)
	save(w)


## game.js:73 leaveHouse
static func leave_house(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var out: Dictionary = st.interior.outside
	st.interior = null
	st.player.x = float(out.x)
	st.player.y = float(out.y)
	save(w)


# ---------- clock, rest, defeat, save ----------

## model.js:82 advanceTime (drops are not in this slice).
static func advance_time(st: Dictionary, dt: float) -> void:
	st.worldAge = float(st.worldAge) + dt
	st.time = float(st.time) + dt
	while float(st.time) >= DAY_LENGTH:
		st.time = float(st.time) - DAY_LENGTH
		st.day = int(st.day) + 1
	st.hunger = maxf(0.0, float(st.hunger) - dt * 0.045)


## game.js:808 sleepUntilMorning: a house order that is due completes first,
## then the morning toast repeats the house text (README, finding 7).
static func rest_until_morning(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.worldAge = float(st.worldAge) + DAY_LENGTH - float(st.time)
	st.day = int(st.day) + 1
	st.time = 0.0
	st.nightsSurvived = int(st.nightsSurvived) + 1
	st.health = max_health(st)
	st.hunger = maxf(25.0, float(st.hunger))
	st.thirst = maxf(50.0, float(st.thirst))
	var ready := finish_house_order(w)
	save(w)
	_notify(w, MSG_HOUSE_DONE if ready else MSG_GOOD_MORNING)


## game.js:471 beginDeath
static func begin_death(w: Dictionary) -> void:
	w.death = {"time": 0.0, "restored": false}
	w.state.player.walk = 0.0
	w.keys = {}


## game.js:472 updateDeath. Build mode is left on (README, finding 4).
static func update_death(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	w.death.time = float(w.death.time) + dt
	if float(w.death.time) >= DEFEAT_RESTORE_AT and not w.death.restored:
		w.death.restored = true
		st.player.x = DEFEAT_RETURN.x
		st.player.y = DEFEAT_RETURN.y
		st.inCave = false
		st.interior = null
		st.boatId = null
		st.health = max_health(st)
		st.hunger = 100.0
		st.thirst = 100.0
		st.day = int(st.day) + 1
		st.time = 0.0
		save(w)
	if float(w.death.time) >= DEFEAT_END_AT:
		w.death = null
		_notify(w, MSG_MORNING)


## game.js:124 save: the resource state goes into the save as the depleted
## and removed ids.
static func save(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var depleted := []
	var removed := []
	for r in w.resources:
		if not r.alive:
			depleted.append(r.id)
		if r.removed:
			removed.append(r.id)
	st.depleted = depleted
	st.stumpsRemoved = removed
	w.stored = JSON.stringify(st, "", false, true)
	_log(w, "save")


## game.js:535 the window blur handler.
static func blur(w: Dictionary) -> void:
	w.keys = {}
	save(w)


static func _ints(list) -> Array:
	var out := []
	for v in list:
		out.append(int(v))
	return out


static func _int_fields(b: Dictionary) -> void:
	for k in ["x", "y", "level", "paidWood"]:
		if b.has(k):
			b[k] = int(b[k])
	if b.has("items"):
		for k in b.items:
			b.items[k] = int(b.items[k])


## The page reload: game.js:28-43 load the last save over a fresh state,
## :91 builds the camp resources, :121 clears round the people and the home,
## then start() (game.js:125). Build mode, the cursor, the input mode, the
## filters and the remembered selections are page memory and start over.
static func reload_page(w: Dictionary) -> void:
	var saved = JSON.parse_string(w.stored)
	var fresh := fresh_state()
	var st := fresh.duplicate(true)
	for k in saved:
		st[k] = saved[k]
	var inventory: Dictionary = fresh.inventory.duplicate()
	for k in saved.inventory:
		inventory[k] = int(saved.inventory[k])
	st.inventory = inventory
	var skills: Dictionary = fresh.skills.duplicate()
	for k in saved.skills:
		skills[k] = int(saved.skills[k])
	st.skills = skills
	for list in [st.buildings, st.roomItems]:
		for b in list:
			_int_fields(b)
	for k in ["day", "level", "xp", "points", "nightsSurvived", "bagSlots", "health"]:
		st[k] = int(st[k])
	st.depleted = _ints(st.get("depleted", []))
	st.stumpsRemoved = _ints(st.get("stumpsRemoved", []))
	var home: Dictionary = st.home
	for k in ["level", "x", "y"]:
		home[k] = int(home[k])
	if home.order != null:
		home.order = {"level": int(home.order.level), "readyDay": int(home.order.readyDay)}
	if st.interior != null:
		st.interior.level = int(st.interior.level)
	w.state = st
	w.modal_open = false
	w.save_found = true
	w.started = false
	w.paused = false
	w.elapsed = 0.0
	w.keys = {}
	w.build_type = null
	w.action_cooldown = 0.0
	w.autosave = 0.0
	w.pad_previous = {}
	w.menu_kind = null
	w.cache = []
	w.content = []
	w.index = 0
	w.rotation = "auto"
	w.build_cursor = null
	w.build_direction = null
	w.build_repeat_at = 0.0
	w.input_mode = "mouse"
	w.menu_direction = null
	w.menu_repeat_at = 0.0
	w.focused_recipe = null
	for k in w.filters:
		w.filters[k] = "all"
	build_resources(w)
	clear_npc_space(w)
	clear_home_space(w)
	w.aim = {"x": 1.0, "y": 0.0}
	w.death = null
	w.target_lock = null
	w.selections = {}
	start(w)


## game.js:125 start
static func start(w: Dictionary) -> void:
	w.started = true
	if float(w.state.time) >= NIGHT_START:
		_log(w, "unmodeled:night monsters")
	_notify(w, MSG_WELCOME_BACK if w.save_found else "unmodeled:first start")


# ---------- movement and the frame ----------

## game.js:457 blocked, for Simm.
static func blocked(w: Dictionary, x: float, y: float) -> bool:
	var st: Dictionary = w.state
	if st.get("interior", null) != null:
		return x < 2 * 32 or x > 10 * 32 or y < 2 * 32 or y > 8 * 32 or solid_building_at(scene_buildings(st), x, y) != null
	if st.get("inCave", false):
		return dungeon_blocked(w, x, y)
	if x < 60 or y < 70 or x > W * TILE - 38 or y > H * TILE - 60:
		return true
	return water(w, x, y) or prefab_blocked(st, x, y) or solid_building_at(st.buildings, x, y) != null


static func _held(w: Dictionary, a: String, b: String) -> bool:
	return bool(w.keys.get(a, false)) or bool(w.keys.get(b, false))


## game.js:491-524 update, the parts this slice owns: the pause and defeat
## returns, walking, the clock with the house order check, night and dawn,
## fuel and the autosave.
static func update(w: Dictionary, dt: float, pad: Dictionary) -> void:
	var st: Dictionary = w.state
	w.elapsed = float(w.elapsed) + dt
	if not w.started or w.paused:
		return
	if w.death != null:
		update_death(w, dt)
		return
	if int(st.health) <= 0:
		begin_death(w)
		return
	w.action_cooldown = maxf(0.0, float(w.action_cooldown) - dt)
	var p: Dictionary = st.player
	var dx: float = (1.0 if _held(w, "KeyD", "ArrowRight") else 0.0) - (1.0 if _held(w, "KeyA", "ArrowLeft") else 0.0) + float(pad.x)
	var dy: float = (1.0 if _held(w, "KeyS", "ArrowDown") else 0.0) - (1.0 if _held(w, "KeyW", "ArrowUp") else 0.0) + float(pad.y)
	var n := sqrt(dx * dx + dy * dy)
	if n > 0.0:
		if n > 1.0:
			dx /= n
			dy /= n
		var nx: float = float(p.x) + dx * WALK_SPEED * dt
		var ny: float = float(p.y) + dy * WALK_SPEED * dt
		var old_x: float = p.x
		var old_y: float = p.y
		if not blocked(w, nx, p.y):
			p.x = nx
		if not blocked(w, p.x, ny):
			p.y = ny
		if dist(Vector2(p.x, p.y), Vector2(old_x, old_y)) > 0.001:
			p.walk = float(p.walk) + dt * 10.0
		else:
			p.walk = 0.0
		if dx != 0.0:
			p.face = -1 if dx < 0.0 else 1
		if not pad.get("aimed", false):
			var length := sqrt(dx * dx + dy * dy)
			w.aim = {"x": dx / length, "y": dy / length}
	else:
		p.walk = 0.0
	var was_night: bool = float(st.time) >= NIGHT_START
	advance_time(st, dt)
	finish_house_order(w)
	if not was_night and float(st.time) >= NIGHT_START:
		_log(w, "unmodeled:night monsters")
		_notify(w, MSG_NIGHT)
	if was_night and float(st.time) < NIGHT_START:
		st.nightsSurvived = int(st.nightsSurvived) + 1
		gain_xp(st, DAWN_XP)
		_notify(w, MSG_DAWN)
	for b in st.buildings:
		if b.type == "fire" or b.type == "furnace":
			b.fuel = maxf(0.0, float(b.get("fuel", 0.0)) - dt)
	w.autosave = float(w.autosave) + dt
	if float(w.autosave) > AUTOSAVE_AFTER:
		save(w)
		w.autosave = 0.0


## One browser frame (game.js:882): the pad is read every frame, the world
## only moves while no menu is open.
static func frame(w: Dictionary, dt: float, pad, now_ms: float) -> void:
	var move := read_pad(w, pad, now_ms)
	if not w.paused and w.started:
		update(w, dt, move)


# ---------- targets and interaction ----------

static func _candidate(found: Array, p: Vector2, kind: String, pos: Vector2, reach: float, ref = null) -> void:
	var d := dist(p, pos)
	if d < reach:
		found.append({"kind": kind, "x": pos.x, "y": pos.y, "d": d, "ref": ref})


## game.js:354 chooseTarget: score d - dot*4, a resource 8 worse when there is
## anything else to do, and the last target kept while it scores within 2.
static func choose_target(w: Dictionary, found: Array):
	if found.is_empty():
		w.target_lock = null
		return null
	var st: Dictionary = w.state
	var p := _player(st)
	var has_interaction := false
	for c in found:
		if c.kind != "resource" and c.kind != "drop":
			has_interaction = true
	var selected: String = TOOL_SLOTS[int(w.get("tool", 0))]
	var score := func(c: Dictionary) -> float:
		var n: float = c.d if c.d != 0.0 else 1.0
		var dot: float = ((c.x - p.x) * float(w.aim.x) + (c.y - p.y) * float(w.aim.y)) / n
		var resource = c.ref if c.kind == "resource" else null
		var tool_match: bool = resource != null and ((selected == "axe" and resource.type == "wood") or
			(selected == "pickaxe" and ["stone", "ironOre", "copperOre"].has(resource.type)))
		return c.d - dot * 4.0 - (18.0 if tool_match and not has_interaction else 0.0) + (8.0 if resource != null and has_interaction else 0.0)
	var best = null
	var best_score := INF
	for c in found:
		var s: float = score.call(c)
		if s < best_score:
			best = c
			best_score = s
	var held = null
	var lock = w.target_lock
	if lock != null:
		for c in found:
			if c.kind == lock.kind and is_same(c.ref, lock.ref) and c.x == lock.x and c.y == lock.y:
				held = c
				break
	var chosen = held if held != null and float(score.call(held)) <= best_score + 2.0 else best
	w.target_lock = chosen
	return chosen


## game.js:360 getTarget outdoors (no boat, no rainbow, no drops in this
## slice) and game.js:619 interiorTarget.
static func get_target(w: Dictionary):
	var st: Dictionary = w.state
	var p := _player(st)
	var found := []
	if st.get("interior", null) != null:
		for b in scene_buildings(st):
			if ["chest", "stairs", "bed", "fire", "furnace"].has(b.type):
				_candidate(found, p, b.type, _centre(b), ROOM_REACH, b)
		_candidate(found, p, "houseExit", ROOM_EXIT, ROOM_EXIT_REACH)
		return choose_target(w, found)
	for r in w.resources:
		if bool(r.inCave) == bool(st.get("inCave", false)) and (r.alive or (r.type == "wood" and not r.removed)):
			_candidate(found, p, "resource", Vector2(r.x, r.y), RESOURCE_REACH, r)
	if st.get("inCave", false):
		_log(w, "unmodeled:cave targets")
		return choose_target(w, found)
	for n in NPCS:
		_candidate(found, p, "npc", Vector2(n.x, n.y), NPC_REACH, n)
	for b in st.buildings:
		if ["chest", "garden", "boat", "door"].has(b.type):
			_candidate(found, p, b.type, _centre(b), BUILDING_REACH, b)
	var home = prefab_house(st)
	if home != null:
		_candidate(found, p, "prefab", Vector2((float(home.door.x) + 0.5) * 32, (float(home.door.y) + 1) * 32), PREFAB_REACH, home)
	_candidate(found, p, "volcano", VOLCANO, VOLCANO_REACH)
	_candidate(found, p, "campRest", CAMP_REST, CAMP_REST_REACH)
	_candidate(found, p, "bench", BENCH, BENCH_REACH)
	_candidate(found, p, "cave", CAVE, CAVE_REACH)
	for b in st.buildings:
		if b.type == "fire" or b.type == "furnace":
			_candidate(found, p, b.type, _centre(b), STATION_REACH, b)
	if st.get("meteorArrived", false) and not st.get("alienFriend", false):
		_candidate(found, p, "alien", METEOR + Vector2(30, 30), ALIEN_REACH)
	return choose_target(w, found)


## game.js:379 interact: in build mode the build point is placed; otherwise
## game.js:625 extraInteract and the rest of interact for this slice.
static func interact(w: Dictionary) -> void:
	if not w.started or w.paused or w.death != null or float(w.action_cooldown) > 0.0:
		return
	if w.build_type != null:
		var at := build_point(w)
		place(w, at.x, at.y)
		return
	var t = get_target(w)
	if t == null:
		_log(w, "jump")
		return
	var st: Dictionary = w.state
	match t.kind:
		"campRest", "bed":
			rest_until_morning(w)
		"prefab":
			enter_house(w, t.ref)
		"door":
			var house = null
			for h in find_houses(st.buildings):
				if is_same(h.door, t.ref):
					house = h
			if house != null:
				enter_house(w, house)
			else:
				t.ref.open = not t.ref.get("open", false)
				_notify(w, MSG_DOOR_OPEN if t.ref.open else MSG_DOOR_CLOSED)
				save(w)
		"houseExit":
			if int(st.interior.level) > 0:
				st.interior.level = int(st.interior.level) - 1
				st.player.y = ROOM_FLOOR_SPAWN.y
				save(w)
			else:
				leave_house(w)
		"stairs":
			if can_ascend(st) or (st.interior.id == PREFAB_ID and int(st.interior.level) < int(home_state(st).level) - 1):
				st.interior.level = int(st.interior.level) + 1
				st.player.x = ROOM_FLOOR_SPAWN.x
				st.player.y = ROOM_FLOOR_SPAWN.y
				_notify(w, MSG_FLOOR_N + str(int(st.interior.level) + 1))
				save(w)
			else:
				_notify(w, MSG_NEED_CEILINGS)
		"resource":
			_log(w, "collect")
			w.action_cooldown = ACTION_COOLDOWN
		"bench":
			open_menu(w, "craft")
		"fire", "furnace":
			open_menu(w, t.kind)
		"cave", "volcano":
			if not st.tools.has("pickaxe") or not st.tools.has("torch"):
				_notify(w, MSG_CAVE_TOOLS)
			else:
				_log(w, "unmodeled:enter cave")
		_:
			# chest, garden, npc, boat and alien open what other slices own.
			_log(w, "unmodeled:" + str(t.kind))


## game.js:400 beginAction: in build mode it only rotates.
static func begin_action(w: Dictionary) -> void:
	if not w.started or w.paused or w.death != null:
		return
	if w.build_type != null:
		rotate_build(w)
		return
	_log(w, "unmodeled:action " + TOOL_SLOTS[int(w.get("tool", 0))])


# ---------- build mode ----------

## game.js:423 rotateBuild: only a wall or a door turns (README, finding 2).
static func rotate_build(w: Dictionary) -> void:
	if not ["wall", "door"].has(w.build_type):
		return
	w.rotation = "h" if w.rotation == "v" else "v"
	_notify(w, MSG_WALL_V if w.rotation == "v" else MSG_WALL_H)


## game.js:424 ensureBuildCursor: the tile 48 px along the aim.
static func ensure_build_cursor(w: Dictionary) -> Dictionary:
	if w.build_cursor == null:
		var p: Dictionary = w.state.player
		w.build_cursor = {"x": int(floor((float(p.x) + float(w.aim.x) * AIM_REACH) / 32.0)),
			"y": int(floor((float(p.y) + float(w.aim.y) * AIM_REACH) / 32.0))}
	return w.build_cursor


## game.js:425 moveBuildCursor: one tile, kept inside 2..9 by 2..7 in a room
## and inside the world edge outdoors. The camera turn is 0 in this slice.
static func move_build_cursor(w: Dictionary, dx: int, dy: int) -> void:
	w.input_mode = "pad"
	var c := ensure_build_cursor(w)
	var inside: bool = w.state.get("interior", null) != null
	c.x = maxi(2, mini(9 if inside else W - 3, int(c.x) + dx))
	c.y = maxi(2, mini(7 if inside else H - 3, int(c.y) + dy))


## game.js:426 buildPoint: the cursor tile in pad mode, otherwise 48 px along
## the aim (no pointer in this slice).
static func build_point(w: Dictionary) -> Vector2:
	if w.input_mode == "pad":
		var c := ensure_build_cursor(w)
		return Vector2((float(c.x) + 0.5) * 32, (float(c.y) + 0.5) * 32)
	var p: Dictionary = w.state.player
	return Vector2(float(p.x) + float(w.aim.x) * AIM_REACH, float(p.y) + float(w.aim.y) * AIM_REACH)


static func _layer(t: String) -> String:
	if t == "floor" or t == "stoneFloor":
		return "floor"
	if t == "roof" or t == "ceiling":
		return t
	if t == "deskLamp" or t == "wallLamp":
		return "lamp"
	return "object"


## game.js:428 placement: the first reason a tile is refused, or "".
static func placement(w: Dictionary, x: float, y: float) -> Dictionary:
	var st: Dictionary = w.state
	var gx := int(floor(x / 32.0))
	var gy := int(floor(y / 32.0))
	var cx := (gx + 0.5) * 32
	var cy := (gy + 0.5) * 32
	var r := recipe(str(w.build_type)) if w.build_type != null else {}
	var items := scene_buildings(st)
	var inside: bool = st.get("interior", null) != null
	var reason := ""
	if r.is_empty():
		reason = MSG_PICK
	elif st.get("inCave", false):
		reason = MSG_CAVE
	elif dist(Vector2(cx, cy), _player(st)) >= BUILD_REACH:
		reason = MSG_FAR
	elif inside and (gx < 2 or gx > 9 or gy < 2 or gy > 7):
		reason = MSG_ROOM_AREA
	elif inside and not INTERIOR_BUILD_IDS.has(w.build_type):
		reason = MSG_OUTDOOR_ONLY
	elif not inside:
		var in_house := false
		for h in find_houses(st.buildings):
			for t in h.tiles:
				if int(t.x) == gx and int(t.y) == gy:
					in_house = true
		var near_path := dist(Vector2(cx, cy), CAVE) <= PATH_CAVE or dist(Vector2(cx, cy), BENCH) <= PATH_BENCH
		for n in NPCS:
			if dist(Vector2(cx, cy), Vector2(n.x, n.y)) < PATH_NPC:
				near_path = true
		var tree := false
		for res in w.resources:
			if not res.inCave and (res.alive or (res.type == "wood" and not res.removed)) and not FORAGE_TYPES.has(res.type) and \
					dist(Vector2(res.x, res.y), Vector2(cx, cy)) < TREE_GAP:
				tree = true
		var boat: bool = w.build_type == "boat"
		var wrong_water: bool = water(w, cx, cy)
		if boat:
			wrong_water = not (water(w, cx, cy) and is_sea(cx, cy))
		if gx < 2 or gy < 2 or gx >= W - 2 or gy >= H - 2:
			reason = MSG_EDGE
		elif home_plot_tile(st, gx, gy):
			reason = MSG_PLOT
		elif in_house:
			reason = MSG_HOUSE_THERE
		elif wrong_water:
			reason = MSG_BOAT_SEA if boat else MSG_WATER
		elif near_path:
			reason = MSG_PATH
		elif tree:
			reason = MSG_TREE
	if reason == "":
		for b in items:
			if int(b.x) == gx and int(b.y) == gy and _layer(b.type) == _layer(w.build_type):
				reason = MSG_TAKEN
				break
	if reason == "" and ["roof", "wall", "door", "window"].has(w.build_type):
		if _at(items, gx, gy, ["floor", "stoneFloor"]) == null:
			reason = MSG_FLOOR_FIRST
	if reason == "" and SOLID_TYPES.has(w.build_type):
		var probe := {"x": gx, "y": gy, "type": w.build_type}
		if w.rotation != "auto":
			probe.rotation = w.rotation
		if solid_building_at([probe], float(st.player.x), float(st.player.y)) != null:
			reason = MSG_ON_SIMM
	if reason == "" and not r.is_empty():
		var missing := missing_materials(st, cost_for(st, r))
		if missing != "":
			reason = MSG_MISSING + missing
	return {"gx": gx, "gy": gy, "cx": cx, "cy": cy, "valid": reason == "", "reason": reason}


## game.js:451 place: pays, adds the building and keeps build mode on.
## Berries, herbs and loose supplies under it stop growing for a day.
static func place(w: Dictionary, x: float, y: float) -> void:
	if w.build_type == null:
		return
	var st: Dictionary = w.state
	var loc := placement(w, x, y)
	if not loc.valid:
		_notify(w, loc.reason)
		return
	var r := recipe(str(w.build_type))
	var cost := cost_for(st, r)
	if not pay_nearby(st, cost):
		return
	var b := {"id": "b%s:%d:%d" % [str(st.worldAge), loc.gx, loc.gy], "x": loc.gx, "y": loc.gy, "type": w.build_type,
		"paidWood": int(cost.get("wood", 0))}
	if st.get("interior", null) != null:
		b.room = st.interior.id
		b.level = int(st.interior.level)
		st.roomItems.append(b)
	else:
		st.buildings.append(b)
	if w.rotation != "auto" and ["wall", "door", "window"].has(w.build_type):
		b.rotation = w.rotation
	if w.build_type == "fire" or w.build_type == "furnace":
		b.fuel = 0.0
	if w.build_type == "chest":
		b.items = {}
	if st.get("interior", null) == null:
		for res in w.resources:
			if not res.inCave and dist(Vector2(res.x, res.y), Vector2(loc.cx, loc.cy)) < TREE_GAP and FORAGE_TYPES.has(res.type):
				res.alive = false
				st.regrowth[str(res.id)] = float(st.worldAge) + REGROW_AFTER
	if w.build_type == "beacon":
		st.beaconBuilt = true
		_log(w, "sound:crystal")
		_notify(w, MSG_BEACON)
	gain_xp(st, PLACE_XP)
	_log(w, "sound:build")
	save(w)
	_notify(w, r.name + MSG_PLACED)


# ---------- recipes and the workbench menus ----------

## game.js:218 nearBench
static func near_bench(st: Dictionary) -> bool:
	return is_outside(st) and dist(_player(st), BENCH) < BENCH_REACH


## game.js:219 nearStation
static func near_station(st: Dictionary, kind: String):
	if st.get("inCave", false):
		return null
	for b in scene_buildings(st):
		if b.type == kind and dist(_player(st), _centre(b)) < STATION_REACH:
			return b
	return null


## game.js:421 shorePoint: the first water point on rings of 20 to 70 px.
static func shore_point(w: Dictionary):
	var st: Dictionary = w.state
	if st.get("inCave", false) or st.get("interior", null) != null:
		return null
	var p := _player(st)
	var radius := 20
	while radius <= 75:
		for a in 16:
			var angle := a * PI / 8.0
			var x := p.x + cos(angle) * radius
			var y := p.y + sin(angle) * radius
			if water(w, x, y):
				return Vector2(x, y)
		radius += 10
	return null


## game.js:226 recipeGroup
static func recipe_group(r: Dictionary) -> String:
	if r.get("service", false):
		return "house"
	if not r.get("build", false):
		var tool: bool = r.has("gear") or (not r.get("item", false) and not r.get("cook", false) and not r.get("smelt", false) and not r.get("upgrade", false))
		return "tools" if tool else "supplies"
	if r.id.ends_with("Lamp"):
		return "lighting"
	return "structure" if STRUCTURES.has(r.id) else "furniture"


## game.js:227 filterOptions
static func filter_options(st: Dictionary, kind: String) -> Array:
	if kind == "build":
		return ["all", "furniture", "lighting", "structure"] if st.get("interior", null) != null else ["all", "house", "furniture", "lighting"]
	return ["all", "tools", "supplies"]


## game.js:246 recipeOwned
static func recipe_owned(st: Dictionary, r: Dictionary) -> bool:
	if r.get("service", false):
		return int(home_state(st).level) >= 3
	if r.has("gear"):
		return bool(st.get("gear", {}).get(r.gear, false))
	if r.get("upgrade", false):
		return int(st.bagSlots) >= 40
	return not r.get("build", false) and not r.get("item", false) and not r.get("cook", false) and not r.get("smelt", false) and st.tools.has(r.id)


## game.js:247 recipeBlock: the first reason, in source order.
static func recipe_block(w: Dictionary, r: Dictionary, kind: String) -> String:
	var st: Dictionary = w.state
	if r.get("service", false):
		var h := home_state(st)
		if h.order != null:
			return MSG_ORDER_READY_DAY + " " + str(int(h.order.readyDay))
		if int(h.level) >= 3:
			return MSG_FULLY
		if home_plot_occupied(st):
			return MSG_PLOT_TAKEN
		var miner := Vector2.ZERO
		for n in NPCS:
			if n.id == "miner":
				miner = Vector2(n.x, n.y)
		if not is_outside(st) or dist(_player(st), miner) > BRONKINGS_REACH:
			return MSG_TO_BRONKINGS
		var missing_house := missing_materials(st, r.cost)
		return MSG_MISSING + missing_house if missing_house != "" else ""
	if recipe_owned(st, r):
		return MSG_OWNED
	if kind == "craft" and not r.get("hand", false) and not near_bench(st):
		return MSG_NEED_BENCH
	if r.has("gear") and ["axe", "pickaxe", "bow"].has(r.gear) and not st.tools.has(r.gear):
		return MSG_BASE_TOOL
	if r.get("water", false) and shore_point(w) == null:
		return MSG_SHORE
	if (kind == "fire" or kind == "furnace") and not (float(_fuel(near_station(st, kind))) > 0.0):
		return MSG_NO_FUEL
	var missing := missing_materials(st, cost_for(st, r))
	return MSG_MISSING + missing if missing != "" else ""


static func _fuel(b) -> float:
	return 0.0 if b == null else float(b.get("fuel", 0.0))


## game.js:262 recipeDescription
static func recipe_description(r: Dictionary) -> String:
	if DESCRIPTIONS.has(r.id):
		return DESCRIPTIONS[r.id]
	if r.get("service", false):
		return TXT_DESC_SERVICE
	if r.get("build", false):
		return TXT_DESC_BUILD
	if r.has("gear"):
		return TXT_DESC_GEAR
	if r.get("hand", false):
		return TXT_DESC_HAND
	return TXT_DESC_DEFAULT


static func _title(r: Dictionary) -> String:
	return r.name + (TXT_TIMES + str(int(r.quantity)) if int(r.get("quantity", 1)) > 1 else "")


## game.js:265-270 activateRecipe
static func activate_recipe(w: Dictionary, r: Dictionary, kind: String) -> void:
	var st: Dictionary = w.state
	if r.get("service", false):
		var block := recipe_block(w, r, kind)
		if block != "":
			_notify(w, block)
			return
		if order_house(st):
			clear_home_space(w)
			_log(w, "sound:build")
			save(w)
			open_menu(w, kind)
			_notify(w, MSG_ORDERED)
		return
	var reason := recipe_block(w, r, kind)
	if reason != "":
		_notify(w, reason)
		return
	if r.get("build", false):
		w.build_type = r.id
		w.rotation = "auto"
		w.build_cursor = null
		w.build_direction = null
		close_menu(w)
		if w.input_mode == "pad":
			ensure_build_cursor(w)
		_notify(w, MSG_BUILD_HELP)
		return
	var cost := cost_for(st, r)
	if r.get("item", false) or r.get("cook", false) or r.get("smelt", false):
		if not craft_item(st, r, cost):
			_notify(w, MSG_BAG_FULL)
			return
		if r.get("cook", false) or r.get("smelt", false):
			var station = near_station(st, kind)
			station.fuel = maxf(0.0, float(station.fuel) - COOK_FUEL)
	else:
		if not pay_nearby(st, cost):
			return
		var health := max_health(st)
		if r.has("gear"):
			if st.get("gear", null) == null:
				st.gear = {}
			st.gear[r.gear] = true
			st.health = int(st.health) + max_health(st) - health
		elif r.get("upgrade", false):
			st.bagSlots = int(st.bagSlots) + 5
		else:
			st.tools.append(r.id)
	gain_xp(st, CRAFT_XP)
	_log(w, "sound:craft")
	save(w)
	open_menu(w, kind)
	_notify(w, r.name + MSG_DONE)


## game.js:277 the fuel button.
static func add_fuel(w: Dictionary, kind: String) -> void:
	var st: Dictionary = w.state
	var station = near_station(st, kind)
	if station != null and pay_nearby(st, {"wood": 1}):
		station.fuel = _fuel(station) + FUEL_PER_WOOD * (2 if _skill(st, "smelter") > 0 else 1)
		save(w)
		open_menu(w, kind)


static func _item(key, id: String, text: String, disabled := false, nav := false, extra := {}) -> Dictionary:
	var it := {"type": "b", "key": key, "id": id, "text": text, "disabled": disabled, "nav": nav}
	it.merge(extra)
	return it


## game.js:272-281 renderWorkbench. Returns the content and the recipe the
## detail panel first shows. Indoors the build list is the interior list;
## outdoors it is every build recipe but the eight house parts, plus the
## house service.
static func workbench_content(w: Dictionary, kind: String) -> Dictionary:
	var st: Dictionary = w.state
	var inside: bool = st.get("interior", null) != null
	if not filter_options(st, kind).has(w.filters[kind]):
		w.filters[kind] = "all"
	w.recipe_actions = {}
	var candidates := []
	for r in RECIPES:
		if not r.get("build", false) or (INTERIOR_BUILD_IDS.has(r.id) if inside else not STRUCTURES.has(r.id)):
			candidates.append(r)
	if kind == "build" and not inside:
		candidates.append(house_service_recipe(st))
	var ranked := []
	for r in candidates:
		var fits: bool
		match kind:
			"build":
				fits = r.get("build", false) or r.get("service", false)
			"fire":
				fits = r.get("cook", false)
			"furnace":
				fits = r.get("smelt", false)
			_:
				fits = not r.get("build", false) and not r.get("cook", false) and not r.get("smelt", false)
		if fits:
			var rank := BASIC_RECIPE_ORDER.find(r.id)
			ranked.append([100 if rank < 0 else rank, ranked.size(), r])
	# Array.sort is stable in V8; the index keeps ties in recipe order here.
	ranked.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]))
	var filter: String = w.filters[kind]
	var list := []
	for e in ranked:
		if filter == "all" or recipe_group(e[2]) == filter:
			list.append(e[2])
	var location := TXT_STATION_LOCATION
	if kind == "craft":
		location = TXT_AT_BENCH if near_bench(st) else TXT_BY_HAND
	elif kind == "build":
		location = TXT_BUILD_LOCATION
	var out := [{"type": "p", "cls": "recipe-location", "text": location}]
	if list.is_empty():
		# game.js:279 replaces the whole list, the fuel button with it.
		out.append({"type": "p", "cls": "", "text": TXT_EMPTY_FILTER})
		return {"content": out, "first": null}
	if kind == "fire" or kind == "furnace":
		var station = near_station(st, kind)
		out.append(_item("fuel", "fuelButton", TXT_FUEL_BUTTON % int(ceil(_fuel(station))),
			station == null or int(available_inventory(st).get("wood", 0)) == 0, false, {"action": "fuel"}))
	for r in list:
		var reason := recipe_block(w, r, kind)
		var owned := recipe_owned(st, r)
		var small := MSG_OWNED if owned else (TXT_SEE if reason != "" else (TXT_CHOOSE if r.get("build", false) else TXT_MAKE))
		var indicator := "\u2713" if owned else ("\u25cb" if reason != "" else "\u25cf")
		w.recipe_actions[r.id] = r
		out.append({"type": "r", "key": r.id, "name": _title(r), "small": small, "indicator": indicator,
			"available": "false" if reason != "" else "true", "nav": true, "disabled": false, "action": "recipe"})
	return {"content": out, "first": list[0]}


## game.js:257 showRecipeDetail, drawn when shown, as the page does.
static func show_recipe_detail(w: Dictionary, r: Dictionary, kind: String) -> void:
	var st: Dictionary = w.state
	w.focused_recipe = r
	var inv := available_inventory(st)
	var cost := cost_for(st, r)
	var reason := recipe_block(w, r, kind)
	var out := [{"type": "h3", "text": _title(r)}, {"type": "p", "cls": "recipe-description", "text": recipe_description(r)}]
	for k in cost:
		var bag: int = int(st.inventory.get(k, 0))
		var have: int = int(inv.get(k, 0))
		out.append({"type": "m", "span": "%s%s: %d \u00b7 %s: %d" % [NAMES[k], TXT_IN_BAG, bag, TXT_IN_CHEST, have - bag],
			"b": "%d / %d" % [have, int(cost[k])], "cls": "enough" if have >= int(cost[k]) else "missing"})
	out.append({"type": "p", "cls": "recipe-state", "text": reason if reason != "" else TXT_READY})
	var capacity := ""
	if r.get("item", false) or r.get("cook", false) or r.get("smelt", false):
		capacity = "%s: %d" % [TXT_IN_BAG, int(st.inventory.get(r.get("output", r.id), 0))]
	elif r.get("build", false):
		capacity = TXT_STAYS_ACTIVE
	out.append({"type": "p", "cls": "recipe-capacity", "text": capacity})
	w.detail_view = out


## game.js:161 cacheMenu: focusable buttons are the nav rows and every
## enabled button.
static func _cache(content: Array) -> Array:
	var out := []
	for it in content:
		if (it.type == "b" or it.type == "r") and (it.get("nav", false) or not it.get("disabled", false)):
			out.append(it)
	return out


static func _key_of(it: Dictionary):
	return it.get("key", null)


static func _name_of(it: Dictionary) -> String:
	return str(it.key) if it.get("key", null) != null else str(it.get("id", ""))


## game.js:283-339 openModal for the four workbench menus. Any other menu
## belongs to another slice and is logged.
static func open_menu(w: Dictionary, kind: String) -> void:
	if w.death != null:
		return
	if not WORKBENCH_KINDS.has(kind):
		_log(w, "unmodeled:menu " + kind)
		return
	if w.menu_kind != null:
		w.selections[w.menu_kind] = _key_of(w.cache[w.index]) if int(w.index) < w.cache.size() else null
	var previous = w.selections.get(kind, null)
	w.paused = true
	w.keys = {}
	w.menu_kind = kind
	w.menu_direction = null
	w.menu_repeat_at = 0.0
	w.detail_view = []
	var drawn := workbench_content(w, kind)
	w.content = drawn.content
	if drawn.first != null:
		show_recipe_detail(w, drawn.first, kind)
	w.modal_open = true
	w.cache = _cache(w.content)
	var keep := -1
	var first_ready := -1
	for i in w.cache.size():
		if keep < 0 and previous != null and previous != "" and _key_of(w.cache[i]) == previous:
			keep = i
		if first_ready < 0 and w.cache[i].get("available", "") == "true":
			first_ready = i
	focus_menu(w, keep if keep >= 0 else first_ready if first_ready >= 0 else 0)


## game.js:164 focusMenu; game.js:190 updateMenuDetail redraws the detail for
## a focused recipe row.
static func focus_menu(w: Dictionary, index: int) -> void:
	if w.cache.is_empty():
		w.active = "close"
		return
	w.index = clampi(index, 0, w.cache.size() - 1)
	var it: Dictionary = w.cache[w.index]
	w.active = _name_of(it)
	if it.type == "r":
		show_recipe_detail(w, w.recipe_actions[it.key], w.menu_kind)


## game.js:132 closeModal
static func close_menu(w: Dictionary) -> void:
	if w.menu_kind != null:
		w.selections[w.menu_kind] = _key_of(w.cache[w.index]) if int(w.index) < w.cache.size() else null
	w.modal_open = false
	w.paused = false
	w.menu_kind = null
	w.cache = []
	w.menu_direction = null


## game.js:173 moveMenu. Every button sits in one column, so up and down step
## through the focusable buttons and left and right find nothing.
static func move_menu(w: Dictionary, dx: int, dy: int) -> void:
	if w.cache.is_empty() or dy == 0:
		return
	var to: int = int(w.index) + (1 if dy > 0 else -1)
	if to >= 0 and to < w.cache.size():
		focus_menu(w, to)


## game.js:189 activateMenu
static func activate_menu(w: Dictionary) -> void:
	if w.cache.is_empty():
		if w.active == "close":
			close_menu(w)
		return
	var it: Dictionary = w.cache[w.index]
	if it.get("disabled", false):
		return
	match it.action:
		"fuel":
			add_fuel(w, w.menu_kind)
		"recipe":
			activate_recipe(w, w.recipe_actions[it.key], w.menu_kind)


## game.js:229 changeRecipeFilter
static func change_filter(w: Dictionary, d: int) -> void:
	var kind = w.menu_kind
	if not WORKBENCH_KINDS.has(kind):
		return
	var options := filter_options(w.state, kind)
	var i := options.find(w.filters[kind])
	w.filters[kind] = options[(i + d + options.size()) % options.size()]
	w.selections.erase(kind)
	w.menu_kind = null
	open_menu(w, kind)


# ---------- input ----------

static func _down(pad: Dictionary, i: int) -> bool:
	return i in pad.get("buttons", [])


## game.js:542-576 readPad. Returns the walk vector and whether the right
## stick aims.
static func read_pad(w: Dictionary, pad, now_ms: float) -> Dictionary:
	if pad == null:
		w.pad_previous = {}
		return {"x": 0.0, "y": 0.0, "aimed": false}
	var axes: Array = pad.get("axes", [0, 0, 0, 0])
	var lx := float(axes[0])
	var ly := float(axes[1])
	var ax := float(axes[2])
	var ay := float(axes[3])
	var prev: Dictionary = w.pad_previous
	var pressed := func(i: int) -> bool: return _down(pad, i) and not prev.get(i, false)
	var released := func(i: int) -> bool: return not _down(pad, i) and prev.get(i, false)
	if w.paused:
		if pressed.call(1) or pressed.call(9):
			close_menu(w)
		else:
			var dir = null
			if _down(pad, 12):
				dir = Vector2i(0, -1)
			elif _down(pad, 13):
				dir = Vector2i(0, 1)
			elif _down(pad, 14):
				dir = Vector2i(-1, 0)
			elif _down(pad, 15):
				dir = Vector2i(1, 0)
			elif maxf(absf(lx), absf(ly)) > MENU_STICK:
				dir = Vector2i(0, int(signf(ly))) if absf(ly) >= absf(lx) else Vector2i(int(signf(lx)), 0)
			var key = null if dir == null else "%d,%d" % [dir.x, dir.y]
			if key != null and key != w.menu_direction:
				move_menu(w, dir.x, dir.y)
				w.menu_repeat_at = now_ms + MENU_REPEAT_FIRST
			elif key != null and now_ms >= float(w.menu_repeat_at):
				move_menu(w, dir.x, dir.y)
				w.menu_repeat_at = now_ms + MENU_REPEAT_NEXT
			w.menu_direction = key
			if key == null:
				w.menu_repeat_at = 0.0
			if pressed.call(0):
				w.input_mode = "pad"
				activate_menu(w)
			if WORKBENCH_KINDS.has(w.menu_kind):
				if pressed.call(6):
					change_filter(w, -1)
				if pressed.call(7):
					change_filter(w, 1)
			if pressed.call(4) or pressed.call(5):
				_log(w, "changeTab")
	elif w.started and w.death == null:
		if w.build_type != null:
			var d = null
			if _down(pad, 12):
				d = Vector2i(0, -1)
			elif _down(pad, 13):
				d = Vector2i(0, 1)
			elif _down(pad, 14):
				d = Vector2i(-1, 0)
			elif _down(pad, 15):
				d = Vector2i(1, 0)
			elif maxf(absf(ax), absf(ay)) > CURSOR_STICK:
				d = Vector2i(int(signf(ax)), 0) if absf(ax) > absf(ay) else Vector2i(0, int(signf(ay)))
			var key = null if d == null else "%d,%d" % [d.x, d.y]
			if key != null and (key != w.build_direction or now_ms >= float(w.build_repeat_at)):
				move_build_cursor(w, d.x, d.y)
				w.build_repeat_at = now_ms + (CURSOR_REPEAT_FIRST if key != w.build_direction else CURSOR_REPEAT_NEXT)
			w.build_direction = key
			if pressed.call(0) or pressed.call(7):
				w.input_mode = "pad"
				interact(w)
		elif pressed.call(0):
			interact(w)
		if pressed.call(2):
			begin_action(w)
		if pressed.call(3):
			w.input_mode = "pad"
			open_menu(w, "build")
		if pressed.call(8):
			w.input_mode = "pad"
			_log(w, "openMain")
		if pressed.call(9):
			_log(w, "unmodeled:menu pause")
		if w.build_type == null and pressed.call(12):
			_log(w, "openMain")
		if pressed.call(1):
			if w.build_type != null:
				w.build_type = null
			else:
				_log(w, "alien")
		for i in [4, 5, 6]:
			if pressed.call(i):
				_log(w, "unmodeled:pad %d" % i)
		if pressed.call(7) and w.build_type == null:
			begin_action(w)
		if released.call(7) and w.build_type == null:
			pass  # endAction: nothing is charging in this slice.
	var now := {}
	for i in 17:
		now[i] = _down(pad, i)
	w.pad_previous = now
	var aimed := sqrt(ax * ax + ay * ay) > AIM_STICK
	if aimed and not w.paused and w.build_type == null:
		var n := sqrt(ax * ax + ay * ay)
		w.aim = {"x": ax / n, "y": ay / n}
		if absf(ax / n) > 0.15:
			w.state.player.face = -1 if ax < 0.0 else 1
	if absf(lx) > PAD_DEADZONE or absf(ly) > PAD_DEADZONE:
		w.input_mode = "pad"
		if w.build_type != null:
			ensure_build_cursor(w)
	return {"x": lx if absf(lx) > PAD_DEADZONE else 0.0, "y": ly if absf(ly) > PAD_DEADZONE else 0.0, "aimed": aimed}


## game.js:525-533 the keydown handler, cut to this slice.
static func key_down(w: Dictionary, code: String, repeat := false) -> void:
	if repeat:
		return
	w.keys[code] = true
	if w.paused:
		if WORKBENCH_KINDS.has(w.menu_kind) and code in ["PageUp", "PageDown"]:
			change_filter(w, -1 if code == "PageUp" else 1)
			return
		if code in ["BracketLeft", "BracketRight", "Tab"]:
			_log(w, "changeTab")
			return
		if code == "Escape":
			close_menu(w)
		elif code in ["ArrowDown", "KeyS"]:
			move_menu(w, 0, 1)
		elif code in ["ArrowUp", "KeyW"]:
			move_menu(w, 0, -1)
		elif code in ["ArrowLeft", "KeyA"]:
			move_menu(w, -1, 0)
		elif code in ["ArrowRight", "KeyD"]:
			move_menu(w, 1, 0)
		elif code == "Enter" or code == "Space":
			activate_menu(w)
		return
	if code == "Escape":
		if w.build_type != null:
			w.build_type = null
		elif w.started:
			_log(w, "unmodeled:menu pause")
		return
	if not w.started or w.death != null:
		return
	match code:
		"KeyE":
			interact(w)
		"Space":
			begin_action(w)
		"KeyC", "KeyK", "KeyI", "KeyJ":
			_log(w, "openMain")
		"KeyB":
			open_menu(w, "build")
		"KeyT":
			_log(w, "alien")
		"KeyF":
			_log(w, "jump")
		"KeyQ":
			rotate_build(w)
		"KeyR":
			_log(w, "unmodeled:eat")


## game.js:534: Space up ends a bow charge; nothing charges in this slice.
static func key_up(w: Dictionary, code: String) -> void:
	w.keys[code] = false


# ---------- what the screen shows ----------

## The open menu in the recorder's shape (browser_house.mjs view()).
static func view(w: Dictionary):
	if not w.modal_open:
		return null
	var out := []
	for it in w.content:
		match it.type:
			"p":
				out.append(["p", it.cls, it.text])
			"b":
				out.append(["b", _name_of(it), it.text, 1 if it.disabled else 0])
			"r":
				out.append(["r", it.key, it.name, it.small, it.indicator, it.available])
	for d in w.detail_view:
		match d.type:
			"h3":
				out.append(["h3", d.text])
			"p":
				out.append(["p", d.cls, d.text])
			"m":
				out.append(["m", d.span, d.b, d.cls])
	return out


static func menu_info(w: Dictionary) -> Dictionary:
	var names := []
	for it in w.cache:
		names.append(_name_of(it))
	var open: bool = w.modal_open
	var kind = w.menu_kind
	var texts: Array = MENU_TEXT.get(kind, [null, null]) if open else [null, null]
	return {"open": open, "kind": kind, "cache": names, "index": w.index if open and not w.cache.is_empty() else null,
		"active": w.active if open else null, "eyebrow": texts[0], "title": texts[1],
		"hint": (HINT_WORKBENCH if WORKBENCH_KINDS.has(kind) else HINT_OTHER) if open else null,
		"filter": w.filters[kind] if WORKBENCH_KINDS.has(kind) else null, "selections": w.selections.duplicate()}
