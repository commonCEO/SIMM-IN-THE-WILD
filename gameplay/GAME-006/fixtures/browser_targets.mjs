// GAME-006 sixth slice: the remaining A targets and solid objects, from the
// browser 0.6 code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-006/fixtures/browser_targets.mjs
// Output: browser_targets.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: heightAt, prefabHouse, homeState,
//   homePlotTile, findHouses, solidBuildingAt, sceneBuildings, cropProgress,
//   availableInventory, inWater, biomeAt, dungeonBlocked, prefabBlocked,
//   dungeonSpawn, dungeonCrystal, WORLD, npcData, names, crops, recipes,
//   forageDefs; tr(), setLanguage() and localizedData() from src/i18n.js.
// - Real, copied at run time out of src/game.js as exact text (each found
//   exactly once): the line that localizes names, recipes, crops, npcData and
//   forageDefs (:5), chooseTarget (:354), getTarget (:360), interact (:379),
//   placement (:428), blocked (:457), gardenDescription (:580), extraInteract
//   (:625), ensureDungeonChests (:812), costFor (:217), missingMaterials (:427)
//   and the interiorBuildIds list (:271). They run inside one function with the
//   names they read declared there.
// - Stand-ins: the world's resources are the case's own list (empty unless a
//   case adds one), so only the objects under test are near; menus, sounds,
//   toasts, saving and entering a house are recorded instead of run.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const loadModule = f => import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(srcPath(f), 'utf8')).toString('base64'));
const M = await loadModule('model.js');
const I18N = await loadModule('i18n.js');
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
I18N.setLanguage('et');   // the game's default; Node has no saved choice
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
const lineOf = at => gameText.slice(0, at).split('\n').length;
function once(needle) {
	const at = gameText.indexOf(needle);
	if (at < 0 || gameText.indexOf(needle, at + 1) >= 0) throw new Error('not found once: ' + needle.slice(0, 60));
	return at;
}
function braceEnd(open) {
	let depth = 0;
	for (let i = open; i < gameText.length; i++) {
		if (gameText[i] === '{') depth++;
		else if (gameText[i] === '}' && --depth === 0) return i;
	}
	throw new Error('unbalanced');
}
function fn(head) { const at = once(head); return {line: lineOf(at), text: gameText.slice(at, braceEnd(gameText.indexOf('{', at)) + 1)}; }
function line(head) { const at = once(head); return {line: lineOf(at), text: gameText.slice(at, gameText.indexOf('\n', at))}; }
const COPY = {
	localized: line('const names=localizedData(sourceNames),'),
	interiorBuildIds: line('const interiorBuildIds='),
	costFor: fn('function costFor(r){'),
	missingMaterials: fn('function missingMaterials(cost){'),
	placement: fn('function placement(x,y){'),
	blocked: fn('function blocked(x,y,enemy=false,inCave=state.inCave){'),
	chooseTarget: fn('function chooseTarget(candidates){'),
	getTarget: fn('function getTarget(){'),
	interact: fn('function interact(){'),
	extraInteract: fn('function extraInteract(t){'),
	gardenDescription: fn('function gardenDescription(bed){'),
	ensureDungeonChests: fn('function ensureDungeonChests(){'),
};

