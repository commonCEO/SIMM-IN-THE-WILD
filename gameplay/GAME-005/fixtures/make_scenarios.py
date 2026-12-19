"""Writes survival_scenarios.json, the input list both recorders replay.

Run from anywhere: python3 gameplay/GAME-005/fixtures/make_scenarios.py
Positions are browser pixels (32 per tile) on the real 0.6 map: biomes, lava
and the eruption come from src/model.js. Frame numbers count from 0; an input
listed for frame f arrives before frame f is updated. Pad buttons use the
standard mapping the browser reads: 0 A, 1 B, 2 X, 3 Y, 4 LB, 5 RB, 6 LT, 7 RT,
8 View, 9 Menu, 12 to 15 the D-pad. Axes are left x, left y, right x, right y.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CAMP = (992, 960)              # forest, 32 px north of where a defeat puts Simm (992, 992)
CAMP_REST = (937, 934)         # base + (-55, 6), game.js:373
DESERT = (3520, 1600)          # desert, 480 px north of the oasis
OASIS_EDGE = (3584, 2080)      # desert, 64 px from the oasis centre (lake near under 70 px)
LAVA = (4424, 3469)            # a lava line, 200 px east and 115 px north of the crater
BELOW_LAVA = (4424, 3524)      # dark stone 55 px south of that line
CRATER_STONE = (4334, 3584)    # dark stone 110 px east of the crater centre
POOL = (1312, 1344)            # volcano cave lava pool (41, 42), game.js:505
SPAWN_IN_CAVE = (1024, 880)    # dungeonSpawn (32, 29) minus 48 px in y
BOW = ["hand", "axe", "bow"]


def tap(f, code="Space", hold=2):
    return [{"f": f, "do": "keydown", "code": code}, {"f": f + hold, "do": "keyup", "code": code}]


def pad(f, buttons, hold=2):
    return [{"f": f, "do": "pad", "buttons": buttons}, {"f": f + hold, "do": "pad", "buttons": []}]


S = []


def add(id, about, frames, setup, events=(), fps=60, every=6):
    S.append({"id": id, "about": about, "fps": fps, "frames": frames, "every": every,
              "setup": setup, "events": sorted(events, key=lambda e: e["f"])})


# ---------- hunger, starving and eating ----------
add("hunger_drains",
    "Hunger falls 0.045 a second (model.js:82): 50 to 49.55 in 10 s.",
    600, {"player": list(CAMP), "time": 10, "hunger": 50}, every=60)

for fps, every in ((60, 30), (30, 15), (144, 72)):
    add("starve_damage_%dfps" % fps,
        "Hunger 0.2 runs out after 4.4 s; 15 s later the first heart goes and the starving timer starts again.",
        int(fps * 22), {"player": list(CAMP), "time": 10, "hunger": 0.2}, fps=fps, every=every)

add("starve_tick_lost_under_protection",
    "Starving timer 14.9 with 1 s of protection left: the tick at 15 s hits protection, so no heart is lost, but the timer resets and the hungry toast still shows.",
    60, {"player": list(CAMP), "time": 10, "hunger": 0, "starve": 14.9, "invulnerable": 1.0}, every=6)

add("eat_keyboard_order",
    "R eats the first food in 0.6 order: stew before berries. Hunger 40 and 3 of 5 hearts become 100 and 5. The second R 0.25 s later still eats a berry: hunger has fallen to 99.99, so the berry adds 0.01.",
    60, {"player": list(CAMP), "time": 10, "hunger": 40, "health": 3, "inventory": {"berries": 2, "stew": 1}},
    tap(5, "KeyR") + tap(20, "KeyR"))

add("eat_pad_lt",
    "Pad LT (button 6) eats: berries at hunger 90 cap hunger at 100.",
    30, {"player": list(CAMP), "time": 10, "hunger": 90, "inventory": {"berries": 1}},
    pad(5, [6]))

add("eat_without_food",
    "R with no food in the bag: the toast asks for berries or cooking.",
    20, {"player": list(CAMP), "time": 10, "hunger": 30},
    tap(5, "KeyR"))

add("eat_in_menu_and_defeat",
    "R in a menu does nothing and the starving timer waits; R during the defeat overlay does nothing; 0.5 s after the morning R eats a berry at hunger 99.99.",
    260, {"player": list(CAMP), "time": 10, "hunger": 0, "starve": 14.97, "health": 1, "inventory": {"berries": 3}},
    [{"f": 1, "do": "menu", "kind": "bag"}] + tap(2, "KeyR") + [{"f": 6, "do": "close"}] + tap(60, "KeyR") + tap(200, "KeyR"),
    every=10)

add("bag_use_water_and_food",
    "Use in the bag: water at thirst 47.3 and heat 14.9 gives +52.7 and heat 0 shown as 15 before the drink cools it; water again at thirst 100 is used up for +0 because heat is above 0; a third water at 100 and 0 is refused; berries at hunger 99.998 are eaten.",
    40, {"player": list(CAMP), "time": 10, "thirst": 47.3, "heat": 50, "inventory": {"water": 3, "berries": 1}},
    [{"f": 2, "do": "use", "id": "water"}, {"f": 8, "do": "use", "id": "water"}, {"f": 14, "do": "use", "id": "water"},
     {"f": 20, "do": "use", "id": "berries"}, {"f": 30, "do": "close"}], every=2)

# ---------- desert heat and thirst ----------
add("desert_heat_and_thirst",
    "In the desert heat rises 2 a second and thirst falls 0.8 a second. Thirst 10 is gone at 12.5 s; 8 s later the first heart goes.",
    60 * 22, {"player": list(DESERT), "time": 10, "thirst": 10}, every=30)

add("desert_oasis",
    "64 px from the oasis thirst rises 7.2 a second net while heat still rises.",
    60 * 8, {"player": list(OASIS_EDGE), "time": 10, "thirst": 50}, every=30)

add("desert_heat_timer_kept_after_drinking",
    "Thirst 0 and a heat timer of 6: water at 1 s stops the timer at 7.0; thirst runs out again 75 s later and the heart goes 1 s after that instead of 8.",
    60 * 80, {"player": list(DESERT), "time": 10, "thirst": 0, "heatDamage": 6, "inventory": {"water": 1}},
    [{"f": 60, "do": "use", "id": "water"}, {"f": 62, "do": "close"}], every=120)

add("heat_cools_outside_desert",
    "Outside the desert heat falls 3 a second; the heat timer stays at 5.",
    60 * 30, {"player": list(CAMP), "time": 10, "heat": 80, "heatDamage": 5}, every=120)

# ---------- lava and the eruption ----------
add("lava_line_outdoors",
    "Standing on a lava line: a heart and the lava toast at once, then every 2 s of protection, five hearts to the defeat at 8 s, then home.",
    60 * 12, {"player": list(LAVA), "time": 10}, every=30)

add("lava_line_guardian",
    "With Kindel suda (guardian) protection is 3 s and there are 8 hearts.",
    60 * 10, {"player": list(LAVA), "time": 10, "skills": {"guardian": 1}}, every=30)

add("lava_walk_in",
    "Walking north from dark stone: the line is reached after about half a second.",
    90, {"player": list(BELOW_LAVA), "time": 10},
    [{"f": 2, "do": "keydown", "code": "KeyW"}, {"f": 60, "do": "keyup", "code": "KeyW"}], every=3)

add("eruption_near_crater",
    "Dark stone 110 px from the crater from world age 214: the warning (215 s) does no harm; the eruption (225 to 240 s) takes a heart every 2 s; then quiet.",
    60 * 28, {"player": list(CRATER_STONE), "time": 10, "worldAge": 214}, every=60)

add("volcano_cave_pool",
    "A volcano cave pool within 24 px: a heart every 2 s, no toast.",
    60 * 5, {"player": [POOL[0] + 20, POOL[1]], "time": 10, "scene": "volcano"}, every=30)

# ---------- arrows and lava ----------
add("arrow_through_lava_defeat",
    "Volcano cave, 1 heart, 0.6 s of protection: a 20-frame bow shot flies east, Simm is defeated in the pool, the arrow waits through the overlay, then hits a volcano bat after Simm is home. The cloth is filed outdoors under the volcano.",
    360, {"player": [POOL[0] + 20, POOL[1]], "time": 10, "scene": "volcano", "health": 1, "invulnerable": 0.6,
          "tools": BOW, "tool": "bow", "aim": [1, 0], "batPos": [[9, POOL[0] + 170, POOL[1] + 10]]},
    tap(1, hold=20), every=6)

# ---------- the clock and the morning ----------
add("defeat_at_night",
    "Starving at 1 heart at night (day 2, time 330) with zombies: the defeat moves to day 3 time 0, clears zombies, counts no night and gives no XP; world age does not jump.",
    240, {"player": list(CAMP), "day": 2, "time": 330, "worldAge": 690, "hunger": 0, "starve": 14.97, "health": 1,
          "nightsSurvived": 1, "zombies": [{"x": 1250, "y": 960}, {"x": 732, "y": 960}]}, every=10)

add("defeat_by_day",
    "The same defeat in the day (day 1, time 100): day 2, time 0. The rest of day 1 and its night are skipped.",
    240, {"player": list(CAMP), "day": 1, "time": 100, "worldAge": 100, "hunger": 0, "starve": 14.97, "health": 1}, every=10)

add("dawn_natural",
    "Dawn at 360 s: day 2, a night counted and 20 XP.",
    20, {"player": list(CAMP), "time": 359.95, "nightsSurvived": 0}, every=1)

add("rest_at_camp_by_day",
    "E at the camp rest spot at time 50: world age jumps 310 s to the next morning, day 2, a night counted with no XP, hearts full, hunger 10 to 25, thirst 20 to 50, the good morning toast and a save.",
    30, {"player": list(CAMP_REST), "time": 50, "worldAge": 50, "hunger": 10, "thirst": 20, "health": 2},
    tap(5, "KeyE"), every=5)

add("rest_at_camp_at_night",
    "E at the rest spot at time 320 with zombies near: they vanish, world age jumps 40 s, a night counted, no 20 XP.",
    30, {"player": list(CAMP_REST), "time": 320, "worldAge": 320,
          "zombies": [{"x": 1197, "y": 934}, {"x": 677, "y": 934}]},
    tap(5, "KeyE"), every=5)

add("rest_pad_a",
    "Pad A at the rest spot does the same.",
    20, {"player": list(CAMP_REST), "time": 200, "worldAge": 200},
    pad(5, [0]), every=5)

add("rest_out_of_reach",
    "36 px from the rest spot E does not rest.",
    20, {"player": [CAMP_REST[0] + 36, CAMP_REST[1]], "time": 200, "worldAge": 200},
    tap(5, "KeyE"), every=5)

add("rest_in_bed",
    "In the house the bed calls the same rest.",
    30, {"player": list(CAMP), "time": 120, "worldAge": 120, "hunger": 60, "thirst": 70, "health": 4},
    [{"f": 2, "do": "enter_house"}, {"f": 10, "do": "rest"}], every=5)

# ---------- the house order ----------
add("house_ready_after_defeat",
    "A house ordered on day 1 for day 2: the defeat moves to day 2 and the house is finished on the first frame after the overlay.",
    240, {"player": list(CAMP), "time": 100, "worldAge": 100, "hunger": 0, "starve": 14.97, "health": 1,
          "order": {"level": 1, "readyDay": 2}}, every=10)

add("house_ready_after_rest",
    "Resting into the ready day: the house toast replaces the good morning toast.",
    20, {"player": list(CAMP_REST), "time": 100, "worldAge": 100, "order": {"level": 1, "readyDay": 2}},
    tap(5, "KeyE"), every=5)

add("house_three_rests",
    "A three-day order made on day 1: three rests in a row on day 1 finish it within a second and count three nights.",
    60, {"player": list(CAMP_REST), "time": 30, "worldAge": 30, "order": {"level": 1, "readyDay": 4}},
    tap(5, "KeyE") + tap(15, "KeyE") + tap(25, "KeyE"), every=5)

add("eruption_through_defeat",
    "Starving defeat at world age 220: the overlay stops the clock, so the eruption starts 5 s of play after control returns, as if nothing happened.",
    60 * 12, {"player": list(CAMP), "time": 220, "worldAge": 220, "hunger": 0, "starve": 14.97, "health": 1}, every=30)

# ---------- an interrupted checkpoint ----------
add("one_heart_starving_no_reload",
    "1 heart, just bitten (2 s protection), starving timer 13.5: the next tick at 1.5 s hits protection and does nothing.",
    180, {"player": list(CAMP), "time": 10, "health": 1, "invulnerable": 2.0, "hunger": 0, "starve": 13.5}, every=10)

add("one_heart_starving_reload",
    "The same, saved and reloaded at once: protection is not saved, the starving timer is, so the tick at 1.5 s ends in a defeat.",
    300, {"player": list(CAMP), "time": 10, "health": 1, "invulnerable": 2.0, "hunger": 0, "starve": 13.5},
    [{"f": 1, "do": "save"}, {"f": 2, "do": "reload"}], every=10)

add("reload_during_overlay_after_blur",
    "Defeat in a volcano pool; focus is lost 0.5 s into the overlay (the blur saves 0 hearts in the cave), then the page is reloaded. The load starts the defeat again on the first frame and Simm wakes at the camp one day later, not two.",
    400, {"player": [POOL[0] + 20, POOL[1]], "time": 10, "worldAge": 10, "scene": "volcano", "health": 1},
    [{"f": 31, "do": "blur"}, {"f": 40, "do": "reload"}], every=10)

add("reload_during_overlay_without_blur",
    "The same without the blur: the last save is the cave entry state written by the test at frame 0 (1 heart at the pool), so the load puts Simm back in the pool with no protection and the defeat comes on the first frame.",
    400, {"player": [POOL[0] + 20, POOL[1]], "time": 10, "worldAge": 10, "scene": "volcano", "health": 1},
    [{"f": 0, "do": "save"}, {"f": 40, "do": "reload"}], every=10)

add("reload_after_restore",
    "Reload 1.5 s into the overlay, after the restore saved: Simm is at the camp with full hearts and the 3 s of protection are gone.",
    200, {"player": list(CAMP), "time": 10, "worldAge": 10, "hunger": 0, "starve": 14.97, "health": 1},
    [{"f": 92, "do": "reload"}], every=10)

# ---------- earlier bat rewards ----------
add("bat_kill_defeat_return_reload",
    "Forest cave, 1 heart: a swing kills the near bat 0 (8 XP, cloth on the cave floor); bat 1 bites and Simm is defeated; back in the cave bat 0 is still dead; after a reload every bat is back.",
    420, {"player": [740, 900], "time": 10, "scene": "cave", "health": 1, "aim": [-1, 0],
          "batPos": [[0, 700, 900], [1, 800, 900]]},
    tap(2) + [{"f": 300, "do": "enter_cave"}, {"f": 330, "do": "save"}, {"f": 340, "do": "reload"}],
    every=10)

# ---------- Nups through a defeat ----------
add("nups_waiting_in_volcano_lava_defeat",
    "Nups waits in the volcano cave; Simm is defeated in a pool. Nups stays in the cave where it was.",
    240, {"player": [POOL[0] + 20, POOL[1]], "time": 10, "scene": "volcano", "health": 1,
          "alien": {"x": 1200, "y": 1300, "following": False}}, every=10)

add("nups_following_in_volcano_lava_defeat",
    "Nups follows in the volcano cave; after the defeat it is outdoors 35 px right and 20 px below Simm at the camp.",
    240, {"player": [POOL[0] + 20, POOL[1]], "time": 10, "scene": "volcano", "health": 1,
          "alien": {"x": 1290, "y": 1344, "following": True}}, every=10)

# ---------- what the defeat keeps ----------
add("defeat_keeps_heat_timers",
    "In the desert at 1 heart with heat 60, thirst 0, heat timer 5 and starving timer 14.97: the starving tick ends it. After the morning hunger and thirst are 100, heat is kept and cools 3 a second at the camp, and the heat timer stays.",
    60 * 6, {"player": list(DESERT), "time": 10, "health": 1, "hunger": 0, "starve": 14.97, "heat": 60, "thirst": 0,
             "heatDamage": 5}, every=30)

doc = {"about": "GAME-005 survival and recovery scenarios. Written by fixtures/make_scenarios.py; replayed by fixtures/browser_survival.mjs and tests/run_tests.gd.",
       "scenarios": S}
with open(os.path.join(HERE, "survival_scenarios.json"), "w") as f:
    json.dump(doc, f, indent=1)
    f.write("\n")
print(len(S), "scenarios", sum(s["frames"] for s in S), "frames")
