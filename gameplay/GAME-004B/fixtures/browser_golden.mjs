// GAME-004B golden generator.
//
// Runs the browser 0.6 targeting code itself (chooseTarget, getTarget, interact,
// extraInteract, beginAction, endAction, attack, collect and the HUD prompt line,
// copied at run time from src/game.js) on the cases below and writes what it
// answered to browser_golden.json next to this file. The Godot tests replay the
// same cases against target_policy.gd and compare every answer.
//
// Read-only on src/. No packages, no network. Run here with Node 22; from anywhere:
//   node gameplay/GAME-004B/fixtures/browser_golden.mjs
//
// What is real and what is a stand-in:
// - Real: the functions named above, tr() and localizedData() from src/i18n.js,
//   names, tools, forageDefs, prefabHouse and bowStats from src/model.js.
// - Stand-ins: the world (positions, levels, items) comes from each case; effects
//   that only open menus, play sounds, show toasts or save are recorded instead of run.
//   Resources get 999 hit points so a press never depletes them; a case depletes
//   them with an explicit step. addItem answers "backpack full" so a drop stays in
//   the list until a case removes it. shorePoint() answers the case's rod_shore flag.
// After every step the generator compares the browser state with the case state
// and stops with an error if a press changed something the case did not mirror.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const loadModule = async f => import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(srcPath(f), 'utf8')).toString('base64'));
const i18n = await loadModule('i18n.js');
const model = await loadModule('model.js');
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');

// ---------- copy functions out of src/game.js ----------
function extractFunction(name) {
	const start = gameText.indexOf('\nfunction ' + name + '(');
	if (start < 0) throw new Error('function not found: ' + name);
	let i = gameText.indexOf('{', start), depth = 0;
	for (; i < gameText.length; i++) {
		const ch = gameText[i];
		if (ch === '{') depth++;
		else if (ch === '}') { depth--; if (depth === 0) break; }
	}
	const text = gameText.slice(start + 1, i + 1);
	const line = gameText.slice(0, start + 1).split('\n').length;
	return {text, line};
}
function extractHudPrompt() {
	const lines = gameText.split('\n');
	const i = lines.findIndex(l => l.trimStart().startsWith('currentTarget=getTarget();'));
	if (i < 0) throw new Error('HUD prompt line not found');
	const first = lines[i], at = first.indexOf('let prompt=');
	const second = lines[i + 1].trim();
	if (at < 0 || !first.endsWith(';') || !second.startsWith('if(!buildType&&!currentTarget&&cliffHintUntil>elapsed)prompt=')) throw new Error('HUD prompt lines changed');
	return {text: first.slice(at) + '\n' + second, line: i + 1};
}
const COPIED = ['chooseTarget', 'getTarget', 'interact', 'extraInteract', 'beginAction', 'endAction', 'attack', 'collect', 'isOutside', 'ensureDungeonChests'];
const copied = Object.fromEntries(COPIED.map(n => [n, extractFunction(n)]));
const hud = extractHudPrompt();
const compile = (scope, text) => new Function('scope', 'with(scope){return (' + text + ');}')(scope);
const compileHud = scope => new Function('scope', 'with(scope){return function hudPrompt(){currentTarget=getTarget();' + hud.text + '\nreturn prompt;};}')(scope);

// ---------- the cases ----------
const FAR = -20000;
const SINGLETON_ID = {crystal: 'crystal', exit: 'cave_exit', volcano: 'volcano', campRest: 'camp_rest', bench: 'bench', cave: 'cave_entrance', alien: 'nups', prefab: 'home_door', whale: 'whale', boatExit: 'boat_exit', rainbow: 'rainbow'};
const UI = {started: true, paused: false, death: false, cooldown: 0, build: false, pad: false, fishing: false, charge_time: -1, rod_shore: false, cliff_hint: false};
const world = w => ({place: 'outside', cave_kind: 'forest', boat: false, tool: 'axe', owned_tools: ['axe', 'pickaxe'], world_age: 100,
	player: [640, 640], aim: [1, 0], levels: [], sources: [], walls: [], creatures: [], ui: {...UI}, ...w, ui: {...UI, ...(w.ui || {})}});
const P = (extra = {}) => ({op: 'prompt', ...extra});
const press = (button, then) => then ? {op: 'press', button, then} : {op: 'press', button};
const set = fields => ({op: 'set', ...fields});
const upd = (id, fields) => ({op: 'update', id, fields});
const add = source => ({op: 'add', source});
const del = id => ({op: 'remove', id});
const W = fields => ({op: 'world', fields});

const cases = [];
const C = (id, title, w, steps) => cases.push({id, title, world: world(w), steps});

C('aim_and_distance', 'Aim can beat distance; the lock holds a target that is within 2 of the best',
	{sources: [
		{kind: 'resource', id: 'bush_up', type: 'berries', x: 640, y: 610},
		{kind: 'resource', id: 'bush_ahead', type: 'berries', x: 673, y: 640}]},
	[P(), set({aim: [0, -1]}), P(), set({aim: [-1, 0]}), P(), set({aim: [0, 1]}), P(), press('E'), set({ui: {cooldown: 0}}), press('A')]);

C('same_level', 'Outside, a target on another level does not count, even in range',
	{tool: 'axe', levels: [{x0: 600, y0: 560, x1: 760, y1: 620, level: 1}], sources: [
		{kind: 'resource', id: 'bush_high', type: 'berries', x: 670, y: 610},
		{kind: 'resource', id: 'tree_low', type: 'wood', x: 640, y: 676}]},
	[P(), upd('tree_low', {alive: false}), P(), upd('tree_low', {removed: true}), P(), press('E'), set({player: [670, 590]}), P(), press('A')]);

