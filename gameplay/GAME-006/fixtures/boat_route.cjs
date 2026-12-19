// GAME-006 second slice: a boat trip and the forest cave in browser 0.6,
// played with a synthetic pad in headless Chromium.
//
// Codex asked at 878a7bf for "actual boarding, boat placement, navigation,
// region access [...] a short route from normal play, blocked landings and
// return after interruption", and to "record where A has competing targets
// and the result". This script plays the real game (src/ served unchanged,
// with the read-only state getters of GAME-005C's pad_driver.cjs) and records
// what it shows after each step: position, toast, the A prompt line, the boat
// record, the bag, and for the competing-target records the aim, the held
// target and every possible A target within 100 px (near()).
//
// Part A, normal play: a new game; walk from camp to the hidden cave; A at the
//   cave mouth without a pickaxe and torch.
// Part B, PREPARED STATE (said here and in the output): the game's own save
//   from the end of part A, with only two changes: state.tools gains pickaxe
//   and torch, and the bag gains 25 wood, 2 iron and 4 fibre (the boat's cost,
//   src/model.js:50). Then: A enters the cave, A at the exit leaves it; walk to
//   Salty's beach; build the boat by pad (a land tile refused, the first sea
//   tile placed); A boards; paddle east and time it; the whale takes A; far
//   from land A cannot step ashore; the pause menu stops the paddling; the
//   tab is hidden (the game saves) and the page is opened again from that
//   save; paddle back and step ashore; A boards again where the boat now is.
// Part C, PREPARED STATE: the save from the end of part B with health 1 and
//   hunger 0 and Simm in the boat 150 px from land; the empty stomach costs the
//   last heart after 15 s (src/game.js:510) and the defeat brings Simm to camp.
//
// Run: node gameplay/GAME-006/fixtures/boat_route.cjs [screenshot dir]
// About four minutes. Output: boat_route.json next to this file.

const path = require('path');
const d = require('./pad_driver.cjs');
const {PAD, CAVE, tap, wait, ev, read, record, shot, walkTo, walkPath, stick, closeMenu} = d;

const BOAT_COST = {wood: 25, iron: 2, fiber: 4};
const BEACH = {x: 5050, y: 2096};
const cases = [];

const boatInfo = () => ev(() => {
	const s = window.__simm.state;
	return {boat_id: s.boatId, boats: s.buildings.filter(b => b.type === 'boat').map(b => ({id: b.id, x: b.x, y: b.y}))};
});
// Every A target source within 100 px of Simm, with what chooseTarget needs:
// positions, kinds, resource state, the aim and the held target. Fixed points
// are src/model.js WORLD and dungeonSpawn and src/game.js base (:27, :373).
const near = () => ev(() => {
	const s = window.__simm.state, p = s.player, R = 100, out = [];
	const add = (kind, x, y, extra) => { const dd = Math.hypot(p.x - x, p.y - y); if (dd < R) out.push({kind, x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10, d: Math.round(dd * 10) / 10, ...(extra || {})}); };
	const inCave = !!s.inCave;
	for (const r of window.__simm.resources) if (!!r.inCave === inCave) add('resource', r.x, r.y, {id: r.id, type: r.type, alive: !!r.alive, removed: !!r.removed});
	for (const dr of s.drops) if (!!dr.inCave === inCave && !dr.room) add('drop', dr.x, dr.y, {item: dr.id, amount: dr.amount});
	if (!inCave) {
		for (const b of s.buildings) if (['chest', 'garden', 'boat', 'door'].includes(b.type)) add(b.type, (b.x + .5) * 32, (b.y + .5) * 32, {id: b.id || null});
		add('volcano', 132 * 32, 112 * 32); add('cave', 65 * 32, 29 * 32); add('bench', 31 * 32 + 35, 29 * 32); add('campRest', 31 * 32 - 55, 29 * 32 + 6);
		add('whale', 183 * 32, 64 * 32);
	} else add('exit', 32 * 32, 29 * 32);
	return {height: window.__simm.nav.height(p.x, p.y), aim: window.__simm.aim, lock: window.__simm.targetLock, sources: out};
});
const where = () => ev(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
async function clearToast() { await ev(() => { const t = document.getElementById('toast'); t.classList.add('hidden'); t.textContent = ''; }); }
async function step(label, part, fn, extra) {
	await clearToast();
	if (fn) await fn();
	await wait(300);
	const b = await boatInfo();
	const n = await near();
	const r = await record(label, part, {...b, near: n, ...(extra || {})});
	cases.push({part, label, x: r.x, y: r.y, toast: r.toast, prompt: r.prompt, in_cave: r.in_cave, menu: r.menu, health: r.health,
		day: r.day, time: r.time, inventory: r.inventory, xp: r.xp, tool: r.tool, ...b, near: n, ...(extra || {})});
	return r;
}
async function hideAndSave() {
	await ev(() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); });
	const saved = await ev(() => localStorage.getItem('simm-save-v1'));
	if (!saved) throw new Error('the game wrote no save');
	return saved;
}
async function hold(x, y, ms) { await stick(x, y); await wait(ms); await stick(0, 0); await wait(150); }
async function paddleTo(x, y, reach = 12) {
	for (let i = 0; i < 400; i++) {
		const p = await where(), dx = x - p.x, dy = y - p.y, n = Math.hypot(dx, dy);
		if (n <= reach) break;
		await stick(dx / n, dy / n); await wait(40);
	}
	await stick(0, 0); await wait(150);
}

