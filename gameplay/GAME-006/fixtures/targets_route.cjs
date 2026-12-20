// GAME-006 sixth slice: the cave chests, the home door and the furniture of
// the home, played in browser 0.6 by synthetic pad.
//
// Uses pad_driver.cjs: src/index.html in headless Chromium 1280x720, an empty
// localStorage, one synthetic standard pad, read-only getters (state,
// resources, targetLock, nav.blocked and nav.height). The pad is the only
// input; src/ is not edited.
//
// Part A, normal play: a new game from the title screen; the game's own save
//   is read back.
// Part B, PREPARED STATE (said here and in the output): the part A save with
//   four fields changed: the tools (pickaxe and torch added), the player's
//   position (south of the hidden cave mouth), caveDiscovered (true) and the
//   home (level 1 at its 0.6 plot, tile (24, 33), as if bought and finished).
//   A continues. Then by pad only:
//   1. walk to the cave mouth and press A (the forest cave);
//   2. walk to the first chest of the forest cave and press A (the chest menu),
//      then B;
//   3. walk to the exit and press A;
//   4. walk to the home door and press A (the home);
//   5. inside: walk below the bed and hold the stick north until Simm stops,
//      then the same below the chest.
//
// Run: node gameplay/GAME-006/fixtures/targets_route.cjs [screenshot dir]
// About two minutes. Output: targets_route.json next to this file.

const d = require('./pad_driver.cjs');
const {PAD, wait, ev, record, walkPath, stick} = d;

const points = [];

// What A would act on now: the HUD line, the lock, the cave chests and the
// resources and drops within 70 px, read from the page.
const look = () => ev(() => {
	const s = window.__simm.state, q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
	const p = q('interaction'), kind = s.caveKind || 'forest';
	const near = o => Math.hypot(o.x - s.player.x, o.y - s.player.y) < 70;
	const here = o => !!o.inCave === !!s.inCave && (!o.inCave || (o.caveKind || 'forest') === kind);
	return {x: s.player.x, y: s.player.y, h: window.__simm.nav.height(s.player.x, s.player.y), in_cave: !!s.inCave, cave_kind: s.caveKind ?? null,
		interior: s.interior ? {id: s.interior.id, level: s.interior.level || 0} : null,
		prompt: p && !p.classList.contains('hidden') ? t(p) : null, lock: window.__simm.targetLock,
		chests: s.dungeonChests ? JSON.parse(JSON.stringify(s.dungeonChests)) : null,
		room_items: s.interior ? JSON.parse(JSON.stringify(s.roomItems)) : null,
		home: JSON.parse(JSON.stringify(s.home)), health: s.health, crystal_found: !!s.crystalFound,
		resources_near: s.interior ? [] : window.__simm.resources.filter(r => here(r) && (r.alive !== false || r.type === 'wood' && !r.removed) && near(r))
			.map(r => ({id: r.id, type: r.type, x: r.x, y: r.y, hp: r.hp, alive: r.alive !== false, removed: !!r.removed, inCave: !!r.inCave, caveKind: r.caveKind ?? null})),
		drops_near: s.drops.filter(o => !o.room && here(o) && near(o)).map(o => JSON.parse(JSON.stringify(o))),
		menu: q('modal').open ? q('modal').dataset.kind : null,
		menu_text: q('modal').open ? t(q('modal')).slice(0, 400) : null,
		toast: q('toast') && !q('toast').classList.contains('hidden') ? t(q('toast')) : null};
});

async function point(label, shotName) {
	const l = await look();
	if (shotName) await d.shot(shotName);
	points.push({label, ...l});
	console.log(`${label}: (${l.x.toFixed(1)}, ${l.y.toFixed(1)}) cave ${l.in_cave} room ${l.interior ? l.interior.id : '-'} prompt ${l.prompt} lock ${JSON.stringify(l.lock)} menu ${l.menu} hp ${l.health}`);
	return l;
}

async function pressA(label, shotName) {
	const before = await look();
	await d.tap(PAD.a, 120, 500);
	const after = await point(label, shotName);
	points[points.length - 1].before = before;
	return after;
}