function makeRunner() {
	const body = `
		const {heightAt, prefabHouse, homeState, homePlotTile, findHouses, solidBuildingAt, sceneBuildings, cropProgress,
			availableInventory, biomeAt, dungeonBlocked, prefabBlocked, dungeonSpawn, dungeonCrystal, WORLD, canAscend} = M;
		const sourceNames = M.names, sourceTools = M.tools, sourceRecipes = M.recipes, sourceSkills = M.skills, sourceCrops = M.crops,
			sourceNpcData = M.npcData, sourceForageDefs = M.forageDefs, localizedData = I.localizedData, tr = I.tr;
		${COPY.localized.text}
		${COPY.interiorBuildIds.text}
		const TILE = 32, W = WORLD.width, H = WORLD.height, base = {x: 31 * TILE, y: 29 * TILE}, cave = WORLD.cave, meteor = {x: 45 * TILE, y: 27 * TILE};
		const water = M.inWater, worldItems = () => sceneBuildings(state);
		let state = S, resources = R, targetLock = null, aim = {x: 1, y: 0}, tool = 0, buildType = null, rotation = 'auto';
		let started = true, paused = false, death = null, actionCooldown = 0, charge = null, chestOpen = null, gardenOpen = null, npcOpen = null, whaleGame = null;
		const arrows = [], rec = name => (...a) => log.push([name, ...a]);
		const notify = rec('notify'), openModal = rec('modal'), jump = rec('jump'), sound = () => {}, save = rec('save'), refresh = () => {},
			moveAlienScene = rec('move_alien'), sleepUntilMorning = rec('rest'), enterHouse = h => log.push(['enter_home', h.id, h.level]),
			gainXP = () => {}, showPickup = () => {}, burst = () => {}, buildPoint = () => ({x: 0, y: 0}), place = rec('build_place'),
			claimRainbow = () => false, addItem = () => false, addOrDrop = () => false, collect = rec('collect'),
			interiorTarget = () => { throw new Error('room targets are GAME-005C'); }, leaveHouse = rec('leave_house');
		tool = tools.findIndex(t => t.id === 'pickaxe');
		${COPY.costFor.text}
		${COPY.missingMaterials.text}
		${COPY.placement.text}
		${COPY.blocked.text}
		${COPY.chooseTarget.text}
		${COPY.getTarget.text}
		${COPY.interact.text}
		${COPY.extraInteract.text}
		${COPY.gardenDescription.text}
		${COPY.ensureDungeonChests.text}
		return {
			getTarget, interact, placement, blocked, gardenDescription, ensureDungeonChests,
			lock: () => targetLock, setLock: l => { targetLock = l; },
			setAim: (x, y) => { aim = {x, y}; }, setTool: id => { tool = tools.findIndex(t => t.id === id); },
			setBuild: id => { buildType = id; }, chestOpen: () => chestOpen, gardenOpen: () => gardenOpen,
		};`;
	return new Function('M', 'I', 'S', 'R', 'log', body);
}

// freshState() has no player; the game puts Simm at the camp.
function fresh() {
	const s = M.freshState();
	s.player = {x: 31 * 32, y: 29 * 32, face: 1, walk: 0};
	s.buildings = []; s.inCave = false; s.caveKind = null; s.interior = null; s.boatId = null; s.drops = [];
	s.tools = ['hand', 'axe', 'pickaxe', 'torch']; s.worldAge = 1000;
	return s;
}
const clone = v => JSON.parse(JSON.stringify(v));

// Stable ids for what a target points at; the GAME-006 module uses the same.
function idOf(s, t) {
	if (!t) return null;
	const ref = t.ref;
	if (t.kind === 'chest' && s.inCave) {
		for (const [k, list] of Object.entries(s.dungeonChests || {})) { const i = list.indexOf(ref); if (i >= 0) return `dchest:${k}:${i}`; }
		throw new Error('cave chest not in dungeonChests');
	}
	if (t.kind === 'drop') return `drop:${ref.id}:${ref.amount}:${ref.x}:${ref.y}`;
	if (t.kind === 'resource') return 'resource:' + ref.id;
	if (t.kind === 'npc') return ref.id;
	if (t.kind === 'prefab') return 'prefab';
	if (['chest', 'garden', 'boat', 'door', 'fire', 'furnace'].includes(t.kind)) return ref.id || `${ref.type}:${ref.x}:${ref.y}`;
	return t.kind;
}
const lockView = (s, l) => l ? {kind: l.kind, id: idOf(s, l), x: l.x, y: l.y} : null;

// One getTarget answer in Estonian and in English from the same lock.
function both(s, R) {
	const before = R.lock();
	I18N.setLanguage('et');
	const t = R.getTarget(), lockEt = R.lock();
	R.setLock(before); I18N.setLanguage('en');
	const ten = R.getTarget(), lockEn = R.lock();
	I18N.setLanguage('et');
	if (JSON.stringify(lockView(s, lockEt)) !== JSON.stringify(lockView(s, lockEn)) || (!!t !== !!ten) || (t && (t.kind !== ten.kind || t.x !== ten.x || t.y !== ten.y)))
		throw new Error('et and en disagree');
	R.setLock(lockEt);
	return t ? {kind: t.kind, id: idOf(s, t), x: t.x, y: t.y, d: t.d, label_et: t.label, label_en: ten.label} : null;
}

