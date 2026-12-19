// GAME-006 third slice: fishing and the cave discovery, from the browser 0.6
// code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22:
//   node gameplay/GAME-006/fixtures/browser_events.mjs
// Output: browser_events.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: WORLD, inWater, addItem, gainXP,
//   freshState, names, tools; tr() and localizedData() from src/i18n.js
//   (Estonian, the game's default).
// - Real, copied at run time out of src/game.js as exact text (each found
//   exactly once): selectTool (:341), cycleTool (:342), addOrDrop (:345),
//   showPickup (:344), beginAction (:400), shorePoint (:421), beginFishing
//   (:422), the cave discovery statement of the world second (:506) and the
//   fishing statement of update() (:511). They run inside one function with
//   the names they read: state, the player p, dt, fishing, tool, charge,
//   started, paused, death and buildType.
// - Stand-ins: notify, save, sound, refresh and attack only record that they
//   ran. rotateBuild is not reached (buildType stays null). The world second's
//   other statements (the rainbow, regrowth, creature returns) and the rest of
//   update() are not run; each step below runs only the copied statements.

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
I18N.setLanguage('et');
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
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
// A function or an if statement: from its head to the brace that closes its
// first block (neither copied statement has an else).
function fn(head) { const at = once(head); return {line: lineOf(at), text: gameText.slice(at, braceEnd(gameText.indexOf('{', at)) + 1)}; }
const stmt = fn;
const COPY = {
	selectTool: fn('function selectTool(i){'),
	cycleTool: fn('function cycleTool(d){'),
	showPickup: fn('function showPickup(id,n,'),
	addOrDrop: fn('function addOrDrop(id,n,'),
	beginAction: fn('function beginAction(){'),
	shorePoint: fn('function shorePoint(){'),
	beginFishing: fn('function beginFishing(){'),
	caveDiscovery: stmt('if(isOutside()&&!state.caveDiscovered&&Math.hypot(p.x-cave.x,p.y-cave.y)<160){'),
	fishingTick: stmt('if(fishing){fishing.time+=dt;'),
};

const names = I18N.localizedData(M.names), tools = I18N.localizedData(M.tools);
function makeRunner() {
	const body = `
		const tr = I.tr, state = S, water = M.inWater, addItem = M.addItem, gainXP = M.gainXP, cave = M.WORLD.cave;
		const names = N, tools = T, pickups = [];
		let fishing = null, charge = null, tool = 0, started = true, paused = false, death = null, buildType = null;
		const notify = m => log.push(['notify', tr(m)]), save = () => log.push(['save']), sound = id => log.push(['sound', id]);
		const refresh = () => {}, attack = () => log.push(['attack', tools[tool].id]), rotateBuild = () => log.push(['rotateBuild']);
		const isOutside = () => !state.inCave && !state.interior;
		${COPY.selectTool.text}
		${COPY.cycleTool.text}
		${COPY.showPickup.text}
		${COPY.addOrDrop.text}
		${COPY.beginAction.text}
		${COPY.shorePoint.text}
		${COPY.beginFishing.text}
		return {
			shorePoint, beginFishing, beginAction, selectTool, cycleTool, pickups,
			second() { const p = state.player; ${COPY.caveDiscovery.text} },
			tick(dt) { const p = state.player; ${COPY.fishingTick.text} },
			get fishing() { return fishing; }, set fishing(v) { fishing = v; },
			get tool() { return tool; }, set tool(v) { tool = v; },
			set paused(v) { paused = v; }, set death(v) { death = v; },
		};`;
	return new Function('S', 'M', 'I', 'N', 'T', 'log', body);
}

// Land on the camp lake's east shore: the rod's first water from (720, 608) is
// 50 px west, on the fourth ring (20, 30, 40, 50).
const LAKE = {x: 720, y: 608};
function world(over = {}) {
	const s = M.freshState();
	s.player = {x: LAKE.x, y: LAKE.y, face: 1, walk: 0};
	s.tools = ['hand', 'axe', 'pickaxe', 'bow', 'torch', 'rod'];
	s.inCave = false; s.interior = null; s.worldAge = 1000;
	for (const [k, v] of Object.entries(over)) {
		if (k === 'inventory') Object.assign(s.inventory, v);
		else if (k === 'skills') Object.assign(s.skills, v);
		else s[k] = v;
	}
	return s;
}
const r3 = v => Math.round(v * 1e6) / 1e6;
function snapshot(S, R) {
	const f = R.fishing;
	return {fishing: f ? {x: f.x, y: f.y, time: f.time, origin: {...f.origin}} : null, tool: tools[R.tool].id,
		fish: S.inventory.fish, xp: S.xp, level: S.level, points: S.points,
		drops: S.drops.map(d => ({...d})), pickups: R.pickups.map(p => ({...p}))};
}

