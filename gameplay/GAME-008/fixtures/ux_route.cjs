// GAME-008: what a child meets on the screen in browser 0.6, read as it runs.
// For every open screen: each visible text with its size in pixels, the number
// of words, the visible buttons with their size, and how many presses the first
// pickaxe takes. 1920 x 1080, because the reading sizes in the Xbox
// Accessibility Guideline 101 are given for that size.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-008/fixtures/ux_route.cjs
// Output: ux_route.json next to this file and pictures in
// gameplay/GAME-008/evidence/.
//
// The serving and the synthetic pad are those of
// gameplay/GAME-007/fixtures/menus_route.cjs. Nothing in src/ is changed. Text
// drawn inside a canvas is not in the page and is not counted here.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = path.join(__dirname, '../evidence');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2'};
const READER = '\n;window.__simm={get state(){return state},get menuKind(){return menuKind},get started(){return started},get tool(){return tool}};';
const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15};
const baseRaw = JSON.parse(fs.readFileSync(path.join(root, 'gameplay/GAME-007/fixtures/browser_saves.json'), 'utf8')).title_cases.find(c => c.id === 'save_pad_a').raw;
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');

const wait = (page, ms) => page.waitForTimeout(ms);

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

async function open(browser, port, {save, pad, lang = 'et'}) {
	const ctx = await browser.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
	const stored = {'simm-language': lang};
	if (save) { const s = JSON.parse(baseRaw); save(s.state); stored['simm-save-v1'] = JSON.stringify(s); }
	await ctx.addInitScript(({stored, pad}) => {
		localStorage.clear();
		for (const [k, v] of Object.entries(stored)) localStorage.setItem(k, v);
		if (!pad) return;
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	}, {stored, pad});
	const page = await ctx.newPage();
	const run = {page, ctx, presses: [], errors: []};
	page.on('pageerror', e => run.errors.push(String(e)));
	await page.goto(`http://127.0.0.1:${port}/src/index.html`, {waitUntil: 'load'});
	await page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	await wait(page, 400);
	return run;
}

async function set(run, i, down) {
	await run.page.evaluate(([i, down]) => { const b = window.__pad.buttons[i]; b.pressed = down; b.value = down ? 1 : 0; window.__pad.timestamp = performance.now(); }, [i, down]);
}
async function tap(run, name) { run.presses.push(name); await set(run, PAD[name], true); await wait(run.page, 110); await set(run, PAD[name], false); await wait(run.page, 230); }

// Every text node that is drawn, with the size of its letters.
async function read(page) {
	return page.evaluate(() => {
		const inView = r => r.width > 1 && r.height > 1 && r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight;
		const modal = document.getElementById('modal');
		const visible = el => {
			for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05) return false; }
			return true;
		};
		// a text counts when nothing opaque lies over the middle of its box; elements that let the mouse through are looked at too
		const see = document.createElement('style'); see.textContent = '*{pointer-events:auto !important}'; document.head.append(see);
		const solid = t => { const c = getComputedStyle(t), m = c.backgroundColor.match(/[\d.]+/g) || []; return ['CANVAS', 'IMG', 'VIDEO'].includes(t.tagName) || c.backgroundImage !== 'none' || (m.length >= 3 && (m.length < 4 || Number(m[3]) > 0.5)); };
		const onTop = (el, r) => {
			const x = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), y = Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2));
			for (const t of document.elementsFromPoint(x, y)) { if (el.contains(t) || t.contains(el)) return true; if (solid(t)) return false; }
			return true;
		};
		const texts = [];
		const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
		while (walker.nextNode()) {
			const n = walker.currentNode, p = n.parentElement, t = n.textContent.trim().replace(/\s+/g, ' ');
			if (!t || p.closest('script,style') || !visible(p)) continue;
			const range = document.createRange(); range.selectNodeContents(n);
			const r = range.getBoundingClientRect();
			if (!inView(r)) continue;
			texts.push({text: t.slice(0, 160), px: parseFloat(getComputedStyle(p).fontSize), words: (t.match(/[\p{L}\p{N}][\p{L}\p{N}%/.:-]*/gu) || []).length, on_top: onTop(p, r), in_menu: !!p.closest('#modal'), box: [r.left, r.top, r.width, r.height].map(Math.round)});
		}
		const buttons = [...document.querySelectorAll('button,input,a[href],[role=button]')].filter(b => visible(b) && inView(b.getBoundingClientRect())).map(b => { const r = b.getBoundingClientRect(); return {id: b.id || b.dataset.key || b.dataset.filter || b.className || b.tagName, w: Math.round(r.width), h: Math.round(r.height), on_top: onTop(b, r), in_menu: !!b.closest('#modal'), text: (b.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60)}; });
		see.remove();
		const c = document.getElementById('modalContent');
		return {menu: modal.open ? window.__simm.menuKind || modal.dataset.kind || 'open' : null, texts, buttons, menu_scroll: modal.open && c ? {inside: c.scrollHeight, window: c.clientHeight} : null};
	});
}

