// GAME-007 first slice: the title screen and loading a save, played in browser
// 0.6 by a synthetic pad.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/title_route.cjs
// Output: title_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Each run opens src/index.html in headless Chromium with an empty localStorage,
// the language set, one synthetic standard-mapping pad and, where the run says
// so, one prepared save put in localStorage before the page loads. The prepared
// saves are taken by id from browser_saves.json (the version 6 save written by
// 0.6's own save() in Node, the saves of older builds made from their own
// freshState(), and named changes to them), so the route and the Node golden file
// load the same text.
//
// Serving and reading the state are as in gameplay/GAME-006/fixtures/pad_driver.cjs:
// the served copy of src/game.js gets one line appended with read-only getters
// on window.__simm. Three getters are added for this slice: saveFound,
// saveVersion and assetsReady. Two serving options are added: hold the ground
// artwork until the run releases it (to press buttons while the art loads), or
// answer it with 404 (to see the art fail). Nothing in src/ is changed and
// nothing is written through the getters; the pad (and in one run the keyboard)
// is the only input.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = path.join(__dirname, '../evidence');
const golden = JSON.parse(fs.readFileSync(path.join(__dirname, 'browser_saves.json'), 'utf8'));
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
const READER = '\n;window.__simm={get state(){return state},get animals(){return animals},get started(){return started},get paused(){return paused},get menuKind(){return menuKind},get saveFound(){return saveFound},get saveVersion(){return saveVersion},get assetsReady(){return assetsReady}};\n';
const GROUND = '/assets/art/diorama-ground.png';
const PAD = {a: 0, b: 1, y: 3, menu: 9, down: 13, left: 14, right: 15};

const loadRaw = id => { const c = golden.load_cases.find(c => c.id === id); if (!c) throw new Error('no load case ' + id); return c.raw; };
const titleRaw = id => { const c = golden.title_cases.find(c => c.id === id); if (!c) throw new Error('no title case ' + id); return c.raw; };

const D = {page: null, browser: null, server: null, errors: [], held: [], art: 'normal', t0: 0, down: new Set()};
const wait = ms => D.page.waitForTimeout(ms);

function serve() {
	const server = http.createServer((req, res) => {
		const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
		const file = path.join(root, rel);
		if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
		if (rel === GROUND && D.art === 'fail') { res.writeHead(404); res.end(); return; }
		const send = () => {
			res.writeHead(200, {'content-type': TYPES[path.extname(file)] || 'application/octet-stream'});
			if (rel === '/src/game.js') { res.end(fs.readFileSync(file, 'utf8') + READER); return; }
			fs.createReadStream(file).pipe(res);
		};
		if (rel === GROUND && D.art === 'hold') D.held.push(send); else send();
	});
	return new Promise(ok => server.listen(0, '127.0.0.1', () => ok(server)));
}

