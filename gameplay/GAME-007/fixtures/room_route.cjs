// GAME-007 tenth slice: a drop inside a room, read from browser 0.6 by a
// synthetic pad. Inside a two-floor home Simm drops items from the bag, reads
// the target and its label near the way out, the bed, the chest and the
// stairs, picks drops up with A (also with a full bag), goes up and down a
// floor, leaves the home and comes back, and sleeps until a drop has passed
// its lifetime. A second run outdoors reads a drop that carries a room.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/room_route.cjs
// Output: room_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Serving, the synthetic pad and the save edits are those of menus_route.cjs.
// The reader appended to the served game.js also returns chestOpen,
// bagFeedback, currentTarget (set by updateHUD each frame, game.js:481),
// targetLock and elapsed. Each record keeps a game read: the room and floor,
// Simm's place and aim, the target and the lock, the prompt line, every drop,
// the room's furniture on this floor, the bag, the open chest, the toast, the
// world age, the day and the time. A frame log is a requestAnimationFrame
// callback started from the page after the game's own frame callback is
// queued, so each entry is read after the game's frame; it keeps the place,
// aim, floor, target, lock and an index into the list of drop sets seen.
//
// PREPARED STATE (said again in each run's about): the save_pad_a save with
// the home at level 2 on its 0.6 plot (two floors), the home's bed and chest
// on the first floor with 40 cloth in the chest, the bag, the world age, the
// time and the drops set by the save edit. The save edits set interior to
// null, as model.js:9 and leaveHouse do. Everything after A continues is pad
// input.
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
	'get charge(){return charge},get keys(){return keys},get whaleHeld(){return whaleHeld},get whaleGame(){return whaleGame},get actionCooldown(){return actionCooldown},get menuIndex(){return menuIndex},get last(){return last},get chestOpen(){return chestOpen},get bagFeedback(){return bagFeedback},get currentTarget(){return currentTarget},get targetLock(){return targetLock},get elapsed(){return elapsed},get menuIds(){return menuCache.map(b=>b.id||b.dataset.language||b.dataset.key||b.dataset.skill||b.textContent.trim().slice(0,40))}};\n';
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
async function axes(a) { input(['axes', a.map(v => Math.round(v * 1000) / 1000)]); await D.page.evaluate(a => { window.__pad.axes = a.slice(); window.__pad.timestamp = performance.now(); }, a); }
async function stick(a, ms) { await axes(a); await wait(ms); await axes([0, 0, 0, 0]); await wait(200); }

