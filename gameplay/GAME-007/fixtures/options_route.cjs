// GAME-007 second slice: the pause menu, the language picker and the options
// (zoom, sound, fullscreen, help), played in browser 0.6 by a synthetic pad, the
// keyboard, the mouse wheel and clicks.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/options_route.cjs
// Output: options_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Each run opens src/index.html in headless Chromium at 1280 x 720 with one
// synthetic standard-mapping pad. Before the first load of a run, localStorage
// is emptied and the run's stored values are put in it (simm-language,
// simm-zoom, a save); a reload in the same run keeps what the game stored.
//
// Serving and reading are as in title_route.cjs: the served copy of src/game.js
// gets one line appended with read-only getters on window.__simm. The getters
// added for this slice: cameraZoom, padReadAt, viewport, menuIndex, the ids of
// the menu buttons, getLanguage(), death, buildType. The pad's getGamepads() also
// writes a log while a run asks for one: for each call, 0.6's padReadAt (set by
// readPad just before the call), the zoom before this frame's update, R3 and the
// right stick. Nothing in src/ is changed and nothing is written through the
// getters.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = path.join(__dirname, '../evidence');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
const READER = '\n;window.__simm={get state(){return state},get started(){return started},get paused(){return paused},get menuKind(){return menuKind},get saveFound(){return saveFound},get assetsReady(){return assetsReady},' +
	'get cameraZoom(){return cameraZoom},get padReadAt(){return padReadAt},get viewport(){return {width:viewport.width,height:viewport.height,zoom:viewport.zoom}},get menuIndex(){return menuIndex},get menuIds(){return menuCache.map(b=>b.id||b.dataset.language||b.textContent)},get language(){return getLanguage()},get death(){return death},get buildType(){return buildType}};\n';
const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, view: 8, menu: 9, r3: 11, up: 12, down: 13, left: 14, right: 15};