function measure(r) {
	const t = r.texts.filter(x => x.on_top && x.words > 0), b = r.buttons.filter(x => x.on_top);
	const px = t.map(x => x.px).sort((a, b) => a - b);
	const words = t.reduce((s, x) => s + x.words, 0);
	return {
		words, texts: t.length, buttons: b.length,
		smallest_px: px[0] ?? null, middle_px: px[Math.floor(px.length / 2)] ?? null, largest_px: px[px.length - 1] ?? null,
		words_under_18px: t.filter(x => x.px < 18).reduce((s, x) => s + x.words, 0),
		words_under_26px: t.filter(x => x.px < 26).reduce((s, x) => s + x.words, 0),
		longest_text_words: Math.max(0, ...t.map(x => x.words)),
		smallest_button: b.length ? b.map(x => [Math.min(x.w, x.h), x.id]).sort((a, b) => a[0] - b[0])[0] : null,
	};
}

const near = (x, y, more = () => {}) => s => { s.player = {...s.player, x, y}; s.effects = {}; s.inCave = false; s.interior = null; more(s); };
const materials = s => { s.inventory = {wood: 3, stone: 3, herbs: 1}; s.tools = ['hand', 'axe']; s.buildings = (s.buildings || []).filter(b => b.type !== 'chest'); };