const out = {
	source: {game_js_sha256: sha('game.js'), model_js_sha256: sha('model.js'), i18n_js_sha256: sha('i18n.js'),
		copied: Object.fromEntries(Object.entries(COPY).map(([k, v]) => [k, v.line]))},
	chest_runs: [], target_runs: [], garden_labels: [], rooms: [], placements: [],
};

// ---------- 1. the cave chests: made on entering, one pair per cave kind, kept ----------
{
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, [], log);
	const snap = label => out.chest_runs.push({label, in_cave: !!s.inCave, cave_kind: s.caveKind ?? null,
		player: [s.player.x, s.player.y], chests: clone(s.dungeonChests ?? null), log: log.splice(0)});
	const press = () => { R.interact(); };
	snap('fresh save, outside');
	s.player.x = M.WORLD.cave.x; s.player.y = M.WORLD.cave.y + 30; press(); snap('A at the hidden cave');
	s.player.x = M.dungeonSpawn.x; s.player.y = M.dungeonSpawn.y; press(); snap('A at the exit');
	s.player.x = M.WORLD.volcano.x; s.player.y = M.WORLD.volcano.y + 30; press(); snap('A at the volcano');
	s.player.x = M.dungeonSpawn.x; s.player.y = M.dungeonSpawn.y; press(); snap('A at the exit of the volcano');
	s.dungeonChests.forest[0].items = {cloth: 2}; s.dungeonChests.forest[1].items.ironOre = 1;
	snap('the forest chests emptied in part (the chest menu, GAME-005C, stands in)');
	s.player.x = M.WORLD.cave.x; s.player.y = M.WORLD.cave.y + 30; press(); snap('A at the hidden cave again');
	s.player.x = 752; s.player.y = 1616 - 30; press(); snap('A beside the first forest chest');
	s.player.x = M.dungeonSpawn.x; s.player.y = M.dungeonSpawn.y; press(); snap('A at the exit');
	s.tools = ['hand', 'axe', 'pickaxe']; s.player.x = M.WORLD.cave.x; s.player.y = M.WORLD.cave.y + 30; press(); snap('A at the hidden cave without the torch');
}
{
	// An older save inside a cave with no cave kind: the forest pair is used.
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, [], log);
	s.inCave = true; s.caveKind = null; s.player.x = 752; s.player.y = 1616 - 30;
	const t = both(s, R);
	out.chest_runs.push({label: 'in a cave with no cave kind (an older save), beside the first chest', in_cave: true, cave_kind: null,
		player: [s.player.x, s.player.y], chests: clone(s.dungeonChests), log: log.splice(0), target: t});
}

// ---------- 2. targets: positions in order, the lock carried from step to step ----------
// A step: {at: [x, y]} and optionally aim, set (state fields), drops, buildings, home, press.
function runTargets(label, setup, steps) {
	const s = fresh(), log = [], resources = [], R = makeRunner()(M, I18N, s, resources, log);
	setup(s, resources);
	const start = {in_cave: s.inCave, cave_kind: s.caveKind ?? null, crystal_found: !!s.crystalFound, home: clone(M.homeState(s)),
		world_age: s.worldAge, drops: clone(s.drops), buildings: clone(s.buildings), resources: clone(resources)};
	const answers = [];
	for (const step of steps) {
		if (step.aim) R.setAim(step.aim[0], step.aim[1]);
		if (step.set) Object.assign(s, clone(step.set));
		if (step.at) { s.player.x = step.at[0]; s.player.y = step.at[1]; }
		const t = both(s, R);
		const row = {at: [s.player.x, s.player.y], h: M.heightAt(s.player.x, s.player.y), target: t, lock: lockView(s, R.lock())};
		if (step.aim) row.aim = step.aim;
		if (step.set) row.set = step.set;
		if (step.press) {
			log.length = 0; R.interact();
			row.press = log.filter(e => e[0] !== 'save').map(e => e.map(v => typeof v === 'object' && v !== null ? clone(v) : v));
			if (R.chestOpen()) row.chest_open = idOf(s, {kind: 'chest', ref: R.chestOpen()});
			if (R.gardenOpen()) row.garden_open = idOf(s, {kind: 'garden', ref: R.gardenOpen()});
		}
		answers.push(row);
	}
	out.target_runs.push({label, setup: start, steps: answers});
}
const C1 = [752, 1616], C2 = [1968, 400], CRY = [M.dungeonCrystal.x, M.dungeonCrystal.y], EXIT = [M.dungeonSpawn.x, M.dungeonSpawn.y];
const off = (p, dx, dy) => ({at: [p[0] + dx, p[1] + dy]});
const cave = kind => s => { s.inCave = true; s.caveKind = kind; };

