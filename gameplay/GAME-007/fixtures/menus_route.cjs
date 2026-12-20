// GAME-007 seventh slice: the menus the fifth slice's route did not open,
// read from browser 0.6 as it runs. The tabs of the journal, build and map
// menus, the map, the language list, the help page, the new game question, an
// NPC, a chest and the whale game, in both languages where they have their own
// texts, and the pause menu's own scroll in a short window.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/menus_route.cjs
// Output: menus_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Serving, the synthetic pad and the reading are those of a11y_route.cjs, with
// more fields per record: the open menu (kind, eyebrow, title), the ids of the
// menu's focusable buttons in their order (menuCache), the window size, and the
// scroll of the box that holds the pad focus: the nearest [data-menu-scroll] or
// #modalContent, as game.js:170 picks it, with its scrollTop, scrollHeight,
// clientHeight and top and bottom, and the pad-focused button's top and bottom.
// Each run is 1280 x 720 except the last, which is 1280 x 360. No screen reader
// is run. Nothing in src/ is changed and nothing is written through the getters.
//
// The save edits set interior to null, as model.js:9 and leaveHouse
// (game.js:73) do. The fifth slice's a11y_route.cjs sets it to false, which no
// 0.6 code writes. The map's own marker (game.js:594) reads
// state.interior?.outside.x, which throws on false and not on null, so with
// false the map tab stops the frame loop. That route never opened the map.
// The last run here keeps that case: interior false, View, LB to the map, B.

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
	'get charge(){return charge},get keys(){return keys},get whaleHeld(){return whaleHeld},get whaleGame(){return whaleGame},get actionCooldown(){return actionCooldown},get menuIndex(){return menuIndex},get last(){return last},get menuIds(){return menuCache.map(b=>b.id||b.dataset.language||b.dataset.key||b.dataset.skill||b.textContent.trim().slice(0,40))}};\n';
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

(async () => {
	// Runs 1 and 2: the main tabs, the language list, the help page and the new
	// game question, in English and in Estonian.
	for (const lang of ['en', 'et']) {
		begin('menus_' + lang, (lang === 'et' ? 'Estonian' : 'English') + '. The save_pad_a save at the camp bench (1027, 952) with 2 herbs added. The pad is in from the start; A continues.', lang, atBench);
		await open(run.stored, 'no-preference');
		await tap(PAD.a); await wait(600); await record('A: the save continues');
		await tap(PAD.view); await wait(200); await record('View: the bag');
		for (const name of ['journal', 'craft', 'build', 'skills', 'map', 'bag']) {
			await tap(PAD.rb); await wait(250); await record('RB: ' + name);
			if (lang === 'en' && name === 'map') await shot('g7_38_map_english');
		}
		await tap(PAD.b); await record('B');
		await tap(PAD.menu); await wait(200); await record('Menu: the pause menu');
		await tap(PAD.down); await tap(PAD.down); await tap(PAD.right); await record('down, down, right');
		await tap(PAD.a); await wait(250); await record('A: the language list');
		if (lang === 'en') await shot('g7_39_language_list_english');
		await tap(PAD.down); await record('down in the language list');
		await tap(PAD.b); await record('B');
		await tap(PAD.menu); await wait(200); await tap(PAD.down); await record('Menu, down');
		await tap(PAD.a); await wait(250); await record('A: the help page');
		await tap(PAD.b); await record('B');
		await tap(PAD.menu); await wait(200); await tap(PAD.down); await tap(PAD.right); await record('Menu, down, right');
		await tap(PAD.a); await wait(250); await record('A: the new game question');
		await tap(PAD.b); await record('B');
		end(); await close();
	}

	// Runs 3 and 4: Bronkings, the smith, next to the camp, in English and in Estonian.
	for (const lang of ['en', 'et']) {
		begin('npc_' + lang, (lang === 'et' ? 'Estonian' : 'English') + '. The save_pad_a save at (1120, 995), 35 px south of Bronkings at (1120, 960). The pad is in from the start; A continues.', lang, atBronkings);
		await open(run.stored, 'no-preference');
		await tap(PAD.a); await wait(600); await record('A: the save continues');
		await tap(PAD.a); await wait(300); await record('A: Bronkings');
		if (lang === 'en') await shot('g7_40_npc_english');
		await tap(PAD.b); await record('B');
		end(); await close();
	}

	// Run 5: the first chest of the forest cave, in English, as in input_route.cjs.
	begin('chest_en', 'English. The save_pad_a save in the forest cave in front of its first chest (752, 1596), camera 1, with 12 wood and 5 stone. The pad is in from the start; A continues.', 'en', atCaveChest);
	await open(run.stored, 'no-preference');
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.a); await wait(300); await record('A: the chest menu');
	await tap(PAD.b); await record('B');
	end(); await close();

	// Run 6: the whale game, in Estonian, as in input_route.cjs.
	begin('whale_et', 'Estonian. The save_pad_a save in a boat on the sea at (5660, 2096), 196 px from the whale. The pad is in from the start; A continues.', 'et', inBoat);
	await open(run.stored, 'no-preference');
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.a); await wait(300); await record('A: the whale menu');
	await tap(PAD.b); await record('B');
	end(); await close();

	// Run 7: the pause menu in a 1280 x 360 window, in English. The d-pad walks
	// the pad focus down to the zoom row and back up.
	begin('short_pause_en', 'English, a 1280 x 360 window. The save_pad_a save at the camp bench (1027, 952). The pad is in from the start; A continues.', 'en', atBench, [1280, 360]);
	await open(run.stored, 'no-preference', {width: 1280, height: 360});
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.menu); await wait(250); await record('Menu: the pause menu');
	for (let i = 1; i <= 4; i++) { await tap(PAD.down); await record('down ' + i); }
	await shot('g7_41_pause_short_window_scrolled');
	await tap(PAD.right); await record('right');
	await tap(PAD.right); await record('right again');
	for (let i = 1; i <= 4; i++) { await tap(PAD.up); await record('up ' + i); }
	await tap(PAD.b); await record('B');
	end(); await close();

	// Run 8: the fifth slice's save edit, interior false, which no 0.6 code
	// writes. The map tab throws at game.js:594 and the frame loop stops: B does
	// nothing after it. Kept as evidence for that route's prepared state.
	begin('map_false_en', 'English. The save_pad_a save at the camp bench (1027, 952) with interior set to false, as a11y_route.cjs sets it. The pad is in from the start; A continues.', 'en', s => { atBench(s); s.interior = false; });
	run.error_stacks = [];
	await open(run.stored, 'no-preference');
	D.page.on('pageerror', e => run.error_stacks.push(String(e.stack).split('\n').slice(0, 3).map(l => l.trim().replace(/\(https?:\/\/[^/]+\//, '(')).join(' | ')));
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.view); await wait(200); await record('View: the bag');
	await tap(PAD.lb); await wait(250); await record('LB: the map');
	await tap(PAD.b); await wait(250); await record('B');
	end(); await close();

	const out = {
		about: 'GAME-007 seventh slice: the menus the fifth slice did not open and the pause menu in a short window, read from browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad.',
		chromium: D.browserVersion,
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'src/style.css': sha('src/style.css'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'menus_route.json'), ascii + '\n');
	console.log('wrote menus_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
