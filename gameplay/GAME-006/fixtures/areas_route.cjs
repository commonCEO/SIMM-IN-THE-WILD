// GAME-006 fifth slice: heights and the remaining areas, played in browser 0.6
// by synthetic pad.
//
// Uses pad_driver.cjs: src/index.html in headless Chromium 1280x720, an empty
// localStorage, one synthetic standard pad, read-only getters (state, nav.height
// for heightAt). The pad is the only input; src/ is not edited.
//
// Part A, normal play: a new game from the title screen. Walk from camp to the
//   foot of the hill south-east of camp (model.js:122, the hill at tile (39, 36);
//   the camp's flat circle cuts its north side) by the route planner, which
//   never climbs. Hold the stick north to the first ledge, where a tree on the
//   same level is in reach, and press A. Then walk to a column 86 px west and
//   hold the stick north again: Simm stops at the ledge, A jumps, twice, and
//   the walk goes on down into camp.
// Part B, PREPARED STATE (said here and in the output): the part A save with
//   only the player's position changed, once per area: the west edge of the
//   snow mountains, the west edge of the desert, the north side of the volcano
//   and the north edge of the jungle. Each time: A continues, then the stick
//   is held toward the area; at a ledge A is pressed with the stick still held.
//
// Each walk samples the position, heightAt, the area name and the HUD line
// every 50 ms and ends when Simm has not moved for 300 ms or after its time.
//
// Run: node gameplay/GAME-006/fixtures/areas_route.cjs [screenshot dir]
// About two minutes. Output: areas_route.json next to this file.

const d = require('./pad_driver.cjs');
const {PAD, button, stick, wait, ev, record, shot, walkPath} = d;

const walks = [];

const sample = () => ev(() => {
	const s = window.__simm.state, q = id => document.getElementById(id), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
	const p = q('interaction');
	return {x: s.player.x, y: s.player.y, h: window.__simm.nav.height(s.player.x, s.player.y), area: t(q('areaName')),
		prompt: p && !p.classList.contains('hidden') ? t(p) : null, jump: s.jump || 0, jump_origin: s.jumpOrigin ?? null, jumps: s.jumps || 0,
		hearts: t(q('hearts')), paused: window.__simm.paused, toast: q('toast') && !q('toast').classList.contains('hidden') ? t(q('toast')) : null,
		resources_near: window.__simm.resources.filter(r => r.alive !== false && Math.hypot(r.x - s.player.x, r.y - s.player.y) < 70)
			.map(r => ({id: r.id, type: r.type, x: r.x, y: r.y, hp: r.hp, h: window.__simm.nav.height(r.x, r.y)}))};
});

// Hold the stick at (vx, vy); with jump, press A once with the stick held.
async function walk(part, label, vx, vy, maxMs, jump = false, shotName = null) {
	const start = await sample();
	await stick(vx, vy);
	if (jump) { await button(PAD.a, true); await wait(60); await button(PAD.a, false); }
	const t0 = Date.now(), trail = [];
	let last = start, still = 0, stopped = false;
	const areas = [{x: start.x, y: start.y, area: start.area}], heights = [start.h];
	while (Date.now() - t0 < maxMs) {
		await wait(50);
		const s = await sample();
		trail.push([Math.round(s.x * 10) / 10, Math.round(s.y * 10) / 10, s.h]);
		if (s.area !== areas[areas.length - 1].area) areas.push({x: s.x, y: s.y, area: s.area});
		if (s.h !== heights[heights.length - 1]) heights.push(s.h);
		if (Math.hypot(s.x - last.x, s.y - last.y) < 0.3) still++; else still = 0;
		last = s;
		if (still >= 6) { stopped = true; break; }
	}
	const end = await sample();   // the stick is still held: the ledge hint shows now if it was refused
	if (shotName) await d.shot(shotName);
	await stick(0, 0);
	await wait(120);
	const entry = {part, label, stick: [vx, vy], a_pressed: jump, start, end, stopped, ms: Date.now() - t0, area_changes: areas, heights_seen: heights,
		trail_every_50ms: trail};
	walks.push(entry);
	console.log(`${part} ${label}: (${start.x.toFixed(1)}, ${start.y.toFixed(1)}) h${start.h} -> (${end.x.toFixed(1)}, ${end.y.toFixed(1)}) h${end.h} ${stopped ? 'stopped' : 'time'} area ${end.area} prompt ${end.prompt} jumps ${end.jumps}`);
	return entry;
}

