// GAME-007 third slice: the HUD and its toasts, from the browser 0.6 code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22 from anywhere
// inside the repository:
//   node gameplay/GAME-007/fixtures/browser_hud.mjs
// Output: browser_hud.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/i18n.js: tr, getLanguage, setLanguage, localizedData.
// - Real, imported from src/model.js: freshState, maxHealth, usedSlots, biomeAt,
//   lavaAt, eruptionPhase, tickEffects, questSteps, tools, WORLD, STACK_SIZE.
// - Real, copied at run time out of src/game.js as exact text (each found exactly
//   once; the line ranges are in `copied`): notify (:123), refresh (:208-216),
//   selectTool and cycleTool (:341-342), isOutside (:56), isSheltered (:456),
//   updateHUD (:478-490), the first statements of update (:492, the toast, the
//   damage flash and the protection counting down), the two controller-line
//   statements of readPad (:545-546) and updateQuestTracker (:587). They run
//   inside one function with the names they read declared there.
// - Stand-ins, named in the output: the DOM (fake elements that count how often
//   each text is written); getTarget returns null (the target and its prompt are
//   GAME-004B's); shorePoint returns false; trackedQuest returns the case's
//   title and text (the tracker's order is GAME-006's); itemIcon returns
//   "<i>id</i>" (the art is not this slice's); paintMenuArt does nothing; in
//   one refresh case the journal steps are all marked done.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
const asModule = text => import('data:text/javascript;base64,' + Buffer.from(text).toString('base64'));
const M = await asModule(fs.readFileSync(srcPath('model.js'), 'utf8'));
const I = await asModule(fs.readFileSync(srcPath('i18n.js'), 'utf8'));
const lineOf = at => gameText.slice(0, at).split('\n').length;
function once(needle) {
	const at = gameText.indexOf(needle);
	if (at < 0 || gameText.indexOf(needle, at + 1) >= 0) throw new Error('not found once: ' + needle.slice(0, 60));
	return at;
}
function braceEnd(open) {
	let depth = 0;
	for (let i = open; i < gameText.length; i++) {
		if (gameText[i] === '{') depth++;
		else if (gameText[i] === '}' && --depth === 0) return i;
	}
	throw new Error('unbalanced');
}
const fn = head => { const at = once(head), end = braceEnd(gameText.indexOf('{', at)); return {line: lineOf(at), to: lineOf(end), text: gameText.slice(at, end + 1)}; };
const line = head => { const at = once(head); return {line: lineOf(at), to: lineOf(at), text: gameText.slice(at, gameText.indexOf('\n', at))}; };
const span = (head, tail) => { const at = once(head), end = gameText.indexOf(tail, at); if (end < 0) throw new Error('no tail'); return {line: lineOf(at), to: lineOf(end), text: gameText.slice(at, end + tail.length)}; };

const COPY = {
	notify: line('function notify(text){'),
	refresh: fn('function refresh(){'),
	selectTool: line('function selectTool(i){'),
	cycleTool: line('function cycleTool(d){'),
	isOutside: line('function isOutside(){'),
	isSheltered: line('function isSheltered(){'),
	updateHUD: fn('function updateHUD(){'),
	countdown: span('toastTime-=dt;if(toastTime<=0)', 'invulnerable=Math.max(0,invulnerable-dt);'),
	controllerLine: span("  if(!pad){if($('controllerStatus').textContent!==tr('KLAVIATUUR + HIIR'))", "$('controllerStatus').textContent=tr('XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST');"),
	updateQuestTracker: line('function updateQuestTracker(){'),
};