(async () => {
	fs.mkdirSync(shotDir, {recursive: true});
	const server = await serve(), port = server.address().port, browser = await chromium.launch();
	const out = {about: 'Browser 0.6 on a 1920 x 1080 screen: visible words, text sizes, buttons and presses. Read from the running page in headless Chromium. Canvas text is not included.', browser: 'Chromium ' + browser.version(), node: process.version, sources: Object.fromEntries(['src/game.js', 'src/index.html', 'src/style.css', 'src/model.js'].map(f => [f, sha(f)])), screens: [], routes: []};
	const note = async (run, id, about, shot) => {
		const r = await read(run.page), m = measure(r);
		out.screens.push({id, about, menu: r.menu, ...m, menu_scroll: r.menu_scroll, texts_seen: r.texts.filter(x => x.on_top && x.words > 0).map(x => [x.px, x.text]), buttons_seen: r.buttons.filter(x => x.on_top).map(x => [x.w, x.h, x.id, x.text])});
		if (shot) await run.page.screenshot({path: path.join(shotDir, `browser_${id}.jpg`), type: 'jpeg', quality: 78});
		console.log(id.padEnd(16), 'menu', String(r.menu).padEnd(9), 'words', String(m.words).padStart(3), 'buttons', String(m.buttons).padStart(3), 'px', m.smallest_px, m.middle_px, m.largest_px, 'under 18', m.words_under_18px, 'under 26', m.words_under_26px, 'longest', m.longest_text_words, 'small button', JSON.stringify(m.smallest_button));
	};

	// A: a fresh game with the pad
	let run = await open(browser, port, {pad: true});
	await note(run, 'title', 'The title screen without a save.', true);
	await tap(run, 'a'); await wait(run.page, 1200);
	await note(run, 'first_minute', 'The first second of a new game, pad in hand.', true);
	await wait(run.page, 5200);
	await note(run, 'after_toast', 'Six seconds later, the first toast is gone.', false);
	for (const [key, id, about] of [['view', 'bag', 'View: the bag of a new game.'], ['rb', 'journal', 'RB: the journal.'], ['rb', 'craft_away', 'RB: making, away from the bench.'], ['rb', 'build', 'RB: building.'], ['rb', 'skills', 'RB: skills.'], ['rb', 'map', 'RB: the map.']]) {
		await tap(run, key); await wait(run.page, 250); await note(run, id, about, ['bag', 'journal', 'craft_away', 'skills'].includes(id));
	}
	await tap(run, 'b'); await tap(run, 'menu'); await wait(run.page, 250); await note(run, 'pause', 'Menu: the pause menu.', true);
	out.errors_a = run.errors; await run.ctx.close();

	// B: the first pickaxe at the camp bench, all materials in the bag except the
	// fibre, which has to be made from the herb. Counted from the world to the world.
	run = await open(browser, port, {pad: true, save: near(1027, 952, materials)});
	await tap(run, 'a'); await wait(run.page, 700); run.presses = [];
	const state = () => run.page.evaluate(() => ({tools: [...window.__simm.state.tools], inventory: Object.fromEntries(Object.entries(window.__simm.state.inventory).filter(([, n]) => n > 0)), menu: window.__simm.menuKind}));
	const focus = () => run.page.evaluate(() => { const f = document.querySelector('#modal .pad-focused'); return f ? f.dataset.key || f.id : null; });
	// the shortest way on the grid: the side first, then the row
	const go = async want => {
		for (let i = 0; i < 30; i++) {
			const step = await run.page.evaluate(want => {
				const f = document.querySelector('#modal .pad-focused'), t = document.querySelector(`#modal [data-key="${want}"]`);
				if (!f || !t || f === t) return null;
				const a = f.getBoundingClientRect(), b = t.getBoundingClientRect(), dx = b.left + b.width / 2 - a.left - a.width / 2, dy = b.top + b.height / 2 - a.top - a.height / 2;
				return Math.abs(dy) > 20 ? (dy > 0 ? 'down' : 'up') : dx > 0 ? 'right' : 'left';
			}, want);
			if (!step) break;
			await tap(run, step);
		}
		return focus();
	};
	const start = await state();
	await tap(run, 'view'); await tap(run, 'rb'); await tap(run, 'rb'); await wait(run.page, 250);
	await note(run, 'craft_bench', 'Making at the camp bench with 3 wood, 3 stone and 1 herb.', true);
	const first = await focus();
	await go('pickaxe'); await wait(run.page, 150);
	await note(run, 'craft_missing', 'The pickaxe chosen while the fibre is missing.', true);
	const before = run.presses.length;
	await tap(run, 'a'); await wait(run.page, 250);
	const toast = await run.page.evaluate(() => { const t = document.getElementById('toast'), r = t.getBoundingClientRect(), top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return {text_letters: t.textContent.length, shown: !t.classList.contains('hidden'), covered_by: top && !t.contains(top) && top !== t ? top.id || top.className || top.tagName : null}; });
	await run.page.screenshot({path: path.join(shotDir, 'browser_refusal.jpg'), type: 'jpeg', quality: 78});
	const refused = await state();
	await go('fiber');
	await tap(run, 'a'); await wait(run.page, 250);
	const fibre = await state();
	await go('pickaxe'); await tap(run, 'a'); await wait(run.page, 250);
	const made = await state();
	await tap(run, 'b'); await wait(run.page, 200);
	const end = await state();
	out.routes.push({id: 'first_pickaxe_pad', about: 'From the world to the world with a pad: open the bag, two tabs to the right, try the pickaxe, read the refusal, make fibre, make the pickaxe, close.', start, first_focus: first, presses_to_the_refusal: before + 1, refusal: toast, refused, fibre, made, end, presses: run.presses, count: run.presses.length});
	console.log('first pickaxe with the pad:', run.presses.length, 'presses', 'first focus', first, JSON.stringify(toast), JSON.stringify(made.tools));
	out.errors_b = run.errors; await run.ctx.close();

	// B2: the shortest way there is, for a player who knows it: A at the bench,
	// fibre first (it has the focus), then the pickaxe.
	run = await open(browser, port, {pad: true, save: near(1027, 952, materials)});
	await tap(run, 'a'); await wait(run.page, 700); run.presses = [];
	const s2 = () => run.page.evaluate(() => ({tools: [...window.__simm.state.tools], menu: window.__simm.menuKind, focus: document.querySelector('#modal .pad-focused')?.dataset.key || null}));
	const known = [];
	for (const key of ['a', 'a', 'right', 'a', 'b']) { await tap(run, key); await wait(run.page, 200); known.push([key, await s2()]); }
	out.routes.push({id: 'first_pickaxe_known', about: 'A at the bench, A on the fibre, right, A on the pickaxe, B. Only for a player who already knows that the fibre comes first.', steps: known, count: run.presses.length});
	console.log('known way:', JSON.stringify(known));
	await run.ctx.close();

	// C: a talk with Bronkings
	run = await open(browser, port, {pad: true, save: near(1120, 995)});
	await tap(run, 'a'); await wait(run.page, 700); await note(run, 'near_person', 'In front of Bronkings.', true);
	await tap(run, 'a'); await wait(run.page, 300); await note(run, 'person', 'A: the talk with Bronkings.', true);
	out.errors_c = run.errors; await run.ctx.close();

	fs.writeFileSync(path.join(__dirname, 'ux_route.json'), JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0')) + '\n');
	await browser.close(); server.close();
	console.log('errors', JSON.stringify([out.errors_a, out.errors_b, out.errors_c]));
})();
