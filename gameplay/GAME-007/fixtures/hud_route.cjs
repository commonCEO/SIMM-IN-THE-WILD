// GAME-007 third slice: the HUD and its toasts, played in browser 0.6 by a
// synthetic pad (and two clicks for the language list).
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/hud_route.cjs
// Output: hud_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Each run opens src/index.html in headless Chromium at 1280 x 720. Before the
// first load, localStorage is emptied and the run's stored language and one
// prepared save are put in it. The prepared saves start from the version 6 save
// in browser_saves.json (title case save_pad_a) with the fields each run names
// changed (the day, the clock, the hearts, the food, the points, the tools, the
// place, the heat). The synthetic pad can be plugged in and out: while it is out,
// getGamepads() returns no pad.
//
// Serving and reading are as in options_route.cjs: the served copy of
// src/game.js gets one line appended with read-only getters on window.__simm.
// The getters added for this slice: toastTime, damageFlash, invulnerable,
// elapsed, tool, maxHealth(state), biomeAt(Simm's place), the first open
// journal step's title, getLanguage(). Three MutationObservers list every text
// written to the controller line, the quest tracker and the toast. Nothing in
// src/ is changed and nothing is written through the getters.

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
	'get toastTime(){return toastTime},get damageFlash(){return damageFlash},get invulnerable(){return invulnerable},get elapsed(){return elapsed},get tool(){return tool},get language(){return getLanguage()},' +
	'get maxHealth(){return maxHealth(state)},get biome(){return biomeAt(state.player.x,state.player.y)},get journalTitle(){const q=questSteps(state).find(q=>!q.done);return q?q.title:null}};\n';
const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15};
const golden = JSON.parse(fs.readFileSync(path.join(__dirname, 'browser_saves.json'), 'utf8'));
const hudGolden = JSON.parse(fs.readFileSync(path.join(__dirname, 'browser_hud.json'), 'utf8'));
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