// ---------- Stand-in DOM ----------
function fakeEl(id) {
	let text = '', html = '';
	const e = {id, writes: 0, dataset: {}, attrs: {}, style: {}, title: '', className: '', kids: [], onclick: null,
		classList: {set: new Set(), add(c) { this.set.add(c); }, remove(c) { this.set.delete(c); }, contains(c) { return this.set.has(c); }, toggle(c, on) { on ? this.set.add(c) : this.set.delete(c); }},
		setAttribute(k, v) { e.attrs[k] = String(v); }, getAttribute(k) { return k in e.attrs ? e.attrs[k] : null; },
		replaceChildren() { e.kids = []; }, append(x) { e.kids.push(x); }};
	Object.defineProperty(e, 'textContent', {get() { return text; }, set(v) { text = String(v); e.writes++; }});
	Object.defineProperty(e, 'innerHTML', {get() { return html; }, set(v) { html = String(v); }});
	return e;
}
const IDS = ['hearts', 'foodBar', 'foodText', 'sunIcon', 'dayLabel', 'timeLabel', 'effectStatus', 'areaName', 'interaction', 'buildInfo', 'protectionStatus',
	'questTracker', 'damageOverlay', 'toast', 'controllerStatus', 'hotbar', 'bagCount', 'pointsLabel', 'skillsButton', 'skillSubtitle', 'questText'];
function makeEnv() {
	const els = {};
	for (const id of IDS) els[id] = fakeEl(id);
	// As index.html has them.
	for (const id of ['interaction', 'toast', 'buildInfo']) els[id].classList.add('hidden');
	els.controllerStatus.textContent = 'KLAVIATUUR + HIIR'; els.controllerStatus.writes = 0;
	return {els, $: id => els[id] || null, document: {createElement: () => fakeEl('')}};
}

// ---------- The runner ----------
function makeRunner() {
	const body = `
		const {tr, getLanguage, localizedData} = I;
		const {$, document} = env;
		const {maxHealth, usedSlots, biomeAt, eruptionPhase, tickEffects} = M;
		// As game.js:6, with the steps from the case where it gives them.
		const questSteps = s => (env.steps || M.questSteps(s)).map(localizedData);
		const TILE = 32, tools = localizedData(M.tools);
		let state = env.state, tool = env.tool || 0, toastTime = 0, damageFlash = 0, invulnerable = 0, elapsed = 0;
		let started = true, paused = false, death = null, buildType = null, fishing = null, charge = null, cliffHintUntil = 0, inputMode = 'keyboard';
		let currentTarget = null, questTrackerCache = '', padPrevious = {};
		let tracked = {title: 'T', text: 'x'};
		const getTarget = () => null, shorePoint = () => false, paintMenuArt = () => {};
		const itemIcon = id => '<i>' + id + '</i>';
		const trackedQuest = () => tracked;
		${COPY.notify.text}
		${COPY.refresh.text}
		${COPY.selectTool.text}
		${COPY.cycleTool.text}
		${COPY.isOutside.text}
		${COPY.isSheltered.text}
		${COPY.updateQuestTracker.text}
		${COPY.updateHUD.text}
		function countdown(dt) { ${COPY.countdown.text} }
		function controller(pad) {
			${COPY.controllerLine.text}
			return {x: 0, y: 0};
		}
		return {
			notify, refresh, selectTool, cycleTool, updateHUD, countdown, controller, updateQuestTracker,
			set(flags) { for (const [k, v] of Object.entries(flags)) eval(k + ' = v'); },
			track(t) { tracked = t; },
			get: () => ({tool, toastTime, damageFlash, invulnerable, questTrackerCache}),
		};`;
	return new Function('I', 'M', 'env', body);
}
const Runner = makeRunner();

// What the HUD shows, read off the fake elements.
function readHud(env) {
	const e = env.els, hid = id => e[id].classList.contains('hidden');
	return {
		hearts: e.hearts.textContent, hearts_hurt: e.hearts.classList.contains('hurt'), hearts_protected: e.hearts.classList.contains('protected'), hearts_label: e.hearts.getAttribute('aria-label'),
		food_width: e.foodBar.style.width, food_text: e.foodText.textContent, sun: e.sunIcon.textContent, day: e.dayLabel.textContent, time: e.timeLabel.textContent,
		effects: e.effectStatus.textContent, protection: e.protectionStatus.textContent, overlay: e.damageOverlay.style.opacity,
		interaction_hidden: hid('interaction'), build_hidden: hid('buildInfo'), tracker: e.questTracker.textContent, tracker_writes: e.questTracker.writes,
	};
}
function readRefresh(env) {
	const e = env.els;
	return {
		hotbar: e.hotbar.kids.map(b => ({cls: b.className, title: b.title, label: b.getAttribute('aria-label'), pressed: b.getAttribute('aria-pressed'), html: b.innerHTML})),
		bag: e.bagCount.textContent, points: e.pointsLabel.textContent, has_points: e.skillsButton.classList.contains('has-points'), level: e.skillSubtitle.textContent, journal: e.questText.textContent,
	};
}

