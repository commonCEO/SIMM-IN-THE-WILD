// Pad driver for the GAME-006 browser 0.6 boat route: a copy of
// gameplay/GAME-005C/fixtures/pad_driver.cjs with one change, two more
// read-only getters in READER: aim (the module's aim vector) and targetLock
// (the kind and position of the target chooseTarget holds). Both are read for
// the competing-target records; nothing is written through them.
//
// The GAME-005C header follows.
//
// Shared pad driver for browser 0.6 player paths.
//
// Serves this repository on a local port, opens src/index.html in headless
// Chromium with an empty localStorage and one synthetic standard-mapping pad,
// and gives a route script small helpers that press buttons, move the left
// stick and read the game state. fresh_start_path.cjs keeps its own copy of the
// same helpers as recorded; first_house_bridge.cjs and full_bag_case.cjs use
// this file.
//
// Reading the state: the served copy of src/game.js gets one line appended that
// puts read-only getters for the module's own variables on window.__simm, plus
// two read-only map queries used for route planning: nav.blocked, the game's own
// blocked() test, and nav.height, the game's heightAt(). Nothing in the game's
// code is changed and nothing is written through these; the pad is the only
// input. src/ is not edited.
//
// Route planning: walkPath() asks the page for a breadth-first route on a 16 px
// grid that the game's blocked() allows and that never climbs (heightAt may stay
// level or drop, as src/model.js canStep allows without a jump), keeping 190 px
// from the home of every live predator outdoors, then steers the left stick
// along it. Outdoors the camera starts at quarter 0, so stick
// directions are world directions; the script never turns the camera.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');

const READER = '\n;window.__simm={get state(){return state},get resources(){return resources},get zombies(){return zombies},get animals(){return animals},get bats(){return bats},get tool(){return tools[tool].id},get menuKind(){return menuKind},get paused(){return paused},get started(){return started},get aim(){return {x:aim.x,y:aim.y}},get targetLock(){return targetLock?{kind:targetLock.kind,x:targetLock.x,y:targetLock.y}:null},nav:{blocked:(x,y,c)=>blocked(x,y,false,c),height:(x,y)=>heightAt(x,y)}};\n';

const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15};
const BASE = {x: 31 * 32, y: 29 * 32};
const WORKBENCH = {x: BASE.x + 35, y: BASE.y};
const REST = {x: BASE.x - 55, y: BASE.y + 6};
const BRONKINGS = {x: 35 * 32, y: 30 * 32};
const CAVE = {x: 65 * 32, y: 29 * 32};

const D = {page: null, browser: null, server: null, t0: 0, steps: [], errors: [], shotDir: null};
const wait = ms => D.page.waitForTimeout(ms);
const now = () => Math.round((Date.now() - D.t0) / 100) / 10;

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