C('cave_ignores_levels', 'In a cave the level check is skipped',
	{place: 'cave', tool: 'pickaxe', levels: [{x0: 600, y0: 560, x1: 760, y1: 620, level: 1}], sources: [
		{kind: 'resource', id: 'ore_high', type: 'ironOre', x: 670, y: 610, in_cave: true, cave_kind: 'forest'}]},
	[P(), press('E')]);

C('scene_filter_outside', 'Outside: drops in a room or in a cave and cave resources do not count',
	{sources: [
		{kind: 'drop', id: 'drop_room', item: 'wood', amount: 2, x: 640, y: 650, room: 'house_1'},
		{kind: 'drop', id: 'drop_cave', item: 'stone', amount: 1, x: 630, y: 640, in_cave: true, cave_kind: 'forest'},
		{kind: 'resource', id: 'ore_cave', type: 'ironOre', x: 640, y: 630, in_cave: true, cave_kind: 'forest'},
		{kind: 'drop', id: 'drop_here', item: 'wood', amount: 3, x: 650, y: 640}]},
	[P(), del('drop_here'), P()]);

C('scene_filter_cave', 'In a cave: only this cave kind counts, and outside things never do',
	{place: 'cave', cave_kind: 'volcano', tool: 'pickaxe', sources: [
		{kind: 'drop', id: 'drop_forest_cave', item: 'crystal', amount: 1, x: 640, y: 650, in_cave: true, cave_kind: 'forest'},
		{kind: 'resource', id: 'ore_forest_cave', type: 'copperOre', x: 650, y: 640, in_cave: true, cave_kind: 'forest'},
		{kind: 'npc', id: 'leina', name: 'LEINA', x: 630, y: 640},
		{kind: 'drop', id: 'drop_outside', item: 'wood', amount: 1, x: 640, y: 630},
		{kind: 'resource', id: 'ore_volcano', type: 'copperOre', x: 640, y: 670, in_cave: true, cave_kind: 'volcano'}]},
	[P(), upd('ore_volcano', {alive: false}), P()]);

C('tool_versus_interaction', 'A matching tool wins only when no interaction is in range; with one, resources pay 8',
	{tool: 'pickaxe', sources: [
		{kind: 'resource', id: 'rock', type: 'stone', x: 640, y: 610},
		{kind: 'resource', id: 'tree', type: 'wood', x: 660, y: 640}]},
	[P(), set({tool: 'axe'}), P(), W({base: [605, 680]}), P(), set({aim: [0, 1]}), P(), set({player: [640, 655]}), P(), press('E')]);

C('nups_or_rock_from_left', 'PC conflict: greeting Nups or mining the rock beside it, coming from the left',
	{tool: 'pickaxe', meteor: [1440, 864], meteor_arrived: true, player: [1430, 894], sources: [
		{kind: 'resource', id: 'rock', type: 'stone', x: 1500, y: 894}]},
	[P(), set({player: [1465, 894]}), P(), press('X'), set({ui: {cooldown: 0}}), press('A', {world: {alien_friend: true}}), P(), press('X'), set({ui: {cooldown: 0}}), press('E')]);

C('nups_or_rock_from_right', 'PC conflict walking left past the rock toward Nups: the rock holds to the exact 2 px edge',
	{tool: 'pickaxe', meteor: [1440, 864], meteor_arrived: true, player: [1530, 894], aim: [-1, 0], sources: [
		{kind: 'resource', id: 'rock', type: 'stone', x: 1500, y: 894}]},
	[P(), set({player: [1520, 894]}), P(), set({player: [1500, 894]}), P(), set({player: [1492, 894]}), P(), press('X'), set({ui: {cooldown: 0}}),
		set({player: [1491.75, 894]}), P(), press('X'), set({ui: {cooldown: 0}}), press('E', {world: {alien_friend: true}}), P()]);

C('lock_exact_boundary', 'Score of the held target equal to best + 2 keeps it; 2^-10 more switches',
	{sources: [{kind: 'resource', id: 'bush_a', type: 'berries', x: 640, y: 652}]},
	[P(), add({kind: 'resource', id: 'bush_b', type: 'berries', x: 640, y: 629.5}), P(),
		upd('bush_b', {y: 630}), P(), upd('bush_b', {y: 630.0009765625}), P()]);

C('empty_resets_lock', 'An empty list clears the lock, so the best wins on return',
	{sources: [
		{kind: 'resource', id: 'bush_a', type: 'berries', x: 640, y: 652},
		{kind: 'resource', id: 'bush_b', type: 'berries', x: 640, y: 621}]},
	[P(), set({aim: [0, -1]}), P(), set({player: [640, 2000]}), P(), set({player: [640, 640]}), P()]);

C('ties', 'Equal scores keep the 0.6 insertion order: kind group first, then world order',
	{sources: [
		{kind: 'resource', id: 'bush_r1', type: 'berries', x: 640, y: 620},
		{kind: 'drop', id: 'drop_d1', item: 'wood', amount: 3, x: 640, y: 660}]},
	[P(), del('drop_d1'), set({player: [640, 3000]}), P(), set({player: [640, 640]}),
		add({kind: 'resource', id: 'bush_r2', type: 'berries', x: 640, y: 660}), P(),
		set({player: [640, 3000]}), P(), set({player: [640, 640]}), del('bush_r1'), del('bush_r2'),
		add({kind: 'npc', id: 'leina', name: 'LEINA', x: 640, y: 660}), W({base: [605, 620]}), P(),
		set({player: [640, 3000]}), P(), set({player: [640, 640]}),
		add({kind: 'drop', id: 'drop_d2', item: 'stone', amount: 1, x: 640, y: 620}), P()]);

