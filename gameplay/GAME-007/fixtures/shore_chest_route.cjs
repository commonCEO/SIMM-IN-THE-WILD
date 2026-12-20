// GAME-007 twelfth slice: the 2 open GAME-006 parts, read from browser 0.6
// by a synthetic pad. G6-66: on a page load Simm standing in water without a
// boat moves to the nearest open tile centre within 5 tiles
// (recoverShorePosition, game.js:464 to :467); which of two equally near
// centres wins. G6-77: A on a chest with X (or RT, View, Y or Menu) in one
// pad read, with the rod in hand at the camp lake (game.js:566 to :570).
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/shore_chest_route.cjs
// Output: shore_chest_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Serving, the synthetic pad and the save edits are those of room_route.cjs.
// The reader appended to the served game.js also returns fishing and the tool
// in hand, and calls 0.6's own blocked, water, getTarget and shorePoint.
//
// The scan (run "scan"): a page with the save_pad_a save is loaded and not
// continued. For every water tile within 5 tiles of open ground and four places
// in it (the centre, the left edge, the top edge, the top left corner) the scan
// lists the open tile centres within 5 tiles as recoverShorePosition does, with
// 0.6's blocked and Math.hypot, and keeps the squared distance in whole pixels
// and each Math.hypot value's 64 bits in hex beside it. From that list it takes
// the first place in row order of each kind in each water body (the camp lake,
// the second lake, the desert pond and the sea), inside the world's bounds: two
// nearest centres in one row, in one column, on a diagonal, three or more,
// nearest centres whose squared distances are equal but whose Math.hypot values
// are not, no tie, and no open centre at all. It also finds a camp lake shore
// place with a chest one tile east as A's target and water for the rod. The
// scan's page is closed without being continued.
//
// PREPARED STATE (said again in each run's about): the save_pad_a save with
// Simm placed by the save edit (in water for the shore runs, on the lake shore
// for the chest run), outdoors, not in a boat or a cave, time 10. The chest run
// also has the six tools, one chest building and 3 stone in the bag. The save
// edits set interior to null, as model.js:9 and leaveHouse do. Everything
// after the page load is pad input.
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
	'get charge(){return charge},get keys(){return keys},get whaleHeld(){return whaleHeld},get whaleGame(){return whaleGame},get actionCooldown(){return actionCooldown},get menuIndex(){return menuIndex},get last(){return last},get chestOpen(){return chestOpen},get bagFeedback(){return bagFeedback},get currentTarget(){return currentTarget},get targetLock(){return targetLock},get elapsed(){return elapsed},get menuIds(){return menuCache.map(b=>b.id||b.dataset.language||b.dataset.key||b.dataset.skill||b.textContent.trim().slice(0,40))},' +
	'get fishing(){return fishing},get toolId(){return tools[tool].id},blockedAt(x,y){return blocked(x,y)},waterAt(x,y){return water(x,y)},targetNow(){const t=getTarget();return t?{kind:t.kind,x:t.x,y:t.y,label:t.label}:null},shoreNow(){return shorePoint()}};\n';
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