// Places: one outdoor point of each kind found on the 0.6 map.
function findPoint(test) {
	for (let ty = 2; ty < M.WORLD.height - 2; ty++) for (let tx = 2; tx < M.WORLD.width - 2; tx++) {
		const x = (tx + .5) * 32, y = (ty + .5) * 32;
		if (test(x, y)) return {x, y};
	}
	throw new Error('no point');
}
const PLACES = {
	camp: {x: 992, y: 992},
	desert: findPoint((x, y) => M.biomeAt(x, y) === 'desert'),
	volcano: findPoint((x, y) => M.biomeAt(x, y) === 'volcano' && !M.lavaAt(x, y) && Math.hypot(x - M.WORLD.volcano.x, y - M.WORLD.volcano.y) > 300),
	snow: findPoint((x, y) => M.biomeAt(x, y) === 'snow'),
};

function baseState(o = {}) {
	const s = M.freshState();
	// As game.js:31 adds it, at the chosen place.
	s.player = {x: PLACES[o.place || 'camp'].x, y: PLACES[o.place || 'camp'].y, face: 1, walk: 0};
	if (o.inCave) { s.inCave = true; s.caveKind = 'forest'; }
	if (o.interior) s.interior = {level: o.interior - 1};
	s.health = o.health ?? 5; s.skills.combat = o.combat || 0; if (o.guardian) s.skills.guardian = 1; if (o.charm) s.gear = {...(s.gear || {}), charm: true};
	s.hunger = o.hunger ?? 100; s.time = o.time ?? 0; s.day = o.day ?? 1; s.worldAge = o.worldAge ?? 0; s.heat = o.heat ?? 0; s.thirst = o.thirst ?? 100;
	s.effects = {speed: o.speed || 0, peace: o.peace || 0};
	s.points = o.points || 0; s.level = o.level || 1;
	if (o.tools) s.tools = o.tools;
	if (o.inventory) s.inventory = o.inventory;
	if (o.bagSlots) s.bagSlots = o.bagSlots;
	return s;
}

const out = {
	about: 'GAME-007 third slice golden file: the HUD and its toasts, from 0.6\'s own updateHUD, refresh, notify and readPad lines run in Node 22 with stand-in elements. See the header of browser_hud.mjs.',
	sources: Object.fromEntries(['game.js', 'i18n.js', 'model.js', 'index.html'].map(f => ['src/' + f, sha(f)])),
	copied: Object.fromEntries(Object.entries(COPY).map(([k, v]) => [k, [v.line, v.to]])),
	node: process.version,
	places: PLACES,
	stand_ins: ['getTarget returns null', 'shorePoint returns false', 'trackedQuest returns the case title and text', 'itemIcon returns <i>id</i>', 'paintMenuArt does nothing'],
};

