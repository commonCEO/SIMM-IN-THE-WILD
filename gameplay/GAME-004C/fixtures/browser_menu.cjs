// GAME-004C menu recorder.
//
// Opens the browser 0.6 game in headless Chromium at 1920x1080, seeds a save in
// localStorage before the game loads, opens the OSKUSED tab and records what the
// real skill menu does: focus moves for every node and direction, the detail
// panel text, purchases with Enter and with pad A, the pad D-pad hold repeat, and
// which node keeps focus when the tab is reopened. Writes browser_menu.json next
// to this file. The Godot tests replay it against skill_rules.gd.
//
// The pad is synthetic: navigator.getGamepads is replaced before the game loads by
// one standard-mapping pad whose buttons this script sets. The game reads it with
// its own polling code (src/game.js:544-562). No physical controller was used.
//
// Read-only on src/. Needs Node 22 and the Playwright that comes with the
// container; serves the repository from a local port. From anywhere:
//   node gameplay/GAME-004C/fixtures/browser_menu.cjs

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff2': 'font/woff2', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.wav': 'audio/wav'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');

function serve() {
	const server = http.createServer((req, res) => {
		const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
		const file = path.join(root, rel);
		if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
		res.writeHead(200, {'content-type': TYPES[path.extname(file)] || 'application/octet-stream'});
		fs.createReadStream(file).pipe(res);
	});
	return new Promise(ok => server.listen(0, '127.0.0.1', () => ok(server)));
}

const IDS = ['combat', 'quickdraw', 'guardian', 'craft', 'mason', 'smelter', 'gather', 'logger', 'angler', 'leap', 'star', 'frost', 'helper'];
const KEYS = {up: 'ArrowUp', down: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight'};
const PAD = {a: 0, b: 1, lb: 4, rb: 5, up: 12, down: 13, left: 14, right: 15};

async function modelFresh() {
	return import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(path.join(root, 'src/model.js'), 'utf8')).toString('base64'));
}

function saveWith(m, patch) {
	const s = m.freshState();
	s.player = {x: 31 * 32, y: 29 * 32 + 64, face: 1, walk: 0};
	s.time = 60;
	Object.assign(s, patch);
	s.skills = {...m.freshState().skills, ...(patch.skills || {})};
	s.health = m.maxHealth(s);
	return {version: 6, state: s};
}

async function boot(browser, base, save, lang) {
	const ctx = await browser.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
	await ctx.addInitScript(([s, l]) => {
		localStorage.clear(); localStorage.setItem('simm-language', l); localStorage.setItem('simm-save-v1', JSON.stringify(s));
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	}, [save, lang]);
	const page = await ctx.newPage();
	const errors = [];
	page.on('pageerror', e => errors.push(String(e)));
	await page.goto(base + '/src/index.html');
	await page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	await page.click('#startButton');
	await page.waitForTimeout(700);
	return {ctx, page, errors};
}

const wait = (page, ms = 120) => page.waitForTimeout(ms);
async function padButton(page, i, down) { await page.evaluate(([i, d]) => { const b = window.__pad.buttons[i]; b.pressed = d; b.value = d ? 1 : 0; window.__pad.timestamp++; }, [i, down]); }
async function padTap(page, i) { await padButton(page, i, true); await wait(page, 120); await padButton(page, i, false); await wait(page, 120); }

async function openSkills(page) {
	await page.keyboard.press('KeyI');
	await wait(page, 200);
	for (let i = 0; i < 7; i++) {
		const kind = await page.evaluate(() => document.querySelector('#modal').dataset.kind);
		if (kind === 'skills') return true;
		await page.keyboard.press('BracketRight');
		await wait(page, 150);
	}
	throw new Error('skills tab not reached');
}