const runs = [];
let run = null;
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, lang, change) {
	run = {id, about, lang, inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set();
	run.stored = {};
	if (lang) run.stored['simm-language'] = lang;
	if (change) run.stored['simm-save-v1'] = prepared(change);
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }
async function watchToast() { await D.page.evaluate(() => { window.__toastWrites = []; new MutationObserver(list => { for (const m of list) if (m.type === 'childList') window.__toastWrites.push(document.getElementById('toast').textContent); }).observe(document.getElementById('toast'), {childList: true}); }); }

async function game() {
	return D.page.evaluate(() => {
		const S = window.__simm, st = S.state, t = document.getElementById('toast'), q = document.getElementById('interaction');
		const nz = o => Object.fromEntries(Object.entries(o || {}).filter(([, v]) => v));
		const ct = S.currentTarget, f = S.fishing;
		return {
			started: S.started, paused: S.paused, menu: S.menuKind, tool: S.tool, tool_id: S.toolId,
			player: {x: st.player.x, y: st.player.y}, aim: {x: S.aim.x, y: S.aim.y}, in_water: S.waterAt(st.player.x, st.player.y),
			target: ct ? {kind: ct.kind, x: ct.x, y: ct.y, label: ct.label} : null,
			prompt: {text: q.textContent, hidden: q.classList.contains('hidden')},
			fishing: f ? {x: f.x, y: f.y, time: f.time, origin: {...f.origin}} : null,
			chest_open: S.chestOpen ? {x: S.chestOpen.x, y: S.chestOpen.y, items: nz(S.chestOpen.items)} : null,
			chests: st.buildings.filter(b => b.type === 'chest').map(b => ({x: b.x, y: b.y, items: nz(b.items)})),
			inventory: nz(st.inventory), boat: st.boatId || null,
			toast: {text: t.textContent, hidden: t.classList.contains('hidden'), writes: window.__toastWrites ? [...window.__toastWrites] : null},
			focus_key: (document.querySelector('#modal .pad-focused') || {dataset: {}}).dataset.key || null,
		};
	});
}
async function rec(label) {
	input(['record', label]);
	const g = await game();
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, game: g};
	run.steps.push(entry);
	const p = g.player;
	console.log(`  ${entry.at_s}s ${label}: (${p.x}, ${p.y}) water ${g.in_water} tool ${g.tool_id} target ${g.target ? g.target.kind : '-'} menu ${g.menu} fishing ${g.fishing ? 'yes' : 'no'} chest ${JSON.stringify(g.chest_open)} bag ${JSON.stringify(g.inventory)} toasts ${JSON.stringify(g.toast.writes)}`);
	return entry;
}
// Buttons pressed together are set in one write, so the next readPad sees
// them pressed in the same read.
async function together(list, label) {
	for (const i of list) D.down.add(i);
	await setPad(); await wait(120);
	for (const i of list) D.down.delete(i);
	await setPad(); await wait(300);
	return rec(label);
}
async function pressA(label) { await tap(PAD.a); await wait(300); return rec(label); }

const outside = s => { s.inCave = false; s.interior = null; s.effects = {}; s.boatId = null; s.camera = 0; s.time = 10; };