runTargets('forest cave: the first chest by distance (range 42)', cave('forest'), [
	off(C1, 0, -30), off(C1, 0, -41.9), off(C1, 0, -42), off(C1, -41.99, 0), off(C1, 29.7, 29.7), off(C1, 29.6, 29.6), {...off(C1, 0, -30), press: true}]);
runTargets('forest cave: the second chest and the crystal', cave('forest'), [
	off(C2, -30, 0), off(C2, -41.5, 10), off(CRY, 30, 0), off(CRY, 0, 47.9), {...off(C2, -30, 0), press: true},
	{...off(CRY, 30, 0), set: {crystalFound: true}}]);
runTargets('volcano cave: its own pair at the same tiles', cave('volcano'), [
	off(C1, 0, -20), {...off(C1, 0, -20), press: true}, off(C2, 20, 0), {...off(C2, 20, 0), press: true}]);
runTargets('forest cave: Simm arrives 48 px above the exit, outside its range', cave('forest'), [
	off(EXIT, 0, -48), off(EXIT, 0, -47.9), off(EXIT, 0, -20)]);
runTargets('forest cave: a drop beside the first chest, walking from the drop to the chest', s => {
	cave('forest')(s);
	s.drops.push({id: 'ironOre', amount: 2, x: 772, y: 1586, inCave: true, caveKind: 'forest'});
}, [
	{aim: [0, 1], at: [772, 1560]}, {at: [770, 1566]}, {at: [767, 1572]}, {at: [764, 1578]}, {at: [761, 1584]}, {at: [758, 1590]},
	{at: [755, 1596]}, {aim: [1, 0], at: [752, 1590]}, {aim: [0, -1], at: [752, 1590]}]);
runTargets('forest cave: a cave ore beside the chest with the pickaxe (an interaction is in range)', (s, res) => {
	cave('forest')(s);
	res.push({id: 70001, type: 'ironOre', x: 752 + 34, y: 1616, hp: 3, alive: true, removed: false, inCave: true, caveKind: 'forest'});
}, [{aim: [1, 0], at: [752 + 10, 1616 - 24]}, {aim: [0, 1], at: [752 + 10, 1616 - 24]}]);
runTargets('forest cave: the volcano pair is not counted in the forest cave', s => {
	cave('volcano')(s); s.player.x = 752; s.player.y = 1590;
}, [off(C1, 0, -26), {set: {caveKind: 'forest'}, at: [752, 1590]}]);

const DOOR = (hx, hy) => [(hx + 0.5) * 32, (hy + 1) * 32];
const home = (level, x = 24, y = 33) => s => { s.home = {level, x, y, order: null}; };
runTargets('outside: no home yet (level 0), no door target', home(0), [{at: [784, 1088 - 30]}, {at: [784, 1088]}]);
runTargets('outside: the home door at level 1 (range 55)', home(1), [
	{at: [784, 1088 - 54.9]}, {at: [784, 1088 - 55]}, {at: [784 + 54.9, 1088]}, {at: [784 - 38.8, 1088 + 38.8]}, {at: [784 - 38.9, 1088 + 38.9]},
	{at: [784, 1088 + 20], press: true}]);
runTargets('outside: the home moved by the 0.6 migration to (26, 40), level 2', home(2, 26, 40), [
	{at: [DOOR(26, 40)[0], DOOR(26, 40)[1] + 30]}, {at: [784, 1088 + 20]}, {at: [DOOR(26, 40)[0], DOOR(26, 40)[1] + 30], press: true}]);
