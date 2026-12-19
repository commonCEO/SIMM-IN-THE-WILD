"""Writes house_scenarios.json, the input list both recorders replay.

Run from anywhere: python3 gameplay/GAME-005C/fixtures/make_scenarios.py
Positions are browser pixels (32 per tile) on the real 0.6 map near the camp.
Frame numbers count from 0; an input listed for frame f arrives before frame f
is updated. Pad buttons use the standard mapping the browser reads: 0 A, 1 B,
2 X, 3 Y, 4 LB, 5 RB, 6 LT, 7 RT, 8 View, 9 Menu, 12 to 15 the D-pad. Axes
are left x, left y, right x, right y.

Places used (browser pixels):
- AT_BENCH (1027, 960): 32 px from the bench spot (1027, 928), reach 46 px
  (game.js:376); the camp rest spot, the stone at (1090, 973) and Bronkings
  are all more than 45 px away.
- AT_BRONKINGS (1070, 960): 50 px from Bronkings (1120, 960). The house
  service needs 65 px or less (game.js:248); talking needs under 44 px, so E
  here would not open the dialogue (it is not pressed here).
- AWAY (1200, 1060): open ground east of the camp, nothing in reach.
- DOOR (784, 1114): the prefab house's exit point (model.js:182), 26 px from
  its door target at (784, 1088), reach 55 px (game.js:373).
- In the house Simm arrives at (192, 240); the way out is at (192, 256),
  reach 50 px; the prefab bed is at tile (3, 3), the chest at (8, 3) and the
  stairs at (9, 6) (game.js:72).

Probes ask placement(x, y) (game.js:428) directly for many tiles and build
types from one setup, without input, and record the reason text.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
A, B, X, Y, LB, RB, LT, RT, VIEW, MENU = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
UP, DOWN, LEFT, RIGHT = 12, 13, 14, 15

AT_BENCH = (1027, 960)
AT_BRONKINGS = (1070, 960)
AWAY = (1200, 1060)
DOOR = (784, 1114)
AT_REST = (940, 950)
BY_POND = (1470, 1150)
HOUSE_MATS = {"wood": 25, "stone": 15, "fiber": 6}
PREFAB = "prefab-home"


def pad(f, buttons, hold=2):
    return [{"f": f, "do": "pad", "buttons": buttons}, {"f": f + hold, "do": "pad", "buttons": []}]


def stick(f, axes, frames):
    return [{"f": f, "do": "pad", "buttons": [], "axes": axes}, {"f": f + frames, "do": "pad", "buttons": []}]


def key(f, code, hold=2):
    return [{"f": f, "do": "keydown", "code": code}, {"f": f + hold, "do": "keyup", "code": code}]


def keys(f, codes, gap=4):
    out = []
    for i, c in enumerate(codes):
        out += key(f + i * gap, c)
    return out


def open_menu(f, kind):
    return [{"f": f, "do": "open", "kind": kind}]


def room_item(t, x, y, level=0):
    return {"type": t, "x": x, "y": y, "room": PREFAB, "level": level}


S = []
P = []


def add(id, about, frames, setup, events=(), every=6, fps=60):
    S.append({"id": id, "about": about, "frames": frames, "fps": fps, "every": every, "setup": setup,
              "events": sorted(events, key=lambda e: e["f"])})


def probe(id, about, setup, types, tiles):
    P.append({"id": id, "about": about, "setup": setup, "types": types, "tiles": tiles})


# ---------- the workbench: crafting ----------

add("craft_bench_menu",
    "E at the bench opens the craft menu. Arrow keys move the focus, PageDown steps the filter all, tools, "
    "supplies and back to all, Escape closes.",
    150, {"player": list(AT_BENCH), "inventory": {"wood": 10, "stone": 10, "fiber": 6, "herbs": 3, "berries": 2, "water": 1}},
    key(5, "KeyE") + keys(20, ["KeyS", "KeyS", "KeyS"]) + keys(50, ["PageDown", "PageDown", "PageDown"], gap=10)
    + keys(90, ["KeyW"]) + key(120, "Escape"))

add("craft_tools_keyboard",
    "Crafting the pickaxe, then Enter on the owned pickaxe (refused: already owned), then the torch and the "
    "bow. Each craft pays the cost, adds the tool, gives 8 XP and opens the menu again.",
    200, {"player": list(AT_BENCH), "inventory": {"wood": 12, "stone": 10, "fiber": 6}},
    key(5, "KeyE") + key(20, "Enter") + key(40, "Enter") + key(60, "KeyS") + key(70, "Enter")
    + key(90, "KeyS") + key(100, "Enter") + key(130, "Escape"))

add("craft_away_from_bench",
    "The craft menu away from the bench (opened as the tab bar would): hand recipes only. Fiber from herbs "
    "(x3), the water row's shore reason, the salve and fiber from cloth (x4).",
    260, {"player": list(AWAY), "inventory": {"herbs": 3, "cloth": 1, "trollMoss": 1}},
    open_menu(5, "craft") + key(15, "Enter") + keys(30, ["KeyS"] * 7, gap=4) + key(70, "Enter")
    + keys(90, ["KeyS"] * 5, gap=4) + key(120, "Enter") + key(140, "KeyS") + key(150, "Enter") + key(200, "Escape"))

add("craft_water_shore",
    "By the pond the water recipe fills a bottle for no cost; the second fill too.",
    120, {"player": list(BY_POND), "inventory": {}},
    open_menu(5, "craft") + key(30, "Enter") + key(50, "Enter") + key(100, "Escape"))

add("craft_gear_pad",
    "With the pad: A at the bench, then the iron axe (needs the stone axe, owned), the copper pickaxe and the "
    "bone bow (refused: base tool missing), and the hunter charm, which raises max hearts from 5 to 6 and "
    "the hearts with it. LT/RT change the filter.",
    400, {"player": list(AT_BENCH), "inventory": {"wood": 10, "iron": 2, "copper": 2, "fiber": 6, "bone": 3, "fang": 2, "fur": 2}},
    pad(5, [A]) + pad(20, [RT]) + pad(40, [DOWN]) + pad(60, [DOWN]) + pad(80, [DOWN]) + pad(100, [DOWN])
    + pad(120, [A]) + pad(140, [UP]) + pad(160, [A]) + pad(180, [DOWN]) + pad(200, [A]) + pad(220, [DOWN])
    + pad(240, [A]) + pad(260, [DOWN]) + pad(280, [A]) + pad(300, [DOWN]) + pad(320, [A]) + pad(340, [LT])
    + pad(370, [B]))

add("craft_bag_upgrades",
    "Four bag upgrades take the bag from 20 to 40 slots; at 40 it shows as owned and Enter is refused.",
    160, {"player": list(AT_BENCH), "inventory": {"fiber": 60, "herbs": 10}},
    key(5, "KeyE") + keys(15, ["KeyS"] * 8, gap=4) + key(60, "Enter") + key(75, "Enter") + key(90, "Enter")
    + key(105, "Enter") + key(120, "Enter") + key(145, "Escape"))

add("craft_skill_discount",
    "Craft skill 2 takes 20% off each cost, rounded up, at least 1 (game.js:217): the bag upgrade costs "
    "10 fiber and 2 herbs.",
    80, {"player": list(AT_BENCH), "skills": {"craft": 2}, "inventory": {"fiber": 10, "herbs": 2}},
    key(5, "KeyE") + keys(15, ["KeyS"] * 8, gap=4) + key(55, "Enter") + key(70, "Escape"))

add("craft_full_bag",
    "A full bag: the healing potion needs a new slot and its materials keep their slots, so craftItem puts "
    "everything back and the menu says the bag is full. Fiber from herbs fits into the fiber stack.",
    120, {"player": list(AT_BENCH), "bagSlots": 20,
          "inventory": {"herbs": 3, "berries": 3, "water": 2, "fiber": 1, "wood": 20, "stone": 20, "iron": 20, "copper": 20,
                        "glass": 20, "slab": 20, "bone": 20, "fang": 20, "fur": 20, "cloth": 20, "gold": 20, "crystal": 20,
                        "star": 20, "frostShard": 20, "carrot": 20, "magicFlower": 20}},
    key(5, "KeyE") + keys(15, ["KeyS"] * 6, gap=4) + key(50, "Enter") + keys(65, ["KeyW"] * 6, gap=3) + key(90, "Enter")
    + key(110, "Escape"))

add("craft_chest_materials",
    "A chest 52 px from Simm lends materials: the torch takes 1 wood from the bag and 1 from the chest, the "
    "fiber from the chest. The detail shows bag and chest counts.",
    90, {"player": list(AT_BENCH), "inventory": {"wood": 1},
         "buildings": [{"type": "chest", "x": 31, "y": 31, "items": {"wood": 5, "fiber": 2}}]},
    key(5, "KeyE") + key(40, "Enter") + key(70, "Escape"))

# ---------- the build menu and the house service ----------

add("build_menu_outdoors",
    "B away from Bronkings: the house service first (refused here: take the materials to Bronkings), then "
    "outdoor furniture and lamps. No floor, wall, door, window or roof is listed. PageDown steps the "
    "filters all, house, furniture, lighting.",
    150, {"player": list(AWAY), "inventory": dict(HOUSE_MATS)},
    key(5, "KeyB") + keys(30, ["PageDown"] * 4, gap=15) + keys(100, ["KeyW", "KeyW"]) + key(130, "Escape"))

add("house_order_at_bronkings",
    "At Bronkings with the materials, the house order pays 25 wood, 15 stone and 6 fiber, sets the ready "
    "day to day + 3 and clears the yard tree. A second Enter is refused with the ready day.",
    110, {"player": list(AT_BRONKINGS), "inventory": dict(HOUSE_MATS, wood=30)},
    key(5, "KeyB") + key(25, "Enter") + key(50, "Enter") + key(90, "Escape"))

add("house_order_plot_occupied",
    "A chest on the house plot blocks the order before anything else is checked.",
    60, {"player": list(AT_BRONKINGS), "inventory": dict(HOUSE_MATS),
         "buildings": [{"type": "chest", "x": 24, "y": 32, "items": {}}]},
    key(5, "KeyB") + key(15, "KeyW") + key(25, "Enter") + key(45, "Escape"))

add("house_order_missing",
    "Too little for the house: the reason lists what is missing.",
    60, {"player": list(AT_BRONKINGS), "inventory": {"wood": 10, "fiber": 6}},
    key(5, "KeyB") + key(12, "KeyW") + key(18, "KeyW") + key(25, "Enter") + key(45, "Escape"))

add("house_completes_at_midnight",
    "An order ready on day 4 completes on the first frame of day 4 (finishHouseOrder runs every frame, "
    "game.js:508): level 1, the order cleared, a toast and a save.",
    60, {"player": list(AWAY), "day": 3, "time": 359.5, "home": {"level": 0, "order": {"level": 1, "readyDay": 4}}})

add("house_completes_on_rest",
    "Resting at camp on day 3 moves to day 4 and completes the order; the morning toast is replaced by the "
    "house toast, which is shown twice.",
    40, {"player": list(AT_REST), "day": 3, "time": 100, "home": {"level": 0, "order": {"level": 1, "readyDay": 4}}},
    key(5, "KeyE"))

add("house_upgrade_order",
    "With a level 1 house the service offers the large forest house for 45 wood, 12 slabs and 4 iron.",
    80, {"player": list(AT_BRONKINGS), "home": {"level": 1}, "inventory": {"wood": 45, "slab": 12, "iron": 4}},
    key(5, "KeyB") + key(25, "Enter") + key(60, "Escape"))

add("house_fully_upgraded",
    "At level 3 the service row shows as owned and its reason says the home is fully upgraded.",
    50, {"player": list(AT_BRONKINGS), "home": {"level": 3}},
    key(5, "KeyB") + key(25, "Enter") + key(40, "Escape"))

# ---------- the prefab house ----------

add("prefab_enter_leave",
    "E at the door enters the level 1 house: a bed and a chest appear once, Simm stands at (192, 240). E at "
    "the way out leaves to the exit point, E enters again without a second bed.",
    100, {"player": list(DOOR), "home": {"level": 1}, "aim": [0, -1]},
    key(5, "KeyE") + key(30, "KeyE") + key(60, "KeyE"))

add("prefab_upper_floors",
    "A level 3 house has stairs on floors 1 and 2. Walking to the stairs and E goes up (KORRUS 2, KORRUS 3); "
    "E at the way out on an upper floor goes down one floor; on floor 1 it leaves the house.",
    320, {"player": list(DOOR), "home": {"level": 3}, "aim": [0, -1]},
    key(5, "KeyE") + key(20, "KeyD", hold=64) + key(100, "KeyE") + key(120, "KeyD", hold=64) + key(200, "KeyE")
    + key(220, "KeyE") + key(250, "KeyE") + key(280, "KeyE"))

add("stairs_need_ceilings",
    "Built stairs in a level 1 house: without ceilings over the whole 8 by 6 area E on them is refused.",
    200, {"player": list(DOOR), "home": {"level": 1}, "aim": [0, -1], "inventory": {"wood": 20}},
    key(5, "KeyE") + key(20, "KeyD", hold=2) + key(30, "KeyB") + key(45, "PageDown") + key(55, "PageDown")
    + key(65, "PageDown") + key(80, "KeyS") + key(90, "Enter") + key(100, "KeyE") + key(115, "Escape")
    + key(125, "KeyD", hold=12) + key(150, "KeyE"))

add("stairs_with_ceilings",
    "The same with ceilings already on all 48 tiles of floor 1: the stairs lead up. The ceilings count as "
    "room items, so entering adds no bed or chest.",
    200, {"player": list(DOOR), "home": {"level": 1}, "aim": [0, -1], "inventory": {"wood": 20},
          "buildings": [room_item("ceiling", x, y) for x in range(2, 10) for y in range(2, 8)]},
    key(5, "KeyE") + key(20, "KeyD", hold=2) + key(30, "KeyB") + key(45, "PageDown") + key(55, "PageDown")
    + key(65, "PageDown") + key(80, "KeyS") + key(90, "Enter") + key(100, "KeyE") + key(115, "Escape")
    + key(125, "KeyD", hold=12) + key(150, "KeyE"))

# ---------- build mode ----------

add("build_fire_keyboard",
    "B, Enter on the fire, E places it 48 px ahead (game.js:426): 5 wood and 4 stone, 5 XP. E again on the "
    "same tile is refused. Walking down and E places a second fire. Q and Space do nothing for a fire. "
    "Escape ends build mode.",
    200, {"player": list(AWAY), "inventory": {"wood": 20, "stone": 10}},
    key(5, "KeyB") + key(20, "Enter") + key(35, "KeyE") + key(50, "KeyE") + key(65, "KeyS", hold=30)
    + key(105, "KeyE") + key(120, "KeyQ") + key(130, "Space") + key(150, "Escape") + key(170, "KeyE"))

add("build_refused_tree",
    "A chest aimed at the tree at (1122, 893) is refused until the tree is gone; Escape ends.",
    80, {"player": [1088, 880], "inventory": {"wood": 20, "fiber": 6}},
    key(5, "KeyB") + key(25, "Enter") + key(40, "KeyE") + key(60, "Escape"))

add("build_chest_pad",
    "Pad: Y opens the build menu, the D-pad goes to the chest, A starts build mode with the cursor at once. "
    "The D-pad held right for 333 ms moves the cursor at 0 and 280 ms. A places, X does nothing for a chest, RT "
    "on the same tile is refused, the right stick moves the cursor, RT places, B ends.",
    260, {"player": list(AWAY), "inventory": {"wood": 30, "fiber": 10}},
    pad(5, [Y]) + pad(35, [A]) + [{"f": 50, "do": "pad", "buttons": [RIGHT]}, {"f": 70, "do": "pad", "buttons": []}]
    + pad(90, [A]) + pad(105, [X]) + pad(120, [RT]) + stick(140, [0, 0, 0, 0.9], 10) + pad(160, [RT])
    + pad(180, [B]) + pad(200, [A]))

add("build_on_simm_pad",
    "The pad cursor moved onto Simm's own tile: a chest there is refused (Simm is in the way), a lamp is "
    "not (it has no body).",
    190, {"player": list(AWAY), "inventory": {"wood": 30, "fiber": 10, "iron": 2, "glass": 2, "copper": 2}},
    pad(5, [Y]) + pad(35, [A]) + pad(50, [LEFT]) + pad(60, [LEFT]) + pad(70, [A]) + pad(85, [Y])
    + pad(100, [DOWN]) + pad(108, [DOWN]) + pad(116, [DOWN]) + pad(124, [DOWN]) + pad(132, [DOWN]) + pad(140, [A])
    + pad(150, [LEFT]) + pad(160, [LEFT]) + pad(170, [A]))

add("build_too_far_pad",
    "The cursor moved 5 tiles right of the first tile is 145 px or more from Simm: too far.",
    160, {"player": list(AWAY), "inventory": {"wood": 30, "stone": 10}},
    pad(5, [Y]) + pad(20, [A]) + [{"f": 40, "do": "pad", "buttons": [RIGHT]}, {"f": 100, "do": "pad", "buttons": []}]
    + pad(110, [A]) + pad(140, [B]))

add("build_garden_berries",
    "A garden bed placed over the berry bush at (927, 1038): berries do not block, the bush is removed and "
    "regrows 360 s later.",
    80, {"player": [912, 1090], "aim": [0, -1], "inventory": {"wood": 8, "stone": 2}},
    key(5, "KeyB") + key(30, "Enter") + key(45, "KeyE") + key(65, "Escape"))

add("build_beacon",
    "The star beacon: placing it sets beaconBuilt with its own toast and sound before the placed toast.",
    110, {"player": list(AWAY), "inventory": {"wood": 10, "star": 4, "crystal": 2, "iron": 2, "copper": 2}},
    key(5, "KeyB") + keys(15, ["KeyS"] * 8, gap=4) + key(50, "Enter") + key(65, "KeyE") + key(90, "Escape"))

add("build_interior_table",
    "In the house: the indoor list, a table placed at tile (7, 7), Simm cannot walk through it, and a "
    "placement past the room's build area is refused.",
    260, {"player": list(DOOR), "home": {"level": 1}, "aim": [0, -1], "inventory": {"wood": 20}},
    key(5, "KeyE") + key(20, "KeyD", hold=2) + key(30, "KeyB") + keys(45, ["KeyS"] * 5, gap=4) + key(70, "Enter")
    + key(80, "KeyE") + key(95, "KeyD", hold=60) + key(170, "KeyW", hold=12) + key(190, "KeyD", hold=60)
    + key(255, "KeyE"))

add("build_interior_pad_clamp",
    "In the house the pad cursor stops at tile 9 right and 7 down; RT places a desk lamp there. With "
    "right and down held together only down moves (the D-pad is read up, down, left, right).",
    290, {"player": list(DOOR), "home": {"level": 1}, "aim": [0, -1], "inventory": {"wood": 10, "copper": 2, "glass": 2}},
    key(5, "KeyE") + pad(20, [Y]) + pad(35, [RT]) + pad(45, [LT]) + pad(55, [DOWN]) + pad(63, [DOWN])
    + pad(71, [DOWN]) + pad(79, [DOWN]) + pad(87, [DOWN]) + pad(95, [DOWN]) + pad(103, [DOWN]) + pad(115, [A])
    + [{"f": 130, "do": "pad", "buttons": [RIGHT, DOWN]}, {"f": 150, "do": "pad", "buttons": [RIGHT]},
       {"f": 210, "do": "pad", "buttons": [DOWN]}, {"f": 250, "do": "pad", "buttons": []}] + pad(260, [RT]))

# ---------- interruptions ----------

add("defeat_in_build_mode",
    "A defeat while choosing a tile: build mode is still on after the morning, and E places a fire next to "
    "the camp return point.",
    260, {"player": list(AWAY), "inventory": {"wood": 20, "stone": 10}},
    key(5, "KeyB") + key(20, "Enter") + [{"f": 40, "do": "hurt"}] + key(240, "KeyE"))

add("reload_in_build_mode",
    "A reload ends build mode (a fresh page) but keeps the house order and the placed fire.",
    120, {"player": list(AT_BRONKINGS), "aim": [-1, 0], "inventory": dict(HOUSE_MATS, wood=40, stone=20)},
    key(5, "KeyB") + key(20, "Enter") + key(35, "KeyB") + key(45, "KeyS") + key(55, "Enter") + key(65, "KeyE")
    + [{"f": 80, "do": "reload"}] + key(95, "KeyB") + key(110, "Escape"))

add("menu_during_build_mode",
    "B in build mode opens the build menu again; Escape closes it and build mode is still on; C goes to the "
    "bag tab (logged only); E then places.",
    120, {"player": list(AWAY), "inventory": {"wood": 20, "stone": 10}},
    key(5, "KeyB") + key(20, "Enter") + key(35, "KeyB") + key(55, "Escape") + key(70, "KeyC") + key(95, "KeyE"))

add("pad_mode_keyboard_place",
    "After the pad has been used, keyboard E places at the pad cursor, not 48 px ahead of Simm: inputMode "
    "stays 'pad' until the mouse moves.",
    140, {"player": list(AWAY), "inventory": {"wood": 20, "stone": 10}},
    pad(5, [Y]) + pad(20, [A]) + pad(35, [RIGHT]) + pad(45, [RIGHT]) + [{"f": 60, "do": "nopad"}]
    + key(70, "KeyE") + key(90, "KeyD", hold=20) + key(120, "KeyE"))

# ---------- across rest and reload (Codex at 8db54e0) ----------

add("order_arrives_after_reload",
    "An order due on day 4, saved by a window blur on day 3 at about 358 s. The reload goes back to that "
    "save with the order still open; the house then arrives in play on the first frame of day 4 and is saved "
    "at once, so a second reload keeps it.",
    200, {"player": list(AWAY), "day": 3, "time": 358, "home": {"level": 0, "order": {"level": 1, "readyDay": 4}}},
    [{"f": 5, "do": "blur"}, {"f": 20, "do": "reload"}, {"f": 170, "do": "reload"}])

add("house_rest_then_reload",
    "Resting at camp on day 3 completes the order and saves; a reload right after keeps day 4 and the house.",
    40, {"player": list(AT_REST), "day": 3, "time": 100, "home": {"level": 0, "order": {"level": 1, "readyDay": 4}}},
    key(5, "KeyE") + [{"f": 20, "do": "reload"}])

add("room_floors_reload",
    "Inside the level 3 home on floor 2 with a table at tile (6, 5) on that floor. A blur saves, a reload keeps "
    "Simm on floor 2 with the table. E at the way out goes down to floor 1, where tile (6, 5) is free: a table "
    "placed there is the second table, on its own floor. A last reload keeps both.",
    150, {"player": [192, 240], "home": {"level": 3}, "interior": {"id": PREFAB, "level": 1}, "inventory": {"wood": 20},
          "buildings": [dict(room_item("bed", 3, 3)), dict(room_item("chest", 8, 3), items={}),
                        room_item("stairs", 9, 6, 0), room_item("stairs", 9, 6, 1), room_item("table", 6, 5, 1)]},
    [{"f": 5, "do": "blur"}, {"f": 15, "do": "reload"}] + key(30, "KeyE") + key(45, "KeyB")
    + keys(55, ["KeyS"] * 5, gap=4) + key(80, "Enter") + key(90, "KeyW", hold=2) + key(100, "KeyE")
    + key(115, "Escape") + [{"f": 130, "do": "reload"}])

add("build_runs_out",
    "Materials for exactly two fires: the third E is refused with the missing list and build mode stays on; "
    "B shows the fire row as not ready, Escape closes the menu and the fire is still chosen.",
    190, {"player": list(AWAY), "inventory": {"wood": 10, "stone": 8}},
    key(5, "KeyB") + key(20, "Enter") + key(35, "KeyE") + key(50, "KeyS", hold=30) + key(90, "KeyE")
    + key(105, "KeyS", hold=30) + key(145, "KeyE") + key(160, "KeyB") + key(175, "Escape"))

# ---------- placement probes ----------

ALL_BUILD = ["fire", "furnace", "chest", "garden", "bed", "table", "boat", "beacon", "nest", "deskLamp", "wallLamp",
             "yardLamp", "crystalLamp", "frostLamp", "goldLamp", "stairs", "ceiling", "floor", "stoneFloor", "wall", "door",
             "window", "roof"]
RICH = {"wood": 99, "stone": 99, "fiber": 99, "iron": 99, "copper": 99, "glass": 99, "crystal": 99, "star": 99,
        "slab": 99, "bone": 99, "frostShard": 99, "gold": 99}


def around(cx, cy, r):
    return [[x, y] for y in range(cy - r, cy + r + 1) for x in range(cx - r, cx + r + 1)]


probe("open_ground", "Open ground east of the camp with a chest, a fire, a desk lamp, a floor and a roof placed "
      "around Simm: layers, bodies on Simm, floors under walls, the 145 px reach.",
      {"player": [1200, 1060], "bagSlots": 40, "inventory": RICH,
       "buildings": [{"type": "chest", "x": 38, "y": 33, "items": {}}, {"type": "fire", "x": 39, "y": 32, "fuel": 0},
                     {"type": "deskLamp", "x": 36, "y": 33}, {"type": "floor", "x": 36, "y": 34},
                     {"type": "floor", "x": 37, "y": 34}, {"type": "roof", "x": 37, "y": 34}]},
      ALL_BUILD, around(37, 33, 5))

probe("camp_paths", "Around the bench, Bronkings, the ranger and the camp trees and stones.",
      {"player": [1040, 940], "bagSlots": 40, "inventory": RICH},
      ["fire", "chest", "yardLamp", "garden"], around(32, 29, 4))

probe("pond_and_plot", "The pond's edge, and the house plot with no house yet.",
      {"player": [1480, 1150], "bagSlots": 40, "inventory": RICH}, ["fire", "boat", "deskLamp"], around(47, 35, 3))

probe("plot_no_house", "The house plot and its doorstep before any house.",
      {"player": [784, 1150], "bagSlots": 40, "inventory": RICH}, ["fire", "chest"], around(24, 33, 3))

probe("plot_prefab", "The same tiles with a level 1 house.",
      {"player": [784, 1150], "bagSlots": 40, "inventory": RICH, "home": {"level": 1}}, ["fire", "chest"], around(24, 33, 3))

probe("world_edge", "Near the west edge of the world.",
      {"player": [64, 1000], "bagSlots": 40, "inventory": RICH}, ["fire"], around(2, 31, 2))

probe("sea", "The sea east of WORLD.seaX: only the boat fits on sea water.",
      {"player": [5230, 1616], "bagSlots": 40, "inventory": RICH}, ["boat", "fire"], around(163, 50, 2))

probe("in_cave", "In a cave nothing can be built.",
      {"player": [1200, 1060], "bagSlots": 40, "inventory": RICH, "inCave": True}, ["fire"], [[37, 33], [38, 33]])

probe("room", "In the prefab house: the 8 by 6 build area, indoor-only ids, the bed and chest bodies.",
      {"player": [192, 240], "bagSlots": 40, "inventory": RICH, "home": {"level": 1},
       "interior": {"id": PREFAB, "level": 0},
       "buildings": [room_item("bed", 3, 3), room_item("chest", 8, 3), room_item("ceiling", 5, 5), room_item("wallLamp", 6, 6)]},
      ALL_BUILD, around(6, 5, 5))

probe("materials", "Materials: an empty bag, then a chest in reach with part of the cost.",
      {"player": [1200, 1060], "inventory": {"wood": 2},
       "buildings": [{"type": "chest", "x": 36, "y": 35, "items": {"wood": 3, "stone": 1}}]},
      ["fire", "furnace", "chest", "table", "beacon"], [[39, 33], [37, 31]])

probe("materials_skill", "Craft skill 3 lowers the build costs the reason lists.",
      {"player": [1200, 1060], "inventory": {}, "skills": {"craft": 3}},
      ["fire", "furnace", "boat", "beacon", "ceiling"], [[39, 33]])

with open(os.path.join(HERE, "house_scenarios.json"), "w") as fh:
    json.dump({"about": "GAME-005C scenarios; see make_scenarios.py.", "scenarios": S, "probes": P}, fh, indent=1)
    fh.write("\n")
print(len(S), "scenarios", len(P), "probes")