async function snap(page) {
	return page.evaluate(() => {
		const q = s => document.querySelector(s), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
		const f = q('.pad-focused');
		const nodes = {};
		for (const b of document.querySelectorAll('#modalContent [data-skill]')) {
			const r = b.getBoundingClientRect();
			nodes[b.dataset.skill] = {rank: t(b.querySelector('.node-rank')), card: b.parentElement.className, cx: Math.round(r.left + r.width / 2), cy: Math.round(r.top + r.height / 2), w: Math.round(r.width), h: Math.round(r.height)};
		}
		const learn = q('#learnSkillButton');
		const toast = q('#toast');
		return {
			kind: q('#modal').dataset.kind, open: q('#modal').open,
			focused: f?.dataset.skill || f?.dataset.key || null,
			points_line: t(q('.skill-points')), hearts: t(q('#hearts')), badge: t(q('#skillsButton')),
			eyebrow: t(q('#modalEyebrow')), title: t(q('#modalTitle')),
			detail: {branch: t(q('#modalDetail .eyebrow')), name: t(q('#modalDetail h3')), description: t(q('#modalDetail p')), rank: t(q('#modalDetail strong')), status: t(q('#modalDetail .unlock-copy')), button: t(learn), button_disabled: learn ? learn.disabled : null},
			toast: toast && !toast.classList.contains('hidden') ? t(toast) : null,
			nodes,
		};
	});
}
async function focusNode(page, id) { await page.evaluate(id => document.querySelector(`#modalContent [data-skill="${id}"]`).click(), id); await wait(page, 60); }