C('npc_resource_tie', 'An NPC and a resource on equal scores: the resource is first in 0.6 order and wins',
	{sources: [
		{kind: 'npc', id: 'leina', name: 'LEINA', x: 640, y: 660},
		{kind: 'resource', id: 'bush_tie', type: 'berries', x: 640, y: 628}]},
	[P(), press('E')]);

C('drop_not_interaction', 'A drop is not an interaction: the tree keeps the axe bonus and gets no +8',
	{tool: 'axe', sources: [
		{kind: 'drop', id: 'drop_side', item: 'stone', amount: 2, x: 640, y: 670},
		{kind: 'resource', id: 'tree_ahead', type: 'wood', x: 680, y: 640}]},
	[P(), press('E')]);

C('same_backing_new_list', 'Each frame builds a new list from the same objects; the lock holds while within 2',
	{sources: [
		{kind: 'resource', id: 'bush_a', type: 'berries', x: 640, y: 660},
		{kind: 'resource', id: 'bush_b', type: 'berries', x: 640, y: 619}]},
	[P(), set({player: [640, 639.5]}), P(), set({player: [640, 639]}), P(), set({player: [640, 638.5]}), P(),
		set({player: [640, 638]}), P(), set({player: [640, 637.5]}), P(), set({player: [640, 637]}), P()]);

C('different_object_same_spot', 'A new object at the held spot is a different target: the lock does not carry over',
	{sources: [{kind: 'drop', id: 'drop_old', item: 'wood', amount: 3, x: 640, y: 660}]},
	[P(), W({base: [605, 621]}), P(), del('drop_old'), add({kind: 'drop', id: 'drop_new', item: 'wood', amount: 3, x: 640, y: 660}), P()]);

C('moved_object', 'The held target moved by half a pixel: the lock is lost',
	{sources: [{kind: 'npc', id: 'leina', name: 'LEINA', x: 640, y: 660}]},
	[P(), W({base: [605, 621]}), P(), upd('leina', {x: 640.5}), P()]);

C('depleted_and_picked', 'A felled tree stays as a stump with the same identity; depleted and picked things drop out',
	{tool: 'axe', sources: [
		{kind: 'resource', id: 'tree', type: 'wood', x: 640, y: 676},
		{kind: 'resource', id: 'bush', type: 'berries', x: 640, y: 610}]},
	[P(), upd('tree', {alive: false}), P(), press('E', {update: {id: 'tree', fields: {removed: true}}}), P(),
		set({ui: {cooldown: 0}}), upd('bush', {alive: false}), P(), press('E'),
		add({kind: 'drop', id: 'drop_wood', item: 'wood', amount: 2, x: 650, y: 640}), P(), press('E'), del('drop_wood'), P(), press('E')]);

C('fresh_check_at_press', 'The press asks again: a change between the prompt and the press decides',
	{sources: [
		{kind: 'resource', id: 'bush_a', type: 'berries', x: 640, y: 620},
		{kind: 'resource', id: 'bush_b', type: 'berries', x: 662, y: 640}]},
	[P(), set({aim: [0, -1]}), press('E'), set({ui: {cooldown: 0}}), P(), upd('bush_a', {alive: false}), press('A'), set({ui: {cooldown: 0}}),
		upd('bush_b', {alive: false}), P(), press('E')]);

C('cooldown', 'A / E does nothing during the action cooldown and leaves the lock alone; X checks its own cooldown',
	{sources: [{kind: 'resource', id: 'bush', type: 'berries', x: 640, y: 620}]},
	[P(), press('E'), add({kind: 'resource', id: 'bush_near', type: 'berries', x: 650, y: 640}), press('E'), press('X'),
		set({ui: {cooldown: 0.01}}), press('X'), set({ui: {cooldown: 0}}), press('E'), P()]);

C('prompt_modes', 'The prompt line: build, fishing, bow charge, target, rod at the shore, jump, ledge',
	{tool: 'axe', sources: [{kind: 'resource', id: 'bush', type: 'berries', x: 640, y: 620}]},
	[set({ui: {build: true}}), P(), press('E'), set({ui: {build: true, pad: true}}), P(), press('X'),
		set({ui: {build: false, pad: false, fishing: true}}), P(), press('E'), set({ui: {fishing: false, cooldown: 0, charge_time: 0.6}}), P(), press('E'),
		set({ui: {cooldown: 0}}), upd('bush', {alive: false}), P(), set({ui: {cliff_hint: true}}), P(), press('E'),
		set({ui: {charge_time: -1, cliff_hint: false}, tool: 'rod'}), P(), set({ui: {rod_shore: true}}), P(), press('E'), press('X'),
		upd('bush', {alive: true}), P(), set({ui: {rod_shore: false}}), P()]);