// Hold the stick until Simm has not moved for 300 ms; samples every 50 ms.
async function hold(label, vx, vy, maxMs, shotName) {
	const start = await look();
	await stick(vx, vy);
	const t0 = Date.now(), trail = [];
	let last = start, still = 0, stopped = false;
	while (Date.now() - t0 < maxMs) {
		await wait(50);
		const s = await ev(() => ({x: window.__simm.state.player.x, y: window.__simm.state.player.y}));
		trail.push([Math.round(s.x * 100) / 100, Math.round(s.y * 100) / 100]);
		if (Math.hypot(s.x - last.x, s.y - last.y) < 0.3) still++; else still = 0;
		last = s;
		if (still >= 6) { stopped = true; break; }
	}
	const end = await look();
	if (shotName) await d.shot(shotName);
	await stick(0, 0);
	await wait(150);
	points.push({label, hold: [vx, vy], start, end, stopped, trail_every_50ms: trail, ...end});
	console.log(`${label}: (${start.x.toFixed(1)}, ${start.y.toFixed(1)}) -> (${end.x.toFixed(2)}, ${end.y.toFixed(2)}) ${stopped ? 'stopped' : 'time'}`);
}

async function go(label, x, y, reach) {
	const r = await walkPath(x, y, reach);
	if (!r.ok) throw new Error(`${label}: ${JSON.stringify(r)}`);
	return point(label);
}

(async () => {
	// ---------- Part A: normal play ----------
	await d.open(process.argv[2]);
	await d.tap(PAD.a, 150, 800);
	await record('title screen, A: a new game at camp', 'A');
	await ev(() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); });
	const savedA = await ev(() => localStorage.getItem('simm-save-v1'));
	if (!savedA) throw new Error('the game wrote no save');
	await d.close();

	// ---------- Part B: prepared state ----------
	const save = JSON.parse(savedA);
	save.state.tools = [...new Set([...save.state.tools, 'pickaxe', 'torch'])];
	save.state.player.x = 2080; save.state.player.y = 1000;
	save.state.caveDiscovered = true;
	save.state.home = {level: 1, x: 24, y: 33, order: null};
	const prepared = 'the part A save with tools ' + JSON.stringify(save.state.tools) + ', player at (2080, 1000), caveDiscovered true, home ' + JSON.stringify(save.state.home);
	await d.open(process.argv[2], JSON.stringify(save));
	await d.tap(PAD.a, 150, 800);
	await record('PREPARED: ' + prepared + '; A continues', 'B');
	await point('B start');

	await go('B1 walked to the hidden cave mouth', 2080, 960, 8);
	await pressA('B1 A at the cave mouth');
	await go('B2 walked to the first chest of the forest cave', 752, 1596, 10);
	await point('B2 in front of the chest', 'browser06_cave_chest');
	await pressA('B2 A: the chest menu', 'browser06_cave_chest_menu');
	await d.tap(PAD.b, 120, 400);
	await point('B2 B closes the menu');
	await go('B3 walked to the exit', 1024, 916, 8);
	await pressA('B3 A at the exit');
	await go('B4 walked to the home door', 784, 1112, 8);
	await point('B4 in front of the home door', 'browser06_home_door');
	await pressA('B4 A: into the home', 'browser06_home_inside');
	await go('B5 walked below the bed', 112, 180, 6);
	await hold('B5 stick north below the bed', 0, -1, 3000, 'browser06_home_bed');
	await go('B5 walked below the chest', 272, 180, 6);
	await hold('B5 stick north below the chest', 0, -1, 3000);
	await d.close();

	d.write(require('path').join(__dirname, 'targets_route.json'), {
		about: 'GAME-006 sixth slice: the cave chests, the home door and the furniture of the home in browser 0.6, played by synthetic pad.',
		prepared_state: 'Part A is a new game. Part B starts from ' + prepared + '.',
		points,
	});
})().catch(e => { console.error(e); process.exit(1); });