async function open(stored, padIn) {
	D.errors = [];
	D.server = await serve();
	D.browser = await chromium.launch(); D.browserVersion = D.browser.version();
	D.ctx = await D.browser.newContext({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1});
	await D.ctx.addInitScript(([stored, padIn]) => {
		localStorage.clear();
		for (const [k, v] of Object.entries(stored)) localStorage.setItem(k, v);
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		window.__padIn = padIn;
		navigator.getGamepads = () => window.__padIn ? [window.__pad, null, null, null] : [null, null, null, null];
		// Every text written to these three elements, in order.
		window.__writes = {controllerStatus: [], questTracker: [], toast: []};
		document.addEventListener('DOMContentLoaded', () => {
			for (const id of Object.keys(window.__writes)) {
				const el = document.getElementById(id);
				new MutationObserver(list => { for (const m of list) if (m.type === 'childList' && (m.addedNodes.length || m.removedNodes.length)) window.__writes[id].push(el.textContent); })
					.observe(el, {childList: true});
			}
		});
	}, [stored, padIn]);
	D.page = await D.ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e)));
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`, {waitUntil: 'load'});
	await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	D.t0 = Date.now();
}
async function close() { await D.browser.close(); D.server.close(); }

// Every input is also logged in run.inputs: ['pad', [held buttons]],
// ['pad_in', true/false], ['click', selector], ['record', label].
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
async function padIn(on) { await D.page.evaluate(on => { window.__padIn = on; }, on); input(['pad_in', on]); await wait(250); }
async function click(sel) { await D.page.click(sel); input(['click', sel]); await wait(250); }

async function read() {
	return D.page.evaluate(() => {
		const q = id => document.getElementById(id), S = window.__simm, s = S.state;
		const hid = id => q(id).classList.contains('hidden');
		return {
			started: S.started, paused: S.paused, menu: q('modal').open ? q('modal').dataset.kind : null, language: S.language,
			state: {health: s.health, max_health: S.maxHealth, combat: s.skills.combat || 0, charm: !!s.gear?.charm, guardian: !!s.skills.guardian,
				hunger: s.hunger, time: s.time, day: s.day, speed: s.effects?.speed || 0, peace: s.effects?.peace || 0,
				outside: !s.inCave && !s.interior, biome: S.biome, world_age: s.worldAge, heat: s.heat, thirst: s.thirst,
				invulnerable: S.invulnerable, damage_flash: S.damageFlash, paused: S.paused, down: !!S.death,
				toast_time: S.toastTime, elapsed: S.elapsed, tool: S.tool, tools: [...s.tools], inventory: {...s.inventory}, bag_slots: s.bagSlots,
				points: s.points, level: s.level, journal_title: S.journalTitle, x: s.player.x, y: s.player.y},
			hud: {hearts: q('hearts').textContent, hearts_hurt: q('hearts').classList.contains('hurt'), hearts_protected: q('hearts').classList.contains('protected'),
				hearts_label: q('hearts').getAttribute('aria-label'), food_width: q('foodBar').style.width, food_text: q('foodText').textContent,
				sun: q('sunIcon').textContent, day: q('dayLabel').textContent, time: q('timeLabel').textContent, effects: q('effectStatus').textContent,
				protection: q('protectionStatus').textContent, overlay: q('damageOverlay').style.opacity, interaction_hidden: hid('interaction')},
			bar: {hotbar: [...q('hotbar').children].map(b => ({cls: b.className, title: b.title, label: b.getAttribute('aria-label'), pressed: b.getAttribute('aria-pressed'), key: b.querySelector('kbd')?.textContent})),
				bag: q('bagCount').textContent, points: q('pointsLabel').textContent, has_points: q('skillsButton').classList.contains('has-points'),
				level: q('skillSubtitle').textContent, journal: q('questText').textContent},
			toast: q('toast').textContent, toast_hidden: hid('toast'), controller: q('controllerStatus').textContent, tracker: q('questTracker').textContent,
			writes: {controllerStatus: [...window.__writes.controllerStatus], questTracker: [...window.__writes.questTracker], toast: [...window.__writes.toast]},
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
	// The write lists are kept once per run, at the end; each step keeps their lengths.
	entry.write_counts = Object.fromEntries(Object.entries(r.writes).map(([k, v]) => [k, v.length]));
	run.writes = r.writes;
	delete entry.writes;
	run.steps.push(entry);
	const s = r.state;
	console.log(`  ${entry.at_s}s ${label}: ${r.hud.time} hearts ${s.health}/${s.max_health} flash ${s.damage_flash.toFixed(3)} inv ${s.invulnerable.toFixed(3)} toast ${r.toast_hidden ? '-' : JSON.stringify(r.toast)} ${s.toast_time.toFixed(3)} menu ${r.menu} fx ${JSON.stringify(r.hud.effects)}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, lang, pad, change) {
	run = {id, about, lang, pad_at_load: pad, inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set();
	run.stored = {'simm-language': lang, 'simm-save-v1': prepared(change)};
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }

(async () => {
	// Run 1: the camp at nightfall, in Estonian. The pad is plugged in after the
	// title shows; A continues the save 3.5 s of game time before night. The tools
	// are cycled and the pause menu opened before night; after night falls the
	// zombies come, so the run ends with the language change before they reach
	// Simm.
	begin('camp_nightfall_et', 'Estonian. Day 12 at 296.5 s, 5 of 7 hearts (combat 2), food 33.4, 2 points at level 4, four tools, a speed and an animal friend potion running. The pad is plugged in on the title; A continues.', 'et', false, s => {
		s.day = 12; s.time = 296.5; s.health = 5; s.skills.combat = 2; s.hunger = 33.4; s.points = 2; s.level = 4;
		s.tools = ['hand', 'axe', 'pickaxe', 'torch']; s.effects = {speed: 20, peace: 8}; s.inventory.wood = 21; s.inventory.stone = 3;
	});
	await open(run.stored, false);
	await record('title, no pad');
	await padIn(true); await record('pad plugged in');
	await tap(PAD.a); await record('A: the save continues');
	await shot('g7_22_hud_estonian_before_night');
	for (const [b, name] of [[PAD.rb, 'RB'], [PAD.rb, 'RB'], [PAD.rb, 'RB'], [PAD.rb, 'RB'], [PAD.lb, 'LB'], [PAD.lb, 'LB']]) { await tap(b); await record(name); }
	await tap(PAD.menu); await record('Menu: pause menu');
	await wait(1500); await record('pause menu, 1.5 s later');
	await shot('g7_23_pause_menu_hud_kept');
	await tap(PAD.b); await record('B: pause menu closed');
	for (let i = 1; i <= 6; i++) { await wait(1000); await record(`${i} s later`); if (i === 2) await shot('g7_24_night_toast'); }
	await padIn(false); await record('pad pulled out');
	await padIn(false); await record('still no pad');
	await padIn(true); await record('pad plugged in again');
	await click('#languageButton'); await record('language button clicked: list open');
	await click('#modalContent [data-language="en"]'); await record('English chosen in the list');
	await shot('g7_25_english_chosen_in_menu');
	await tap(PAD.b); await record('B: list closed');
	await wait(500); await record('0.5 s later');
	end(); await close();

	// Run 2: the desert with no water, in English. heatDamage is a field of
	// state, so the save carries it; at 7.7 the heat hurts within 0.3 s.
	begin('desert_heat_en', 'English. Day 3 at 100 s in the desert, heat 99, water 0, heatDamage 7.7, 3 of 5 hearts. The pad is in from the start; A continues.', 'en', true, s => {
		s.day = 3; s.time = 100; s.health = 3; s.heat = 99; s.thirst = 0; s.heatDamage = 7.7; s.effects = {};
		const p = hudGolden.places.desert; s.player = {...s.player, x: p.x, y: p.y};
	});
	await open(run.stored, true);
	await record('title, pad in');
	await tap(PAD.a); await record('A: the save continues');
	for (let i = 1; i <= 14; i++) { await wait(100); await record(`${i * 100} ms later`); if (i === 3) await shot('g7_26_desert_heat_hurt'); }
	await wait(1500); await record('1.5 s more');
	end(); await close();

	// Run 3: the volcano's warning and eruption, in Estonian.
	begin('volcano_et', 'Estonian. Day 2 at 50 s on the volcano, more than 300 px from the crater, the eruption clock at 212.5 s of its 240 s cycle. The pad is in from the start; A continues.', 'et', true, s => {
		s.day = 2; s.time = 50; s.worldAge = 212.5; s.effects = {};
		const p = hudGolden.places.volcano; s.player = {...s.player, x: p.x, y: p.y};
	});
	await open(run.stored, true);
	await tap(PAD.a); await record('A: the save continues');
	for (let i = 1; i <= 15; i++) { await wait(1000); await record(`${i} s later`); if (i === 4) await shot('g7_27_volcano_warning'); if (i === 14) await shot('g7_28_volcano_erupting'); }
	end(); await close();

	const out = {
		about: 'GAME-007 third slice: the HUD and its toasts, played in browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad and two clicks. Read with getters appended to the served game.js and MutationObservers on three elements; nothing in src/ changed.',
		chromium: D.browserVersion, viewport: [1280, 720],
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const ascii = JSON.stringify(withF64(out), null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'hud_route.json'), ascii + '\n');
	console.log('wrote hud_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
