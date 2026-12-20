// GAME-007 fourth slice: the pointer, key up, blur and a hidden page, Alt and
// Meta, the camera turn, the chest menu and the whale game, played in browser
// 0.6 by mouse, keyboard and a synthetic pad.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/input_route.cjs
// Output: input_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Each run opens src/index.html in headless Chromium at 1280 x 720 with one
// prepared save in localStorage, made from the version 6 save in
// browser_saves.json (title case save_pad_a) with the fields each run names
// changed. The mouse and the keyboard are Playwright's (Chromium input events);
// the pad is a synthetic standard pad behind navigator.getGamepads().
//
// Four events are not real input and are dispatched by this script, as the
// GAME-006 routes did for the hidden page: window 'blur', document
// 'visibilitychange' with document.hidden defined as true and then false,
// window 'pagehide' and canvas 'pointercancel'. Headless Chromium does not lose
// the focus or hide the page on its own.
//
// Serving and reading are as in options_route.cjs: the served copy of
// src/game.js gets one line appended with read-only getters on window.__simm.
// The getters added for this slice: inputMode, aim, cam, viewport, charge,
// keys, whaleHeld, whaleGame, actionCooldown, menuIndex, last. A listener on the
// canvas logs each pointermove's client point and movement, a MutationObserver
// lists every text written to the toast, and Storage.setItem is wrapped to count
// writes of the save (the call goes through unchanged). Nothing in src/ is
// changed and nothing is written through the getters.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = path.join(__dirname, '../evidence');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
const READER = '\n;window.__simm={get state(){return state},get started(){return started},get paused(){return paused},get menuKind(){return menuKind},get death(){return death},get buildType(){return buildType},' +
	'get toastTime(){return toastTime},get tool(){return tool},get language(){return getLanguage()},get inputMode(){return inputMode},get aim(){return aim},get cam(){return cam},get viewport(){return viewport},' +
	'get charge(){return charge},get keys(){return keys},get whaleHeld(){return whaleHeld},get whaleGame(){return whaleGame},get actionCooldown(){return actionCooldown},get menuIndex(){return menuIndex},get last(){return last}};\n';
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