(async () => {
	const m = await modelFresh();
	const server = await serve();
	const base = `http://127.0.0.1:${server.address().port}`;
	const browser = await chromium.launch();
	const out = {generator: 'gameplay/GAME-004C/fixtures/browser_menu.cjs', viewport: [1920, 1080], chromium: browser.version(), source_sha256: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/style.css': sha('src/style.css'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html')}, errors: []};

	// 1. Layout and every focus move, keyboard arrows (the same moveMenu the D-pad calls).
	{
		const {ctx, page, errors} = await boot(browser, base, saveWith(m, {level: 2, points: 1}), 'et');
		await openSkills(page);
		const first = await snap(page);
		out.first_open = {focused: first.focused, eyebrow: first.eyebrow, title: first.title, points_line: first.points_line};
		out.layout = Object.fromEntries(Object.entries(first.nodes).map(([k, v]) => [k, {cx: v.cx, cy: v.cy, w: v.w, h: v.h}]));
		out.dom_order = Object.keys(first.nodes);
		out.moves = [];
		for (const id of IDS) for (const [dir, key] of Object.entries(KEYS)) {
			await focusNode(page, id);
			await page.keyboard.press(key); await wait(page, 60);
			out.moves.push({from: id, dir, to: (await snap(page)).focused});
		}
		out.errors.push(...errors);
		await ctx.close();
	}

	// 2. Detail panel and node marks in several states, both languages.
	const STATES = {
		one_point: {level: 2, points: 1},
		no_points: {level: 2, points: 0},
		roots_two_points: {level: 6, points: 2, skills: {combat: 1, craft: 1, gather: 1, star: 1}},
		full_mix: {level: 9, points: 1, skills: {combat: 3, quickdraw: 1, craft: 1, gather: 2, leap: 2, star: 0}},
	};
	out.panels = [];
	for (const lang of ['et', 'en']) for (const [name, patch] of Object.entries(STATES)) {
		const {ctx, page, errors} = await boot(browser, base, saveWith(m, patch), lang);
		await openSkills(page);
		const head = await snap(page);
		for (const id of IDS) {
			await focusNode(page, id);
			const s = await snap(page);
			out.panels.push({lang, state: name, id, points_line: head.points_line, title: head.title, eyebrow: head.eyebrow, node_rank: s.nodes[id].rank, card: s.nodes[id].card, ...s.detail});
		}
		out.errors.push(...errors);
		await ctx.close();
	}

	// 3. Purchases: Enter and pad A, refused presses, health, focus after learning.
	out.purchases = [];
	const record = async (page, label) => { const s = await snap(page); const save = await page.evaluate(() => JSON.parse(localStorage.getItem('simm-save-v1') || 'null')); out.purchases.push({label, focused: s.focused, points_line: s.points_line, hearts: s.hearts, toast: s.toast, ranks: Object.fromEntries(Object.entries(s.nodes).map(([k, v]) => [k, v.rank])), saved: save ? {level: save.state.level, xp: save.state.xp, points: save.state.points, health: save.state.health, skills: save.state.skills} : null}); };
	{
		const {ctx, page, errors} = await boot(browser, base, saveWith(m, {level: 4, points: 3}), 'et');
		await openSkills(page);
		await record(page, 'L4 3 points: opened');
		await focusNode(page, 'quickdraw'); await page.keyboard.press('Enter'); await wait(page);
		await record(page, 'Enter on locked Taepsuslask');
		await focusNode(page, 'combat'); await page.keyboard.press('Enter'); await wait(page, 200);
		await record(page, 'Enter on Vapper seikleja');
		await padTap(page, PAD.down);
		await record(page, 'pad D-pad down');
		await padTap(page, PAD.a); await wait(page, 200);
		await record(page, 'pad A on Taepsuslask');
		await padTap(page, PAD.down);
		await padTap(page, PAD.a); await wait(page, 200);
		await record(page, 'pad D-pad down, pad A on Kindel suda');
		await padTap(page, PAD.a); await wait(page, 200);
		await record(page, 'pad A again with 0 points');
		await page.keyboard.press('Escape'); await wait(page, 200);
		await record(page, 'Escape closes the menu');
		out.errors.push(...errors);
		await ctx.close();
	}
	{
		const {ctx, page, errors} = await boot(browser, base, saveWith(m, {level: 9, points: 2, skills: {combat: 3}}), 'et');
		await openSkills(page);
		await focusNode(page, 'combat'); await page.keyboard.press('Enter'); await wait(page);
		await record(page, 'Enter on full Vapper seikleja');
		await focusNode(page, 'craft'); await page.keyboard.press('Space'); await wait(page, 200);
		await record(page, 'Space on Nutikas meister');
		out.errors.push(...errors);
		await ctx.close();
	}

	// 4. Pad hold repeat (first move at once, then after 260 ms, then every 85 ms).
	out.hold = [];
	for (const [from, dir, ms] of [['gather', 'down', 600], ['combat', 'right', 600], ['combat', 'right', 150], ['leap', 'up', 1000]]) {
		const {ctx, page, errors} = await boot(browser, base, saveWith(m, {level: 2, points: 1}), 'et');
		await openSkills(page);
		await focusNode(page, from);
		const seen = [];
		await page.exposeFunction('__seen', k => seen.push(k));
		await page.evaluate(() => { new MutationObserver(() => { const f = document.querySelector('.pad-focused'); if (f) window.__seen(f.dataset.skill); }).observe(document.querySelector('#modalContent'), {subtree: true, attributes: true, attributeFilter: ['class']}); });
		await padButton(page, PAD[dir], true); await wait(page, ms); await padButton(page, PAD[dir], false); await wait(page, 150);
		const path = seen.filter((k, i) => k !== seen[i - 1]);
		out.hold.push({from, dir, held_ms: ms, path, focused: (await snap(page)).focused});
		out.errors.push(...errors);
		await ctx.close();
	}

	// 5. Which node has focus when the tab comes back.
	out.reopen = [];
	{
		const {ctx, page, errors} = await boot(browser, base, saveWith(m, {level: 2, points: 1}), 'et');
		await openSkills(page);
		await focusNode(page, 'angler');
		await page.keyboard.press('BracketRight'); await wait(page, 200);
		const away = await snap(page);
		await page.keyboard.press('BracketLeft'); await wait(page, 200);
		out.reopen.push({how: 'RB to the map tab and LB back', away_kind: away.kind, focused: (await snap(page)).focused});
		await focusNode(page, 'frost');
		await page.keyboard.press('Escape'); await wait(page, 200);
		await openSkills(page);
		out.reopen.push({how: 'Escape, then I and RB to the skills tab', focused: (await snap(page)).focused});
		await page.keyboard.press('Escape'); await wait(page, 200);
		await page.keyboard.press('KeyK'); await wait(page, 200);
		out.reopen.push({how: 'K from play', kind: (await snap(page)).kind});
		out.errors.push(...errors);
		await ctx.close();
	}

	await browser.close();
	server.close();
	const file = path.join(__dirname, 'browser_menu.json');
	fs.writeFileSync(file, JSON.stringify(out, null, 1) + '\n');
	console.log(`wrote ${path.relative(root, file)}: ${out.moves.length} moves, ${out.panels.length} panels, ${out.purchases.length} purchase steps, ${out.hold.length} holds, ${out.reopen.length} reopen checks, ${out.errors.length} page errors`);
})().catch(e => { console.error(e); process.exit(1); });