// ---------- 1. The HUD for many states ----------
const HUD_STATES = [];
const add = (id, o) => HUD_STATES.push({id, ...o});
// Hearts and their maximum.
add('fresh', {});
add('hearts_0_of_5', {health: 0});
add('hearts_3_of_7', {health: 3, combat: 2});
add('hearts_7_of_7', {health: 7, combat: 2});
add('hearts_1_of_6_charm', {health: 1, charm: true});
add('hearts_8_of_8_guardian', {health: 8, guardian: true});
add('hearts_2_5_of_5', {health: 2.5});
add('hearts_6_of_12', {health: 6, combat: 3, charm: true, guardian: true});
// Food.
for (const h of [99.2, 50.5, 100 / 3, 0.1, 0, 12.75, 99.99999]) add('hunger_' + h, {hunger: h});
// The clock.
for (const [t, d] of [[0.4, 1], [59.5, 2], [240.01, 3], [299, 4], [299.5, 5], [299.99, 6], [300, 7], [300.2, 8], [330.5, 9], [359, 10], [359.99, 11], [359.999, 12], [245, 100]]) add('time_' + t + '_day_' + d, {time: t, day: d});
// Effects and places.
add('speed_6_5', {speed: 6.5});
add('speed_0_01', {speed: 0.01});
add('peace_3_2', {peace: 3.2});
add('speed_and_peace', {speed: 30, peace: 12.0001});
add('desert', {place: 'desert', heat: 37.2, thirst: 40.01});
add('desert_hot', {place: 'desert', heat: 100, thirst: 0});
add('desert_and_speed', {place: 'desert', heat: 0, thirst: 100, speed: 2});
for (const a of [0, 214.99, 215, 224.99, 225, 239.99, 240, 455, 465]) add('volcano_age_' + a, {place: 'volcano', worldAge: a});
add('volcano_warning_speed_peace', {place: 'volcano', worldAge: 220, speed: 4, peace: 5});
add('snow', {place: 'snow'});
add('cave', {inCave: true, speed: 3});
add('interior', {interior: 1, peace: 1});
// Indoors on volcano and desert ground: no volcano or desert line.
add('volcano_ground_in_cave', {place: 'volcano', worldAge: 220, inCave: true});
add('desert_ground_interior', {place: 'desert', interior: 1, heat: 50, thirst: 50});
// Protection and the damage flash (set as module variables, below).
for (const [inv, flash] of [[3, 0.55], [2.7, 0.3], [0.01, 0], [0, 0.6], [0, 0.01], [1.5, 0.275]]) add('protect_' + inv + '_flash_' + flash, {health: 4, inv, flash});
// The interaction line while a menu is open and while Simm is down.
add('paused', {paused: true});
add('down', {death: true, health: 0});

const hudCases = [];
for (const lang of ['et', 'en']) {
	I.setLanguage(lang);
	for (const c of HUD_STATES) {
		const env = makeEnv();
		env.state = baseState(c);
		const R = Runner(I, M, env);
		R.set({damageFlash: c.flash || 0, invulnerable: c.inv || 0, paused: !!c.paused, death: c.death ? {t: 0} : null});
		R.updateHUD();
		const s = env.state;
		hudCases.push({id: c.id, lang, state: {health: s.health, max_health: M.maxHealth(s), combat: s.skills.combat || 0, charm: !!s.gear?.charm, guardian: !!s.skills.guardian, hunger: s.hunger, time: s.time, day: s.day, speed: s.effects.speed, peace: s.effects.peace,
			outside: !s.inCave && !s.interior, biome: M.biomeAt(s.player.x, s.player.y), world_age: s.worldAge, heat: s.heat, thirst: s.thirst,
			invulnerable: c.inv || 0, damage_flash: c.flash || 0, paused: !!c.paused, down: !!c.death}, hud: readHud(env)});
	}
}
out.hud_cases = hudCases;