async function game() {
	return D.page.evaluate(() => {
		const S = window.__simm, st = S.state, t = document.getElementById('toast'), q = document.getElementById('interaction');
		const nz = o => Object.fromEntries(Object.entries(o || {}).filter(([, v]) => v));
		const ct = S.currentTarget, tl = S.targetLock;
		return {
			interior: st.interior ? {id: st.interior.id, level: st.interior.level || 0} : null,
			player: {x: st.player.x, y: st.player.y}, aim: {x: S.aim.x, y: S.aim.y},
			target: ct ? {kind: ct.kind, x: ct.x, y: ct.y, d: ct.d ?? null, label: ct.label} : null,
			lock: tl ? {kind: tl.kind, x: tl.x, y: tl.y} : null,
			prompt: {text: q.textContent, hidden: q.classList.contains('hidden'), target: q.dataset.target},
			drops: JSON.parse(JSON.stringify(st.drops)),
			scene: st.interior ? st.roomItems.filter(b => (b.room || null) === st.interior.id && (b.level || 0) === (st.interior.level || 0)).map(b => ({type: b.type, x: b.x, y: b.y})) : null,
			inventory: nz(st.inventory), bag_slots: st.bagSlots,
			used_slots: Object.values(st.inventory).reduce((n, v) => n + Math.ceil(v / 20), 0),
			chest: S.chestOpen ? {...S.chestOpen.items} : null,
			toast: {text: t.textContent, hidden: t.classList.contains('hidden'), time: S.toastTime, writes: window.__toastWrites ? window.__toastWrites.length : null},
			bag_feedback: S.bagFeedback, world_age: st.worldAge, day: st.day, time: st.time, home: {...st.home},
			paused: S.paused, menu: S.menuKind,
			focus_key: (document.querySelector('#modal .pad-focused') || {dataset: {}}).dataset.key || null,
		};
	});
}
// Each write of the toast's text is counted by a MutationObserver (notify sets
// textContent, game.js:123), so a second toast with the same text is seen.
async function watchToast() { await D.page.evaluate(() => { window.__toastWrites = []; new MutationObserver(list => { for (const m of list) if (m.type === 'childList') window.__toastWrites.push(document.getElementById('toast').textContent); }).observe(document.getElementById('toast'), {childList: true}); }); }
async function rec(label) {
	input(['record', label]);
	const g = await game();
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, game: g};
	run.steps.push(entry);
	const p = g.player, tg = g.target;
	console.log(`  ${entry.at_s}s ${label}: ${g.interior ? g.interior.id + '/' + g.interior.level : 'out'} (${p.x.toFixed(1)}, ${p.y.toFixed(1)}) aim (${g.aim.x.toFixed(2)}, ${g.aim.y.toFixed(2)}) target ${tg ? tg.kind + ' ' + tg.label : '-'} lock ${g.lock ? g.lock.kind : '-'} prompt "${g.prompt.text}" drops ${g.drops.map(d => d.id + '@' + Math.round(d.x) + ',' + Math.round(d.y) + '/' + (d.room || '-') + d.level).join(' ')} bag ${JSON.stringify(g.inventory)} slots ${g.used_slots} toast "${g.toast.hidden ? '' : g.toast.text}" menu ${g.menu} focus ${g.focus_key} age ${g.world_age.toFixed(1)} time ${g.time.toFixed(1)} day ${g.day}`);
	return entry;
}

// The frame log. Drop sets are kept once each; a frame holds the index.
async function logOn() {
	await D.page.evaluate(() => {
		// Each log has its own loop: a loop from an earlier log stops at its
		// next callback, before it writes anything.
		window.__frames = []; window.__logging = true; window.__dropSets = window.__dropSets || [];
		const gen = window.__gen = (window.__gen || 0) + 1;
		const f = t => {
			if (window.__gen !== gen || !window.__logging) return;
			const S = window.__simm, st = S.state, p = window.__pad, ct = S.currentTarget, tl = S.targetLock;
			const key = JSON.stringify(st.drops);
			let ds = window.__dropSets.indexOf(key);
			if (ds < 0) { window.__dropSets.push(key); ds = window.__dropSets.length - 1; }
			window.__frames.push({t: Math.round(t * 10) / 10, age: st.worldAge, time: st.time, day: st.day, x: st.player.x, y: st.player.y, ax: S.aim.x, ay: S.aim.y,
				lv: st.interior ? st.interior.level || 0 : -1, sx: p.axes[0], sy: p.axes[1], p: S.paused, m: S.menuKind,
				tk: ct ? ct.kind : null, tx: ct ? ct.x : null, ty: ct ? ct.y : null, lk: tl ? tl.kind : null, lx: tl ? tl.x : null, ly: tl ? tl.y : null, ds});
			requestAnimationFrame(f);
		};
		requestAnimationFrame(f);
	});
}
const frames = {};
async function logOff(name) { frames[name] = await D.page.evaluate(() => { window.__logging = false; return window.__frames; }); run.frames = run.frames || {}; run.frames[name] = frames[name]; }

