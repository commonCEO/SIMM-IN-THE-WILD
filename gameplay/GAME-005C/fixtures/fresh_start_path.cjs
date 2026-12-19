// Fresh-start player path in browser 0.6, played with a synthetic pad.
//
// Codex asked at 8db54e0 for a reproducible fresh start through the first night
// and the first upgrade. This script opens the browser 0.6 game in headless
// Chromium with an empty localStorage (no save), presses A on the title screen
// and plays one fixed route with pad input only: the left stick walks, A acts,
// RB and LB change the tool, View opens the bag, RB and LB change the menu tab,
// the D-pad moves menu focus. It records the game state at each step and writes
// fresh_start_path.json next to this file.
//
// The map is the same in every new 0.6 game: src/game.js:28 seeds its own
// generator with 1742, and Math.random is used only for particles (:343).
//
// Reading the state: the page is served from this repository, and the served
// copy of src/game.js gets one line appended that puts read-only getters for
// the module's own variables on window.__simm. Nothing in the game's code is
// changed and no state is written through those getters; the pad is the only
// input. src/ is not edited; both source hashes are recorded.
//
// The pad is synthetic: navigator.getGamepads is replaced before the game loads
// by one standard-mapping pad whose buttons and axes this script sets. The game
// reads it with its own polling code (src/game.js:544-575). No physical
// controller was used. Times are real browser time at the page's frame rate, so
// a second run gives the same route and results but not the same frame counts.
//
// Read-only on src/. Needs Node 22 and the Playwright that comes with the
// container. From anywhere:
//   node gameplay/GAME-005C/fixtures/fresh_start_path.cjs [screenshot dir]
// The run takes about six minutes, most of it the first day. FAST=1 skips the
// wait for the night to check the script itself; the recorded file names it.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = process.argv[2] || null;
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');

const READER = '\n;window.__simm={get state(){return state},get resources(){return resources},get zombies(){return zombies},get tool(){return tools[tool].id},get menuKind(){return menuKind},get paused(){return paused},get started(){return started}};\n';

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

const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15};
const BASE = {x: 31 * 32, y: 29 * 32};
const WORKBENCH = {x: BASE.x + 35, y: BASE.y};
const REST = {x: BASE.x - 55, y: BASE.y + 6};

let page, t0, steps = [], errors = [];
const wait = ms => page.waitForTimeout(ms);
const now = () => Math.round((Date.now() - t0) / 100) / 10;

async function button(i, down) { await page.evaluate(([i, d]) => { const b = window.__pad.buttons[i]; b.pressed = d; b.value = d ? 1 : 0; window.__pad.timestamp++; }, [i, down]); }
async function tap(i, hold = 120, after = 200) { await button(i, true); await wait(hold); await button(i, false); await wait(after); }
async function stick(x, y) { await page.evaluate(([x, y]) => { window.__pad.axes[0] = x; window.__pad.axes[1] = y; window.__pad.timestamp++; }, [x, y]); }

async function read() {
	return page.evaluate(() => {
		const s = window.__simm.state, q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
		const inv = {}; for (const [k, v] of Object.entries(s.inventory)) if (v) inv[k] = v;
		const toast = q('toast');
		const focused = document.querySelector('.pad-focused');
		return {
			x: Math.round(s.player.x), y: Math.round(s.player.y), day: s.day, time: Math.round(s.time * 10) / 10, world_age: Math.round(s.worldAge * 10) / 10,
			health: s.health, hunger: Math.round(s.hunger), thirst: Math.round(s.thirst), xp: s.xp, level: s.level, points: s.points,
			skills: Object.fromEntries(Object.entries(s.skills).filter(([, v]) => v)), nights: s.nightsSurvived || 0, bag_slots: s.bagSlots,
			tools: [...s.tools], tool: window.__simm.tool, gathered: {...s.gathered}, inventory: inv,
			zombies: window.__simm.zombies.map(z => [Math.round(z.x), Math.round(z.y)]),
			menu: document.getElementById('modal').open ? document.getElementById('modal').dataset.kind : null,
			focused: focused ? (focused.dataset.recipe || focused.dataset.skill || focused.dataset.key || t(focused)) : null,
			quest: t(q('questTracker')), toast: toast && !toast.classList.contains('hidden') ? t(toast) : null,
			bag: t(q('bagCount')), hearts: t(q('hearts')), skills_badge: t(q('skillsButton')),
		};
	});
}

async function record(label, step) {
	const r = await read();
	const entry = {label, at_s: now(), ...r};
	if (step) entry.step = step;
	steps.push(entry);
	console.log(`${entry.at_s}s ${label}: (${r.x}, ${r.y}) day ${r.day} t ${r.time} xp ${r.xp} L${r.level} p${r.points} ${JSON.stringify(r.inventory)} tool ${r.tool} toast ${r.toast}`);
	return r;
}