async function open(stored) {
	D.errors = [];
	D.server = await serve();
	D.browser = await chromium.launch(); D.browserVersion = D.browser.version();
	D.ctx = await D.browser.newContext({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1});
	await D.ctx.addInitScript(stored => {
		localStorage.clear();
		for (const [k, v] of Object.entries(stored)) localStorage.setItem(k, v);
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
		window.__stores = {};
		const setItem = Storage.prototype.setItem;
		Storage.prototype.setItem = function (k, v) { window.__stores[k] = (window.__stores[k] || 0) + 1; return setItem.call(this, k, v); };
		window.__moves = [];
		window.__toasts = [];
		document.addEventListener('DOMContentLoaded', () => {
			document.getElementById('game').addEventListener('pointermove', e => window.__moves.push([e.clientX, e.clientY, e.movementX, e.movementY]));
			const el = document.getElementById('toast');
			new MutationObserver(list => { for (const m of list) if (m.type === 'childList' && (m.addedNodes.length || m.removedNodes.length)) window.__toasts.push(el.textContent); })
				.observe(el, {childList: true});
		});
	}, stored);
	D.page = await D.ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e)));
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`, {waitUntil: 'load'});
	await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	D.t0 = Date.now();
}
async function close() { await D.browser.close(); D.server.close(); }

// Every input is also logged in run.inputs: ['pad', [held buttons]],
// ['mouse_move', x, y], ['mouse_down'], ['mouse_up'], ['key_down', code],
// ['key_up', code], ['press', keys], ['dispatch', event], ['record', label].
function input(x) { if (run) run.inputs.push(x); }
async function setPad() {
	input(['pad', [...D.down].sort((a, b) => a - b)]);
	await D.page.evaluate(down => {
		window.__pad.buttons.forEach((b, i) => { b.pressed = down.includes(i); b.value = b.pressed ? 1 : 0; });
		window.__pad.timestamp = performance.now();
	}, [...D.down]);
}
async function button(i, down) { if (down) D.down.add(i); else D.down.delete(i); await setPad(); }
async function tap(i) { await button(i, true); await wait(120); await button(i, false); await wait(200); }
async function move(x, y) { input(['mouse_move', x, y]); await D.page.mouse.move(x, y); await wait(150); }
async function mouseDown() { input(['mouse_down']); await D.page.mouse.down(); await wait(150); }
async function mouseUp() { input(['mouse_up']); await D.page.mouse.up(); await wait(150); }
async function keyDown(code) { input(['key_down', code]); await D.page.keyboard.down(code); await wait(150); }
async function keyUp(code) { input(['key_up', code]); await D.page.keyboard.up(code); await wait(150); }
async function press(keys) { input(['press', keys]); await D.page.keyboard.press(keys); await wait(250); }
// The state just before and just after the event is read in the same call as
// the dispatch, so no frame (and no autosave) runs in between.
async function dispatch(kind) {
	input(['dispatch', kind]);
	const seen = await D.page.evaluate(kind => {
		const S = window.__simm;
		const now = () => ({save_writes: window.__stores['simm-save-v1'] || 0, keys: {...S.keys}, charge: S.charge ? {time: S.charge.time} : null, last: S.last, paused: S.paused});
		const before = now();
		if (kind === 'blur') window.dispatchEvent(new Event('blur'));
		else if (kind === 'hidden' || kind === 'shown') { Object.defineProperty(document, 'hidden', {value: kind === 'hidden', configurable: true}); document.dispatchEvent(new Event('visibilitychange')); }
		else if (kind === 'pagehide') window.dispatchEvent(new Event('pagehide'));
		else if (kind === 'pointercancel') document.getElementById('game').dispatchEvent(new PointerEvent('pointercancel', {pointerId: 1, bubbles: true}));
		return {before, after: now()};
	}, kind);
	run.dispatches.push({kind, step: run.steps.length, ...seen});
	await wait(150);
}

async function read() {
	return D.page.evaluate(() => {
		const q = id => document.getElementById(id), S = window.__simm, s = S.state, c = q('game'), r = c.getBoundingClientRect();
		const ptr = c._pointer;
		const act = document.activeElement;
		return {
			started: S.started, paused: S.paused, menu: S.menuKind, language: S.language, input_mode: S.inputMode,
			camera: s.camera, in_cave: !!s.inCave, interior: !!s.interior, x: s.player.x, y: s.player.y, face: s.player.face, swing: s.player.swing || 0,
			aim: [S.aim.x, S.aim.y], cam: [S.cam.x, S.cam.y], viewport: [S.viewport.width, S.viewport.height], rect: {left: r.left, top: r.top, width: r.width, height: r.height},
			pointer: ptr ? [ptr.x, ptr.y] : null, charge: S.charge ? {time: S.charge.time} : null, keys: {...S.keys}, whale_held: S.whaleHeld,
			whale: S.whaleGame ? {status: S.whaleGame.status, marker: S.whaleGame.marker, progress: S.whaleGame.progress} : null,
			action_cooldown: S.actionCooldown, tool: S.tool, arrows_fired: s.arrowsFired || 0, inventory: {...s.inventory},
			menu_index: S.menuIndex, focus: act ? (act.id || act.tagName) : null, focus_key: act?.dataset?.key || null,
			toast: q('toast').textContent, toast_hidden: q('toast').classList.contains('hidden'),
			moves: [...window.__moves], toasts: [...window.__toasts], save_writes: window.__stores['simm-save-v1'] || 0,
		};
	});
}

// Godot's string-to-number parse is off by one bit for some 16- and 17-digit
// numbers, so every number here that is not a whole number is also listed in
// f64 with its exact 64-bit pattern (little-endian hex).
function withF64(obj) {
	const f64 = {};
	const walk = v => { if (typeof v === 'number') { if (!Number.isInteger(v) && Number.isFinite(v)) { const b = Buffer.alloc(8); b.writeDoubleLE(v); f64[String(v)] = b.toString('hex'); } } else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
	walk(obj);
	return {...obj, f64};
}

const runs = [];
let run = null;
async function record(label) {
	input(['record', label]);
	const r = await read();
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, ...r};
	// The move and toast lists are kept once per run, at the end; each step keeps their lengths.
	entry.move_count = r.moves.length; entry.toast_count = r.toasts.length;
	run.moves = r.moves; run.toasts = r.toasts;
	delete entry.moves; delete entry.toasts;
	run.steps.push(entry);
	console.log(`  ${entry.at_s}s ${label}: cam ${r.camera} mode ${r.input_mode} aim ${r.aim.map(v => v.toFixed(3))} face ${r.face} ptr ${JSON.stringify(r.pointer)} charge ${JSON.stringify(r.charge)} arrows ${r.arrows_fired} saves ${r.save_writes} menu ${r.menu} whale ${JSON.stringify(r.whale)} held ${r.whale_held} toast ${r.toast_hidden ? '-' : JSON.stringify(r.toast)}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, lang, change) {
	run = {id, about, lang, inputs: [], steps: [], shots: [], dispatches: []}; runs.push(run); D.down = new Set();
	run.stored = {'simm-language': lang, 'simm-save-v1': prepared(change)};
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }

(async () => {
	// Run 1: the camp by mouse and keyboard, in Estonian. The bow is the fourth
	// tool. Pointer moves at four points, the camera turned by Z, V and the
	// d-pad, Alt and Meta with Z and V, a click with the hand, the bow drawn by
	// Space and by the mouse, then blur, a hidden page and pagehide.
	begin('camp_mouse_et', 'Estonian. The save_pad_a save at camp (1200, 992), camera 0, with the tools hand, axe, pickaxe and bow. The pad is in from the start; A continues.', 'et', s => {
		s.tools = ['hand', 'axe', 'pickaxe', 'bow']; s.effects = {}; s.camera = 0;
	});
	await open(run.stored);
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await move(640, 360); await record('mouse to 640, 360');
	await move(900, 300); await record('mouse to 900, 300');
	await move(400, 500); await record('mouse to 400, 500');
	await move(1000, 620); await record('mouse to 1000, 620');
	await shot('g7_29_pointer_aim_camp');
	await press('KeyZ'); await record('Z: the camera turns');
	await shot('g7_30_camera_turn_toast');
	await move(700, 250); await record('mouse to 700, 250 with the camera turned');
	await press('KeyV'); await record('V');
	await press('KeyV'); await record('V again');
	await tap(PAD.right); await record('d-pad right');
	await tap(PAD.left); await record('d-pad left');
	await move(520, 440); await record('mouse to 520, 440 at camera 1');
	await press('Alt+KeyZ'); await record('Alt+Z');
	await press('Meta+KeyV'); await record('Meta+V');
	await press('Alt+Digit4'); await record('Alt+4');
	await move(760, 360); await mouseDown(); await record('mouse down with the hand');
	await mouseUp(); await record('mouse up');
	await press('Digit4'); await record('4: the bow');
	await keyDown('Space'); await wait(500); await record('Space held 0.5 s with the bow');
	await keyUp('Space'); await record('Space let go');
	await keyDown('Space'); await wait(300); await record('Space held again');
	await dispatch('blur'); await record('blur while Space is held');
	await keyUp('Space'); await record('Space let go after the blur');
	await mouseDown(); await wait(300); await record('mouse down with the bow');
	await dispatch('pointercancel'); await record('pointercancel');
	await mouseUp(); await record('mouse up after the cancel');
	await mouseDown(); await wait(400); await record('mouse down with the bow again');
	await mouseUp(); await record('mouse up: the arrow');
	await keyDown('KeyW'); await wait(400); await record('W held');
	await dispatch('hidden'); await wait(400); await record('page hidden while W is held');
	await wait(400); await record('0.4 s later');
	await dispatch('shown'); await record('page shown');
	await keyUp('KeyW'); await record('W let go');
	await dispatch('pagehide'); await record('pagehide');
	end(); await close();

	// Run 2: the first chest of the forest cave, in English. The camera turn is
	// refused in the cave; the pointer is not turned or lifted there. A opens the
	// chest; RT and X are pressed in the chest menu; Escape closes it.
	begin('cave_chest_en', 'English. The save_pad_a save in the forest cave in front of its first chest (752, 1596), camera 1, with 12 wood and 5 stone. The pad is in from the start; A continues.', 'en', s => {
		s.inCave = true; s.caveDiscovered = true; s.player = {...s.player, x: 752, y: 1596}; s.camera = 1; s.effects = {};
		s.inventory.wood = 12; s.inventory.stone = 5;
	});
	await open(run.stored);
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await press('KeyZ'); await record('Z in the cave');
	await tap(PAD.right); await record('d-pad right in the cave');
	await move(640, 360); await record('mouse to 640, 360');
	await move(300, 200); await record('mouse to 300, 200');
	await tap(PAD.a); await wait(300); await record('A: the chest menu');
	await shot('g7_31_cave_chest_menu');
	await button(PAD.rt, true); await wait(300); await record('RT held in the chest menu');
	await button(PAD.rt, false); await wait(300); await record('RT let go');
	await tap(PAD.x); await wait(300); await record('X: the focused stack');
	await press('Escape'); await record('Escape');
	end(); await close();

	// Run 3: the whale game, in Estonian. Simm sits in a boat 196 px from the
	// whale, as in GAME-006's boat route. A opens the whale menu and A starts the
	// game; then A, Enter, RT and Space are pressed during the game.
	begin('whale_et', 'Estonian. The save_pad_a save in a boat on the sea at (5660, 2096), 196 px from the whale. The pad is in from the start; A continues.', 'et', s => {
		const bx = Math.floor(5660 / 32), by = Math.floor(2096 / 32);
		s.buildings.push({type: 'boat', x: bx, y: by, id: 'boat-route'});
		s.boatId = 'boat-route'; s.player = {...s.player, x: 5660, y: 2096}; s.effects = {};
	});
	await open(run.stored);
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.a); await wait(300); await record('A: the whale menu');
	await tap(PAD.a); await wait(100); await record('A: the game starts');
	await shot('g7_32_whale_game_started');
	await tap(PAD.a); await record('A during the game');
	await press('Enter'); await record('Enter during the game');
	await button(PAD.rt, true); await wait(500); await record('RT held 0.5 s');
	await button(PAD.rt, false); await wait(500); await record('RT let go 0.5 s');
	await keyDown('Space'); await wait(500); await record('Space held 0.5 s');
	await keyUp('Space'); await wait(300); await record('Space let go');
	await press('Escape'); await record('Escape');
	end(); await close();

	const out = {
		about: 'GAME-007 fourth slice: the pointer, key up, blur and a hidden page, Alt and Meta, the camera turn, the chest menu and the whale game, played in browser 0.6 (src/index.html served from this checkout) in headless Chromium by mouse, keyboard and a synthetic pad, with four events dispatched by the script. Read with getters appended to the served game.js; nothing in src/ changed.',
		chromium: D.browserVersion, viewport: [1280, 720],
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(withF64(out), null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'input_route.json'), ascii + '\n');
	console.log('wrote input_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