async function scan() {
	return D.page.evaluate(() => {
		const S = window.__simm, st = S.state;
		// A double's 64 bits as hex, big-endian, so a reader can compare it exactly.
		const hex = v => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, v); let s = ''; for (let i = 0; i < 8; i++) s += b.getUint8(i).toString(16).padStart(2, '0'); return s; };
		const pointsAt = (px, py) => {
			const pts = [];
			for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) {
				const x = (Math.floor(px / 32) + dx + .5) * 32, y = (Math.floor(py / 32) + dy + .5) * 32;
				if (!S.blockedAt(x, y)) pts.push({x, y, d: Math.hypot(x - px, y - py), e: (x - px) * (x - px) + (y - py) * (y - py)});
			}
			pts.sort((a, b) => a.d - b.d);
			return pts;
		};
		const W = 192, H = 144, wet = [];
		for (let ty = 0; ty < H; ty++) { wet.push([]); for (let tx = 0; tx < W; tx++) wet[ty].push(S.waterAt((tx + .5) * 32, (ty + .5) * 32)); }
		const nearDry = (tx, ty) => { for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) { const y = ty + dy, x = tx + dx; if (y >= 0 && y < H && x >= 0 && x < W && !wet[y][x]) return true; } return false; };
		// The water bodies of model.js:88, :103 and :104: the camp lake, the
		// second lake, the desert pond and the sea.
		const region = (tx, ty) => Math.hypot((tx - 15) / 6, (ty - 19) / 8) < 2 ? 'lake' : Math.hypot((tx - 53) / 6, (ty - 39) / 6) < 2 ? 'lake2' : Math.hypot(tx - 110, ty - 65) < 6 ? 'pond' : 'sea';
		const kinds = {}, counts = {places: 0}, OFFS = [[16, 16], [0, 16], [16, 0], [0, 0]];
		let none = null;
		for (let ty = 0; ty < H; ty++) for (let tx = 0; tx < W; tx++) {
			if (!wet[ty][tx]) continue;
			for (const [ox, oy] of OFFS) {
				const px = tx * 32 + ox, py = ty * 32 + oy;
				if (!S.waterAt(px, py) || px < 60 || py < 70 || px > W * 32 - 38 || py > H * 32 - 60) continue;
				if (!nearDry(tx, ty)) { if (!none && px > 160 * 32 && py > 2400 && py < 2600 && pointsAt(px, py).length === 0) none = {px, py}; continue; }
				const pts = pointsAt(px, py);
				if (!pts.length) continue;
				counts.places++;
				const emin = Math.min(...pts.map(q => q.e)), exact = pts.filter(q => q.e === emin), float = pts.filter(q => q.d === pts[0].d);
				let kind;
				if (exact.length === 1) kind = 'no_tie';
				else if (float.length !== exact.length) kind = 'float_broken';
				else if (exact.length >= 3) kind = 'tie_many';
				else if (exact[0].y === exact[1].y) kind = 'tie_row';
				else if (exact[0].x === exact[1].x) kind = 'tie_column';
				else kind = 'tie_diagonal';
				counts[kind] = (counts[kind] || 0) + 1;
				const body = region(tx, ty), key = kind + '_' + body;
				counts[key] = (counts[key] || 0) + 1;
				if (!kinds[key]) kinds[key] = {kind, body, px, py, first: {x: pts[0].x, y: pts[0].y}, nearest: exact.map(q => ({x: q.x, y: q.y, d: q.d, h: hex(q.d), e: q.e})), next: pts.slice(0, 6).map(q => ({x: q.x, y: q.y, d: q.d, h: hex(q.d), e: q.e})), open: pts.length};
			}
		}
		if (none) kinds.none_in_range_sea = {kind: 'none_in_range', body: 'sea', ...none, first: null, nearest: [], next: [], open: 0};
		// The chest place: on the camp lake's shore, a land tile centre with a
		// land tile east of it for the chest, water for the rod and the chest
		// as getTarget's choice.
		const keep = {player: {...st.player}, buildings: st.buildings};
		let chest = null;
		for (let ty = 8; ty < 32 && !chest; ty++) for (let tx = 4; tx < 28 && !chest; tx++) {
			const px = (tx + .5) * 32, py = (ty + .5) * 32, cx = (tx + 1.5) * 32;
			if (S.blockedAt(px, py) || S.blockedAt(cx, py)) continue;
			st.player.x = px; st.player.y = py;
			if (!S.shoreNow()) continue;
			st.buildings = [...keep.buildings, {type: 'chest', x: tx + 1, y: ty, items: {wood: 5}}];
			const t = S.targetNow();
			if (!S.blockedAt(px, py) && t && t.kind === 'chest') chest = {px, py, cx: tx + 1, cy: ty, shore: S.shoreNow(), target: t};
			st.buildings = keep.buildings;
		}
		st.player.x = keep.player.x; st.player.y = keep.player.y; st.buildings = keep.buildings;
		return {kinds, counts, chest};
	});
}