C('x_paths', 'X follows its own order: wall with the axe, then a creature, then a resource target only',
	{tool: 'axe', walls: [{id: 'wall_1', x: 680, y: 640}], sources: [{kind: 'resource', id: 'tree', type: 'wood', x: 640, y: 676}]},
	[P(), press('X'), set({ui: {cooldown: 0}}), press('E'), set({ui: {cooldown: 0}, tool: 'pickaxe'}), P(), press('X'),
		set({ui: {cooldown: 0}}), set({creatures: [{id: 'fox', x: 640, y: 600}]}), press('X'), set({ui: {cooldown: 0}}),
		set({tool: 'bow'}), press('X'), set({ui: {cooldown: 0}, tool: 'rod'}), press('X'), set({tool: 'axe'}), P()]);

C('boat_keeps_lock', 'In a boat the answer is the whale or going ashore, and the lock is left as it was',
	{whale: [5856, 2048], sources: [{kind: 'resource', id: 'bush', type: 'berries', x: 640, y: 620}]},
	[P(), W({boat: true}), add({kind: 'resource', id: 'bush_2', type: 'berries', x: 640, y: 659}), P(), set({player: [5616.5, 2048]}), P(), press('E'),
		set({player: [5616, 2048]}), P(), press('E'), W({boat: false}), set({player: [640, 640]}), P()]);

C('home_door_lock', '0.6 builds a new home object on every call, so the home door never holds the lock',
	{home: {x: 24, y: 33, level: 1}, player: [784, 1068], sources: []},
	[P(), W({base: [749, 1049]}), P()]);

C('npc_holds_lock', 'Control for home_door_lock: an NPC in the same place keeps the lock',
	{player: [784, 1068], sources: [{kind: 'npc', id: 'salty', name: 'SALTY', x: 784, y: 1088}]},
	[P(), W({base: [749, 1049]}), P()]);

C('cave_actions', 'Cave targets and their presses',
	{place: 'cave', tool: 'pickaxe', crystal: [1792, 384], exit: [1024, 928], sources: [
		{kind: 'chest', id: 'cave_chest', x: 752, y: 1616, in_cave: true, cave_kind: 'forest'},
		{kind: 'resource', id: 'ore', type: 'ironOre', x: 1800, y: 420, in_cave: true, cave_kind: 'forest'}]},
	[set({player: [752, 1590]}), P(), press('E'), set({player: [1792, 410]}), P(), set({aim: [0, -1], player: [1792, 405]}), P(), press('E', {world: {crystal_found: true}}),
		set({ui: {cooldown: 0}}), P(), set({player: [1024, 900]}), P(), press('E', {world: {place: 'outside'}})]);

// Range sweep: every kind alone, first at exactly its range (not counted), then half a pixel inside.
function sweep(id, title, place, kinds, extra = {}) {
	const sources = [], steps = [];
	const w = {place, tool: 'axe', owned_tools: ['axe', 'pickaxe'], sources, ...extra};
	let campX = null;
	kinds.forEach((k, i) => {
		let x = 1000 + 400 * i, y = 3000;
		const s = {...k.source};
		if (k.singleton === 'base') { w.base = [x + 55, y - 6]; campX = x; }
		else if (k.singleton === 'bench') { x = campX + 90; y = 2994; }
		else if (k.singleton === 'meteor') { w.meteor = [x - 30, y - 30]; w.meteor_arrived = true; }
		else if (k.singleton === 'home') { w.home = {x: x / 32 - 0.5, y: y / 32 - 1, level: 1}; }
		else if (k.singleton) { w[k.singleton] = [x, y]; }
		else sources.push({...s, id: s.id, x, y});
		steps.push(set({player: [x + k.range, y], aim: [1, 0], tool: k.tool || 'axe'}), P(),
			set({player: [x + k.range - 0.5, y]}), P());
		if (k.press) steps.push(press('E'), set({ui: {cooldown: 0}}));
	});
	C(id, title, w, steps);
}
const R = (kind, range, source, more = {}) => ({range, source: {kind, ...source}, ...more});
sweep('range_outside', 'Outside ranges, strict: at the range no, half a pixel inside yes; labels and presses', 'outside', [
	R('drop', 40, {id: 'drop_wood', item: 'wood', amount: 3}, {press: true}),
	R('drop', 40, {id: 'drop_ore', item: 'ironOre', amount: 1}),
	R('drop', 40, {id: 'drop_star', item: 'star', amount: 6}),
	R('resource', 45, {id: 'tree', type: 'wood'}, {press: true}),
	R('resource', 45, {id: 'tree_pickaxe', type: 'wood'}, {tool: 'pickaxe', press: true}),
	R('resource', 45, {id: 'stump', type: 'wood', alive: false}),
	R('resource', 45, {id: 'rock', type: 'stone'}, {tool: 'pickaxe', press: true}),
	R('resource', 45, {id: 'iron', type: 'ironOre'}),
	R('resource', 45, {id: 'copper', type: 'copperOre'}),
	R('resource', 45, {id: 'herbs', type: 'herbs'}),
	R('resource', 45, {id: 'cactus', type: 'cactus'}),
	R('resource', 45, {id: 'berries', type: 'berries'}, {press: true}),
	R('resource', 45, {id: 'branch', type: 'branch'}, {press: true}),
	R('resource', 45, {id: 'pebble', type: 'pebble'}),
	R('resource', 45, {id: 'sand', type: 'sand'}),
	R('npc', 44, {id: 'leina', name: 'LEINA'}, {press: true}),
	R('chest', 42, {id: 'chest'}, {press: true}),
	R('garden', 42, {id: 'garden'}, {press: true}),
	R('boat', 42, {id: 'boat'}),
	R('door', 42, {id: 'door'}, {press: true}),
	R('rainbow', 45, {id: 'rainbow', until: 200}, {press: true}),
	R('prefab', 55, {}, {singleton: 'home', press: true}),
	R('volcano', 60, {}, {singleton: 'volcano', press: true}),
	R('campRest', 35, {}, {singleton: 'base', press: true}),
	R('bench', 46, {}, {singleton: 'bench', press: true}),
	R('cave', 58, {}, {singleton: 'cave_entrance', press: true}),
	R('fire', 48, {id: 'fire'}, {press: true}),
	R('furnace', 48, {id: 'furnace'}, {press: true}),
	R('alien', 55, {}, {singleton: 'meteor'}),
]);
sweep('range_cave', 'Cave ranges and labels', 'cave', [
	R('drop', 40, {id: 'drop_crystal', item: 'crystal', amount: 2, in_cave: true, cave_kind: 'forest'}, {press: true}),
	R('resource', 45, {id: 'ore', type: 'ironOre', in_cave: true, cave_kind: 'forest'}, {tool: 'pickaxe', press: true}),
	R('chest', 42, {id: 'cave_chest', in_cave: true, cave_kind: 'forest'}, {press: true}),
	R('crystal', 48, {}, {singleton: 'crystal'}),
	R('exit', 48, {}, {singleton: 'exit'}),
]);
C('whale_range', 'In a boat the whale counts below 240 px',
	{boat: true, whale: [5856, 2048], player: [6096, 2048], sources: []},
	[P(), set({player: [6095.5, 2048]}), P()]);