// ---------- 2. refresh: the hotbar, bag, points, level, journal line ----------
const REFRESH = [
	{id: 'fresh'},
	{id: 'axe_selected', tool: 1},
	{id: 'all_tools_rod', tools: ['hand', 'axe', 'pickaxe', 'bow', 'torch', 'rod'], tool: 5},
	{id: 'locked_bow_selected', tools: ['hand', 'axe'], tool: 3},
	{id: 'points_1_level_2', points: 1, level: 2},
	{id: 'points_5_level_12', points: 5, level: 12},
	{id: 'bag_21_wood', inventory: {wood: 21}},
	{id: 'bag_mixed', inventory: {wood: 40, stone: 1, fiber: 19, berries: 0}},
	{id: 'bag_30_slots', inventory: {wood: 5}, bagSlots: 30},
	{id: 'journal_done', allDone: true},
];
const refreshCases = [];
for (const lang of ['et', 'en']) {
	I.setLanguage(lang);
	for (const c of REFRESH) {
		const env = makeEnv();
		env.state = baseState(c);
		env.tool = c.tool || 0;
		const R = Runner(I, M, env);
		if (c.allDone) env.steps = M.questSteps(env.state).map(q => ({...q, done: true}));
		const steps = (env.steps || M.questSteps(env.state)).map(I.localizedData);
		const open = steps.find(q => !q.done);
		R.refresh();
		refreshCases.push({id: c.id, lang, tools: env.state.tools, tool: env.tool, inventory: env.state.inventory, bag_slots: env.state.bagSlots, points: env.state.points, level: env.state.level,
			journal_title: open ? open.title : null, out: readRefresh(env)});
	}
}
out.refresh_cases = refreshCases;
// Every journal step's title, so the module can take the first open one.
I.setLanguage('et');
out.journal_titles_fresh = M.questSteps(baseState()).map(q => [q.title, q.done]);

// ---------- 3. Tool cycling and selecting ----------
const cycleCases = [];
const toolSets = [['hand'], ['hand', 'axe'], ['hand', 'axe', 'pickaxe', 'torch'], ['hand', 'bow', 'rod'], ['hand', 'axe', 'pickaxe', 'bow', 'torch', 'rod'], ['axe', 'rod']];
I.setLanguage('et');
for (const owned of toolSets) for (let start = 0; start < 6; start++) for (const d of [-1, 1]) {
	const env = makeEnv(); env.state = baseState({tools: owned}); env.tool = start;
	const R = Runner(I, M, env);
	R.cycleTool(d);
	cycleCases.push({tools: owned, start, d, tool: R.get().tool, active: env.els.hotbar.kids.findIndex(b => b.className.includes('active'))});
}
out.cycle_cases = cycleCases;
const selectCases = [];
for (const lang of ['et', 'en']) {
	I.setLanguage(lang);
	for (const i of [0, 1, 3, 5, 6]) {
		const env = makeEnv(); env.state = baseState({tools: ['hand', 'axe']}); env.tool = 0;
		const R = Runner(I, M, env);
		R.selectTool(i);
		selectCases.push({lang, i, tool: R.get().tool, toast: env.els.toast.classList.contains('hidden') ? null : env.els.toast.textContent, toast_time: R.get().toastTime, refreshed: env.els.hotbar.kids.length > 0});
	}
}
out.select_cases = selectCases;

// ---------- 4. The toast and the countdowns ----------
// Each script is a list of ['notify', text] and ['dt', seconds, repeat]; after
// each step the toast's text, whether it is hidden, and the three timers.
const TOAST_SCRIPTS = [
	{id: 'frames_60hz', script: [['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', 1 / 60, 245]]},
	{id: 'frames_capped', script: [['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', .05, 82]]},
	{id: 'frames_144hz', script: [['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', 1 / 144, 580]]},
	{id: 'replaced', script: [['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', .05, 40], ['notify', 'Seljakott on t\u00e4is.'], ['dt', .05, 82]]},
	{id: 'zero_frames', script: [['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', 0, 5], ['dt', 4, 1]]},
	{id: 'one_long_frame', script: [['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', 3.999, 1], ['dt', .001, 1], ['dt', .001, 1]]},
	{id: 'late_notify', script: [['dt', .05, 200], ['notify', '\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.'], ['dt', .05, 81]]},
	{id: 'untranslated', script: [['notify', 'Midagi uut'], ['dt', 1, 5]]},
];
const toastCases = [];
for (const lang of ['et', 'en']) {
	I.setLanguage(lang);
	for (const t of TOAST_SCRIPTS) {
		const env = makeEnv(); env.state = baseState();
		const R = Runner(I, M, env);
		R.set({damageFlash: .55, invulnerable: 3});
		// One step per notify and per frame: hidden, toastTime, damageFlash,
		// invulnerable. The toast's text is listed once per notify.
		const steps = [], shown = [];
		const snap = () => { const g = R.get(); steps.push([env.els.toast.classList.contains('hidden'), g.toastTime, g.damageFlash, g.invulnerable]); };
		for (const s of t.script) {
			if (s[0] === 'notify') { R.notify(s[1]); shown.push(env.els.toast.textContent); snap(); }
			else for (let k = 0; k < s[2]; k++) { R.countdown(s[1]); snap(); }
		}
		toastCases.push({id: t.id, lang, script: t.script, shown, steps});
	}
}
out.toast_cases = toastCases;

