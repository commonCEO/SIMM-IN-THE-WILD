// GAME-007 fifth slice: localization and accessibility, read from browser 0.6
// as it runs. The page's language, the static texts and labels in both
// languages, the accessibility attributes of the title, the bench, the bag, the
// skills, the pause menu and the fire menu, the focus outline, and the one
// reduced-motion rule.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/a11y_route.cjs
// Output: a11y_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Each run opens src/index.html in headless Chromium at 1280 x 720. Run 1 has
// nothing stored and Chromium's reduced-motion setting on; the other runs have
// it off and one prepared save in localStorage, made from the version 6 save in
// browser_saves.json (title case save_pad_a) with the fields each run names
// changed. The pad is a synthetic standard pad behind navigator.getGamepads();
// the keyboard and the clicks are Playwright's.
//
// Serving and reading are as in input_route.cjs: the served copy of
// src/game.js gets one line appended with read-only getters on window.__simm
// (the same getters). Each record reads the page itself: document.lang, the
// title, every element with a role, an aria-* attribute, a tabindex or a title
// (svg icons counted, not listed), the focused element and the pad-focused
// elements with their computed outline, matchMedia for reduced motion and the
// title art's computed animation name. On the title steps it also lists every
// text node of the body, as game.js's own static copy collects them. No screen
// reader is run. Nothing in src/ is changed and nothing is written through the
// getters.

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

async function open(stored, reducedMotion) {
	D.errors = [];
	D.server = await serve();
	D.browser = await chromium.launch(); D.browserVersion = D.browser.version();
	D.ctx = await D.browser.newContext({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1, reducedMotion});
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
	const shownEls = r.elements.filter(e => e.shown).length;
	console.log(`  ${entry.at_s}s ${label}: lang ${r.lang} menu ${r.menu} focus ${r.focus ? (r.focus.id || r.focus.tag) + ' ' + r.focus.outline.join(' ') : null} pad-focused ${r.pad_focused.length} shown ${shownEls} motion ${JSON.stringify(r.motion)} fuel ${JSON.stringify(r.fuel)}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, lang, reducedMotion, change) {
	run = {id, about, lang, reduced_motion: reducedMotion, inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set();
	run.stored = {};
	if (lang) run.stored['simm-language'] = lang;
	if (change) run.stored['simm-save-v1'] = prepared(change);
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }
const atBench = s => { s.player = {...s.player, x: 1027, y: 952}; s.effects = {}; s.inCave = false; s.interior = false; s.inventory.herbs = 2; };
const atFire = s => { s.player = {...s.player, x: 1200, y: 992}; s.effects = {}; s.buildings.push({type: 'fire', x: 37, y: 30, fuel: 30, id: 'fire-route'}); };

(async () => {
	// Run 1: the title with nothing stored, so in English, with reduced motion on.
	// Tab moves the keyboard focus; the title's language buttons are clicked.
	begin('title_reduced_en', 'Nothing stored, so English and no save. Chromium reduced motion on.', null, 'reduce', null);
	await open(run.stored, 'reduce');
	await record('the title in English, reduced motion on', true);
	await shot('g7_33_title_english_reduced_motion');
	await press('Tab'); await record('Tab: the keyboard focus');
	await click('[data-language="et"]'); await record('a click on Eesti', true);
	await click('[data-language="en"]'); await record('a click on English', true);
	end(); await close();

	// Runs 2 and 3: at the camp bench, in Estonian and in English, reduced motion off.
	// A continues and A opens the bench; the d-pad moves the focus; B closes;
	// View opens the bag and RB four times reaches the skills; B closes; Menu
	// opens the pause menu; Escape closes it.
	for (const lang of ['et', 'en']) {
		begin('bench_' + lang, (lang === 'et' ? 'Estonian' : 'English') + '. The save_pad_a save at the camp bench (1027, 952) with 2 herbs added, so plant fibre can be made. Reduced motion off. The pad is in from the start.', lang, 'no-preference', atBench);
		await open(run.stored, 'no-preference');
		await record('the title, reduced motion off', true);
		await tap(PAD.a); await wait(600); await record('A: the save continues');
		await tap(PAD.a); await wait(300); await record('A: the bench');
		if (lang === 'et') await shot('g7_34_bench_estonian_focus');
		await tap(PAD.down); await record('d-pad down');
		await tap(PAD.b); await record('B');
		await tap(PAD.view); await wait(200); await record('View: the bag');
		for (let i = 0; i < 4; i++) await tap(PAD.rb);
		await wait(200); await record('RB four times: the skills');
		if (lang === 'en') await shot('g7_35_skills_english');
		await tap(PAD.b); await record('B');
		await tap(PAD.menu); await wait(200); await record('Menu: the pause menu');
		if (lang === 'en') await shot('g7_36_pause_menu_focus_english');
		await press('Escape'); await record('Escape');
		end(); await close();
	}

	// Runs 4 and 5: at a fire with 30 s of fuel next to the camp, in English and in Estonian.
	for (const lang of ['en', 'et']) {
		begin('fire_' + lang, (lang === 'et' ? 'Estonian' : 'English') + '. The save_pad_a save at the camp (1200, 992) with a fire added at tile (37, 30) with 30 s of fuel. The pad is in from the start.', lang, 'no-preference', atFire);
		await open(run.stored, 'no-preference');
		await tap(PAD.a); await wait(600); await record('A: the save continues');
		await tap(PAD.a); await wait(300); await record('A: the fire');
		if (lang === 'en') await shot('g7_37_fire_menu_english');
		await tap(PAD.b); await record('B');
		end(); await close();
	}

	const out = {
		about: 'GAME-007 fifth slice: localization and accessibility read from browser 0.6 (src/index.html served from this checkout) in headless Chromium, by a synthetic pad, the keyboard and clicks.',
		chromium: D.browserVersion, viewport: [1280, 720],
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'src/style.css': sha('src/style.css'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'a11y_route.json'), ascii + '\n');
	console.log('wrote a11y_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