// open(shotDir, save): save, when given, is a complete JSON string in the game's
// own save format (localStorage 'simm-save-v1'), put in place before the page
// loads; a route that uses it starts from prepared state and must say so.
async function open(shotDir, save) {
	D.shotDir = shotDir || null;
	D.server = await serve();
	D.browser = await chromium.launch();
	const ctx = await D.browser.newContext({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1});
	await ctx.addInitScript(save => {
		localStorage.clear(); localStorage.setItem('simm-language', 'et');
		if (save) localStorage.setItem('simm-save-v1', save);
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	}, save || null);
	D.page = await ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e)));
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`);
	await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	D.t0 = Date.now();
	return D.page;
}

async function close() { await D.browser.close(); D.server.close(); }

async function button(i, down) { await D.page.evaluate(([i, d]) => { const b = window.__pad.buttons[i]; b.pressed = d; b.value = d ? 1 : 0; window.__pad.timestamp++; }, [i, down]); }
async function tap(i, hold = 120, after = 200) { await button(i, true); await wait(hold); await button(i, false); await wait(after); }
async function stick(x, y) { await D.page.evaluate(([x, y]) => { window.__pad.axes[0] = x; window.__pad.axes[1] = y; window.__pad.timestamp++; }, [x, y]); }
const ev = (fn, arg) => D.page.evaluate(fn, arg);

async function read() {
	return D.page.evaluate(() => {
		const s = window.__simm.state, q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
		const inv = {}; for (const [k, v] of Object.entries(s.inventory)) if (v) inv[k] = v;
		const toast = q('toast'), focused = document.querySelector('.pad-focused'), prompt = q('interaction');
		const slots = Object.values(s.inventory).reduce((n, v) => n + Math.ceil(v / 20), 0);
		return {
			x: Math.round(s.player.x), y: Math.round(s.player.y), day: s.day, time: Math.round(s.time * 10) / 10, world_age: Math.round(s.worldAge * 10) / 10,
			in_cave: !!s.inCave, interior: s.interior ? {id: s.interior.id, level: s.interior.level || 0} : null,
			health: s.health, hunger: Math.round(s.hunger), thirst: Math.round(s.thirst), xp: s.xp, level: s.level, points: s.points,
			skills: Object.fromEntries(Object.entries(s.skills).filter(([, v]) => v)), nights: s.nightsSurvived || 0, bag_slots: s.bagSlots, used_slots: slots,
			tools: [...s.tools], tool: window.__simm.tool, inventory: inv,
			home: s.home ? {level: s.home.level, order: s.home.order ? {...s.home.order} : null} : null,
			zombies: window.__simm.zombies.map(z => [Math.round(z.x), Math.round(z.y)]),
			bats_near: s.inCave ? window.__simm.bats.filter(b => b.hp > 0 && (b.caveKind || 'forest') === (s.caveKind || 'forest') && Math.hypot(b.x - s.player.x, b.y - s.player.y) < 300).map(b => Math.round(Math.hypot(b.x - s.player.x, b.y - s.player.y))) : [],
			hostiles_near: s.inCave ? [] : window.__simm.animals.filter(a => ['wolf', 'bear', 'skeleton', 'polarBear', 'troll', 'jaguar'].includes(a.type) && !a.dead && Math.hypot(a.x - s.player.x, a.y - s.player.y) < 400).map(a => [a.type, Math.round(a.x), Math.round(a.y), Math.round(Math.hypot(a.x - s.player.x, a.y - s.player.y))]),
			menu: q('modal').open ? q('modal').dataset.kind : null,
			focused: focused ? (focused.dataset.recipe || focused.dataset.skill || focused.dataset.key || t(focused)) : null,
			quest: t(q('questTracker')), toast: toast && !toast.classList.contains('hidden') ? t(toast) : null,
			prompt: prompt && !prompt.classList.contains('hidden') ? t(prompt) : null,
			bag: t(q('bagCount')), hearts: t(q('hearts')), area: t(q('areaName')), build_info: t(q('buildInfo')),
		};
	});
}

async function record(label, step, extra) {
	const r = await read();
	const entry = {label, at_s: now(), ...r, ...(extra || {})};
	if (step) entry.step = step;
	D.steps.push(entry);
	console.log(`${entry.at_s}s ${label}: (${r.x}, ${r.y}) day ${r.day} t ${r.time} L${r.level} hp ${r.health} ${JSON.stringify(r.inventory)} slots ${r.used_slots}/${r.bag_slots} home ${JSON.stringify(r.home)} tool ${r.tool} toast ${r.toast}`);
	return entry;
}

async function shot(name) {
	if (!D.shotDir) return;
	fs.mkdirSync(D.shotDir, {recursive: true});
	await D.page.screenshot({path: path.join(D.shotDir, name + '.png')});
}

// Straight steering with the stick, as in fresh_start_path.cjs.
async function walkTo(x, y, reach = 20, stopOk = 0, limit = 1200) {
	let last = null, still = 0, side = 0;
	for (let i = 0; i < limit; i++) {
		const p = await ev(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
		const dx = x - p.x, dy = y - p.y, d = Math.hypot(dx, dy);
		if (d <= reach) break;
		if (last && Math.hypot(p.x - last.x, p.y - last.y) < 0.5) still++; else still = 0;
		last = p;
		if (still > 10 && d <= stopOk) break;
		if (still > 40) break;
		let vx = dx / d, vy = dy / d;
		if (still > 10) side = 12;
		if (side > 0) { side--; [vx, vy] = [vx * 0.3 - vy, vy * 0.3 + vx]; }
		const slow = d < 40 ? 0.45 : 1;
		await stick(vx * slow, vy * slow);
		await wait(40);
	}
	await stick(0, 0);
	await wait(150);
	const p = await ev(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
	return Math.hypot(x - p.x, y - p.y);
}

// Breadth-first route on a 16 px grid, computed in the page from the game's own
// blocked() and heightAt(); returns waypoints or null.
async function plan(x, y, near = 24) {
	return ev(([gx, gy, near]) => {
		const s = window.__simm.state, nav = window.__simm.nav, C = 16, cave = !!s.inCave, out = !cave && !s.interior;
		const sx = Math.round(s.player.x / C), sy = Math.round(s.player.y / C);
		const key = (a, b) => a * 4096 + b, prev = new Map([[key(sx, sy), -1]]), queue = [[sx, sy]];
		// Predator dens: outdoors, cells within 190 px of a live predator's home are
		// avoided (a wolf starts a chase at 150 px), unless the walk starts or ends
		// inside that circle.
		const dens = out ? window.__simm.animals.filter(a => ['wolf', 'bear', 'jaguar', 'troll', 'polarBear'].includes(a.type) && !a.dead)
			.map(a => [a.homeX ?? a.x, a.homeY ?? a.y]).filter(([x, y]) => Math.hypot(s.player.x - x, s.player.y - y) > 190 && Math.hypot(gx - x, gy - y) > 190) : [];
		const safe = (px, py) => !dens.some(([x, y]) => Math.hypot(px - x, py - y) < 190);
		const free = (a, b) => !nav.blocked(a * C, b * C, cave) && safe(a * C, b * C) && [[-6, -6], [6, -6], [-6, 6], [6, 6]].every(([u, v]) => !nav.blocked(a * C + u, b * C + v, cave));
		let found = null;
		for (let qi = 0; qi < queue.length && qi < 400000; qi++) {
			const [a, b] = queue[qi];
			if (Math.hypot(a * C - gx, b * C - gy) <= near) { found = [a, b]; break; }
			const h = out ? nav.height(a * C, b * C) : 0;
			for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
				const na = a + u, nb = b + v, k = key(na, nb);
				if (prev.has(k) || !free(na, nb)) continue;
				if (u && v && (!free(a + u, b) || !free(a, b + v))) continue;
				if (out && (nav.height(na * C, nb * C) > h || nav.height(a * C + u * 8, b * C + v * 8) > h)) continue;
				prev.set(k, key(a, b)); queue.push([na, nb]);
			}
		}
		if (!found) return null;
		const pts = []; let k = key(found[0], found[1]);
		while (k !== -1) { pts.push([Math.floor(k / 4096) * C, (k % 4096) * C]); k = prev.get(k); }
		pts.reverse();
		const simple = [pts[0]];
		for (let i = 1; i < pts.length - 1; i++) {
			const [ax, ay] = simple[simple.length - 1], [bx, by] = pts[i + 1];
			const n = Math.ceil(Math.hypot(bx - ax, by - ay) / 6);
			let ok = true, level = out ? nav.height(ax, ay) : 0;
			for (let j = 1; j <= n && ok; j++) {
				const px = ax + (bx - ax) * j / n, py = ay + (by - ay) * j / n;
				if (!safe(px, py) || [[-7, -7], [7, -7], [-7, 7], [7, 7]].some(([u, v]) => nav.blocked(px + u, py + v, cave))) ok = false;
				if (ok && out) { const h = nav.height(px, py); if (h > level) ok = false; else level = h; }
			}
			if (!ok) simple.push(pts[i]);
		}
		simple.push(pts[pts.length - 1]);
		return simple.slice(1);
	}, [x, y, near]);
}

async function walkPath(x, y, reach = 20, stopOk = 0) {
	if (await ev(() => document.getElementById('modal').open)) throw new Error('walkPath with a menu open');
	let first = null, left = 1e9, plans = 0;
	for (; plans < 4 && left > Math.max(reach, stopOk) + 2; plans++) {
		const pts = await plan(x, y, Math.max(reach, 16));
		if (!pts) return {ok: false, reason: 'no route', plans: plans + 1};
		if (!first) {
			let length = 0, from = await ev(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
			for (const [px, py] of pts) { length += Math.hypot(px - from.x, py - from.y); from = {x: px, y: py}; }
			first = {waypoints: pts.length, route_px: Math.round(length)};
		}
		let stuck = false;
		for (let i = 0; i < pts.length - 1 && !stuck; i++) stuck = await walkTo(pts[i][0], pts[i][1], 10, 0, 600) > 12;
		if (!stuck) left = await walkTo(x, y, reach, stopOk);
	}
	return {ok: left <= Math.max(reach, stopOk) + 2, ...first, plans, left_px: Math.round(left)};
}

async function selectTool(id) {
	for (let i = 0; i < 8; i++) {
		if (await ev(() => window.__simm.tool) === id) return;
		await tap(PAD.rb);
	}
	throw new Error('tool not reached: ' + id);
}

async function focusRow(attr, id) {
	for (let i = 0; i < 60; i++) {
		const g = await ev(([a, id]) => {
			const f = document.querySelector('.pad-focused'), w = document.querySelector(`#modal [data-${a}="${id}"]`);
			if (!f || !w) return null;
			const fr = f.getBoundingClientRect(), wr = w.getBoundingClientRect();
			return {done: f === w, dy: wr.top - fr.top, dx: wr.left - fr.left};
		}, [attr, id]);
		if (!g) break;
		if (g.done) return;
		const dir = Math.abs(g.dy) > 8 ? (g.dy > 0 ? PAD.down : PAD.up) : (g.dx > 0 ? PAD.right : PAD.left);
		await tap(dir, 90, 140);
	}
	const seen = await ev(() => ({open: document.getElementById('modal').open, kind: document.getElementById('modal').dataset.kind, focused: document.querySelector('.pad-focused')?.dataset.key || null}));
	throw new Error('row not reached: ' + id + ' ' + JSON.stringify(seen));
}

