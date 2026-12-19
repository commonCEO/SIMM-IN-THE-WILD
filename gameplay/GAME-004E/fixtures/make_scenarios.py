"""Writes nups_scenarios.json, the GAME-004E Nups scenarios.

Each scenario is a start state plus timed inputs. fixtures/browser_nups.mjs runs
them through the browser 0.6 code and records what happened; the Godot tests
replay them with nups_rules.gd and compare.

Run from the repository root:
    python3 gameplay/GAME-004E/fixtures/make_scenarios.py

Places used below (browser 0.6 numbers, game.js:27 and model.js:1, :245):
    meteor greeting point (1470, 894): meteor (1440, 864) + (30, 30)
    camp base (992, 928); Simm's morning spot (992, 992)
    forest cave mouth (2080, 928); its exit point (2080, 976)
    volcano mouth (4224, 3584); its exit point (4224, 3632)
    cave entry point (1024, 880): dungeonSpawn (1024, 928) - (0, 48)
Stand-in terrain (fixtures/arena.gd and ARENA in browser_nups.mjs):
    pond x 1504 to 1696, y 1088 to 1280; sea strip x 2560 to 2880, y 640 to 1600;
    cave room x 64 to 2240, y 64 to 1600 with a pillar x 1152 to 1216, y 768 to 832.
Real targets near camp (model.npcData, game.js:368-374): Bronkings (1120, 960) and
Leina (928, 864), talk range 44; workbench (1027, 928), range 46; camp rest
(937, 934), range 35. A drop is in reach below 40 px, a resource below 45.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'nups_scenarios.json')

GREET = (1470, 894)
MORNING = (992, 992)
CAVE_EXIT = (2080, 976)
CAVE_ENTRY = (1024, 880)


def key(f, code, repeat=False):
    e = {'f': f, 'do': 'keydown', 'code': code}
    if repeat:
        e['repeat'] = True
    return e


def up(f, code):
    return {'f': f, 'do': 'keyup', 'code': code}


def hold(code, f0, f1):
    return [key(f0, code), up(f1, code)]


def tap(code, f):
    return hold(code, f, f + 2)


def pad(f, buttons=(), axes=(0, 0, 0, 0)):
    return {'f': f, 'do': 'pad', 'buttons': list(buttons), 'axes': list(axes)}


def ev(f, what, **kw):
    e = {'f': f, 'do': what}
    e.update(kw)
    return e


def sc(id, about, frames, setup, events=(), fps=60, every=6):
    base = {'player': list(MORNING), 'aim': [1, 0], 'time': 100}
    base.update(setup)
    return {'id': id, 'about': about, 'fps': fps, 'frames': frames, 'every': every, 'setup': base,
            'events': sorted(events, key=lambda e: e['f'])}


def following(x, y, scene=None):
    a = {'x': x, 'y': y, 'following': True}
    if scene:
        a['scene'] = scene
    return a


def waiting(x, y, scene=None):
    a = {'x': x, 'y': y, 'following': False}
    if scene:
        a['scene'] = scene
    return a


# Nest at tile (34, 31): its centre is (1104, 1008).
NEST = [34, 31]
NEST_C = (1104, 1008)
NEAR_NEST = waiting(1100, 900)  # 108.07 px from the nest centre
FULL_BAG = {'wood': 400}         # 20 stacks of 20: every slot of a 20-slot bag

S = []

# ---------- meteor ----------
S.append(sc('meteor_after_55s', 'The meteor lands on the first frame after time 55 on day 1, then falls for 1.5 s.',
            150, {'time': 54.5, 'meteorArrived': False}, every=10))
S.append(sc('meteor_day_two', 'On day 2 the meteor lands on the first frame whatever the time.',
            100, {'time': 0, 'day': 2, 'meteorArrived': False}, every=10))
S.append(sc('meteor_after_defeat_morning', 'A defeat at time 10 on day 1 turns the day to 2; the meteor lands on the first frame after the defeat ends.',
            240, {'time': 10, 'meteorArrived': False}, [ev(5, 'hurt')], every=10))

# ---------- greeting ----------
S.append(sc('greet_in_range', 'E 50 px from the greeting point: friend, following, 6 star metal, 35 XP, the B / T toast.',
            30, {'player': [GREET[0] - 50, GREET[1]], 'friend': False}, tap('KeyE', 5)))
S.append(sc('greet_at_54_99', 'E 54.99 px from the greeting point still greets.',
            12, {'player': [GREET[0] - 54.99, GREET[1]], 'friend': False}, tap('KeyE', 3)))
S.append(sc('greet_at_55', 'E exactly 55 px from the greeting point jumps instead.',
            12, {'player': [GREET[0] - 55, GREET[1]], 'friend': False}, tap('KeyE', 3)))
S.append(sc('greet_full_bag', 'Greeting with a full bag: friend and XP, the star metal drops at Simm, no B / T toast.',
            30, {'player': [GREET[0] - 40, GREET[1]], 'friend': False, 'inventory': FULL_BAG}, tap('KeyE', 5)))
S.append(sc('greet_pad_a', 'Pad A greets the same way as E.',
            20, {'player': [GREET[0] - 30, GREET[1] + 10], 'friend': False}, [pad(5, [0]), pad(8)]))
S.append(sc('greet_before_meteor', 'Before the meteor lands there is nobody to greet: E jumps.',
            12, {'player': [GREET[0] - 20, GREET[1]], 'friend': False, 'meteorArrived': False, 'time': 10}, tap('KeyE', 3)))
S.append(sc('greet_in_cave', 'In a cave the greeting is never offered, even at the same coordinates.',
            12, {'player': [GREET[0] - 20, GREET[1]], 'friend': False, 'scene': 'cave'}, tap('KeyE', 3)))
S.append(sc('greet_in_menu', 'E with a menu open does nothing.',
            12, {'player': [GREET[0] - 20, GREET[1]], 'friend': False}, [ev(2, 'menu', kind='pause')] + tap('KeyE', 4)))
S.append(sc('greet_then_walk', 'Greet, then walk right for 2 s and stop: Nups follows from the greeting point.',
            240, {'player': [GREET[0] - 50, GREET[1]], 'friend': False}, tap('KeyE', 5) + hold('ArrowRight', 20, 140)))

# ---------- following ----------
WALK = hold('ArrowRight', 10, 130) + hold('ArrowDown', 130, 190)
S.append(sc('follow_walk_60fps', 'Walk right 2 s, then down 1 s, then stand: Nups trails 28 px behind the aim at 105 px/s.',
            300, {'alien': following(MORNING[0] + 35, MORNING[1] + 20)}, WALK))
S.append(sc('follow_walk_30fps', 'The same walk at 30 fps.', 150, {'alien': following(MORNING[0] + 35, MORNING[1] + 20)},
            hold('ArrowRight', 5, 65) + hold('ArrowDown', 65, 95), fps=30, every=3))
S.append(sc('follow_walk_144fps', 'The same walk at 144 fps.', 720, {'alien': following(MORNING[0] + 35, MORNING[1] + 20)},
            hold('ArrowRight', 24, 312) + hold('ArrowDown', 312, 456), fps=144, every=12))
S.append(sc('follow_speed_effect', 'With the speed potion Simm walks at 157.5 px/s, Nups still at 105: the gap grows, then closes.',
            420, {'alien': following(MORNING[0] - 28, MORNING[1]), 'effects': {'speed': 20}}, hold('ArrowRight', 10, 190), every=10))
S.append(sc('follow_stop_at_10', 'Exactly 10 px from the follow point Nups does not move.',
            20, {'alien': following(MORNING[0] - 38, MORNING[1])}, every=2))
S.append(sc('follow_stop_at_10_1', '10.1 px from the follow point Nups steps once, to 8.35 px, and stops.',
            20, {'alien': following(MORNING[0] - 38.1, MORNING[1])}, every=2))
S.append(sc('follow_stuck_at_pond', 'A following Nups behind the pond walks into the water edge and stays there; the first T makes it wait 230 px away, the second T is too far.',
            200, {'player': [1600, 1050], 'aim': [0, 1], 'alien': following(1600, 1300)}, tap('KeyT', 90) + tap('KeyT', 120), every=10))
S.append(sc('follow_slides_round_pond', 'The same start; Simm walks right and Nups slides along the pond edge until it clears the corner.',
            400, {'player': [1600, 1050], 'aim': [0, 1], 'alien': following(1600, 1300)}, hold('ArrowRight', 30, 200), every=10))
S.append(sc('follow_aim_orbit_pad', 'Standing still, the right stick turns the aim and Nups walks round Simm to stay behind it.',
            240, {'alien': following(MORNING[0] - 28, MORNING[1])},
            [pad(10, axes=(0, 0, -1, 0)), pad(70, axes=(0, 0, 0, 1)), pad(130, axes=(0, 0, 0.6, -0.6)), pad(190)], every=6))
S.append(sc('follow_cave_pillar', 'In the cave a following Nups is stopped by the pillar, then slides down its face when Simm walks down.',
            300, {'scene': 'cave', 'player': [1100, 800], 'alien': following(1260, 800, 'cave')}, hold('ArrowDown', 60, 120), every=10))

# ---------- boat and house ----------
S.append(sc('boat_strands_nups', 'In a boat the following Nups may only step on sea water, so it stands on the shore. T waits, T from afar fails, T near follows, landing frees it.',
            450, {'player': [2530, 1000], 'alien': following(2502, 1000)},
            [ev(10, 'board', x=2600, y=1000)] + hold('ArrowRight', 20, 140) + tap('KeyT', 150) + tap('KeyT', 170)
            + hold('ArrowLeft', 180, 330) + tap('KeyT', 335) + [ev(350, 'land', x=2530, y=1000)], every=10))
S.append(sc('house_freezes_follow', 'In a house Nups neither moves nor works; after Simm leaves it walks on from where it was.',
            260, {'player': [1032, 1018], 'alien': following(1300, 1100)},
            [ev(30, 'enter_house'), ev(120, 'leave_house')], every=10))
S.append(sc('house_command_in_room', 'T works inside the house: the first T makes Nups wait outside, the second is too far.',
            120, {'player': [1032, 1018], 'alien': following(1060, 1030)},
            [ev(10, 'enter_house')] + tap('KeyT', 40) + tap('KeyT', 70) + [ev(100, 'leave_house')], every=10))

# ---------- commands ----------
S.append(sc('command_not_friend', 'Before the greeting T and pad B only say to find Nups first.',
            20, {'friend': False}, tap('KeyT', 3) + [pad(8, [1]), pad(10)], every=2))
S.append(sc('command_call_94_99', 'Nups waiting 94.99 px away comes along on T; a second T makes it wait again.',
            60, {'alien': waiting(MORNING[0] + 94.99, MORNING[1])}, tap('KeyT', 5) + tap('KeyT', 30), every=5))
S.append(sc('command_call_at_95', 'Nups waiting exactly 95 px away is too far.',
            12, {'alien': waiting(MORNING[0] + 95, MORNING[1])}, tap('KeyT', 3), every=2))
S.append(sc('command_other_scene', 'Nups waiting outside at the same coordinates as Simm in a cave is in another scene.',
            12, {'scene': 'cave', 'alien': waiting(MORNING[0], MORNING[1], 'outside')}, tap('KeyT', 3), every=2))
S.append(sc('command_guards', 'T is ignored as a key repeat, in a menu and during the defeat; after the morning it works.',
            240, {'alien': following(MORNING[0] - 28, MORNING[1])},
            [key(5, 'KeyT', repeat=True), up(6, 'KeyT'), ev(10, 'menu', kind='pause')] + tap('KeyT', 15)
            + [ev(20, 'close'), ev(25, 'hurt')] + tap('KeyT', 40) + tap('KeyT', 200), every=10))
S.append(sc('pad_b_build_then_command', 'Pad B first leaves build mode; the next B commands Nups. T in build mode commands at once and keeps build mode.',
            60, {'alien': following(MORNING[0] - 28, MORNING[1])},
            [ev(5, 'build'), pad(10, [1]), pad(12), pad(20, [1]), pad(22), ev(30, 'build')] + tap('KeyT', 35), every=5))
S.append(sc('pad_b_closes_menu', 'Pad B in a menu closes it and does not command Nups; the next B does.',
            30, {'alien': following(MORNING[0] - 28, MORNING[1])},
            [ev(5, 'menu', kind='pause'), pad(10, [1]), pad(12), pad(20, [1]), pad(22)], every=5))
S.append(sc('pad_b_held', 'Holding pad B for a second commands Nups once.',
            80, {'alien': following(MORNING[0] - 28, MORNING[1])}, [pad(5, [1]), pad(65)], every=10))

# ---------- scenes ----------
S.append(sc('cave_following_in_out', 'A following Nups goes into the cave at Simm + (35, 20) and comes out the same way.',
            160, {'player': list(CAVE_EXIT), 'alien': following(CAVE_EXIT[0] + 35, CAVE_EXIT[1] + 20)},
            [ev(10, 'enter_cave', kind='forest')] + hold('ArrowLeft', 20, 80) + [ev(100, 'exit_cave')], every=10))
S.append(sc('cave_waiting_outside', 'A waiting Nups stays outside; T in the cave is too far; after leaving, T near calls it.',
            90, {'player': list(CAVE_EXIT), 'alien': waiting(2150, 1000)},
            [ev(10, 'enter_cave', kind='forest')] + tap('KeyT', 20) + [ev(40, 'exit_cave')] + tap('KeyT', 50), every=5))
S.append(sc('cave_volcano_confusion', 'Nups left waiting in the forest cave answers T in the volcano cave, because only inCave is saved.',
            90, {'scene': 'cave', 'player': list(CAVE_ENTRY), 'alien': waiting(1060, 900, 'cave')},
            [ev(10, 'exit_cave'), ev(20, 'enter_cave', kind='volcano')] + tap('KeyT', 30) + [ev(60, 'exit_cave')], every=5))
S.append(sc('defeat_following_in_cave', 'A defeat in the cave brings a following Nups out to the camp beside Simm.',
            200, {'scene': 'cave', 'player': list(CAVE_ENTRY), 'alien': following(CAVE_ENTRY[0] + 35, CAVE_ENTRY[1] + 20, 'cave')},
            [ev(10, 'hurt')], every=10))
S.append(sc('defeat_waiting_in_cave', 'A waiting Nups stays in the cave after the defeat; T at the camp is too far.',
            230, {'scene': 'cave', 'player': list(CAVE_ENTRY), 'alien': waiting(CAVE_ENTRY[0] + 35, CAVE_ENTRY[1] + 20, 'cave')},
            [ev(10, 'hurt')] + tap('KeyT', 200), every=10))

# ---------- nest work ----------
S.append(sc('nest_star0_60fps', 'Star rank 0: a waiting Nups 108 px from a nest brings 2 berries every 35 s.',
            2200, {'alien': NEAR_NEST, 'nests': [NEST]}, every=120))
S.append(sc('nest_star1_144fps', 'Star rank 1 at 144 fps: one batch every 35 / 1.5 s.',
            3400, {'alien': NEAR_NEST, 'nests': [NEST], 'skills': {'star': 1}}, fps=144, every=240))
S.append(sc('nest_star2_20fps', 'Star rank 2 at 20 fps: one batch every 17.5 s.',
            720, {'alien': NEAR_NEST, 'nests': [NEST], 'skills': {'star': 2}}, fps=20, every=40))
S.append(sc('nest_star3_helper_30fps', 'Star rank 3 with Usin abiline at 30 fps: 4 berries every 14 s.',
            870, {'alien': NEAR_NEST, 'nests': [NEST], 'skills': {'star': 3, 'helper': 1}}, fps=30, every=60))
S.append(sc('nest_edge_120', 'Exactly 120 px from the nest centre Nups does not work.',
            30, {'alien': waiting(NEST_C[0] + 120, NEST_C[1]), 'nests': [NEST]}, every=5))
S.append(sc('nest_edge_119_99', '119.99 px from the nest centre Nups works.',
            30, {'alien': waiting(NEST_C[0] + 119.99, NEST_C[1]), 'nests': [NEST]}, every=5))
S.append(sc('nest_following_no_work', 'A following Nups next to the nest does not work.',
            60, {'player': [NEST_C[0] + 28, NEST_C[1]], 'alien': following(NEST_C[0], NEST_C[1]), 'nests': [NEST]}, every=10))
S.append(sc('nest_waiting_in_cave_no_work', 'A Nups waiting in the cave at nest coordinates does not work.',
            60, {'scene': 'cave', 'alien': waiting(NEST_C[0], NEST_C[1], 'cave'), 'nests': [NEST]}, every=10))
S.append(sc('nest_full_bag_simm_in_cave', 'Full bag, Simm in the cave: the berries drop at Nups outside but are filed under the cave.',
            860, {'scene': 'cave', 'alien': waiting(1100, 900, 'outside'), 'nests': [NEST], 'skills': {'star': 3},
                  'inventory': FULL_BAG}, every=60))
S.append(sc('nest_pauses', 'Work stops in a menu, in the house and during the defeat, and goes on after each.',
            1400, {'alien': NEAR_NEST, 'nests': [NEST], 'skills': {'star': 3}, 'player': [1032, 1018]},
            [ev(60, 'menu', kind='pause'), ev(180, 'close'), ev(240, 'enter_house'), ev(360, 'leave_house'), ev(420, 'hurt')],
            every=60))
S.append(sc('nest_save_reload', 'Work progress is saved and goes on after a reload.',
            900, {'alien': NEAR_NEST, 'nests': [NEST], 'skills': {'star': 3}},
            [ev(300, 'save'), ev(300, 'reload')], every=60))

# ---------- load ----------
S.append(sc('load_missing_following', 'An old save without alienFollowing loads as following: a far waiting Nups starts walking to Simm.',
            200, {'alien': waiting(1300, 992)}, [ev(10, 'forget_following'), ev(10, 'save'), ev(10, 'reload')], every=10))
S.append(sc('load_missing_alien', 'A friend without a Nups record gets one at Simm + (35, 25) on load.',
            60, {'alien': waiting(1300, 992)}, [ev(10, 'forget_alien'), ev(10, 'save'), ev(10, 'reload')], every=5))
S.append(sc('load_missing_alien_in_cave', 'The same in the cave: the new Nups takes Simm\'s inCave.',
            30, {'scene': 'cave', 'player': list(CAVE_ENTRY), 'alien': waiting(1300, 992, 'cave')},
            [ev(10, 'forget_alien'), ev(10, 'save'), ev(10, 'reload')], every=5))
S.append(sc('load_waiting_in_cave', 'A Nups waiting in the cave while Simm is outside stays there after a reload.',
            40, {'alien': waiting(1027, 1012, 'cave')}, [ev(10, 'save'), ev(10, 'reload')] + tap('KeyT', 20), every=5))

# ---------- Codex's cases (review 90eeba8): targets in reach, menus, a full bag, defeat ----------
BRONKINGS_SPOT = (1120, 990)  # 30 px below Bronkings
S.append(sc('command_beside_npc_and_tree', 'Beside Bronkings and a tree, T and pad B command Nups as usual; E talks to Bronkings (the tree scores 8 worse); T in the NPC menu does nothing.',
            100, {'player': list(BRONKINGS_SPOT), 'alien': following(BRONKINGS_SPOT[0] - 28, BRONKINGS_SPOT[1]),
                  'resources': [['wood', BRONKINGS_SPOT[0] + 30, BRONKINGS_SPOT[1]]]},
            tap('KeyT', 10) + [pad(20, [1]), pad(22)] + tap('KeyE', 40) + tap('KeyT', 50) + tap('Escape', 60)
            + tap('KeyT', 70) + tap('KeyT', 80), every=5))
S.append(sc('command_during_collect_cooldown', 'With the axe and only a tree in reach, E chops and starts the 0.28 s cooldown; T still commands Nups at once, E in the cooldown does nothing.',
            90, {'tool': 1, 'alien': following(MORNING[0] - 28, MORNING[1]), 'resources': [['wood', MORNING[0] + 30, MORNING[1]]]},
            tap('KeyE', 10) + tap('KeyT', 12) + tap('KeyE', 14) + tap('KeyT', 16) + tap('KeyE', 40)
            + [pad(50, [0]), pad(52), pad(60, [0]), pad(62), pad(70, [1]), pad(72)], every=5))
S.append(sc('greet_loses_to_drop', 'A drop 10 px away beats the greeting 40 px away: the first E picks the drop up, the second E greets.',
            30, {'player': [GREET[0] - 40, GREET[1]],
                 'drops': [{'id': 'wood', 'amount': 1, 'x': GREET[0] - 30, 'y': GREET[1], 'inCave': False, 'caveKind': 'forest',
                            'room': None, 'level': 0, 'expires': 99999}]},
            tap('KeyE', 10) + tap('KeyE', 20), every=5))
S.append(sc('follow_npc_menu_mid_walk', 'Walking right past Bronkings with Nups following, E opens the NPC menu: the held D is dropped, Simm and Nups stop; after Esc Simm stands although D is still down, and Nups, 8.75 px from its spot, stays put.',
            260, {'player': [1050, 990], 'alien': following(1022, 990)},
            [key(0, 'KeyD'), up(150, 'KeyD')] + tap('KeyE', 30) + tap('Escape', 60) + hold('KeyD', 170, 230), every=10))
S.append(sc('follow_pause_menu_mid_walk', 'Walking right with Nups following, Esc opens the pause menu: both freeze, T does nothing, and after Esc Simm stands although D is still down, until D is pressed again.',
            260, {'alien': following(MORNING[0] - 28, MORNING[1])},
            [key(0, 'KeyD'), up(150, 'KeyD')] + tap('Escape', 40) + tap('KeyT', 50) + tap('Escape', 80) + hold('KeyD', 170, 230),
            every=10))
S.append(sc('nest_full_bag_outdoors_pickup', 'Full bag, Simm outside: the berries drop at Nups with the bag-full toast and no Nups toast; E on the drop says the bag is full; after one slot is freed E picks it up; the next batch goes into the bag with the Nups toast.',
            600, {'player': [1080, 900], 'alien': NEAR_NEST, 'nests': [NEST], 'skills': {'star': 3}, 'inventory': FULL_BAG},
            tap('KeyE', 290) + [ev(295, 'take', items={'wood': 380})] + tap('KeyE', 300), fps=20, every=40))
S.append(sc('defeat_then_back_into_cave', 'A waiting Nups stays in the cave through the defeat; at camp T is too far; back in the cave T calls it; leaving brings it out at the cave mouth.',
            270, {'scene': 'cave', 'player': list(CAVE_ENTRY), 'alien': waiting(CAVE_ENTRY[0] + 35, CAVE_ENTRY[1] + 20, 'cave')},
            [ev(10, 'hurt')] + tap('KeyT', 190) + [ev(200, 'enter_cave')] + tap('KeyT', 210) + [ev(240, 'exit_cave')], every=10))
S.append(sc('defeat_then_walk_back', 'A waiting Nups stays where it was through the defeat; from the camp T is too far; Simm walks back past Bronkings and T calls it.',
            420, {'player': [1300, 992], 'alien': waiting(1330, 992)},
            [ev(10, 'hurt')] + tap('KeyT', 190) + hold('KeyD', 200, 380) + tap('KeyT', 390), every=10))

ids = [s['id'] for s in S]
assert len(ids) == len(set(ids)), 'duplicate scenario id'
doc = {'about': 'GAME-004E Nups scenarios. Written by fixtures/make_scenarios.py; recorded by fixtures/browser_nups.mjs.',
       'scenarios': S}
with open(OUT, 'w', encoding='ascii') as f:
    json.dump(doc, f, indent=1, ensure_ascii=True)
    f.write('\n')
print(len(S), 'scenarios,', sum(s['frames'] for s in S), 'frames')