async function hideAndSave() {
	await ev(() => { Object.defineProperty(document, 'hidden', {value: true, configurable: true}); document.dispatchEvent(new Event('visibilitychange')); });
	const saved = await ev(() => localStorage.getItem('simm-save-v1'));
	if (!saved) throw new Error('the game wrote no save');
	return saved;
}

const AREAS = [
	{name: 'snow', at: [1450, 720], dir: [1, 0], label: 'the west edge of the snow mountains, stick east', shot: 'game006_j_browser_snow_edge'},
	{name: 'desert', at: [2560, 1936], dir: [1, 0], label: 'the west edge of the desert, stick east', shot: 'game006_j_browser_desert'},
	{name: 'volcano', at: [4112, 2900], dir: [0, 1], label: 'north of the volcano, stick south', shot: 'game006_j_browser_volcano'},
	{name: 'jungle', at: [1744, 2000], dir: [0, 1], label: 'north of the jungle, stick south', shot: 'game006_j_browser_jungle'},
];

(async () => {
	// ---------- Part A: normal play ----------
	await d.open(process.argv[2]);
	await d.tap(PAD.a, 150, 800);
	await record('title screen, A: a new game at camp', 'A');
	const foot = {x: 1296, y: 1392};
	const went = await walkPath(foot.x, foot.y, 6);
	const atFoot = await record('walked by the route planner to the foot of the hill south-east of camp', 'A', {walk: went});
	walks.push({part: 'A', label: 'route planner to the foot of the hill', planner: went, end: await sample()});
	await walk('A', 'stick north to the first ledge', 0, -1, 4000, false, 'game006_j_browser_tree_at_ledge');
	await walk('A', 'A with the stick held, a tree in reach on the same level', 0, -1, 1500, true);
	// A column 86 px further west, x = 1210, found before the run by searching
	// the new game's layout: two ledges going north with no resource on the
	// same level within 50 px of either stop, so A meets no target there.
	const column = 1210;
	const went2 = await walkPath(column, 1440, 6);
	walks.push({part: 'A', label: 'route planner to the foot of the column at x 1210', planner: went2, end: await sample()});
	await walk('A', 'stick north to the first ledge, nothing in reach', 0, -1, 4000, false, 'game006_j_browser_hill_ledge');
	await walk('A', 'A with the stick held: jump to level 1, on to the next ledge', 0, -1, 3000, true);
	await walk('A', 'A again: level 2', 0, -1, 1500, true, 'game006_j_browser_hill_top');
	await walk('A', 'stick north: on and down into camp', 0, -1, 2500, false);
	const savedA = await hideAndSave();
	await d.close();

	// ---------- Part B: prepared positions ----------
	const prepared = [];
	for (const a of AREAS) {
		const save = JSON.parse(savedA);
		save.state.player.x = a.at[0]; save.state.player.y = a.at[1];
		prepared.push(`${a.name}: player at (${a.at[0]}, ${a.at[1]})`);
		await d.open(process.argv[2], JSON.stringify(save));
		await d.tap(PAD.a, 150, 800);
		await record(`PREPARED: ${a.name}, the part A save with Simm moved to (${a.at[0]}, ${a.at[1]}); A continues`, 'B');
		const [vx, vy] = a.dir;
		const w1 = await walk('B', `${a.label}: walk until Simm stops`, vx, vy, 5000, false, a.shot);
		if (a.name !== 'jungle') {
			await walk('B', `${a.name}: A with the stick held`, vx, vy, 3000, true);
			await walk('B', `${a.name}: A again`, vx, vy, 3000, true);
		}
		await d.close();
	}

	d.write(require('path').join(__dirname, 'areas_route.json'), {
		about: 'GAME-006 fifth slice: heights, ledges, jumps and area names in browser 0.6, played by synthetic pad. Walks sample every 50 ms.',
		prepared_state: 'Part A is a new game. Part B starts four times from the part A save with only the player position changed: ' + prepared.join('; ') + '.',
		walks,
	});
})().catch(e => { console.error(e); process.exit(1); });