const D = {page: null, browser: null, ctx: null, server: null, errors: [], t0: 0, down: new Set(), axes: [0, 0, 0, 0]};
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
		// Only the first load of a run seeds localStorage; a reload keeps what the game stored.
		if (!sessionStorage.getItem('__seeded')) {
			localStorage.clear();
			for (const [k, v] of Object.entries(stored)) localStorage.setItem(k, v);
			sessionStorage.setItem('__seeded', '1');
		}
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		window.__padLog = null;
		navigator.getGamepads = () => {
			if (window.__padLog && window.__simm) window.__padLog.push([window.__simm.padReadAt, window.__simm.cameraZoom, window.__pad.buttons[11].pressed, window.__pad.axes[3]]);
			return [window.__pad, null, null, null];
		};
	}, stored);
	D.page = await D.ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e)));
	await gotoPage();
}
async function gotoPage() {
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`, {waitUntil: 'load'});
	await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	D.t0 = Date.now();
}
async function reload() { D.down = new Set(); D.axes = [0, 0, 0, 0]; input(['reload']); await D.page.reload({waitUntil: 'load'}); await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000}); }
async function close() { await D.browser.close(); D.server.close(); }

// Every input is also logged in run.inputs, so the module replay can feed the
// same inputs in the same order: ['pad', [held buttons], [axes]], ['key', code],
// ['wheel', deltaY], ['click', selector], ['volume', value], ['reload'],
// ['pad_log', [[padReadAt, zoomBefore, r3, ay], ...]] and ['record', label].
function input(x) { if (run) run.inputs.push(x); }
async function setPad() {
	input(['pad', [...D.down].sort((a, b) => a - b), [...D.axes]]);
	await D.page.evaluate(([down, axes]) => {
		window.__pad.buttons.forEach((b, i) => { b.pressed = down.includes(i); b.value = b.pressed ? 1 : 0; });
		window.__pad.axes = axes; window.__pad.timestamp = performance.now();
	}, [[...D.down], D.axes]);
}
async function button(i, down) { if (down) D.down.add(i); else D.down.delete(i); await setPad(); }
async function tap(i) { await button(i, true); await wait(150); await button(i, false); await wait(350); }
async function key(code) { await D.page.keyboard.press(code); input(['key', code]); await wait(150); }
async function click(sel) { await D.page.click(sel); input(['click', sel]); await wait(250); }
async function wheel(dy) {
	const box = await D.page.locator('#game').boundingBox();
	await D.page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
	await D.page.mouse.wheel(0, dy); input(['wheel', dy]); await wait(200);
}
async function volume(v) {
	await D.page.evaluate(v => { const r = document.getElementById('volume'); r.value = String(v); r.dispatchEvent(new Event('input', {bubbles: true})); }, v);
	input(['volume', v]); await wait(100);
}
// Hold R3 with the right stick at ay for ms, logging every pad read from just
// before the press to just after the release.
async function zoomStick(ay, ms) {
	await D.page.evaluate(() => { window.__padLog = []; });
	await wait(60);
	D.down.add(PAD.r3); D.axes = [0, 0, 0, ay]; await setPad();
	await wait(ms);
	D.down.delete(PAD.r3); D.axes = [0, 0, 0, 0]; await setPad();
	await wait(60);
	const log = await D.page.evaluate(() => { const l = window.__padLog; window.__padLog = null; return l; });
	run.inputs.pop(); run.inputs.pop(); // the two ['pad', ...] lines are carried by the log
	input(['pad_log', log]);
	return log;
}

async function read() {
	return D.page.evaluate(() => {
		const q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
		const S = window.__simm, s = S.state;
		const toast = q('toast'), modal = q('modal'), focused = document.querySelector('.pad-focused'), content = q('modalContent');
		const rect = b => { const r = b.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; };
		const hud = {};
		for (const id of ['zoomOut', 'zoomValue', 'zoomIn', 'audioButton', 'fullscreenButton', 'helpButton', 'languageButton', 'pauseButton', 'controllerStatus'])
			hud[id] = t(q(id));
		const aria = {zoomOut: q('zoomOut').getAttribute('aria-label'), zoomIn: q('zoomIn').getAttribute('aria-label'), volume: q('volume').getAttribute('aria-label'),
			languageButton: q('languageButton').getAttribute('aria-label'), closeModal: q('closeModal').getAttribute('aria-label'), audio_pressed: q('audioButton').getAttribute('aria-pressed')};
		const title_lang = [...document.querySelectorAll('.language-choices [data-language]')].map(b => [b.dataset.language, t(b), b.getAttribute('aria-pressed')]);
		let stored = null;
		try { const p = JSON.parse(localStorage.getItem('simm-save-v1') || 'null'); stored = p ? {version: p.version, day: p.state?.day} : null; } catch { stored = 'unreadable'; }
		return {
			started: S.started, paused: S.paused, menu: modal.open ? modal.dataset.kind : null, menu_kind: S.menuKind, death: !!S.death, build: S.buildType || null,
			language: S.language, html_lang: document.documentElement.lang, title: document.title,
			zoom: S.cameraZoom, viewport: S.viewport, canvas_zoom: q('game').dataset.zoom,
			stored_language: localStorage.getItem('simm-language'), stored_zoom: localStorage.getItem('simm-zoom'), stored_save: stored,
			focus: document.activeElement ? (document.activeElement.id || document.activeElement.dataset.language || document.activeElement.tagName) : null,
			pad_focused: focused ? (focused.id || focused.dataset.language || t(focused)) : null, menu_index: S.menuIndex, menu_ids: S.menuIds,
			hud, aria, title_lang, volume: q('volume').value, fullscreen: !!document.fullscreenElement,
			start_text: t(q('startButton')), new_text: t(q('newGameButton')), load_status: t(q('loadStatus')), intro: t(document.querySelector('.intro-card p')),
			overlay_hidden: q('startOverlay').classList.contains('hidden'),
			toast: toast && !toast.classList.contains('hidden') ? t(toast) : null,
			modal: modal.open ? {eyebrow: t(q('modalEyebrow')), title: t(q('modalTitle')), hint: t(document.querySelector('.modal-hint')),
				tabs_hidden: q('menuTabs').classList.contains('hidden'),
				buttons: [...content.querySelectorAll('button')].map(b => [b.id || b.dataset.language || '', t(b), b.getAttribute('aria-pressed')]),
				notes: [...content.querySelectorAll('p')].map(t), text: t(content), scroll: content.scrollTop, scroll_max: content.scrollHeight - content.clientHeight,
				rects: [...content.querySelectorAll('button')].map(rect)} : null,
		};
	});
}

// Godot's string-to-number parse is off by one bit for some 16- and 17-digit
// numbers, so every number here that is not a whole number is also listed in
// f64 with its exact 64-bit pattern (little-endian hex); the tests read numbers
// through that table.
function withF64(obj) {
	const f64 = {};
	const walk = v => { if (typeof v === 'number') { if (!Number.isInteger(v) && Number.isFinite(v)) { const b = Buffer.alloc(8); b.writeDoubleLE(v); f64[String(v)] = b.toString('hex'); } } else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
	walk(obj);
	return {...obj, f64};
}

const runs = [];
let run = null;
async function record(label, extra) {
	input(['record', label]);
	const r = await read();
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, ...r, ...(extra || {})};
	run.steps.push(entry);
	console.log(`  ${entry.at_s}s ${label}: lang ${r.language} started ${r.started} menu ${r.menu} focus ${r.pad_focused || r.focus} zoom ${r.zoom} (${r.hud.zoomValue}) audio ${r.hud.audioButton} toast ${r.toast}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, stored) {
	run = {id, about, stored, inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set(); D.axes = [0, 0, 0, 0];
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }

// The walk through the pause menu: d-pad presses from the first button.
const WALK = ['right', 'right', 'down', 'left', 'left', 'down', 'right', 'right', 'down', 'up', 'left', 'down', 'left', 'up', 'up', 'up', 'right', 'down', 'down', 'down'];

(async () => {
	// Run 1: no stored language or zoom. The title, the title's language buttons,
	// R3 on the title, then the pause menu by pad: its buttons, the walk, the
	// three zoom buttons, the language list, the help page.
	begin('pad_pause_menu', 'No stored language or zoom. Title, the title language buttons by click, R3 on the title, then the pause menu by pad.', {});
	await open({});
	await record('title, nothing stored');
	await shot('g7_10_title_default_english');
	const titleLog = await zoomStick(-1, 400);
	await record('title, R3 held with the right stick up', {pad_reads: titleLog.length});
	await zoomStick(1, 400);
	await record('title, R3 held with the right stick down');
	await click('.language-choices [data-language="et"]');
	await record('title, Eesti clicked');
	await shot('g7_11_title_eesti');
	await click('.language-choices [data-language="en"]');
	await record('title, English clicked');
	await tap(PAD.a);
	await record('A: game started');
	await tap(PAD.menu);
	await record('Menu: pause menu');
	await shot('g7_12_pause_menu_english');
	for (const d of WALK) { await tap(PAD[d]); await record('walk ' + d); }
	// To the zoom row: from the first button, down three times reaches the zoom row (checked by the record).
	await tap(PAD.menu); await record('Menu: pause menu closed');
	await tap(PAD.menu); await record('Menu: pause menu again');
	await tap(PAD.down); await tap(PAD.down); await tap(PAD.down);
	await record('down three times');
	await tap(PAD.right); await record('right');
	for (let i = 0; i < 8; i++) { await tap(PAD.a); await record('A on the focused zoom button ' + (i + 1)); }
	await tap(PAD.left); await record('left');
	for (let i = 0; i < 12; i++) { await tap(PAD.a); await record('A on the focused zoom button, back ' + (i + 1)); }
	await tap(PAD.right); await record('right: stays on the zoom-in button');
	await tap(PAD.left); await tap(PAD.down); await record('left and down: the default zoom button, scrolled into view');
	await tap(PAD.a); await record('A on the default zoom button');
	await shot('g7_13_pause_zoom_row');
	await tap(PAD.up); await tap(PAD.up); await record('up twice');
	await tap(PAD.right); await record('right');
	await tap(PAD.a); await record('A: language list');
	await shot('g7_14_language_list_english');
	await tap(PAD.down); await record('down in the language list');
	await tap(PAD.a); await record('A: Eesti chosen');
	await shot('g7_15_language_list_after_eesti');
	await tap(PAD.a); await record('A again on the focused button');
	await tap(PAD.down); await tap(PAD.a); await record('down and A: Eesti again');
	await tap(PAD.b); await record('B: language list closed');
	await shot('g7_16_hud_estonian');
	await tap(PAD.menu); await record('Menu: pause menu in Estonian');
	await shot('g7_17_pause_menu_estonian');
	await tap(PAD.down); await record('down');
	await tap(PAD.a); await record('A: help page');
	await shot('g7_18_help_estonian');
	await tap(PAD.down); await record('down on the help page');
	await tap(PAD.down); await record('down again on the help page');
	await tap(PAD.up); await record('up on the help page');
	await tap(PAD.lb); await record('LB on the help page');
	await tap(PAD.a); await record('A on the help page');
	await tap(PAD.menu); await record('Menu: pause menu');
	await tap(PAD.b); await record('B: pause menu closed');
	end(); await close();

	// Run 2: the keyboard, the mouse wheel, R3 in the game, and the HUD by click,
	// in Estonian; then a reload.
	begin('keys_wheel_clicks', 'Language et stored. Keyboard, wheel, R3 in the game and the HUD by click; then a reload.', {'simm-language': 'et'});
	await open({'simm-language': 'et'});
	await record('title, et stored');
	await key('Equal'); await record('Equal before the start');
	await key('Escape'); await record('Escape before the start');
	await key('Enter'); await record('Enter: game started');
	await key('Equal'); await record('Equal'); await key('NumpadAdd'); await record('NumpadAdd');
	await key('Minus'); await record('Minus'); await key('NumpadSubtract'); await record('NumpadSubtract');
	await wheel(-100); await record('wheel up'); await wheel(-100); await record('wheel up');
	await wheel(100); await record('wheel down'); await wheel(3); await record('wheel down by 3');
	const gameLog = await zoomStick(-1, 700);
	await record('R3 held with the right stick up', {pad_reads: gameLog.length});
	const gameLog2 = await zoomStick(0.2, 300);
	await record('R3 held with the right stick at 0.2', {pad_reads: gameLog2.length});
	const gameLog3 = await zoomStick(0.6, 500);
	await record('R3 held with the right stick at 0.6', {pad_reads: gameLog3.length});
	await key('Escape'); await record('Escape: pause menu');
	await key('Equal'); await record('Equal while paused');
	await wheel(-100); await record('wheel while paused');
	await zoomStick(-1, 300); await record('R3 while paused');
	await key('ArrowRight'); await record('ArrowRight in the pause menu');
	await key('KeyS'); await record('KeyS in the pause menu');
	await key('Escape'); await record('Escape: pause menu closed');
	await click('#zoomIn'); await record('zoomIn clicked'); await click('#zoomOut'); await record('zoomOut clicked');
	await click('#helpButton'); await record('helpButton clicked');
	await click('#closeModal'); await record('closeModal clicked');
	await click('#languageButton'); await record('languageButton clicked');
	await shot('g7_19_language_list_estonian');
	await click('#modalContent [data-language="en"]'); await record('English clicked in the list');
	await key('Escape'); await record('Escape: list closed');
	await click('#audioButton'); await wait(300); await record('audioButton clicked');
	await volume(30); await record('volume 30');
	await click('#audioButton'); await wait(300); await record('audioButton clicked again');
	await click('#fullscreenButton'); await wait(500); await record('fullscreenButton clicked');
	await shot('g7_20_after_fullscreen_click');
	await click('#fullscreenButton'); await wait(500); await record('fullscreenButton clicked again');
	await click('#pauseButton'); await record('pauseButton clicked');
	await click('#resumeGame'); await record('resumeGame clicked');
	await reload(); await record('reloaded');
	await shot('g7_21_reloaded');
	end(); await close();

	// Run 3: the pause menu's other buttons by pad, in English with a save.
	begin('pause_buttons', 'Language en stored. The pause menu buttons by pad: skills, journal, new game, resume; Menu and B close.', {'simm-language': 'en'});
	await open({'simm-language': 'en'});
	await tap(PAD.a); await record('A: game started');
	await tap(PAD.menu); await tap(PAD.right); await record('Menu and right');
	await tap(PAD.a); await record('A: skills');
	await tap(PAD.b); await record('B: skills closed');
	await tap(PAD.menu); await tap(PAD.down); await tap(PAD.down); await record('Menu, down, down');
	await tap(PAD.a); await record('A: journal');
	await tap(PAD.menu); await record('Menu: journal closed');
	await tap(PAD.menu); await tap(PAD.down); await tap(PAD.right); await record('Menu, down, right');
	await tap(PAD.a); await record('A: new game question');
	await tap(PAD.b); await record('B: question closed');
	await tap(PAD.menu); await tap(PAD.rb); await record('Menu and RB');
	await tap(PAD.y); await record('Y in the pause menu');
	await tap(PAD.a); await record('A: resume');
	await tap(PAD.view); await record('View: bag');
	await tap(PAD.menu); await record('Menu while the bag is open');
	end(); await close();

	// Run 4: stored values read at load.
	begin('stored_values', 'Stored simm-zoom and simm-language values read at page load.', {});
	const cases = [['1.2', 'et'], ['0x1', 'EN'], ['2', 'fr'], ['abc', ''], [' 0.6 ', 'en'], ['0.55', 'et'], ['1e0', 'et']];
	const loads = [];
	for (const [z, l] of cases) {
		await open({'simm-zoom': z, 'simm-language': l});
		const r = await read();
		loads.push({stored_zoom: z, stored_language: l, zoom: r.zoom, zoom_text: r.hud.zoomValue, language: r.language, html_lang: r.html_lang, start_text: r.start_text, viewport: r.viewport, after_zoom: r.stored_zoom, after_language: r.stored_language});
		console.log(`  zoom ${JSON.stringify(z)} lang ${JSON.stringify(l)} -> ${r.zoom} ${r.hud.zoomValue} ${r.language}`);
		await close();
	}
	run.loads = loads; run.page_errors = [];

	const out = {
		about: 'GAME-007 second slice: the pause menu, the language picker, zoom, sound, fullscreen and help, played in browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad, the keyboard, the wheel and clicks. Read with getters appended to the served game.js; nothing in src/ changed.',
		chromium: D.browserVersion, viewport: [1280, 720],
		sources: {'src/game.js': sha('src/game.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/audio.js': sha('src/audio.js'), 'src/index.html': sha('src/index.html')},
		walk: WALK, runs,
	};
	const ascii = JSON.stringify(withF64(out), null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'options_route.json'), ascii + '\n');
	console.log('wrote options_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