async function shot(name) {
	if (!shotDir) return;
	fs.mkdirSync(shotDir, {recursive: true});
	await page.screenshot({path: path.join(shotDir, name + '.png')});
}

// Walk with the left stick until within `reach` px of (x, y). A step that stops
// moving for 0.5 s while within `stopOk` px counts as arrived (bodies stop Simm).
async function walkTo(x, y, reach = 20, stopOk = 0) {
	let last = null, still = 0, side = 0;
	for (let i = 0; i < 1200; i++) {
		const p = await page.evaluate(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
		const dx = x - p.x, dy = y - p.y, d = Math.hypot(dx, dy);
		if (d <= reach) break;
		if (last && Math.hypot(p.x - last.x, p.y - last.y) < 0.5) still++; else still = 0;
		last = p;
		if (still > 10 && d <= stopOk) break;
		let vx = dx / d, vy = dy / d;
		if (still > 10) side = 12;
		if (side > 0) { side--; [vx, vy] = [vx * 0.3 - vy, vy * 0.3 + vx]; }
		const slow = d < 40 ? 0.45 : 1;
		await stick(vx * slow, vy * slow);
		await wait(40);
	}
	await stick(0, 0);
	await wait(150);
}

// Stand at (x, y), press A, and check that `item` went up; one retry from a
// spot 10 px closer if the target choice picked something else.
async function gatherAt(x, y, tx, ty, item) {
	for (let attempt = 0; attempt < 3; attempt++) {
		const before = (await read()).inventory[item] || 0;
		await walkTo(x + (tx - x) * attempt * 0.25, y + (ty - y) * attempt * 0.25, 6, 30);
		await tap(PAD.a, 120, 420);
		if (((await read()).inventory[item] || 0) > before) return attempt;
	}
	throw new Error('nothing gathered: ' + item);
}

async function selectTool(id) {
	for (let i = 0; i < 8; i++) {
		if (await page.evaluate(() => window.__simm.tool) === id) return;
		await tap(PAD.rb);
	}
	throw new Error('tool not reached: ' + id);
}

// The craft list is a two-column grid: step the D-pad toward the wanted row by
// its position on screen, rows first, then columns.
async function focusRow(attr, id) {
	for (let i = 0; i < 40; i++) {
		const g = await page.evaluate(([a, id]) => {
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
	const seen = await page.evaluate(() => ({open: document.getElementById('modal').open, kind: document.getElementById('modal').dataset.kind, focused: document.querySelector('.pad-focused')?.dataset.key || null}));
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
		if (await page.evaluate(() => document.getElementById('modal').open && document.getElementById('modal').dataset.kind) === kind) return;
		await tap(PAD.rb, 120, 250);
	}
	throw new Error('tab not reached: ' + kind);
}

async function closeMenu() {
	for (let i = 0; i < 4 && await page.evaluate(() => document.getElementById('modal').open); i++) await tap(PAD.b, 120, 250);
}

function nearest(res, type, from) {
	return res.filter(r => r.type === type && r.alive && !r.inCave).sort((a, b) => Math.hypot(a.x - from.x, a.y - from.y) - Math.hypot(b.x - from.x, b.y - from.y))[0];
}

(async () => {
	const server = await serve();
	const base = `http://127.0.0.1:${server.address().port}`;
	const browser = await chromium.launch();
	const ctx = await browser.newContext({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1});
	await ctx.addInitScript(() => {
		localStorage.clear(); localStorage.setItem('simm-language', 'et');
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	});
	page = await ctx.newPage();
	page.on('pageerror', e => errors.push(String(e)));
	await page.goto(base + '/src/index.html');
	await page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	t0 = Date.now();
	await shot('00_title');
	await tap(PAD.a, 150, 600);
	await record('title screen, A: a new game starts', 1);
	await shot('01_start');

	// Step 2: the first objective, five wood from the camp tree west of the tent.
	await selectTool('axe');
	const tree = {x: BASE.x - 95, y: BASE.y + 60};
	await walkTo(tree.x + 30, tree.y + 4, 8, 45);
	await record('at the camp tree with the axe', 2);
	for (let i = 0; i < 3; i++) await tap(PAD.a, 120, 420);
	await record('A three times on the tree', 2);

	// Step 3: three small stones by hand (pebbles round the camp) and the camp herbs.
	for (let i = 0; i < 8 && (await read()).inventory.stone !== 3; i++) {
		const loose = await page.evaluate(() => window.__simm.resources.filter(r => r.type === 'pebble' && r.alive).map(r => ({x: r.x, y: r.y, type: r.type, alive: true})));
		const me = await read();
		const pebble = nearest(loose, 'pebble', me);
		await walkTo(pebble.x, pebble.y, 12, 30);
		await tap(PAD.a, 120, 420);
	}
	await record('three small stones picked up', 3);
	const herbs = {x: BASE.x + 65, y: BASE.y + 150};
	await gatherAt(herbs.x, herbs.y + 26, herbs.x, herbs.y, 'herbs');
	await record('camp herbs picked', 3);

	// Step 4: the workbench: fibre, the stone pickaxe and the torch.
	await walkTo(WORKBENCH.x, WORKBENCH.y + 34, 8, 44);
	await tap(PAD.a, 120, 500);
	await record('A at the workbench', 4);
	await shot('04_workbench');
	await craft('fiber');
	await record('fibre made from one herb', 4);
	await craft('pickaxe');
	await record('stone pickaxe made', 4);
	await craft('torch');
	await record('torch made', 4);
	await closeMenu();

	// Step 5: the first skill point, spent in the skill menu.
	await tap(PAD.view, 120, 400);
	await openTab('skills');
	await record('skills tab open', 5);
	await shot('05_skills');
	const before = await page.evaluate(() => window.__simm.state.points);
	for (let i = 0; i < 3 && await page.evaluate(() => window.__simm.state.points) === before; i++) await tap(PAD.a, 120, 400);
	await record('A in the skill menu', 5);
	await closeMenu();

	// Step 6: the first night at the camp with the torch in hand.
	await walkTo(REST.x + 20, REST.y + 4, 6, 34);
	await selectTool('torch');
	await record('waiting at the camp rest spot with the torch', 6);
	while (!process.env.FAST && await page.evaluate(() => window.__simm.state.time < 300 && window.__simm.state.day === 1)) await wait(500);
	await wait(400);
	await record('nightfall', 6);
	await shot('06_nightfall');
	let closest = 1e9, lowest = 99;
	for (let i = 0; i < 40; i++) {
		const z = await page.evaluate(() => ({h: window.__simm.state.health, d: Math.min(1e9, ...window.__simm.zombies.map(z => Math.hypot(z.x - window.__simm.state.player.x, z.y - window.__simm.state.player.y)))}));
		closest = Math.min(closest, z.d); lowest = Math.min(lowest, z.h);
		await wait(250);
	}
	const night = await record('ten seconds of night with the torch', 6);
	night.closest_zombie_px = Math.round(closest); night.lowest_health = lowest;
	steps[steps.length - 1].closest_zombie_px = Math.round(closest);
	steps[steps.length - 1].lowest_health = lowest;
	await shot('06_night_torch');
	await walkTo(REST.x, REST.y, 20, 34);
	await tap(PAD.a, 120, 700);
	await record('A at the camp rest spot', 7);
	await shot('07_morning');

	// Step 8: the bag upgrade: more herbs, fibre, then the bag at the workbench.
	// The camp herbs regrow 360 s of world age after picking, which the rest
	// does not reach here, so the two nearest other herb plants are used.
	const herbSpots = [];
	for (let k = 0; k < 2; k++) {
		const res = await page.evaluate(() => window.__simm.resources.map(r => ({x: r.x, y: r.y, type: r.type, alive: r.alive, inCave: !!r.inCave})));
		const herb = nearest(res, 'herbs', await read());
		await gatherAt(herb.x, herb.y + 26, herb.x, herb.y, 'herbs');
		herbSpots.push([Math.round(herb.x), Math.round(herb.y)]);
	}
	const h = await record('two herb plants near the camp', 8);
	steps[steps.length - 1].herbs_at = herbSpots;
	await walkTo(WORKBENCH.x, WORKBENCH.y + 34, 8, 44);
	await tap(PAD.a, 120, 500);
	const fibreNeeded = Math.max(0, Math.ceil((12 - (h.inventory.fiber || 0)) / 3));
	await craft('fiber', fibreNeeded);
	await record('fibre for the bag', 8);
	await craft('bag');
	await record('bag upgrade made', 8);
	await shot('08_bag');
	await closeMenu();
	await record('menu closed', 8);

	const out = {
		generator: 'gameplay/GAME-005C/fixtures/fresh_start_path.cjs',
		chromium: browser.version(), viewport: [1280, 720],
		source_sha256: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/index.html': sha('src/index.html')},
		served_change: 'one line appended to the served copy of src/game.js: ' + READER.trim(),
		input: 'synthetic standard pad only; empty localStorage; Estonian',
		fast: !!process.env.FAST,
		page_errors: errors,
		steps,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'fresh_start_path.json'), ascii + '\n');
	console.log('steps', steps.length, 'errors', errors.length);
	await browser.close();
	server.close();
})().catch(e => { console.error(e); process.exit(1); });
