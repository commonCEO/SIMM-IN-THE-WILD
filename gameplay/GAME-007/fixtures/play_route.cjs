// GAME-007 ninth slice: three open play items read from browser 0.6 by a
// synthetic pad: the chest menu's single moves and stack moves (also into a
// full bag), the regrowth of resources across world seconds and a sleep, and
// the speed potion drunk from the bag with Simm's speed read before, during
// and after the effect.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/play_route.cjs
// Output: play_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Serving, the synthetic pad and the reading are those of menus_route.cjs. The
// reader appended to the served game.js also returns resources, elapsed,
// worldTick, chestOpen, npcData and bagFeedback. Each record also keeps a game
// read: the bag's non-zero counts, the open chest's items, the toast, the
// effects, the world age, the day and time, and Simm's place. A frame log is a
// requestAnimationFrame callback started from the page after the game's own
// frame callback is queued, so each entry is read after the game's frame.
//
// The world age, the depleted list, the regrowth times, the chests and the bag
// are set by the prepared save. The save edits set interior to null, as
// model.js:9 and leaveHouse do.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = path.join(__dirname, '../evidence');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
const READER = '\n;window.__simm={get state(){return state},get started(){return started},get paused(){return paused},get menuKind(){return menuKind},get death(){return death},get buildType(){return buildType},' +
	'get toastTime(){return toastTime},get tool(){return tool},get language(){return getLanguage()},get inputMode(){return inputMode},get aim(){return aim},get cam(){return cam},get viewport(){return viewport},' +
	'get charge(){return charge},get keys(){return keys},get whaleHeld(){return whaleHeld},get whaleGame(){return whaleGame},get actionCooldown(){return actionCooldown},get menuIndex(){return menuIndex},get last(){return last},get resources(){return resources},get elapsed(){return elapsed},get worldTick(){return worldTick},get chestOpen(){return chestOpen},get npcs(){return npcData},get bagFeedback(){return bagFeedback},get menuIds(){return menuCache.map(b=>b.id||b.dataset.language||b.dataset.key||b.dataset.skill||b.textContent.trim().slice(0,40))}};\n';
const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15};
const golden = JSON.parse(fs.readFileSync(path.join(__dirname, 'browser_saves.json'), 'utf8'));
const baseRaw = golden.title_cases.find(c => c.id === 'save_pad_a').raw;

function prepared(change) {
	const save = JSON.parse(baseRaw);
	change(save.state);
	return JSON.stringify(save);
}

const D = {page: null, browser: null, ctx: null, server: null, errors: [], t0: 0, down: new Set()};
const wait = ms => D.page.waitForTimeout(ms);

function serve() {
	const server = http.createServer((req, res) => {
		const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
		const file = path.join(root, rel);
		if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
		res.writeHead(200, {'content-type': TYPES[path.extname(file)] || 'application/octet-stream'});
		if (rel === '/src/game.js') { res.end(fs.readFileSync(file, 'utf8') + READER); return; }
		fs.createReadStream(file).pipe(res);
	});
	return new Promise(ok => server.listen(0, '127.0.0.1', () => ok(server)));
}

