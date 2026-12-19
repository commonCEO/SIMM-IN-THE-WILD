// GAME-006 third slice: the cave discovery and fishing in browser 0.6, played
// with a synthetic pad in headless Chromium.
//
// Uses the second slice's pad_driver.cjs (src/ served unchanged, plus the
// read-only state getters it appends). Nothing here reads the module's
// `fishing` variable: a cast is seen as the player sees it, through the toast
// and the A prompt line.
//
// Part A, normal play: a new game; walk from camp to the hidden cave. While
//   walking, the page is asked every 100 ms whether state.caveDiscovered is set;
//   the samples on both sides of the change are recorded with their distance
//   to the cave, and the toast.
// Part B, PREPARED STATE (said here and in the output): the game's own save
//   from the end of part A with one change: the bag gains 4 wood and 2 fibre
//   (the rod's cost, src/model.js:23). Then: craft the rod at the workbench by
//   pad, RB to the rod, walk to a quiet spot on the camp lake's shore (chosen
//   below: the rod finds water within 30 px, no resource within 60 px, every
//   creature's home more than 260 px away); the prompt; X casts; wait for the
//   fish; X and X again; X and walk away; X then RB (the hand) and wait; X then
//   Menu; at camp, away from water, X.
// Part C, PREPARED STATE: the game's own save from the end of part B, nothing
//   changed. RB to the rod (a page load selects the hand), walk to the lake's
//   east shore at (720, 608), the start of the timelines in browser_events.json:
//   the prompt there, a cast, and what the wolf whose home is at (768, 704)
//   does during the 3 s wait.
//
// Run: node gameplay/GAME-006/fixtures/events_route.cjs [screenshot dir]
// About two minutes. Output: events_route.json next to this file.

const path = require('path');
const d = require('./pad_driver.cjs');
const {PAD, CAVE, BASE, WORKBENCH, tap, wait, ev, record, shot, walkTo, walkPath, stick, closeMenu, selectTool} = d;

const fs = require('fs');
const ROD_COST = {wood: 4, fiber: 2};
const EAST_SHORE = {x: 720, y: 608};
const HOSTILE = ['wolf', 'bear', 'jaguar', 'troll', 'polarBear', 'skeleton'];

// Land tile centres around the camp lake from which the rod finds water within
// 30 px (src/game.js:421 with src/model.js inWater), nearest to camp first.
async function shoreCandidates() {
	const M = await import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(path.resolve(__dirname, '../../../src/model.js'), 'utf8')).toString('base64'));
	const out = [];
	for (let ty = 6; ty <= 32; ty++) for (let tx = 4; tx <= 26; tx++) {
		const x = (tx + .5) * 32, y = (ty + .5) * 32;
		if (M.inWater(x, y)) continue;
		let ring = null;
		for (const r of [20, 30]) { for (let a = 0; a < 16 && ring === null; a++) if (M.inWater(x + Math.cos(a * Math.PI / 8) * r, y + Math.sin(a * Math.PI / 8) * r)) ring = r; if (ring) break; }
		if (ring) out.push({x, y, ring, height: M.heightAt(x, y)});
	}
	return out.sort((a, b) => Math.hypot(a.x - 992, a.y - 992) - Math.hypot(b.x - 992, b.y - 992));
}
async function quietShore() {
	const cands = await shoreCandidates();
	return ev(cands => {
		const res = window.__simm.resources.filter(r => r.alive && !r.inCave), homes = window.__simm.animals.filter(a => !a.dead).map(a => [a.homeX ?? a.x, a.homeY ?? a.y]);
		return cands.find(c => !res.some(r => Math.hypot(r.x - c.x, r.y - c.y) < 60) && !homes.some(([x, y]) => Math.hypot(x - c.x, y - c.y) < 260) && !window.__simm.nav.blocked(c.x, c.y, false)) || null;
	}, cands);
}
const hostiles = () => ev(H => { const p = window.__simm.state.player; return window.__simm.animals.filter(a => H.includes(a.type) && !a.dead && Math.hypot(a.x - p.x, a.y - p.y) < 300)
	.map(a => ({type: a.type, home: [a.homeX, a.homeY], at: [Math.round(a.x), Math.round(a.y)], d: Math.round(Math.hypot(a.x - p.x, a.y - p.y))})); }, HOSTILE);
const cases = [];

const where = () => ev(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y, found: !!window.__simm.state.caveDiscovered}));
async function clearToast() { await ev(() => { const t = document.getElementById('toast'); t.classList.add('hidden'); t.textContent = ''; }); }
async function step(label, part, fn, extra) {
	await clearToast();
	if (fn) await fn();
	await wait(250);
	const r = await record(label, part, extra);
	cases.push({part, label, x: r.x, y: r.y, toast: r.toast, prompt: r.prompt, menu: r.menu, tool: r.tool, inventory: r.inventory, xp: r.xp,
		world_age: r.world_age, ...(extra || {})});
	return r;
}
async function hideAndSave() {
	await ev(() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); });
	const saved = await ev(() => localStorage.getItem('simm-save-v1'));
	if (!saved) throw new Error('the game wrote no save');
	return saved;
}
async function hold(x, y, ms) { await stick(x, y); await wait(ms); await stick(0, 0); await wait(150); }
const distCave = p => Math.round(Math.hypot(p.x - CAVE.x, p.y - CAVE.y) * 10) / 10;