async function open({save = null, lang = 'et', art = 'normal', ready = true} = {}) {
	D.art = art; D.held = []; D.errors = [];
	D.server = await serve();
	D.browser = await chromium.launch(); D.browserVersion = D.browser.version();
	const ctx = await D.browser.newContext({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1});
	await ctx.addInitScript(([save, lang]) => {
		localStorage.clear(); localStorage.setItem('simm-language', lang);
		if (save !== null) localStorage.setItem('simm-save-v1', save);
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	}, [save, lang]);
	D.page = await ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e) + ' | ' + String(e.stack || '').split('\n').slice(1, 3).map(s => s.trim().replace(/https?:\/\/127\.0\.0\.1:\d+/, '')).join(' | ')));
	// With the art held the load event waits for it, so that run waits for the DOM only.
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`, {waitUntil: art === 'hold' ? 'domcontentloaded' : 'load'});
	if (art === 'normal' && ready) await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	else if (art === 'normal') await D.page.waitForLoadState('load');
	else await D.page.waitForFunction(() => !!window.__simm, null, {timeout: 30000});
	D.t0 = Date.now();
}
async function close() { await D.browser.close(); D.server.close(); }
async function releaseArt() { const h = D.held.splice(0); h.forEach(f => f()); await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000}); input(['art', 'load']); }

// Every input is also logged in run.inputs, so the module replay can feed the same
// inputs in the same order: ['art', 'load'|'fail'], ['pad', [held buttons]],
// ['key', code] and ['record', label] where a step was recorded.
function input(x) { if (run) run.inputs.push(x); }
async function key(code) { await D.page.keyboard.press(code); input(['key', code]); }
async function button(i, down) { if (down) D.down.add(i); else D.down.delete(i); input(['pad', [...D.down].sort((a, b) => a - b)]); await D.page.evaluate(([i, d]) => { const b = window.__pad.buttons[i]; b.pressed = d; b.value = d ? 1 : 0; window.__pad.timestamp++; }, [i, down]); }
async function tap(i) { await button(i, true); await wait(150); await button(i, false); await wait(350); }

async function read() {
	return D.page.evaluate(() => {
		const q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
		// If the game's script stopped before its last line, only the page can be read.
		if (!window.__simm) return {game_script_ran: false, start_text: t(q('startButton')), start_disabled: q('startButton').disabled,
			new_text: t(q('newGameButton')), new_disabled: q('newGameButton').disabled, load_status: t(q('loadStatus')),
			overlay_hidden: q('startOverlay').classList.contains('hidden'), stored_length: (localStorage.getItem('simm-save-v1') || '').length};
		const S = window.__simm, s = S.state;
		const toast = q('toast'), modal = q('modal'), focused = document.querySelector('.pad-focused');
		let stored = null;
		try { const p = JSON.parse(localStorage.getItem('simm-save-v1') || 'null'); stored = p ? {version: p.version, day: p.state?.day, x: p.state?.player?.x, y: p.state?.player?.y, wood: p.state?.inventory?.wood ?? null} : null; } catch { stored = 'unreadable'; }
		const byType = {};
		for (const a of S.animals) byType[a.type] = (byType[a.type] || 0) + 1;
		const boats = (Array.isArray(s.buildings) ? s.buildings : []).filter(b => b && b.type === 'boat').map(b => [b.x, b.y]);
		return {
			game_script_ran: true, started: S.started, paused: S.paused, menu: modal.open ? modal.dataset.kind : null, save_found: S.saveFound, save_version: S.saveVersion, assets_ready: S.assetsReady,
			focus: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null, pad_focused: focused ? (focused.id || t(focused)) : null,
			start_text: t(q('startButton')), start_disabled: q('startButton').disabled, new_text: t(q('newGameButton')), new_disabled: q('newGameButton').disabled,
			load_status: t(q('loadStatus')), intro: t(document.querySelector('.intro-card p')), overlay_hidden: q('startOverlay').classList.contains('hidden'),
			toast: toast && !toast.classList.contains('hidden') ? t(toast) : null,
			modal: modal.open ? {eyebrow: t(q('modalEyebrow')), title: t(q('modalTitle')), buttons: [...q('modalContent').querySelectorAll('button')].map(b => [b.id, t(b)])} : null,
			day: s.day, time: Math.round(s.time * 10) / 10, x: Math.round(s.player.x), y: Math.round(s.player.y), wood: s.inventory.wood,
			home: s.home ? {level: s.home.level, x: s.home.x, y: s.home.y} : null, boat_id: s.boatId ?? null, boats, in_cave: !!s.inCave, cave_kind: s.caveKind ?? null,
			animals: S.animals.length, animals_by_type: byType, stored,
		};
	});
}

const runs = [];
let run = null;
async function record(label, extra) {
	input(['pad', [...D.down].sort((a, b) => a - b)]); input(['record', label]);
	const r = await read();
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, ...r, ...(extra || {})};
	run.steps.push(entry);
	if (!r.game_script_ran) { console.log(`  ${entry.at_s}s ${label}: game script did not finish; start ${JSON.stringify(r.start_text)} disabled ${r.start_disabled}; status ${r.load_status}; errors ${JSON.stringify(D.errors)}`); return entry; }
	console.log(`  ${entry.at_s}s ${label}: started ${r.started} menu ${r.menu} focus ${r.pad_focused || r.focus} toast ${r.toast} day ${r.day} (${r.x}, ${r.y}) wood ${r.wood} stored ${JSON.stringify(r.stored)}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, prepared, opts) {
	run = {id, prepared, save_from: opts.save_from || null, lang: opts.lang || 'et', art: opts.art || 'normal', inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set();
	if (run.art === 'normal') input(['art', 'load']); else if (run.art === 'fail') input(['art', 'fail']);
	console.log(`run ${id}`);
}
async function end() { run.page_errors = [...D.errors]; await close(); }

(async () => {
	// 1. No save, the art held back: nothing works until it loads, and a press
	// held through loading does not count.
	begin('no_save_art_held', 'none', {art: 'hold'});
	await open({art: 'hold'});
	await wait(600);
	await record('page open, art held');
	await shot('g7_01_title_loading');
	await button(PAD.a, true); await wait(400);
	await record('A held while the art loads');
	await key('Enter'); await wait(300);
	await record('Enter while the art loads');
	await releaseArt(); await wait(500);
	await record('art loaded, A still held');
	await button(PAD.a, false); await wait(300);
	await record('A released');
	await shot('g7_02_title_ready');
	await tap(PAD.a);
	await record('A');
	await end();

	// 2. No save: Y starts a new game at once.
	begin('no_save_y', 'none', {});
	await open();
	await tap(PAD.y); await wait(200);
	await record('Y');
	await end();

	// 3. A version 6 save (day 4, 9 wood, Simm at x 1200): Y asks, A on the first
	// button keeps the save, Y and right and A replace it.
	const v6 = titleRaw('save_pad_a');
	begin('v6_save_y_keep_then_replace', 'browser_saves.json title case save_pad_a: the 0.6 new-game save with day 4, 9 wood, the meteor down and Simm at x 1200', {save_from: ['title', 'save_pad_a']});
	await open({save: v6});
	await record('page open');
	await shot('g7_03_title_save_found');
	await tap(PAD.y);
	await record('Y');
	await shot('g7_04_new_game_question');
	await tap(PAD.a);
	await record('A on the first button');
	await tap(PAD.y);
	await record('Y again');
	await tap(PAD.right);
	await record('right');
	await tap(PAD.left);
	await record('left');
	await tap(PAD.down);
	await record('down');
	await tap(PAD.right);
	await record('right again');
	await tap(PAD.a); await wait(200);
	await record('A on the second button');
	await end();

	// 4. The same save: B and Menu close the question, A continues.
	begin('v6_save_b_menu_continue', 'browser_saves.json title case save_pad_a', {save_from: ['title', 'save_pad_a']});
	await open({save: v6});
	await tap(PAD.y); await tap(PAD.b);
	await record('Y then B');
	await tap(PAD.y); await tap(PAD.menu);
	await record('Y then Menu');
	await tap(PAD.a); await wait(200);
	await record('A');
	await shot('g7_05_continued');
	await end();

	// 5. A version 5 save on board a boat at the old sea (x 104) with a fire on the
	// default home plot.
	begin('v5_boat_and_plot', 'browser_saves.json title case v5_save_pad_a: the 0.5 new-game save with a fire at (24, 32) and Simm on board a boat at (104, 40)', {save_from: ['title', 'v5_save_pad_a']});
	await open({save: titleRaw('v5_save_pad_a')});
	await record('page open');
	await tap(PAD.a); await wait(400);
	await record('A');
	await shot('g7_06_v5_boat_at_sea');
	await end();

	// 6. Four moored boats in a version 5 save.
	begin('v5_moored_boats', 'browser_saves.json load case boat_moored_v5: boats at x 57, 58, 163 and 164', {save_from: ['load', 'boat_moored_v5']});
	await open({save: loadRaw('boat_moored_v5')});
	await record('page open');
	await end();

	// 7 and 8. Animals after loading saves of versions 1 and 3.
	begin('v1_animals', 'browser_saves.json load case checkpoint_v1: the 0.1 new-game save (no animal list)', {save_from: ['load', 'checkpoint_v1']});
	await open({save: loadRaw('checkpoint_v1')});
	await record('page open');
	await end();
	begin('v3_animals', 'browser_saves.json load case checkpoint_v3: the 0.3 new-game save with four prepared animals', {save_from: ['load', 'checkpoint_v3']});
	await open({save: loadRaw('checkpoint_v3')});
	await record('page open');
	await end();
	begin('v6_animals', 'browser_saves.json load case checkpoint_v6: the 0.6 new-game save from Node (17 animals)', {save_from: ['load', 'checkpoint_v6']});
	await open({save: loadRaw('checkpoint_v6')});
	await record('page open');
	await end();

	// 9. The art fails to load.
	begin('art_fails', 'browser_saves.json title case save_pad_a', {art: 'fail', save_from: ['title', 'save_pad_a']});
	await open({save: v6, art: 'fail'});
	await wait(1500);
	await record('page open, ground art answered 404');
	await tap(PAD.a); await tap(PAD.y);
	await record('A and Y');
	await shot('g7_07_art_failed');
	await end();

	// 10. English.
	begin('en_save_continue', 'browser_saves.json title case save_pad_a', {lang: 'en', save_from: ['title', 'save_pad_a']});
	await open({save: v6, lang: 'en'});
	await record('page open');
	await shot('g7_08_title_english');
	await tap(PAD.y);
	await record('Y');
	await tap(PAD.b);
	await tap(PAD.a); await wait(200);
	await record('B, then A');
	await end();
	begin('en_no_save_y', 'none', {lang: 'en'});
	await open({lang: 'en'});
	await tap(PAD.y); await wait(200);
	await record('Y');
	await end();

	// 11. The keyboard: Enter starts when no button has focus.
	begin('keyboard_enter', 'browser_saves.json title case save_pad_a', {save_from: ['title', 'save_pad_a']});
	await open({save: v6});
	await key('Escape'); await wait(200);
	await record('Escape');
	await key('KeyY'); await wait(200);
	await record('Y key');
	await key('Enter'); await wait(300);
	await record('Enter');
	await end();

	// 12. A save whose buildings are null passes the guard and throws inside it.
	begin('corrupt_buildings_null', 'browser_saves.json load case corrupt_buildings_null_v6: the 0.6 save with buildings null', {save_from: ['load', 'corrupt_buildings_null_v6']});
	// The start button never comes on in this run, so it does not wait for it.
	await open({save: loadRaw('corrupt_buildings_null_v6'), ready: false});
	await wait(3000);
	await record('page open, 3 s');
	await shot('g7_09_buildings_null');
	await tap(PAD.a); await wait(800);
	await record('A');
	await key('Enter'); await wait(500);
	await record('Enter');
	await end();

	const out = {
		about: 'GAME-007 first slice: browser 0.6 title screen and save loading, played in headless Chromium on Linux with one synthetic standard pad (three runs also use the keyboard). Prepared saves are named in each run.',
		chromium: D.browserVersion || null,
		sources: {game_js_sha256: sha('src/game.js'), model_js_sha256: sha('src/model.js'), i18n_js_sha256: sha('src/i18n.js'), index_html_sha256: sha('src/index.html'), browser_saves_json_sha256: sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		runs,
	};
	const text = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0')) + '\n';
	fs.writeFileSync(path.join(__dirname, 'title_route.json'), text);
	console.log(`title_route.json: ${runs.length} runs, ${runs.reduce((n, r) => n + r.steps.length, 0)} steps, page errors ${runs.reduce((n, r) => n + r.page_errors.length, 0)}`);
})().catch(e => { console.error(e); process.exit(1); });