// ---------- 5. The controller line and the tracker ----------
const controllerCases = [];
for (const lang of ['et', 'en']) {
	I.setLanguage(lang);
	const env = makeEnv(); env.state = baseState();
	const R = Runner(I, M, env);
	const seq = [false, false, true, true, true, false, true, false, false];
	const steps = seq.map(p => { R.controller(p ? {connected: true} : null); return [p, env.els.controllerStatus.textContent, env.els.controllerStatus.writes]; });
	controllerCases.push({lang, steps});
}
out.controller_cases = controllerCases;
const trackerCases = [];
I.setLanguage('et');
{
	const env = makeEnv(); env.state = baseState();
	const R = Runner(I, M, env);
	const seq = [['LEINA', 'Porgand: 0/3'], ['LEINA', 'Porgand: 0/3'], ['LEINA', 'Porgand: 1/3'], ['LEINA', 'Porgand: 1/3'], ['SALTY', 'Kala: 0/2'], ['LEINA', 'Porgand: 1/3']];
	const steps = seq.map(([title, text]) => { R.track({title, text}); R.updateQuestTracker(); return [title, text, env.els.questTracker.textContent, env.els.questTracker.writes]; });
	trackerCases.push({steps});
}
out.tracker_cases = trackerCases;

// ---------- 6. Texts the module needs, in both languages ----------
const PIECES = ['\u00d6\u00f6', 'P\u00e4ev', '\u27a4 KIIRUS ', '\u2767 LOOMAS\u00d5BER ', 'VULKAAN PURSKAB!', '\u2600 KUUMUS ', '% \u00b7 VESI ', 'Ajutine kaitse', 'Elupunktid',
	'Sinu seiklus j\u00e4tkub', ' \u00b7 Seiklusp\u00e4evik \u2191', 'KLAVIATUUR + HIIR', 'XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST', 'Meisterda k\u00f5igepealt see t\u00f6\u00f6riist.',
	'\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind.', 'Seljakott on t\u00e4is.', 'Midagi uut', 'A / E \u00b7 H\u00fcppa', 'RT / t\u00fchik \u00b7 P\u00fc\u00fca kala'];
const WARNING = 'VULKAAN M\u00dcRISEB \u2014 HOIA EEMALE!';
const texts = {};
for (const lang of ['et', 'en']) {
	I.setLanguage(lang);
	texts[lang] = {pieces: PIECES.map(p => [p, I.tr(p)]), warning: I.tr(WARNING), tools: localizedTools(), points: [0, 1, 2, 5, 11].map(n => I.tr`${n} OSKUSPUNKTI`),
		level: [1, 2, 12].map(n => I.tr`Tase ${n} \u00b7 I / View`), protection: [1, 3].map(n => I.tr`\u25c8 Ajutine kaitse \u00b7 ${n} s`)};
}
function localizedTools() { return I.localizedData(M.tools).map(t => [t.id, t.name]); }
out.texts = texts;
I.setLanguage('et');

// ---------- Output ----------
function withF64(obj) {
	const f64 = {};
	const walk = v => { if (typeof v === 'number') { if (!Number.isInteger(v) && Number.isFinite(v)) { const b = Buffer.alloc(8); b.writeDoubleLE(v); f64[String(v)] = b.toString('hex'); } } else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
	walk(obj);
	return {...obj, f64};
}
const asciiJson = v => JSON.stringify(v).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_hud.json'), asciiJson(withF64(out)) + '\n');
console.log('hud', hudCases.length, 'refresh', refreshCases.length, 'cycle', cycleCases.length, 'select', selectCases.length, 'toast', toastCases.length);