runTargets('outside: the home door and a chest, the door never held', s => {
	home(1)(s); s.buildings.push({id: 'c1', type: 'chest', x: 26, y: 35, items: {}});
}, [{aim: [-1, -1], at: [816, 1112]}, {aim: [1, 1], at: [816, 1112]}, {aim: [-0.6, -0.8], at: [816, 1112]}, {aim: [-1, 0], at: [816, 1112]},
	{aim: [1, 1], at: [816, 1112]}, {aim: [0.6, 0.8], at: [816, 1112]}]);
runTargets('outside: garden beds, empty and growing', s => {
	s.worldAge = 1000;
	s.buildings.push({id: 'g1', type: 'garden', x: 34, y: 36}, {id: 'g2', type: 'garden', x: 36, y: 36, crop: 'carrot', planted: 1000});
}, [{at: [34.5 * 32, 36.5 * 32 - 30]}, {at: [36.5 * 32, 36.5 * 32 - 30]}, {set: {worldAge: 1059.4}, at: [36.5 * 32, 36.5 * 32 - 30]},
	{set: {worldAge: 1180}, at: [36.5 * 32, 36.5 * 32 - 30]}, {at: [36.5 * 32, 36.5 * 32 - 30], press: true}, {at: [34.5 * 32, 36.5 * 32 - 30], press: true}]);

// ---------- 3. gardenDescription over every crop and stage ----------
{
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, [], log);
	for (const [crop, c] of Object.entries(M.crops)) {
		const D = c.duration;
		for (const e of [0, 1, 0.33 * D - 0.01, 0.33 * D, 0.5 * D, 0.66 * D - 0.01, 0.66 * D, D - 120, D - 60.5, D - 60, D - 59.5, D - 1, D - 0.5, D, D + 100]) {
			s.worldAge = 1000 + e;
			const bed = {type: 'garden', x: 0, y: 0, crop, planted: 1000};
			I18N.setLanguage('et'); const et = R.gardenDescription(bed);
			I18N.setLanguage('en'); const en = R.gardenDescription(bed);
			I18N.setLanguage('et');
			out.garden_labels.push({crop, planted: 1000, world_age: s.worldAge, progress: M.cropProgress(s, bed), et, en});
		}
	}
}

// ---------- 4. blocked() in a room: the walls and the furniture of this room ----------
// Every 4 px from 48 to 340 across and 48 to 272 down; one string per row, 1 = blocked.
function roomGrid(label, interior, items) {
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, [], log);
	s.interior = interior; s.roomItems = clone(items);
	const xs = [], ys = [], rows = [];
	for (let x = 48; x <= 340; x += 4) xs.push(x);
	for (let y = 48; y <= 272; y += 4) ys.push(y);
	for (const y of ys) rows.push(xs.map(x => R.blocked(x, y) ? '1' : '0').join(''));
	out.rooms.push({label, interior, items, x0: 48, y0: 48, step: 4, cols: xs.length, rows});
}
const furniture = [
	{type: 'bed', x: 3, y: 3, room: 'prefab-home', level: 0}, {type: 'chest', x: 8, y: 3, room: 'prefab-home', level: 0, items: {}},
	{type: 'table', x: 5, y: 5, room: 'prefab-home', level: 0}, {type: 'stairs', x: 9, y: 6, room: 'prefab-home', level: 0},
	{type: 'wall', x: 7, y: 6, room: 'prefab-home', level: 0}, {type: 'wall', x: 8, y: 6, room: 'prefab-home', level: 0},
	{type: 'door', x: 6, y: 4, room: 'prefab-home', level: 0, open: true}, {type: 'window', x: 3, y: 6, room: 'prefab-home', level: 0, rotation: 'v'},
	{type: 'bed', x: 6, y: 6, room: 'prefab-home', level: 1}, {type: 'chest', x: 4, y: 7, room: 'house:30:6', level: 0, items: {}},
	{type: 'deskLamp', x: 5, y: 3, room: 'prefab-home', level: 0}, {type: 'fire', x: 9, y: 4, room: 'prefab-home', level: 0, fuel: 0}];
roomGrid('the home, ground floor: bed, chest, table, stairs, two walls, an open door, a window, a lamp, a fire',
	{id: 'prefab-home', level: 0, outside: {x: 784, y: 1130}}, furniture);