// 1. shorePoint at many places. Rings of points around each water body and
//    the coast, a random spread over the map, a cave and a room.
const shore = [];
let seed = 11;
const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
{
	const S = world(), R = makeRunner()(S, M, I18N, names, tools, []);
	const ask = (x, y) => { S.player.x = x; S.player.y = y; const a = R.shorePoint(); shore.push([x, y, a ? a.x : null, a ? a.y : null]); };
	const bodies = [[15 * 32, 19 * 32, 6 * 32 + 90, Math.sqrt(65) * 32 + 90], [53 * 32, 39 * 32, Math.sqrt(32) * 32 + 90, Math.sqrt(27) * 32 + 90], [110 * 32, 65 * 32, 56 + 90, 56 + 90]];
	for (const [cx, cy, ax, ay] of bodies) for (let i = 0; i < 900; i++) {
		const a = rnd() * Math.PI * 2, k = 0.55 + rnd() * 0.45;
		ask(Math.round((cx + Math.cos(a) * ax * k) * 4) / 4, Math.round((cy + Math.sin(a) * ay * k) * 4) / 4);
	}
	for (let i = 0; i < 1200; i++) {
		const y = Math.round((40 + rnd() * (M.WORLD.height * 32 - 80)) * 4) / 4;
		let tx = 0; while (tx < M.WORLD.width && !M.inWater((tx + .5) * 32, y)) tx++;
		ask(Math.round((tx * 32 - 100 + rnd() * 140) * 4) / 4, y);
	}
	for (let i = 0; i < 800; i++) ask(Math.round(rnd() * M.WORLD.width * 32 * 4) / 4, Math.round(rnd() * M.WORLD.height * 32 * 4) / 4);
	S.inCave = true; S.player.x = LAKE.x; S.player.y = LAKE.y; shore.push(['inCave', LAKE.x, LAKE.y, R.shorePoint()]);
	S.inCave = false; S.interior = {id: 'room', level: 0}; shore.push(['interior', LAKE.x, LAKE.y, R.shorePoint()]);
}

// 2. Fishing timelines. Each step is one call; `tick` steps run the :511
//    statement with the given dt and may move Simm first.
function timeline(name, over, steps) {
	const S = world(over), log = [], R = makeRunner()(S, M, I18N, names, tools, log);
	R.tool = tools.findIndex(t => t.id === (over.startTool || 'rod'));
	const out = [];
	for (const st of steps) {
		const n0 = log.length;
		const [op, a, b] = st;
		let frames = 0;
		if (op === 'cast') R.beginFishing();
		else if (op === 'action') R.beginAction();
		else if (op === 'select') R.selectTool(a);
		else if (op === 'cycle') R.cycleTool(a);
		else if (op === 'move') { S.player.x += a; S.player.y += b; }
		else if (op === 'set') Object.assign(S, a);
		else if (op === 'tick') { R.tick(a); frames = 1; }
		else if (op === 'ticks') { // a frames of dt b, stopping when the cast ends
			while (frames < a && R.fishing) { R.tick(b); frames++; }
		}
		out.push({step: st, frames, log: log.slice(n0), after: snapshot(S, R)});
	}
	return {name, over, steps: out};
}
const full = {inventory: {}}; // 20 kinds of one item each fill the 20 slots
['wood', 'stone', 'berries', 'herbs', 'fiber', 'bone', 'cloth', 'fang', 'fur', 'gold', 'banana', 'salve', 'crystal', 'star', 'meat', 'roast', 'stew', 'ironOre', 'copperOre', 'iron'].forEach(k => full.inventory[k] = 1);
const fullWithFish = {inventory: {...full.inventory, iron: 0, fish: 5}};
const fullFishStack = {inventory: {...full.inventory, iron: 0, fish: 19}};
const timelines = [
	timeline('cast, wait at 1/60 s frames, catch', {}, [['cast'], ['ticks', 400, 1 / 60]]),
	timeline('cast, wait at 0.05 s frames, catch', {}, [['cast'], ['ticks', 400, 0.05]]),
	timeline('cast, one 3 s frame', {}, [['cast'], ['tick', 3]]),
	timeline('cast, 2.999 s then 0.001 s', {}, [['cast'], ['tick', 2.999], ['tick', 0.001]]),
	timeline('move exactly 12 px east, the cast stays', {}, [['cast'], ['move', 12, 0], ['tick', 0.5], ['ticks', 400, 0.05]]),
	timeline('move 9.6 by 7.2 px, just over 12 px after rounding, the cast ends', {}, [['cast'], ['move', 9.6, 7.2], ['tick', 0.5]]),
	timeline('move 12.01 px, the cast ends', {}, [['cast'], ['move', 12.01, 0], ['tick', 0.5]]),
	timeline('move 20 px and back before the tick, the cast stays', {}, [['cast'], ['move', 20, 0], ['move', -20, 0], ['tick', 0.5]]),
	timeline('the rod again puts it away', {}, [['cast'], ['tick', 1], ['action'], ['tick', 5]]),
	timeline('Space or RT with the rod casts', {}, [['action'], ['ticks', 400, 0.05]]),
	timeline('no water near', {set: null}, [['set', {player: {x: 992, y: 992, face: 1, walk: 0}}], ['cast'], ['action']]),
	timeline('in the cave', {inCave: true}, [['cast']]),
	timeline('in a room', {interior: {id: 'room', level: 0}}, [['cast']]),
	timeline('Kalameister gives 2 fish', {skills: {angler: 1}}, [['cast'], ['tick', 3]]),
	timeline('a full bag drops the fish at the feet', full, [['cast'], ['tick', 3]]),
	timeline('a full bag with fish in it keeps the catch', fullWithFish, [['cast'], ['tick', 3]]),
	timeline('a full bag with 19 fish and Kalameister drops both', {...fullFishStack, skills: {angler: 1}}, [['cast'], ['tick', 3]]),
	timeline('8 XP crosses a level', {xp: 30}, [['cast'], ['tick', 3]]),
	timeline('a number key ends the cast', {}, [['cast'], ['select', 1], ['tick', 5]]),
	timeline('a number key for a tool not made', {tools: ['hand', 'rod']}, [['cast'], ['select', 2], ['tick', 5]]),
	timeline('LB or RB keeps the cast and the catch', {}, [['cast'], ['cycle', 1], ['tick', 1], ['action'], ['tick', 2]]),
	timeline('in the boat at sea', {}, [['set', {player: {x: 5300, y: 2096, face: 1, walk: 0}, boatId: 'b1'}], ['cast'], ['tick', 3]]),
	timeline('cast with the axe selected swings', {startTool: 'axe'}, [['action'], ['tick', 5]]),
];