(async () => {
	// ---------- Part A: normal play ----------
	await d.open(process.argv[2]);
	await tap(PAD.a, 150, 800);
	await step('title screen, A: a new game at camp', 'A');
	const samples = [];
	let walking = true, toast = null;
	const watch = (async () => {
		while (walking) {
			const p = await where();
			samples.push({x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10, d: distCave(p), found: p.found, t: d.now()});
			if (p.found && !toast) toast = await ev(() => { const t = document.getElementById('toast'); return t.classList.contains('hidden') ? null : t.innerText.trim(); });
			await wait(100);
		}
	})();
	const toCave = await walkPath(CAVE.x, CAVE.y + 40, 14, 30);
	walking = false;
	await watch;
	const k = samples.findIndex(s => s.found);
	const discovery = k < 0 ? null : {last_not_found: samples[k - 1] || null, first_found: samples[k], toast,
		min_distance_before: Math.min(...samples.slice(0, Math.max(k, 1)).map(s => s.d))};
	await step('walked from camp to the hidden cave mouth; caveDiscovered sampled every 100 ms', 'A', null, {walk: toCave, discovery});
	const savedA = await hideAndSave();
	await d.close();

	// ---------- Part B: prepared rod materials ----------
	const save = JSON.parse(savedA);
	for (const [id, n] of Object.entries(ROD_COST)) {
		if (!(id in save.state.inventory)) throw new Error('not an inventory item: ' + id);
		save.state.inventory[id] = (save.state.inventory[id] || 0) + n;
	}
	await d.open(process.argv[2], JSON.stringify(save));
	await tap(PAD.a, 150, 800);
	await step('PREPARED: the part A save with 4 wood and 2 fibre added; A continues', 'B');
	const toBench = await walkPath(WORKBENCH.x, WORKBENCH.y + 34, 10, 44);
	await step('walked to the workbench', 'B', null, {walk: toBench});
	await tap(PAD.a, 120, 500);
	await d.focusRow('recipe', 'rod');
	await step('A opens the workbench, the rod row, A crafts it', 'B', () => tap(PAD.a, 120, 350));
	await closeMenu();
	await selectTool('rod');
	await step('B closes the menu, RB until the rod is in hand', 'B');
	const SHORE = await quietShore();
	if (!SHORE) throw new Error('no quiet shore spot');
	const toShore = await walkPath(SHORE.x, SHORE.y, 8, 20);
	await walkTo(SHORE.x, SHORE.y, 3, 12, 200);
	await step('walked to a quiet spot on the camp lake\'s shore: the prompt', 'B', null, {walk: toShore, spot: SHORE, hostiles: await hostiles()});
	await shot('browser06_rod_at_shore');
	await step('X: the cast', 'B', () => tap(PAD.x, 120, 100));
	await shot('browser06_cast');
	await step('3.5 s keeping still', 'B', () => wait(3500));
	await step('X: a new cast', 'B', () => tap(PAD.x, 120, 100));
	await step('X again', 'B', () => tap(PAD.x, 120, 100));
	await step('X: a cast, then the stick south for 0.4 s', 'B', async () => { await tap(PAD.x, 120, 100); await clearToast(); await hold(0, 1, 400); });
	await walkTo(SHORE.x, SHORE.y, 3, 12, 200);
	await step('back on the shore, X, then RB to the next tool', 'B', async () => { await tap(PAD.x, 120, 100); await tap(PAD.rb, 120, 100); });
	await step('3.5 s keeping still with the hand in use', 'B', () => wait(3500));
	await selectTool('rod');
	await step('RB back to the rod; X, then Menu', 'B', async () => { await tap(PAD.x, 120, 100); await tap(PAD.menu, 120, 300); });
	await step('B closes the menu, then 3.5 s keeping still', 'B', async () => { await closeMenu(); await wait(3500); });
	const toCamp = await walkPath(BASE.x, BASE.y + 64, 16, 30);
	await step('walked back to camp, away from water: X', 'B', () => tap(PAD.x, 120, 100), {walk: toCamp});
	const savedB = await hideAndSave();
	await d.close();

	// ---------- Part C: the east shore ----------
	await d.open(process.argv[2], savedB);
	await tap(PAD.a, 150, 800);
	await step('the part B save, nothing changed; A continues (the tool is the hand again: it is not saved)', 'C');
	await selectTool('rod');
	const toEast = await walkPath(EAST_SHORE.x, EAST_SHORE.y, 8, 20);
	await walkTo(EAST_SHORE.x, EAST_SHORE.y, 3, 12, 200);
	await step('walked to the east shore at (720, 608): the prompt', 'C', null, {walk: toEast, hostiles: await hostiles(),
		resources_within_45: await ev(() => { const p = window.__simm.state.player; return window.__simm.resources.filter(r => r.alive && !r.inCave && Math.hypot(r.x - p.x, r.y - p.y) < 45).map(r => ({type: r.type, x: r.x, y: r.y, d: Math.round(Math.hypot(r.x - p.x, r.y - p.y))})); })});
	await shot('browser06_east_shore');
	await step('X: the cast', 'C', () => tap(PAD.x, 120, 100), {hostiles: await hostiles()});
	await step('1.5 s keeping still', 'C', () => wait(1500), {});
	cases[cases.length - 1].hostiles = await hostiles();
	await step('1.5 s more', 'C', () => wait(1500), {});
	cases[cases.length - 1].hostiles = await hostiles();

	d.write(path.join(__dirname, 'events_route.json'), {
		generator: 'gameplay/GAME-006/fixtures/events_route.cjs (driver: gameplay/GAME-006/fixtures/pad_driver.cjs)',
		chromium: d.D.browser.version(), viewport: [1280, 720],
		prepared_state: {
			A: 'none: a new game from the title screen',
			B: 'the game\'s own save from the end of part A with the bag + ' + JSON.stringify(ROD_COST) + '; nothing else changed',
			C: 'the game\'s own save from the end of part B; nothing changed',
		},
		discovery_samples: samples,
		cases,
	});
	console.log('cases', cases.length, 'errors', d.D.errors.length);
	await d.close();
})().catch(e => { console.error(e); process.exit(1); });