// ---------- one browser world ----------
function makeBrowser(c) {
	const w = JSON.parse(JSON.stringify(c.world));
	const ui = {...w.ui};
	const log = [];
	const S = Object.create(null);
	const ids = new Map();
	const objs = new Map();
	const tile = v => v / 32 - 0.5;
	const st = {
		player: {x: w.player[0], y: w.player[1], swing: 0, face: 1}, interior: null,
		boatId: w.boat ? 'boat:case' : null, inCave: w.place === 'cave', caveKind: w.place === 'cave' ? w.cave_kind : null,
		drops: [], buildings: [], dungeonChests: {forest: [], volcano: []}, rainbow: null, worldAge: w.world_age,
		crystalFound: !!w.crystal_found, meteorArrived: !!w.meteor_arrived, alienFriend: !!w.alien_friend,
		tools: w.owned_tools, skills: {}, gear: {}, regrowth: {}, gathered: {}, level: 1, xp: 0,
		home: w.home ? {level: w.home.level, x: w.home.x, y: w.home.y, order: null} : {level: 0, x: 24, y: 33, order: null},
		arrowsFired: 0,
	};
	const resources = [], npcData = [], bats = [], animals = [], zombies = [], arrows = [];
	function addSource(s) {
		let o;
		if (s.kind === 'drop') { o = {id: s.item, amount: s.amount, x: s.x, y: s.y, inCave: !!s.in_cave, caveKind: s.in_cave ? (s.cave_kind || 'forest') : undefined, room: s.room || null, level: 0, expires: 1e9}; st.drops.push(o); }
		else if (s.kind === 'resource') { o = {id: s.id, type: s.type, x: s.x, y: s.y, alive: s.alive !== false, removed: !!s.removed, inCave: !!s.in_cave, caveKind: s.in_cave ? (s.cave_kind || 'forest') : undefined, hp: 999}; resources.push(o); }
		else if (s.kind === 'npc') { o = {id: s.id, name: s.name, x: s.x, y: s.y}; npcData.push(o); }
		else if (s.kind === 'chest' && s.in_cave) { o = {type: 'chest', x: tile(s.x), y: tile(s.y), items: {}}; st.dungeonChests[s.cave_kind || 'forest'].push(o); }
		else if (['chest', 'garden', 'boat', 'door', 'fire', 'furnace'].includes(s.kind)) { o = {type: s.kind, x: tile(s.x), y: tile(s.y)}; st.buildings.push(o); }
		else if (s.kind === 'rainbow') { o = {x: s.x, y: s.y, claimed: !!s.claimed, until: s.until}; st.rainbow = o; }
		else throw new Error('unknown source kind ' + s.kind);
		ids.set(o, s.id); objs.set(s.id, o);
	}
	function removeSource(id) {
		const o = objs.get(id);
		for (const list of [st.drops, resources, npcData, st.buildings, st.dungeonChests.forest, st.dungeonChests.volcano]) { const i = list.indexOf(o); if (i >= 0) list.splice(i, 1); }
		if (st.rainbow === o) st.rainbow = null;
		objs.delete(id);
	}
	w.sources.forEach(addSource);
	for (const wall of w.walls) { const o = {type: 'wall', x: tile(wall.x), y: tile(wall.y), hp: 99}; st.buildings.push(o); ids.set(o, wall.id); objs.set(wall.id, o); }
	function setCreatures(list) {
		animals.length = 0; bats.length = 0;
		for (const cr of list) { const o = {x: cr.x, y: cr.y, hp: cr.hp ?? 3, caveKind: cr.cave_kind || 'forest'}; ids.set(o, cr.id); (cr.in_cave ? bats : animals).push(o); }
	}
	setCreatures(w.creatures);
	const singles = {
		base: {x: FAR, y: FAR}, WORLD: {volcano: {x: FAR, y: FAR}, whale: {x: FAR, y: FAR}, cave: {x: FAR, y: FAR}},
		meteor: {x: FAR, y: FAR}, dungeonCrystal: {x: FAR, y: FAR}, dungeonSpawn: {x: FAR, y: FAR},
	};
	function applyWorld(f) {
		if ('base' in f) { singles.base.x = f.base[0]; singles.base.y = f.base[1]; }
		if ('volcano' in f) { singles.WORLD.volcano.x = f.volcano[0]; singles.WORLD.volcano.y = f.volcano[1]; }
		if ('whale' in f) { singles.WORLD.whale.x = f.whale[0]; singles.WORLD.whale.y = f.whale[1]; }
		if ('cave_entrance' in f) { singles.WORLD.cave.x = f.cave_entrance[0]; singles.WORLD.cave.y = f.cave_entrance[1]; }
		if ('meteor' in f) { singles.meteor.x = f.meteor[0]; singles.meteor.y = f.meteor[1]; }
		if ('crystal' in f) { singles.dungeonCrystal.x = f.crystal[0]; singles.dungeonCrystal.y = f.crystal[1]; }
		if ('exit' in f) { singles.dungeonSpawn.x = f.exit[0]; singles.dungeonSpawn.y = f.exit[1]; }
		if ('meteor_arrived' in f) st.meteorArrived = f.meteor_arrived;
		if ('alien_friend' in f) st.alienFriend = f.alien_friend;
		if ('crystal_found' in f) st.crystalFound = f.crystal_found;
		if ('boat' in f) st.boatId = f.boat ? 'boat:case' : null;
		if ('home' in f) st.home = {level: f.home.level, x: f.home.x, y: f.home.y, order: null};
		if ('place' in f) { st.inCave = f.place === 'cave'; st.caveKind = st.inCave ? (f.cave_kind || w.cave_kind) : null; }
	}
	applyWorld(w);
	const heightAt = (x, y) => { let level = 0; for (const r of w.levels) if (x >= r.x0 && x < r.x1 && y >= r.y0 && y < r.y1) level = r.level; return level; };
	const names = i18n.localizedData(model.names);
	const forageDefs = Object.fromEntries(Object.entries(model.forageDefs).map(([k, d]) => [k, i18n.localizedData(d)]));
	const rec = name => (...args) => { log.push([name, ...args]); };
	Object.assign(S, {
		state: st, resources, npcData, bats, animals, zombies, arrows, names, forageDefs, tr: i18n.tr, TILE: 32,
		heightAt, prefabHouse: model.prefabHouse, bowStats: model.bowStats,
		base: singles.base, WORLD: singles.WORLD, cave: singles.WORLD.cave, meteor: singles.meteor,
		dungeonCrystal: singles.dungeonCrystal, dungeonSpawn: singles.dungeonSpawn,
		targetLock: null, actionCooldown: ui.cooldown, started: ui.started, paused: ui.paused, death: ui.death ? {} : null,
		buildType: ui.build ? 'wall' : null, inputMode: ui.pad ? 'pad' : 'mouse', fishing: ui.fishing ? {} : null,
		charge: ui.charge_time >= 0 ? {time: ui.charge_time} : null, tools: [{id: w.tool}], tool: 0,
		aim: {x: w.aim[0], y: w.aim[1]}, currentTarget: null, elapsed: 10, cliffHintUntil: ui.cliff_hint ? 11 : 0,
		chestOpen: null, gardenOpen: null, npcOpen: null, whaleGame: null,
		interiorTarget: () => { throw new Error('rooms are out of scope'); }, gardenDescription: () => { throw new Error('crops are out of scope'); },
		jump: rec('jump'), notify: rec('notify'), openModal: rec('modal'), sleepUntilMorning: rec('rest'), enterHouse: rec('enter_home'),
		claimRainbow: (...a) => { log.push(['claim_rainbow']); return true; }, addOrDrop: (id, n) => { log.push(['addOrDrop', id, n]); return true; },
		addItem: (s, id, n) => { log.push(['addItem', id, n]); return false; }, gatherLoose: () => { log.push(['gatherLoose']); return true; },
		hitEntity: e => { log.push(['hitEntity', ids.get(e)]); }, rotateBuild: rec('rotate_build'), beginFishing: rec('fish'),
		place: rec('build_place'), buildPoint: () => ({x: 0, y: 0}), findHouses: () => [], moveAlienScene: () => {},
		showPickup: () => {}, sound: () => {}, refresh: () => {}, save: () => {}, gainXP: () => {}, burst: () => {},
		shorePoint: () => (ui.rod_shore ? {x: 0, y: 0} : null), water: () => true, blocked: () => true,
	});
	for (const n of COPIED) S[n] = compile(S, copied[n].text);
	const realChoose = S.chooseTarget, realGetTarget = S.getTarget, realCollect = S.collect;
	let lastSorted = null, getTargetCalls = 0;
	S.chooseTarget = cands => { const r = realChoose(cands); lastSorted = cands.slice(); return r; };
	S.getTarget = () => { getTargetCalls++; lastSorted = null; return realGetTarget(); };
	S.collect = r => { log.push(['collect', ids.get(r)]); return realCollect(r); };
	const hudPrompt = compileHud(S);

	const idOf = c => (c.ref && ids.has(c.ref)) ? ids.get(c.ref) : SINGLETON_ID[c.kind];
	const view = c => c ? {kind: c.kind, id: idOf(c), x: c.x, y: c.y} : null;
	function syncUi() {
		S.actionCooldown = ui.cooldown; S.started = ui.started; S.paused = ui.paused; S.death = ui.death ? {} : null;
		S.buildType = ui.build ? 'wall' : null; S.inputMode = ui.pad ? 'pad' : 'mouse'; S.fishing = ui.fishing ? {} : null;
		S.charge = ui.charge_time >= 0 ? {time: ui.charge_time} : null; S.cliffHintUntil = ui.cliff_hint ? 11 : 0;
	}
	function promptStep() {
		const before = S.targetLock;
		i18n.setLanguage('et');
		const pet = hudPrompt(); const t = S.currentTarget, lockEt = S.targetLock, sorted = lastSorted;
		const labelEt = t ? t.label : null;
		S.targetLock = before; i18n.setLanguage('en');
		const pen = hudPrompt(); const ten = S.currentTarget;
		if (JSON.stringify(view(t)) !== JSON.stringify(view(ten)) || JSON.stringify(view(lockEt)) !== JSON.stringify(view(S.targetLock))) throw new Error('et and en runs disagree in ' + c.id);
		S.targetLock = lockEt; i18n.setLanguage('et');
		return {target: t ? {...view(t), d: t.d ?? null, label_et: labelEt, label_en: ten.label} : null, lock: view(S.targetLock),
			prompt_et: pet, prompt_en: pen, order: sorted ? sorted.map(x => idOf(x)) : null};
	}
	function pressStep(button) {
		i18n.setLanguage('et');
		log.length = 0; getTargetCalls = 0;
		const lockBefore = view(S.targetLock), inCaveBefore = st.inCave, wallHp = new Map(st.buildings.filter(b => b.type === 'wall').map(b => [b, b.hp]));
		const arrowsBefore = arrows.length;
		let t = null, action;
		if (button === 'E' || button === 'A') {
			const realGT = S.getTarget; S.getTarget = () => { t = realGT(); return t; };
			S.interact();
			S.getTarget = realGT;
			action = interactAction(t, log, inCaveBefore, getTargetCalls);
		} else if (button === 'X') {
			if (!S.started || S.paused || S.death) action = 'ignored';
			else if (S.buildType) { S.rotateBuild(); action = 'rotate_build'; }
			else {
				const realGT = S.getTarget; S.getTarget = () => { t = realGT(); return t; };
				const cooldownBefore = S.actionCooldown;
				S.beginAction(); if (S.tools[S.tool].id === 'bow') S.endAction();
				S.getTarget = realGT;
				action = xAction(log, wallHp, arrowsBefore, cooldownBefore);
			}
		} else throw new Error('button ' + button);
		ui.cooldown = S.actionCooldown;
		const notes = log.filter(e => e[0] === 'notify').map(e => e[1]);
		const toolRefused = notes.includes('Vali kirves.') || notes.includes('Vali kirka.');
		const hit = log.find(e => e[0] === 'hitEntity');
		let wallHit = null; for (const [b, hp] of wallHp) if (b.hp !== hp) wallHit = ids.get(b);
		return {action, target: view(t), lock: view(S.targetLock), lock_before: lockBefore, cooldown: S.actionCooldown,
			tool_ok: (action === 'collect' || action === 'swing_collect') ? !toolRefused : null, hit: hit ? hit[1] : wallHit};
	}
	function interactAction(t, log, inCaveBefore, calls) {
		const has = n => log.some(e => e[0] === n);
		const modal = n => log.some(e => e[0] === 'modal' && e[1] === n);
		const note = m => log.some(e => e[0] === 'notify' && e[1] === m);
		if (has('build_place')) return 'build_place';
		if (calls === 0) return 'ignored';
		if (has('jump')) { if (t) throw new Error('jump with a target'); return 'jump'; }
		const k = t.kind, expect = (ok, name) => { if (!ok) throw new Error('press on ' + k + ' did not take the ' + name + ' path in ' + c.id + ': ' + JSON.stringify(log)); return name; };
		switch (k) {
			case 'resource': return expect(has('collect'), 'collect');
			case 'drop': return expect(has('addItem'), 'pick_up');
			case 'bench': return expect(modal('craft'), 'open_craft');
			case 'fire': return expect(modal('fire'), 'open_fire');
			case 'furnace': return expect(modal('furnace'), 'open_furnace');
			case 'chest': return expect(modal('chest'), 'open_chest');
			case 'garden': return expect(modal('garden'), 'open_garden');
			case 'npc': return expect(modal('npc'), 'talk');
			case 'whale': return expect(modal('whale'), 'whale');
			case 'boatExit': return expect(note('Väljumiseks aeruta ranna lähedale.'), 'go_ashore');
			case 'campRest': return expect(has('rest'), 'rest');
			case 'prefab': return expect(has('enter_home'), 'enter_home');
			case 'rainbow': return expect(has('claim_rainbow'), 'claim_rainbow');
			case 'crystal': return expect(log.some(e => e[0] === 'addOrDrop' && e[1] === 'crystal'), 'take_crystal');
			case 'alien': return expect(log.some(e => e[0] === 'addOrDrop' && e[1] === 'star'), 'greet_nups');
			case 'door': return expect(note('Uks lahti.') || note('Uks kinni.'), 'door');
			case 'boat': return expect(!!st.boatId, 'board_boat');
			case 'exit': return expect(inCaveBefore && !st.inCave, 'leave_cave');
			case 'cave': case 'volcano':
				if (note('Koopasse minekuks vajad kirkat ja tõrvikut.')) return 'need_pickaxe_torch';
				return expect(st.inCave, k === 'cave' ? 'enter_cave' : 'enter_volcano');
			default: throw new Error('no action name for ' + k);
		}
	}
	function xAction(log, wallHp, arrowsBefore, cooldownBefore) {
		if (log.some(e => e[0] === 'fish')) return 'fish';
		if (arrows.length > arrowsBefore) return 'bow_shot';
		for (const [b, hp] of wallHp) if (b.hp !== hp) return 'hit_wall';
		if (log.some(e => e[0] === 'hitEntity')) return 'hit_creature';
		if (log.some(e => e[0] === 'collect')) return 'swing_collect';
		if (cooldownBefore > 0) return 'ignored';
		return 'swing';
	}
	function check(cw) {
		// The browser world must still match the case world after every step.
		const bad = m => { throw new Error('case ' + c.id + ' does not mirror the browser: ' + m); };
		for (const s of cw.sources) {
			const o = objs.get(s.id); if (!o) bad('missing ' + s.id);
			if (s.kind === 'resource' && ((s.alive !== false) !== o.alive || !!s.removed !== o.removed)) bad('resource ' + s.id);
			if ('x' in o && s.kind !== 'chest' && !['garden', 'boat', 'door', 'fire', 'furnace'].includes(s.kind) && (o.x !== s.x || o.y !== s.y)) bad('position ' + s.id);
		}
		if (objs.size !== cw.sources.length + cw.walls.length) bad('source count');
		if (st.alienFriend !== !!cw.alien_friend) bad('alien_friend');
		if (st.crystalFound !== !!cw.crystal_found) bad('crystal_found');
		if (st.inCave !== (cw.place === 'cave')) bad('place');
		if (!!st.boatId !== !!cw.boat) bad('boat');
	}
	return {S, st, ui, addSource, removeSource, applyWorld, setCreatures, promptStep, pressStep, syncUi, objs, check, resources, npcData};
}