// 3. The cave discovery (:506): distances around 160 px in 16 directions, a
//    random spread within 220 px, indoors, and already found.
const discovery = [];
{
	const S = world(), log = [], R = makeRunner()(S, M, I18N, names, tools, log);
	const at = (x, y, over = {}) => {
		S.caveDiscovered = false; S.inCave = false; S.interior = null; Object.assign(S, over);
		S.player.x = x; S.player.y = y; log.length = 0; R.second();
		discovery.push([x, y, over.inCave ? 'inCave' : over.interior ? 'interior' : over.caveDiscovered ? 'found' : '', S.caveDiscovered, log.slice()]);
	};
	const c = M.WORLD.cave;
	for (let a = 0; a < 16; a++) for (const d of [159.99, 160, 160.01]) at(c.x + Math.cos(a * Math.PI / 8) * d, c.y + Math.sin(a * Math.PI / 8) * d);
	at(c.x + 160, c.y); at(c.x, c.y - 160); at(c.x + 96, c.y + 128); at(c.x + 96.01, c.y + 128);
	for (let i = 0; i < 600; i++) at(Math.round((c.x - 220 + rnd() * 440) * 4) / 4, Math.round((c.y - 220 + rnd() * 440) * 4) / 4);
	at(c.x, c.y + 40, {inCave: true}); at(c.x, c.y + 40, {interior: {id: 'room', level: 0}}); at(c.x, c.y + 40, {caveDiscovered: true});
}

const out = {
	generator: 'gameplay/GAME-006/fixtures/browser_events.mjs',
	node: process.version,
	source_sha256: {'src/game.js': sha('game.js'), 'src/model.js': sha('model.js'), 'src/i18n.js': sha('i18n.js')},
	copied: COPY,
	lake_start: LAKE,
	cave: M.WORLD.cave,
	tools: tools.map(t => t.id),
	full_bag: full.inventory,
	shore_points: shore,
	timelines,
	cave_discovery: discovery,
};
const ascii = JSON.stringify(out).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_events.json'), ascii + '\n');
const found = shore.filter(s => typeof s[0] === 'number' && s[2] !== null).length;
console.log('shore points', shore.length, 'with water near', found);
for (const t of timelines) console.log(t.name, '|', t.steps.map(s => s.frames + ':' + s.log.map(l => l[0] === 'notify' ? 'N' : l[0][0]).join('')).join(' '), '| fish', t.steps.at(-1).after.fish, 'xp', t.steps.at(-1).after.xp, 'drops', t.steps.at(-1).after.drops.length);
console.log('discovery', discovery.length, 'found', discovery.filter(d => d[3] && d[2] === '').length);
console.log('sha', crypto.createHash('sha256').update(ascii + '\n').digest('hex').slice(0, 12));