(async () => {
	begin('scan', 'The scan: the save_pad_a save loaded and not continued; 0.6\'s blocked, water, getTarget and shorePoint called from the page.', 'en', s => outside(s));
	await open(run.stored, 'no-preference');
	const found = await scan();
	run.found = found;
	console.log(JSON.stringify(found.counts), Object.keys(found.kinds), JSON.stringify(found.chest));
	end(); await close();

	const ORDER = ['tie_row', 'tie_column', 'tie_diagonal', 'tie_many', 'float_broken', 'no_tie', 'none_in_range'], BODIES = ['lake', 'lake2', 'pond', 'sea'];
	const cases = [];
	for (const k of ORDER) for (const b of BODIES) if (found.kinds[k + '_' + b]) cases.push({id: k + '_' + b, ...found.kinds[k + '_' + b]});
	for (const b of ['lake', 'sea']) {
		const row = found.kinds['tie_row_' + b];
		if (row) cases.push({id: 'tie_row_first_blocked_' + b, kind: 'tie_row_first_blocked', body: b, px: row.px, py: row.py, chest: {x: Math.floor(row.first.x / 32), y: Math.floor(row.first.y / 32)}});
	}
	for (const c of cases) {
		begin('shore_' + c.id, 'English. PREPARED STATE: the save_pad_a save with Simm at (' + c.px + ', ' + c.py + ') in water, outdoors, not in a boat, time 10' + (c.chest ? ', and a chest building on tile (' + c.chest.x + ', ' + c.chest.y + '), the first of the two nearest open centres' : '') + '. The pad is in from the start; A continues.', 'en', s => {
			outside(s); s.player = {...s.player, x: c.px, y: c.py};
			if (c.chest) s.buildings = [...s.buildings, {type: 'chest', x: c.chest.x, y: c.chest.y, items: {}}];
		});
		run.case = c;
		await open(run.stored, 'no-preference'); await watchToast();
		run.loaded = await game();
		await pressA('A: the save continues');
		if (c.id === 'tie_row_lake' || c.id === 'float_broken_sea') await shot('g7_52_shore_' + c.id);
		end(); await close();
	}

	const ch = found.chest;
	begin('chest_rod_en', 'English. PREPARED STATE: the save_pad_a save with Simm at (' + ch.px + ', ' + ch.py + ') on the camp lake shore, outdoors, time 10, the six tools, 3 stone in the bag and a chest building on tile (' + ch.cx + ', ' + ch.cy + ') with 5 wood. The pad is in from the start; A continues; LB picks the rod; everything after is pad input.', 'en', s => {
		outside(s); s.player = {...s.player, x: ch.px, y: ch.py};
		s.tools = ['hand', 'axe', 'pickaxe', 'bow', 'torch', 'rod'];
		s.inventory.stone = 3;
		s.buildings = [...s.buildings, {type: 'chest', x: ch.cx, y: ch.cy, items: {wood: 5}}];
	});
	await open(run.stored, 'no-preference'); await watchToast();
	run.loaded = await game();
	await pressA('A: the save continues');
	for (let n = 0; n < 6 && (await game()).tool_id !== 'rod'; n++) { await tap(PAD.lb); await rec('LB'); }
	await rec('the rod in hand, the chest as the target');
	await shot('g7_53_chest_rod_at_the_lake');
	await together([PAD.a, PAD.x], 'A and X in one read');
	await shot('g7_54_chest_after_a_and_x');
	await tap(PAD.b); await rec('B');
	await together([PAD.a, PAD.rt], 'A and RT in one read');
	await tap(PAD.b); await rec('B');
	await tap(PAD.x); await rec('X alone: the cast');
	await pressA('A on the chest during the cast');
	await tap(PAD.b); await rec('B');
	await tap(PAD.x); await rec('X alone: the cast again');
	await together([PAD.a, PAD.x], 'A and X in one read during the cast');
	await tap(PAD.b); await rec('B');
	await together([PAD.a, PAD.view], 'A and View in one read');
	await tap(PAD.b); await rec('B');
	if ((await game()).menu) { await tap(PAD.b); await rec('B'); }
	await together([PAD.a, PAD.y], 'A and Y in one read');
	await tap(PAD.b); await rec('B');
	if ((await game()).menu) { await tap(PAD.b); await rec('B'); }
	await together([PAD.a, PAD.menu], 'A and Menu in one read');
	await tap(PAD.b); await rec('B');
	if ((await game()).menu) { await tap(PAD.b); await rec('B'); }
	await together([PAD.x, PAD.view], 'X and View in one read');
	await tap(PAD.b); await rec('B');
	if ((await game()).menu) { await tap(PAD.b); await rec('B'); }
	end(); await close();

	const out = {
		about: 'GAME-007 twelfth slice: the 2 open GAME-006 parts, read from browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad: which open tile centre recoverShorePosition picks on a page load when two or more are equally near, and A on a chest with X, RT, View, Y or Menu in one pad read with the rod at the camp lake.',
		chromium: D.browserVersion,
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'src/style.css': sha('src/style.css'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'shore_chest_route.json'), ascii + '\n');
	console.log('wrote shore_chest_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