// ---------- run ----------
function runCase(c) {
	const b = makeBrowser(c);
	const cw = JSON.parse(JSON.stringify(c.world));
	const out = [];
	const steps = JSON.parse(JSON.stringify(c.steps));
	const applyUpdate = (id, fields) => {
		const s = cw.sources.find(x => x.id === id); Object.assign(s, fields);
		const o = b.objs.get(id);
		if ('alive' in fields) o.alive = fields.alive;
		if ('removed' in fields) o.removed = fields.removed;
		if ('claimed' in fields) o.claimed = fields.claimed;
		if ('x' in fields) o.x = ['garden', 'boat', 'door', 'fire', 'furnace', 'chest'].includes(s.kind) ? fields.x / 32 - 0.5 : fields.x;
		if ('y' in fields) o.y = ['garden', 'boat', 'door', 'fire', 'furnace', 'chest'].includes(s.kind) ? fields.y / 32 - 0.5 : fields.y;
	};
	const applyWorldFields = f => { Object.assign(cw, f); b.applyWorld(f); };
	for (const step of steps) {
		const recordStep = JSON.parse(JSON.stringify(step));
		let rec = null;
		if (step.op === 'prompt') { b.syncUi(); rec = b.promptStep(); }
		else if (step.op === 'press') {
			b.syncUi(); rec = b.pressStep(step.button); cw.ui.cooldown = b.ui.cooldown;
			if (step.then?.world) applyWorldFields(step.then.world);
			if (step.then?.update) applyUpdate(step.then.update.id, step.then.update.fields);
		}
		else if (step.op === 'set') {
			if (step.player) { cw.player = step.player; b.st.player.x = step.player[0]; b.st.player.y = step.player[1]; }
			if (step.aim) { cw.aim = step.aim; b.S.aim = {x: step.aim[0], y: step.aim[1]}; }
			if (step.tool) { cw.tool = step.tool; b.S.tools = [{id: step.tool}]; }
			if (step.ui) { Object.assign(cw.ui, step.ui); Object.assign(b.ui, step.ui); }
			if (step.creatures) { cw.creatures = step.creatures; b.setCreatures(step.creatures); }
		}
		else if (step.op === 'update') applyUpdate(step.id, step.fields);
		else if (step.op === 'add') { cw.sources.push({...step.source}); b.addSource({...step.source}); }
		else if (step.op === 'remove') { cw.sources = cw.sources.filter(s => s.id !== step.id); b.removeSource(step.id); }
		else if (step.op === 'world') applyWorldFields(step.fields);
		else throw new Error('op ' + step.op);
		b.check(cw);
		out.push(rec ? {...recordStep, expect: rec} : recordStep);
	}
	return {id: c.id, title: c.title, world: c.world, steps: out};
}

const golden = {
	note: 'Generated by browser_golden.mjs from the browser 0.6 source. Do not edit by hand.',
	source: {
		'src/game.js': sha('game.js'), 'src/i18n.js': sha('i18n.js'), 'src/model.js': sha('model.js'),
		copied_functions: Object.fromEntries(Object.entries(copied).map(([n, f]) => [n, 'src/game.js:' + f.line])),
		hud_prompt: 'src/game.js:' + hud.line + '-' + (hud.line + 1),
	},
	cases: cases.map(runCase),
};
const file = path.join(here, 'browser_golden.json');
fs.writeFileSync(file, JSON.stringify(golden, null, 1) + '\n');
const steps = golden.cases.reduce((n, c) => n + c.steps.filter(s => s.expect).length, 0);
console.log('wrote ' + path.relative(root, file) + ': ' + golden.cases.length + ' cases, ' + steps + ' recorded answers');