// Walking. The stick points at the goal every 40 ms until Simm is within
// reach; a goal is reached by one straight leg when only x or y differs.
async function walkTo(x, y, reach = 3, limitMs = 8000) {
	const t0 = Date.now();
	while (Date.now() - t0 < limitMs) {
		const p = await D.page.evaluate(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
		const dx = x - p.x, dy = y - p.y, n = Math.hypot(dx, dy);
		if (n < reach) { await axes([0, 0, 0, 0]); await wait(200); return p; }
		await axes([dx / n, dy / n, 0, 0]);
		await wait(40);
	}
	await axes([0, 0, 0, 0]); await wait(200);
	throw new Error(`did not reach (${x}, ${y})`);
}
// Hold the stick until Simm has not moved for 300 ms.
async function holdUntilStill(a, limitMs = 4000) {
	await axes(a);
	const t0 = Date.now();
	let last = null, still = 0;
	while (Date.now() - t0 < limitMs) {
		await wait(50);
		const p = await D.page.evaluate(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
		if (last && Math.hypot(p.x - last.x, p.y - last.y) < 0.3) still++; else still = 0;
		last = p;
		if (still >= 6) break;
	}
	await axes([0, 0, 0, 0]); await wait(200);
}
async function walkUntil(a, test, limitMs = 6000) {
	await axes(a);
	const t0 = Date.now();
	while (Date.now() - t0 < limitMs) {
		const p = await D.page.evaluate(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
		if (test(p)) break;
		await wait(20);
	}
	await axes([0, 0, 0, 0]); await wait(200);
}

// Menus by the d-pad. Each tap is recorded.
async function focusTo(key, label) {
	for (let n = 0; n < 40; n++) {
		const g = await game();
		if (g.focus_key === key) return;
		// The d-pad moves by the buttons' places (moveMenu, game.js:173), so
		// the direction is read from the focused button and the goal.
		const r = await D.page.evaluate(key => {
			const f = document.querySelector('#modal .pad-focused'), goal = [...document.querySelectorAll('#modal [data-key]')].find(b => b.dataset.key === key);
			if (!f || !goal) return null;
			const a = f.getBoundingClientRect(), z = goal.getBoundingClientRect();
			return {dx: z.left - a.left, dy: z.top - a.top};
		}, key);
		if (!r) throw new Error('no ' + key);
		const b = Math.abs(r.dy) > 8 ? (r.dy > 0 ? PAD.down : PAD.up) : (r.dx > 0 ? PAD.right : PAD.left);
		await tap(b);
		await rec(({[PAD.right]: 'right', [PAD.left]: 'left', [PAD.down]: 'down', [PAD.up]: 'up'})[b] + ' toward ' + key + (label ? ' (' + label + ')' : ''));
	}
	throw new Error('no focus on ' + key);
}
async function bagDrop(id) {
	await tap(PAD.view); await wait(300); await rec('View: the bag');
	await focusTo(id);
	await tap(PAD.a); await wait(300); await rec('A on ' + id + ': the detail');
	await focusTo('drop:' + id);
	await tap(PAD.a); await wait(300); await rec('A on drop:' + id + ': one ' + id + ' dropped');
	await tap(PAD.b); await wait(300); await rec('B');
	if ((await game()).menu) { await tap(PAD.b); await wait(300); await rec('B'); }
}
async function goTo(key) {
	for (let n = 0; n < 12; n++) {
		const g = await game();
		if (g.focus_key === key) return;
		const [d0, id0] = (g.focus_key || '').split(':'), [d1, id1, s1] = key.split(':');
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
async function pressA(label) { await tap(PAD.a); await wait(300); return rec(label); }
async function until(test, limitMs, what) {
	const t0 = Date.now();
	while (Date.now() - t0 < limitMs) { if (await D.page.evaluate(test)) return; await wait(100); }
	throw new Error('timed out: ' + what);
}

const W = 5000;
const clearBag = s => { for (const k of Object.keys(s.inventory)) s.inventory[k] = 0; };
const ROOM = 'prefab-home';
const atDoor = s => {
	s.player = {...s.player, x: 784, y: 1112}; s.camera = 0; s.inCave = false; s.interior = null; s.effects = {}; s.boatId = null;
	s.home = {level: 2, x: 24, y: 33, order: null};
	s.roomItems = [...(s.roomItems || []).filter(b => b.room !== ROOM), {type: 'bed', x: 3, y: 3, room: ROOM, level: 0}, {type: 'chest', x: 8, y: 3, room: ROOM, level: 0, items: {cloth: 40}}];
	clearBag(s); Object.assign(s.inventory, {fiber: 340, wood: 3, stone: 1}); s.bagSlots = 20;
	s.worldAge = W; s.time = 10;
	s.drops = [{id: 'berries', amount: 1, x: 96, y: 176, inCave: false, caveKind: 'forest', room: ROOM, level: 0, expires: W + 8}];
};
const atMeadow = s => {
	s.player = {...s.player, x: 700, y: 952}; s.camera = 0; s.inCave = false; s.interior = null; s.effects = {}; s.boatId = null;
	s.worldAge = W; s.time = 10;
	s.drops = [
		{id: 'stone', amount: 1, x: 700, y: 930, inCave: false, caveKind: 'forest', room: ROOM, level: 0, expires: W + 600},
		{id: 'wood', amount: 1, x: 720, y: 952, inCave: false, caveKind: 'forest', room: null, level: 0, expires: W + 600},
	];
};
const dropsIn = () => window.__simm.state.drops.map(d => d.id);

(async () => {
	// Run 1: inside the home.
	begin('room_en', 'English. PREPARED STATE: the save_pad_a save in front of the home door (784, 1112), camera 0, with the home at level 2 on its 0.6 plot (tile 24, 33), the bed at tile (3, 3) and the chest at tile (8, 3) on the first floor with 40 cloth in the chest, the bag set to 340 fiber, 3 wood and 1 stone (19 of 20 slots), world age ' + W + ', time 10, and one drop: 1 berries in the home on the first floor at (96, 176) with expires ' + (W + 8) + '. The pad is in from the start; A continues; everything after is pad input.', 'en', atDoor);
	await open(run.stored, 'no-preference'); await watchToast();
	run.loaded = await game();
	await pressA('A: the save continues');
	await pressA('A at the door: into the home');
	await logOn(); await until(() => !window.__simm.state.drops.length, 20000, 'the berries'); await wait(300); await logOff('expire');
	await rec('standing until the berries are gone');

	await logOn(); await walkTo(90, 240); await logOff('to_keeper'); await rec('walked left to (90, 240)');
	await bagDrop('fiber');
	await logOn(); await walkTo(192, 240); await walkTo(192, 176); await logOff('to_middle'); await rec('walked to the middle (192, 176)');
	await bagDrop('wood');
	await logOn(); await walkUntil([0, 1, 0, 0], p => p.y >= 206); await walkUntil([0, -1, 0, 0], p => p.y <= 166); await logOff('range'); await rec('down to 206 and back up to 166');
	await pressA('A: the wood in the middle');

	await logOn(); await walkTo(116, 180); await holdUntilStill([0, -1, 0, 0]); await logOff('to_bed'); await rec('below the bed, stick north until Simm stops');
	await shot('g7_47_room_below_bed');
	await bagDrop('wood');
	await logOn(); await wait(300); await logOff('bed_after_drop'); await rec('the wood dropped on the bed');
	await logOn(); await wait(200); await tap(PAD.a); await wait(600); await logOff('bed_a'); await rec('A below the bed');
	await logOn(); await walkTo(116, 150); await walkTo(156, 150); await walkTo(156, 112); await stick([-1, 0, 0, 0], 60); await wait(200); await logOff('bedside'); await rec('right of the bed, facing left');
	await pressA('A right of the bed');

	await logOn(); await walkTo(156, 180); await walkTo(268, 180); await holdUntilStill([0, -1, 0, 0]); await logOff('to_chest'); await rec('below the chest, stick north until Simm stops');
	await bagDrop('stone');
	await logOn(); await wait(300); await logOff('chest_after_drop'); await rec('the stone dropped under the chest');
	await pressA('A below the chest: the chest menu');
	await goTo('out:cloth');
	await tap(PAD.x); await wait(300); await rec('X on out:cloth: a stack');
	await tap(PAD.a); await wait(300); await rec('A on out:cloth: one cloth');
	await tap(PAD.b); await wait(300); await rec('B');
	await logOn(); await walkTo(236, 126); await walkTo(236, 106); await holdUntilStill([1, 0, 0, 0]); await logOff('chest_side'); await rec('left of the chest, stick east until Simm stops');
	await shot('g7_48_room_left_of_chest');
	await pressA('A left of the chest: the stone with a full bag');
	await logOn(); await walkTo(236, 176); await walkTo(192, 176); await logOff('to_middle_full'); await rec('walked to the middle (192, 176)');
	await bagDrop('wood');
	await pressA('A: the wood in the middle with a full bag');
	await logOn(); await walkTo(268, 176); await holdUntilStill([0, -1, 0, 0]); await logOff('to_chest_again'); await rec('below the chest again');
	await pressA('A below the chest: the chest menu');
	await goTo('in:cloth');
	await tap(PAD.a); await wait(300); await rec('A on in:cloth: one cloth into the chest');
	await tap(PAD.b); await wait(300); await rec('B');
	await logOn(); await walkTo(236, 126); await walkTo(236, 106); await holdUntilStill([1, 0, 0, 0]); await logOff('chest_side_again'); await rec('left of the chest again');
	await pressA('A left of the chest: the stone with a free slot');

	await logOn(); await walkTo(236, 208); await walkTo(262, 208); await logOff('to_stairs'); await rec('walked to (262, 208) left of the stairs');
	await pressA('A at the stairs');
	await bagDrop('wood');
	await logOn(); await wait(300); await logOff('floor2_after_drop'); await rec('the wood dropped on the second floor');
	await logOn(); await walkTo(192, 250); await logOff('floor2_to_exit'); await rec('walked to (192, 250) on the second floor');
	await pressA('A on the second floor: down');
	await shot('g7_49_room_first_floor_after_down');
	await pressA('A on the first floor: outside');
	await logOn(); await wait(1000); await logOff('outside'); await rec('outside for a second');
	await pressA('A at the door: into the home again');
	await logOn(); await walkTo(262, 240); await walkTo(262, 208); await logOff('to_stairs_again'); await rec('walked to (262, 208) again');
	await pressA('A at the stairs');
	await shot('g7_50_room_second_floor_drop');
	await pressA('A on the second floor: the wood');
	await logOn(); await walkTo(192, 250); await logOff('floor2_to_exit_again'); await rec('walked to (192, 250) on the second floor');
	await pressA('A on the second floor: down');

	await logOn(); await walkTo(116, 180); await holdUntilStill([0, -1, 0, 0]); await logOff('to_bed_again'); await rec('below the bed again');
	for (let n = 1; n <= 2; n++) {
		if (!(await D.page.evaluate(() => window.__simm.state.drops.some(d => d.id === 'fiber')))) break;
		await logOn(); await wait(200); await tap(PAD.a); await wait(800); await logOff('sleep_' + n); await rec('A below the bed: rest, night ' + n);
	}
	run.drop_sets = await D.page.evaluate(() => window.__dropSets.map(s => JSON.parse(s)));
	end(); await close();

	// Run 2: a drop that carries a room, outdoors.
	begin('outdoor_en', 'English. PREPARED STATE: the save_pad_a save on open ground at (700, 952), camera 0, world age ' + W + ', time 10, and two drops: 1 stone with room prefab-home, level 0, at (700, 930) and 1 wood with no room at (720, 952), both with expires ' + (W + 600) + '. The pad is in from the start; A continues.', 'en', atMeadow);
	await open(run.stored, 'no-preference'); await watchToast();
	run.loaded = await game();
	await pressA('A: the save continues');
	await logOn(); await walkTo(700, 936); await logOff('to_room_drop'); await rec('walked to (700, 936), 6 px from the stone');
	await shot('g7_51_room_drop_outdoors');
	await pressA('A next to the stone');
	await logOn(); await wait(300); await logOff('after'); await rec('after');
	run.drop_sets = await D.page.evaluate(() => window.__dropSets.map(s => JSON.parse(s)));
	end(); await close();

	const out = {
		about: 'GAME-007 tenth slice: a drop inside a room, read from browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad: drops from the bag inside a two-floor home, the target and its label near the way out, the bed, the chest and the stairs, picking up with A also with a full bag, the floors, leaving and coming back, the drop lifetime across two nights, and a drop with a room outdoors.',
		chromium: D.browserVersion,
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'src/style.css': sha('src/style.css'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'room_route.json'), ascii + '\n');
	console.log('wrote room_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