(async () => {
	// ---------- Part A: normal play ----------
	await d.open(process.argv[2]);
	await tap(PAD.a, 150, 800);
	await step('title screen, A: a new game at camp', 'A');
	const toCave = await walkPath(CAVE.x, CAVE.y + 40, 14, 30);
	await step('walked from camp to the hidden cave mouth', 'A', null, {walk: toCave});
	await step('A at the cave mouth with the axe and hands only', 'A', () => tap(PAD.a, 120, 200));
	const savedA = await hideAndSave();
	await d.close();

	// ---------- Part B: prepared tools and boat materials ----------
	const save = JSON.parse(savedA);
	for (const t of ['pickaxe', 'torch']) if (!save.state.tools.includes(t)) save.state.tools.push(t);
	for (const [k, n] of Object.entries(BOAT_COST)) {
		if (!(k in save.state.inventory)) throw new Error('not an inventory item: ' + k);
		save.state.inventory[k] = (save.state.inventory[k] || 0) + n;
	}
	await d.open(process.argv[2], JSON.stringify(save));
	await tap(PAD.a, 150, 800);
	await step('PREPARED: the part A save with pickaxe, torch and the boat materials; A continues', 'B');
	await step('A at the cave mouth with pickaxe and torch', 'B', () => tap(PAD.a, 120, 300));
	await shot('browser06_cave_inside');
	await step('stick down for a moment: the exit comes within reach', 'B', () => hold(0, 0.6, 160));
	await step('A at the exit', 'B', () => tap(PAD.a, 120, 300));

	const toBeach = await walkPath(BEACH.x - 40, BEACH.y, 16, 40);
	await step('walked from the cave to Salty\'s beach', 'B', null, {walk: toBeach});
	await walkTo(BEACH.x, BEACH.y, 4, 60, 200);
	await step('stick east into the water edge: Simm stops on the last land tile, facing the sea', 'B', () => hold(1, 0, 400));
	await shot('browser06_beach');

	await tap(PAD.y, 120, 400);
	await d.focusRow('recipe', 'boat');
	await step('Y opens the build menu, the boat row, A: build mode', 'B', () => tap(PAD.a, 120, 300));
	await step('D-pad left twice: the cursor on the beach tile', 'B', async () => { await tap(PAD.left, 90, 140); await tap(PAD.left, 90, 140); });
	await step('A: the boat on a land tile', 'B', () => tap(PAD.a, 120, 200));
	await step('D-pad right once: the cursor on the first sea tile', 'B', () => tap(PAD.right, 90, 140));
	await step('A: the boat on the first sea tile', 'B', () => tap(PAD.a, 120, 200));
	await step('B leaves build mode', 'B', () => tap(PAD.b, 120, 200));
	await shot('browser06_boat_built');

	await step('A at the boat', 'B', () => tap(PAD.a, 120, 300));
	const t0 = await where();
	await hold(1, 0, 2000);
	const t1 = await where();
	await step('stick east for 2 s in the boat', 'B', null, {moved_px: Math.round(Math.hypot(t1.x - t0.x, t1.y - t0.y))});
	await paddleTo(5660, 2096);
	await step('paddled to 196 px from the whale: the prompt', 'B');
	await shot('browser06_whale_in_reach');
	await paddleTo(5330, 2096);
	await step('paddled back to about 270 px from land: A', 'B', () => tap(PAD.a, 120, 200));
	await step('Menu opens the pause menu', 'B', () => tap(PAD.menu, 120, 300));
	const p0 = await where();
	await hold(1, 0, 1000);
	const p1 = await where();
	await step('stick east for 1 s with the pause menu open', 'B', null, {moved_px: Math.round(Math.hypot(p1.x - p0.x, p1.y - p0.y))});
	await step('B closes the menu', 'B', () => closeMenu());

	const savedB = await hideAndSave();
	await d.close();
	await d.open(process.argv[2], savedB);
	await tap(PAD.a, 150, 800);
	await step('the tab was hidden (the game saved) and the page opened again from that save; A continues', 'B');
	await paddleTo(5120, 1760, 10);
	await step('paddled north-west towards land', 'B');
	await step('stick west into the shore: the boat stops at the water edge', 'B', () => hold(-1, 0, 600));
	await step('A next to the shore', 'B', () => tap(PAD.a, 120, 300));
	await shot('browser06_ashore');
	const boatNow = (await boatInfo()).boats[0];
	await walkTo(boatNow.x * 32 + 16 - 30, boatNow.y * 32 + 16, 6, 40, 200);
	await step('walked back next to the boat where it now lies', 'B');
	await step('A at the boat again', 'B', () => tap(PAD.a, 120, 300));
	await hold(1, 0, 1800);
	await step('paddled east about 150 px', 'B');
	const savedC = await hideAndSave();
	await d.close();

	// ---------- Part C: prepared defeat at sea ----------
	const c = JSON.parse(savedC);
	c.state.health = 1; c.state.hunger = 0;
	await d.open(process.argv[2], JSON.stringify(c));
	await tap(PAD.a, 150, 800);
	await step('PREPARED: the part B save with health 1 and hunger 0, Simm in the boat; A continues', 'C');
	await wait(16500);
	await step('16.5 s later', 'C');
	await wait(3000);
	await step('3 s after that', 'C');
	await shot('browser06_after_defeat');

	d.write(path.join(__dirname, 'boat_route.json'), {
		generator: 'gameplay/GAME-006/fixtures/boat_route.cjs (driver: gameplay/GAME-006/fixtures/pad_driver.cjs)',
		chromium: d.D.browser.version(), viewport: [1280, 720],
		prepared_state: {
			A: 'none: a new game from the title screen',
			B: 'the game\'s own save from the end of part A with state.tools + [pickaxe, torch] and the bag + ' + JSON.stringify(BOAT_COST) + '; nothing else changed',
			C: 'the game\'s own save from the end of part B with state.health = 1 and state.hunger = 0; nothing else changed',
		},
		cases,
	});
	console.log('cases', cases.length, 'errors', d.D.errors.length);
	await d.close();
})().catch(e => { console.error(e); process.exit(1); });