async function craft(id, times = 1) {
	for (let n = 0; n < times; n++) {
		await focusRow('recipe', id);
		await tap(PAD.a, 120, 350);
	}
}

async function openTab(kind) {
	for (let i = 0; i < 8; i++) {
		if (await ev(() => document.getElementById('modal').open && document.getElementById('modal').dataset.kind) === kind) return;
		await tap(PAD.rb, 120, 250);
	}
	throw new Error('tab not reached: ' + kind);
}

async function closeMenu() {
	for (let i = 0; i < 4 && await ev(() => document.getElementById('modal').open); i++) await tap(PAD.b, 120, 250);
}

async function resources() {
	return ev(() => window.__simm.resources.map(r => ({id: r.id, x: r.x, y: r.y, type: r.type, alive: r.alive, removed: !!r.removed, inCave: !!r.inCave, caveKind: r.caveKind || 'forest'})));
}

function nearest(res, type, from, skip = new Set()) {
	return res.filter(r => r.type === type && r.alive && !r.inCave && !skip.has(r.id)).sort((a, b) => Math.hypot(a.x - from.x, a.y - from.y) - Math.hypot(b.x - from.x, b.y - from.y))[0];
}

function write(file, extra) {
	const out = {
		...extra,
		source_sha256: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/index.html': sha('src/index.html')},
		served_change: 'one line appended to the served copy of src/game.js: ' + READER.trim(),
		input: 'synthetic standard pad only; empty localStorage; Estonian',
		page_errors: D.errors,
		steps: D.steps,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(file, ascii + '\n');
}

module.exports = {D, PAD, BASE, WORKBENCH, REST, BRONKINGS, CAVE, READER, wait, now, tap, button, stick, ev, read, record, shot, walkTo, plan, walkPath, selectTool, focusRow, craft, openTab, closeMenu, resources, nearest, open, close, write};