async function open(stored, reducedMotion, viewport = {width: 1280, height: 720}) {
	D.errors = [];
	D.server = await serve();
	D.browser = await chromium.launch(); D.browserVersion = D.browser.version();
	D.ctx = await D.browser.newContext({viewport, deviceScaleFactor: 1, reducedMotion});
	await D.ctx.addInitScript(stored => {
		localStorage.clear();
		for (const [k, v] of Object.entries(stored)) localStorage.setItem(k, v);
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	}, stored);
	D.page = await D.ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e)));
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`, {waitUntil: 'load'});
	await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	D.t0 = Date.now();
}
async function close() { await D.browser.close(); D.server.close(); }

// Every input is also logged in run.inputs: ['pad', [held buttons]],
// ['press', keys], ['click', selector], ['record', label].
function input(x) { if (run) run.inputs.push(x); }
async function setPad() {
	input(['pad', [...D.down].sort((a, b) => a - b)]);
	await D.page.evaluate(down => {
		window.__pad.buttons.forEach((b, i) => { b.pressed = down.includes(i); b.value = b.pressed ? 1 : 0; });
		window.__pad.timestamp = performance.now();
	}, [...D.down]);
}
async function button(i, down) { if (down) D.down.add(i); else D.down.delete(i); await setPad(); }
async function tap(i) { await button(i, true); await wait(120); await button(i, false); await wait(250); }
async function press(keys) { input(['press', keys]); await D.page.keyboard.press(keys); await wait(250); }
async function click(selector) { input(['click', selector]); await D.page.click(selector); await wait(300); }

async function read(statics) {
	return D.page.evaluate(statics => {
		const S = window.__simm;
		const shown = el => !el.closest('.hidden') && el.getClientRects().length > 0;
		const cs = el => { const c = getComputedStyle(el); return {outline: [c.outlineStyle, c.outlineWidth, c.outlineColor, c.outlineOffset], shadow: c.boxShadow}; };
		const desc = el => ({
			tag: el.tagName.toLowerCase(), id: el.id || null, cls: typeof el.className === 'string' ? el.className : null, key: el.dataset?.key || null,
			language: el.dataset?.language || null, skill: el.dataset?.skill || null, filter: el.dataset?.filter || null, recipe: el.dataset?.recipe || null,
			role: el.getAttribute('role'), label: el.getAttribute('aria-label'), title: el.getAttribute('title'), pressed: el.getAttribute('aria-pressed'),
			selected: el.getAttribute('aria-selected'), aria_disabled: el.getAttribute('aria-disabled'), aria_hidden: el.getAttribute('aria-hidden'), live: el.getAttribute('aria-live'),
			tabindex: el.getAttribute('tabindex'), tab_index: el.tabIndex, disabled: !!el.disabled, available: el.dataset?.available ?? null,
			text: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 120), shown: shown(el),
		});
		const sel = '[role],[aria-label],[aria-pressed],[aria-selected],[aria-disabled],[aria-hidden],[aria-live],[tabindex],[title]';
		const all = [...document.querySelectorAll(sel)];
		const svgs = [...document.querySelectorAll('svg')];
		const elements = all.filter(el => el.tagName.toLowerCase() !== 'svg').map(desc);
		const act = document.activeElement;
		const out = {
			started: S.started, paused: S.paused, menu: S.menuKind, language: S.language, tool: S.tool, menu_index: S.menuIndex,
			lang: document.documentElement.lang, title: document.title,
			elements,
			svg: {all: svgs.length, item_icons: svgs.filter(s => s.classList.contains('item-icon')).length, hidden: svgs.filter(s => s.getAttribute('aria-hidden') === 'true').length},
			canvases: [...document.querySelectorAll('canvas')].map(c => ({id: c.id || null, cls: c.className || null, label: c.getAttribute('aria-label'), aria_hidden: c.getAttribute('aria-hidden'), tabindex: c.getAttribute('tabindex'), shown: shown(c)})),
			focus: act ? {...desc(act), ...cs(act)} : null,
			pad_focused: [...document.querySelectorAll('.pad-focused')].map(el => ({...desc(el), ...cs(el)})),
			motion: {reduce: matchMedia('(prefers-reduced-motion: reduce)').matches, title_art: [...document.querySelectorAll('.intro-art canvas')].map(c => getComputedStyle(c).animationName)},
			fuel: document.getElementById('fuelButton') ? document.getElementById('fuelButton').textContent : null,
			modal: (() => { const m = document.getElementById('modal'); return {open: m.open, kind: m.dataset.kind || null, eyebrow: (document.getElementById('modalEyebrow').textContent || '').trim(), title: (document.getElementById('modalTitle').textContent || '').trim()}; })(),
			menu_ids: S.menuIds,
			scroll: (() => {
				const m = document.getElementById('modal'), c = document.getElementById('modalContent');
				if (!m.open || !c) return null;
				const f = document.querySelector('#modal .pad-focused');
				const cont = f ? (f.closest('[data-menu-scroll]') || c) : c;
				const b = cont.getBoundingClientRect(), box = f ? f.getBoundingClientRect() : null;
				return {container: cont.id || cont.className || cont.tagName.toLowerCase(), scroll_top: cont.scrollTop, scroll_height: cont.scrollHeight, client_height: cont.clientHeight,
					bounds: [b.top, b.bottom], focus_box: box ? [box.top, box.bottom] : null, focus: f ? (f.id || f.dataset.language || f.dataset.key || null) : null};
			})(),
			window: [innerWidth, innerHeight],
		};
		if (statics) {
			const texts = [];
			const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement.closest('script,style,canvas') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
			while (walker.nextNode()) { const t = walker.currentNode.textContent; if (t.trim()) texts.push(t); }
			out.texts = texts;
		}
		return out;
	}, statics);
}

const runs = [];
let run = null;
async function record(label, statics = false) {
	input(['record', label]);
	const r = await read(statics);
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, ...r};
	run.steps.push(entry);
	console.log(`  ${entry.at_s}s ${label}: lang ${r.lang} menu ${r.menu} focus ${r.focus ? (r.focus.id || r.focus.tag) : null} modal ${r.modal.kind} ${r.modal.open} ids ${JSON.stringify((r.menu_ids || []).slice(0, 8))} scroll ${JSON.stringify(r.scroll)}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, lang, change, viewport = [1280, 720]) {
	run = {id, about, lang, viewport, inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set();
	run.stored = {};
	if (lang) run.stored['simm-language'] = lang;
	if (change) run.stored['simm-save-v1'] = prepared(change);
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }
const atBench = s => { s.player = {...s.player, x: 1027, y: 952}; s.effects = {}; s.inCave = false; s.interior = null; s.inventory.herbs = 2; };
const atBronkings = s => { s.player = {...s.player, x: 1120, y: 995}; s.effects = {}; s.inCave = false; s.interior = null; };
const atCaveChest = s => { s.inCave = true; s.caveDiscovered = true; s.player = {...s.player, x: 752, y: 1596}; s.camera = 1; s.effects = {}; s.inventory.wood = 12; s.inventory.stone = 5; };
const inBoat = s => { const bx = Math.floor(5660 / 32), by = Math.floor(2096 / 32); s.buildings.push({type: 'boat', x: bx, y: by, id: 'boat-route'}); s.boatId = 'boat-route'; s.player = {...s.player, x: 5660, y: 2096}; s.effects = {}; };

// The stick.
async function axes(a) { input(['axes', a]); await D.page.evaluate(a => { window.__pad.axes = a.slice(); window.__pad.timestamp = performance.now(); }, a); }
async function stick(a, ms) { await axes(a); await wait(ms); await axes([0, 0, 0, 0]); await wait(200); }

async function game() {
	return D.page.evaluate(() => {
		const S = window.__simm, st = S.state, t = document.getElementById('toast');
		const nz = o => Object.fromEntries(Object.entries(o || {}).filter(([, v]) => v));
		return {
			inventory: nz(st.inventory), bag_slots: st.bagSlots,
			used_slots: Object.values(st.inventory).reduce((n, v) => n + Math.ceil(v / 20), 0),
			chest: S.chestOpen ? {...S.chestOpen.items} : null,
			toast: {text: t.textContent, hidden: t.classList.contains('hidden'), time: S.toastTime, writes: window.__toastWrites ? window.__toastWrites.length : null},
			bag_feedback: S.bagFeedback, effects: {...st.effects}, world_age: st.worldAge, day: st.day, time: st.time,
			player: {x: st.player.x, y: st.player.y}, boat: st.boatId, paused: S.paused, menu: S.menuKind,
			focus_key: (document.querySelector('#modal .pad-focused') || {dataset: {}}).dataset.key || null,
			stacks: [...document.querySelectorAll('#modal .storage-stack')].map(b => [b.dataset.key, b.textContent]), rows: [...document.querySelectorAll('#modal .storage-row')].map(b => [b.dataset.key, b.textContent.trim()]),
			hint: document.getElementById('modal').open ? document.querySelector('.modal-hint').textContent : null,
		};
	});
}
// Each write of the toast's text is counted by a MutationObserver (notify sets
// textContent, game.js:123), so a second toast with the same text is seen.
async function watchToast() { await D.page.evaluate(() => { window.__toastWrites = []; new MutationObserver(list => { for (const m of list) if (m.type === 'childList') window.__toastWrites.push(document.getElementById('toast').textContent); }).observe(document.getElementById('toast'), {childList: true}); }); }
async function rec(label, statics = false) { const e = await record(label, statics); e.game = await game(); console.log('    game', JSON.stringify(e.game).slice(0, 260)); return e; }

// The d-pad toward a key in the chest menu. Each tap is recorded.
async function goTo(key) {
	for (let n = 0; n < 12; n++) {
		const g = await game();
		if (g.focus_key === key) return;
		const [d0, id0, s0] = (g.focus_key || '').split(':'), [d1, id1, s1] = key.split(':');
		const ids = await D.page.evaluate(() => window.__simm.menuIds);
		const i0 = ids.indexOf(g.focus_key), i1 = ids.indexOf(key);
		let b;
		if (d0 !== d1) b = d1 === 'out' ? PAD.right : PAD.left;
		else if (id0 !== id1) b = i1 > i0 ? PAD.down : PAD.up;
		else b = s1 ? PAD.right : PAD.left;
		await tap(b);
		await rec(({[PAD.right]: 'right', [PAD.left]: 'left', [PAD.down]: 'down', [PAD.up]: 'up'})[b] + ' toward ' + key);
	}
	throw new Error('no focus on ' + key);
}

// The regrowth picks. Each one is [id, type, regrowth time from the save as an
// offset from the world age, or null for no time].
const W = 5000;
const PICKS = [
	[268, 'herbs', 3], [260, 'wood', 5], [182, 'berries', 200], [101, 'berries', 2000], [52561, 'cactus', 4], [113331, 'sand', 4],
	[8002, 'branch', null], [105, 'wood', null], [10398, 'pebble', null], [148, 'herbs', null],
	[215, 'stone', 3], [60082, 'ironOre', 3], [600, 'ironOre', 3],
	[52, 'wood', 3], [188, 'wood', 3], [10784, 'pebble', 3],
	[94, 'herbs', 3], [49435, 'herbs', 3],
];
const PICK_BUILDINGS = [{type: 'chest', x: 17, y: 38, items: {}, id: 'route-chest-94'}, {type: 'chest', x: 26, y: 49, items: {}, id: 'route-chest-49435'}];
const clearBag = s => { for (const k of Object.keys(s.inventory)) s.inventory[k] = 0; };
const atChest = (bag, items) => s => {
	s.inCave = true; s.caveKind = 'forest'; s.caveDiscovered = true; s.player = {...s.player, x: 752, y: 1596}; s.camera = 1; s.effects = {}; s.interior = null;
	clearBag(s); Object.assign(s.inventory, bag);
	s.dungeonChests = {forest: [{type: 'chest', x: 23, y: 50, items}, {type: 'chest', x: 61, y: 12, items: {ironOre: 4, crystal: 1}}]};
};
const atCampRest = s => {
	s.player = {...s.player, x: 937, y: 934}; s.effects = {}; s.inCave = false; s.interior = null; s.camera = 0;
	s.worldAge = W; s.time = 100;
	s.depleted = PICKS.map(p => p[0]); s.stumpsRemoved = [52, 260];
	s.regrowth = Object.fromEntries(PICKS.filter(p => p[2] !== null).map(p => [p[0], W + p[2]]));
	s.buildings = [...s.buildings, ...PICK_BUILDINGS];
};
const atMeadow = s => { s.player = {...s.player, x: 700, y: 952}; s.effects = {}; s.inCave = false; s.interior = null; s.camera = 0; s.inventory.speedPotion = 2; };

async function picksRead() {
	return D.page.evaluate(ids => {
		const S = window.__simm, st = S.state, by = new Map(S.resources.map(r => [r.id, r]));
		return ids.map(id => { const r = by.get(id); return {id, x: r.x, y: r.y, type: r.type, alive: r.alive, removed: !!r.removed, hp: r.hp, in_cave: !!r.inCave, regrowth: st.regrowth[id] ?? null}; });
	}, PICKS.map(p => p[0]));
}
async function logOn(kind) {
	await D.page.evaluate(({kind, ids}) => {
		window.__frames = []; window.__logging = true;
		const f = t => {
			const S = window.__simm, st = S.state, p = window.__pad;
			const r = {t: Math.round(t * 10) / 10, age: st.worldAge, paused: S.paused, menu: S.menuKind};
			if (kind === 'regrow') {
				const by = new Map(S.resources.map(x => [x.id, x]));
				r.tick = S.worldTick; r.alive = ids.map(id => by.get(id).alive ? 1 : 0); r.regrowth = ids.map(id => st.regrowth[id] ?? null);
			} else { r.lx = p.axes[0]; r.x = st.player.x; r.y = st.player.y; r.speed = st.effects.speed ?? null; r.boat = st.boatId || null; }
			window.__frames.push(r);
			if (window.__logging) requestAnimationFrame(f);
		};
		requestAnimationFrame(f);
	}, {kind, ids: PICKS.map(p => p[0])});
}
async function logOff(name) { run[name] = await D.page.evaluate(() => { window.__logging = false; return window.__frames; }); }
async function untilSpeedBelow(v, limitMs) {
	const t0 = Date.now();
	while (Date.now() - t0 < limitMs) { const s = await D.page.evaluate(() => window.__simm.state.effects.speed || 0); if (s < v) return s; await wait(250); }
	throw new Error('speed did not fall below ' + v);
}

(async () => {
	// Run 1: the chest with room in the bag.
	begin('chest_en', 'English. The save_pad_a save in the forest cave in front of its first chest (752, 1596), camera 1. The bag is set to 25 wood and 5 stone, nothing else; the chest to 45 cloth and 3 water. The pad is in from the start; A continues.', 'en', atChest({wood: 25, stone: 5}, {cloth: 45, water: 3}));
	await open(run.stored, 'no-preference'); await watchToast();
	await tap(PAD.a); await wait(600); await rec('A: the save continues');
	await tap(PAD.a); await wait(300); await rec('A: the chest menu');
	await tap(PAD.a); await wait(300); await rec('A on in:wood: one wood');
	await tap(PAD.x); await wait(300); await rec('X on in:wood: a stack');
	await tap(PAD.x); await wait(300); await rec('X on in:wood: the rest');
	await goTo('in:stone:stack');
	await tap(PAD.a); await wait(300); await rec('A on in:stone:stack: a stack');
	await goTo('out:cloth');
	await tap(PAD.a); await wait(300); await rec('A on out:cloth: one cloth');
	await tap(PAD.x); await wait(300); await rec('X on out:cloth: a stack');
	await goTo('out:cloth:stack');
	await tap(PAD.x); await wait(300); await rec('X on out:cloth:stack: a stack');
	await tap(PAD.a); await wait(300); await rec('A on out:cloth:stack: the rest');
	await tap(PAD.b); await rec('B');
	end(); await close();

	// Run 2: the chest with a full bag.
	begin('chest_full_en', 'English. The save_pad_a save in the forest cave in front of its first chest (752, 1596), camera 1. The bag is set to 380 fiber and 15 cloth, nothing else (20 of 20 slots); the chest to 30 cloth and 3 water. The pad is in from the start; A continues.', 'en', atChest({fiber: 380, cloth: 15}, {cloth: 30, water: 3}));
	await open(run.stored, 'no-preference'); await watchToast();
	await tap(PAD.a); await wait(600); await rec('A: the save continues');
	await tap(PAD.a); await wait(300); await rec('A: the chest menu');
	await goTo('out:cloth');
	await tap(PAD.x); await wait(300); await rec('X on out:cloth: as much as fits');
	await tap(PAD.x); await wait(300); await rec('X on out:cloth: nothing fits');
	await shot('g7_45_chest_full_bag');
	await tap(PAD.a); await wait(300); await rec('A on out:cloth: nothing fits');
	await goTo('out:water');
	await tap(PAD.a); await wait(300); await rec('A on out:water: no free slot');
	await goTo('in:fiber');
	await tap(PAD.x); await wait(300); await rec('X on in:fiber: a stack into the chest');
	await goTo('out:cloth');
	await tap(PAD.x); await wait(300); await rec('X on out:cloth: a stack into the freed slot');
	await tap(PAD.b); await rec('B');
	end(); await close();

	// Run 3: regrowth across world seconds and a sleep.
	begin('regrow_en', 'English. The save_pad_a save at the camp rest place (937, 934), camera 0, world age ' + W + ', time 100. The save lists the 18 picked resources as depleted, wood 52 and 260 as stumps removed, a regrowth time for 14 of them and two chests at tiles (17, 38) and (26, 49). The pad is in from the start; A continues; Simm stands still for 8 seconds; A rests until morning.', 'en', atCampRest);
	run.picks = PICKS.map(([id, type, offset]) => ({id, type, regrowth_from_save: offset === null ? null : W + offset}));
	run.pick_buildings = PICK_BUILDINGS;
	await open(run.stored, 'no-preference'); await watchToast();
	run.npcs = await D.page.evaluate(() => window.__simm.npcs.map(n => ({id: n.id, x: n.x, y: n.y})));
	run.picks_loaded = await picksRead();
	await logOn('regrow');
	await tap(PAD.a); await wait(600); await rec('A: the save continues');
	run.picks_start = await picksRead();
	await wait(8000); await rec('8 seconds standing');
	run.picks_world = await picksRead();
	await logOff('frames');
	await tap(PAD.a); await wait(400); await rec('A: rest until morning');
	run.picks_sleep = await picksRead();
	await wait(1500); await rec('1.5 seconds after');
	run.picks_after = await picksRead();
	end(); await close();

	// Run 4: the speed potion.
	begin('speed_en', 'English. The save_pad_a save on open ground at (700, 952), camera 0, with 2 speed potions added. The pad is in from the start; A continues. The left stick is held at 1, 0 and -1, 0 for 1000 ms each before the potion, during it and after it.', 'en', atMeadow);
	await open(run.stored, 'no-preference'); await watchToast();
	await tap(PAD.a); await wait(600); await rec('A: the save continues');
	await logOn('speed');
	await stick([1, 0, 0, 0], 1000); await stick([-1, 0, 0, 0], 1000); await rec('before: right 1000 ms, left 1000 ms');
	await logOff('frames_before');
	await tap(PAD.view); await wait(300); await rec('View: the bag');
	for (let n = 0; n < 12; n++) { if ((await game()).focus_key === 'speedPotion') break; await tap(PAD.right); await rec('right toward speedPotion'); }
	await tap(PAD.a); await wait(300); await rec('A on speedPotion: the detail');
	await tap(PAD.a); await wait(300); await rec('A on use: the first potion');
	await wait(1000); await rec('1000 ms in the bag');
	await shot('g7_46_speed_potion_used');
	await tap(PAD.b); await rec('B');
	await logOn('speed');
	await stick([1, 0, 0, 0], 1000); await stick([-1, 0, 0, 0], 1000); await rec('during: right 1000 ms, left 1000 ms');
	await logOff('frames_during');
	await tap(PAD.view); await wait(300); await rec('View: the bag');
	await tap(PAD.a); await wait(300); await rec('A on use: the second potion');
	await tap(PAD.b); await rec('B');
	await untilSpeedBelow(1.2, 110000); await rec('standing until under 1.2 seconds are left');
	await logOn('speed');
	await stick([1, 0, 0, 0], 2000); await stick([-1, 0, 0, 0], 1000); await rec('across the end: right 2000 ms, left 1000 ms');
	await logOff('frames_end');
	end(); await close();

	// Run 5: the speed potion in a boat.
	begin('speed_boat_en', 'English. The save_pad_a save in a boat on the sea at (5660, 2096), camera 0, with 2 speed potions added. The pad is in from the start; A continues. The left stick is held at -1, 0 for 1000 ms before and after the potion.', 'en', s => { inBoat(s); s.camera = 0; s.inventory.speedPotion = 2; });
	await open(run.stored, 'no-preference'); await watchToast();
	await tap(PAD.a); await wait(600); await rec('A: the save continues');
	await logOn('speed');
	await stick([-1, 0, 0, 0], 1000); await rec('before: left 1000 ms');
	await logOff('frames_before');
	await tap(PAD.view); await wait(300); await rec('View: the bag');
	for (let n = 0; n < 12; n++) { if ((await game()).focus_key === 'speedPotion') break; await tap(PAD.right); await rec('right toward speedPotion'); }
	await tap(PAD.a); await wait(300); await rec('A on speedPotion: the detail');
	await tap(PAD.a); await wait(300); await rec('A on use: the potion');
	await tap(PAD.b); await rec('B');
	await logOn('speed');
	await stick([-1, 0, 0, 0], 1000); await rec('during: left 1000 ms');
	await logOff('frames_during');
	end(); await close();

	const out = {
		about: 'GAME-007 ninth slice: the chest menu\'s single moves and stack moves, the regrowth of resources across world seconds and a sleep, and the speed potion in play, read from browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad.',
		chromium: D.browserVersion,
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'src/style.css': sha('src/style.css'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'play_route.json'), ascii + '\n');
	console.log('wrote play_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