roomGrid('the home, first floor: only the bed of that floor', {id: 'prefab-home', level: 1, outside: {x: 784, y: 1130}}, furniture);
roomGrid('another house: only its own chest', {id: 'house:30:6', level: 0, outside: {x: 1024, y: 330}}, furniture);
roomGrid('the furniture the home gets on its first entry (game.js:72)', {id: 'prefab-home', level: 0, outside: {x: 784, y: 1130}},
	[{type: 'bed', x: 3, y: 3, room: 'prefab-home', level: 0}, {type: 'chest', x: 8, y: 3, room: 'prefab-home', level: 0, items: {}}]);

// ---------- 5. placement() for the boat and the star beacon near a finished house ----------
// A 5 x 4 house at tiles (30..34, 6..9): floors, walls round the edge with a door at
// (32, 9), roofs on every tile. Dry ground at height 0 (checked below).
function house({door = true, roofs = true} = {}) {
	const b = [];
	for (let x = 30; x <= 34; x++) for (let y = 6; y <= 9; y++) {
		b.push({id: `f${x}:${y}`, type: 'floor', x, y});
		if (roofs || !(x === 32 && y === 7)) b.push({id: `r${x}:${y}`, type: 'roof', x, y});
		const edge = x === 30 || x === 34 || y === 6 || y === 9;
		if (edge) b.push({id: `w${x}:${y}`, type: door && x === 32 && y === 9 ? 'door' : 'wall', x, y});
	}
	return b;
}
for (let x = 30; x <= 34; x++) for (let y = 6; y <= 9; y++) {
	const px = (x + 0.5) * 32, py = (y + 0.5) * 32;
	if (M.inWater(px, py) || M.heightAt(px, py) !== 0) throw new Error('house tile not dry and flat');
}
function placements(label, buildings, build, tiles, inventory) {
	const s = fresh(), log = [], R = makeRunner()(M, I18N, s, [], log);
	s.buildings = clone(buildings); s.player.x = 32.5 * 32; s.player.y = 10.5 * 32;
	Object.assign(s.inventory, inventory);
	R.setBuild(build);
	const answers = [];
	for (const [gx, gy] of tiles) {
		I18N.setLanguage('et'); const r = R.placement((gx + 0.5) * 32, (gy + 0.5) * 32);
		I18N.setLanguage('en'); const ren = R.placement((gx + 0.5) * 32, (gy + 0.5) * 32);
		I18N.setLanguage('et');
		answers.push({gx, gy, valid: r.valid, reason_et: r.reason, reason_en: ren.reason});
	}
	out.placements.push({label, build, player: [s.player.x, s.player.y], inventory, houses: M.findHouses(s.buildings).map(h => h.id), buildings, answers});
}
const RICH = {wood: 60, star: 8, crystal: 4, iron: 6, copper: 4, fiber: 8};
const TILES = [[32, 7], [31, 8], [30, 6], [32, 9], [34, 9], [35, 8], [32, 10], [29, 7]];
placements('the star beacon, finished house', house(), 'beacon', TILES, RICH);
placements('the star beacon, one roof missing (not a finished house)', house({roofs: false}), 'beacon', TILES, RICH);
placements('the star beacon, no door (not a finished house)', house({door: false}), 'beacon', TILES, RICH);
placements('the boat, finished house', house(), 'boat', TILES, RICH);
placements('the boat, one roof missing', house({roofs: false}), 'boat', TILES, RICH);
placements('the star beacon, finished house, bag empty', house(), 'beacon', TILES, {});

// One line per top-level scalar and one line per array element.
const lines = ['{'];
const keys = Object.keys(out);
keys.forEach((k, i) => {
	const v = out[k], comma = i < keys.length - 1 ? ',' : '';
	if (Array.isArray(v)) lines.push(JSON.stringify(k) + ': [\n' + v.map(e => JSON.stringify(e)).join(',\n') + '\n]' + comma);
	else lines.push(JSON.stringify(k) + ': ' + JSON.stringify(v) + comma);
});
lines.push('}');
const json = lines.join('\n').replace(/[\u0080-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_targets.json'), json + '\n');
console.log(`chest runs ${out.chest_runs.length}, target runs ${out.target_runs.length} (${out.target_runs.reduce((n, r) => n + r.steps.length, 0)} steps), garden labels ${out.garden_labels.length}, rooms ${out.rooms.length}, placement sets ${out.placements.length}`);
