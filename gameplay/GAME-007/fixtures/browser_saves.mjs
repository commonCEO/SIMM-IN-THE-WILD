// GAME-007 first slice: loading a save and the title screen, from the browser
// 0.6 code itself and from the save files the older builds wrote.
//
// Read-only on src/ and on git history. No packages, no network. Run with Node 22
// from anywhere inside the repository:
//   node gameplay/GAME-007/fixtures/browser_saves.mjs
// Output: browser_saves.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: freshState, migrateWorld, inWater,
//   hostileTypes, creatureHealth, WORLD (migrateWorld itself uses the real
//   homeState, homePlotOccupied and heightAt); tr() and setLanguage() from
//   src/i18n.js.
// - Real, copied at run time out of src/game.js as exact text (each found
//   exactly once): TILE and base (:26-27), the starting state and the save flags
//   (:30-32), the load guard (:33-43), the module variables (:44-51), changeTab
//   (:58), the fixed animals and the version steps for animals (:97-105), save()
//   (:124), start() (:125), the two title buttons (:126), the found-save title
//   text (:127), closeModal (:132), activateMenu (:189), startNewGame
//   (:199-206), the new-game question (:291), the keyboard lines that run before
//   the game starts (:526-530), the pad lines that run before the game starts
//   (:547, :549, :552, :561, :564, with :572 checked as text) and the art gate
//   (:880-881). They run inside one function with the names they read declared
//   there. The dry-and-flat test inside migrateWorld (model.js:234) is copied as
//   text too and run on stand-in terrains with one wet or one raised point.
// - Real, from git history: freshState() of the five builds that wrote save
//   versions 1 to 5, imported from `git show <commit>:src/model.js`, and the
//   version number and the lists each build's save() writes, read from that
//   build's game.js.
// - Stand-ins, named in the output: the animal lists in the old saves (wildlifeFor
//   below), the 14 random rabbits and deer of the 0.6 start (left out: they come
//   from the seeded random walk over the forest layout), the DOM (a few fake
//   elements), drawing and sounds, openModal (only the 'newgame' kind; it runs
//   the copied :291 text), moveMenu (one button per press along the two buttons;
//   the browser route checks the real one), the browser's own Enter on a focused
//   button (a click), and recoverShorePosition and spawnZombies (recorded, not
//   run; GAME-006 and GAME-004D cover them).

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const asModule = text => import('data:text/javascript;base64,' + Buffer.from(text).toString('base64'));
const M = await asModule(fs.readFileSync(srcPath('model.js'), 'utf8'));
const I18N = await asModule(fs.readFileSync(srcPath('i18n.js'), 'utf8'));
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const pageText = fs.readFileSync(srcPath('index.html'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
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
const line = head => { const at = once(head); return {line: lineOf(at), text: gameText.slice(at, gameText.indexOf('\n', at))}; };
const piece = text => ({line: lineOf(once(text)), text});
const span = (head, tail) => { const at = once(head), end = gameText.indexOf(tail, at); if (end < 0) throw new Error('no tail'); return {line: lineOf(at), to: lineOf(end), text: gameText.slice(at, end + tail.length)}; };

const COPY = {
	tile: line('const TILE=32, W=WORLD.width, H=WORLD.height;'),
	base: line('const base={x:31*TILE,y:29*TILE}, cave=WORLD.cave,'),
	stateInit: span('const state=freshState();\nstate.player=', 'let saveFound=false,saveVersion=6;'),
	guard: span("try {\n  const saved=JSON.parse(localStorage.getItem('simm-save-v1')", '}catch{}'),
	assetsReady: line('let assetsReady=false;'),
	vars45: line('let started=false,paused=false,last=0,'),
	vars46: line('let cliffHintUntil=0,buildCursor=null,'),
	vars47: line('const pickups=[];'),
	vars48: line('let aim={x:1,y:0},charge=null,'),
	vars49: line('const particles=[],resources=[],animals=[],'),
	vars50: line('const water=inWater;'),
	mainTabs: line("const mainTabs=['bag','journal',"),
	changeTab: line('function changeTab(direction){'),
	hostiles: line("for(const[type,x,y]of[['wolf',24,22]"),
	animalHomes: line('for(const a of animals){a.homeX??=a.x;a.homeY??=a.y;}'),
	expandedDecl: line('const expandedWildlife=[];'),
	expanded: line("for(const[type,tx,ty]of[['fox',42,45]"),
	expandedPush: line('animals.push(...expandedWildlife);'),
	initialWildlife: line('const initialWildlife=animals.map('),
	wildlifeLoad: line('if(Array.isArray(state.wildlife)){animals.length=0;'),
	wildlifeOld: line('if(saveVersion<4&&Array.isArray(state.wildlife))'),
	wildlifeNew: line('if(saveFound&&saveVersion<5)animals.push('),
	save: line('function save(){try{state.wildlife='),
	start: line('function start(){if(!assetsReady)return;'),
	buttons: line("$('startButton').onclick=start;"),
	foundText: (() => { const at = once("\nif(saveFound){$('startButton').textContent=tr(") + 1; return {line: lineOf(at), text: gameText.slice(at, gameText.indexOf('\n', at))}; })(),
	closeModal: line('function closeModal(){'),
	activateMenu: line('function activateMenu(){'),
	startNewGame: fn('function startNewGame(){'),
	newgame: span("content.innerHTML=tr('<div class=\"newgame-confirm\">", "$('confirmNewGame').onclick=startNewGame;"),
	keyMods: piece('if(e.ctrlKey||e.metaKey||e.altKey)return;'),
	keyPrevent: piece("if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Escape'].includes(e.code))e.preventDefault();"),
	keyRepeat: piece('if(e.repeat)return;keys[e.code]=true;'),
	keyPaused: line("if(paused){if(workbenchKinds.includes(menuKind)&&['PageUp','PageDown']"),
	keyTitle: line("if(e.code==='Escape'){if(buildType)buildType=null;else if(started)openModal('pause');return;}"),
	padDown: piece('const down=i=>!!pad.buttons[i]&&(pad.buttons[i].pressed||pad.buttons[i].value>.25),pressed=i=>down(i)&&!padPrevious[i],released=i=>!down(i)&&padPrevious[i];'),
	padNotReady: piece('if(!assetsReady){pad.buttons.forEach((_,i)=>padPrevious[i]=down(i));return{x:0,y:0};}'),
	padClose: piece('if(pressed(1)||pressed(9))closeModal();'),
	padA: piece("if(pressed(0))inputMode='pad';if(pressed(0)&&!(menuKind==='whale'&&whaleGame?.status==='playing'))activateMenu();"),
	padTitle: piece("else if(!started){if(pressed(0))start();if(pressed(3)){if(saveFound)openModal('newgame');else startNewGame();}"),
	assetGate: span("$('startButton').disabled=true;$('newGameButton').disabled=true;\nPromise.all([groundReady,dioramaReady])", "Uus kunst ei laadunud. V\u00e4rskenda lehte.');});"),
};
// The pad lines end with the same update as the not-ready line; check the text of
// the last line of readPad (:572) is exactly that update.
const PAD_END = 'pad.buttons.forEach((_,i)=>padPrevious[i]=down(i));';
if (gameText.split('\n')[571].trim() !== PAD_END) throw new Error('game.js:572 changed');

function makeRunner() {
	const body = `
		const {freshState, migrateWorld, WORLD, inWater, hostileTypes, creatureHealth} = M;
		const tr = I.tr, localStorage = env.localStorage, document = env.document, canvas = env.canvas, $ = env.$, log = env.log;
		const groundReady = env.groundReady, dioramaReady = env.dioramaReady;
		const console = {error: (m, e) => log.push(['console_error', String(m)])};
		const notify = t => log.push(['toast', t]);
		${COPY.tile.text}
		${COPY.base.text}
		${COPY.stateInit.text}
		${COPY.guard.text}
		${COPY.assetsReady.text}
		${COPY.vars45.text}
		${COPY.vars46.text}
		${COPY.vars47.text}
		${COPY.vars48.text}
		${COPY.vars49.text}
		${COPY.vars50.text}
		${COPY.mainTabs.text}
		${COPY.changeTab.text}
		${COPY.hostiles.text}
		${COPY.animalHomes.text}
		${COPY.expandedDecl.text}
		${COPY.expanded.text}
		${COPY.expandedPush.text}
		${COPY.initialWildlife.text}
		${COPY.wildlifeLoad.text}
		${COPY.wildlifeOld.text}
		${COPY.wildlifeNew.text}
		const loaded = {save_found: saveFound, save_version: saveVersion, state: JSON.parse(JSON.stringify(state)), animals: animals.map(a => ({...a}))};
		// Stand-ins for what the title code calls and this file does not run.
		const recoverShorePosition = () => log.push(['recover_shore', state.player.x, state.player.y]);
		const spawnZombies = () => log.push(['spawn_zombies', state.time]);
		const refresh = () => {}, updateHUD = () => {}, draw = () => {}, paintTitlePortrait = () => {}, paintDioramaIcons = () => {};
		const clearNPCSpace = () => log.push(['clear_npc_space']), learnSelectedSkill = () => {};
		const recipeFilters = {craft: 'tools'}, menuSelections = {}, workbenchKinds = ['craft', 'fire', 'furnace'];
		let focusedRecipe = null, chestOpen = null, gardenOpen = null, npcOpen = null, whaleGame = null, whaleHeld = false, worldTick = 0;
		const changeRecipeFilter = d => log.push(['recipe_filter', d]);
		// Stand-in for moveMenu (:173-188), which picks the nearest button in the
		// pressed direction on screen. The two buttons of the question sit side by
		// side at 1280 x 720 (title_route.cjs checks it), so left and right step one
		// button and up and down find nothing.
		function moveMenu(dx, dy) {
			if (!menuCache.length || !dx) return;
			menuIndex = Math.max(0, Math.min(menuCache.length - 1, menuIndex + dx));
			menuCache[menuIndex].focus();
		}
		function openModal(kind) {
			if (death) return;
			charge = null; fishing = null; paused = true; keys = {};
			const modal = $('modal'), content = $('modalContent'); menuKind = kind; modal.dataset.kind = kind; content.clear();
			if (kind === 'newgame') { ${COPY.newgame.text} }
			else throw new Error('openModal stand-in knows only newgame: ' + kind);
			modal.open = true; menuCache = content.buttons(); menuIndex = 0; menuCache[0].focus();
			log.push(['modal', kind]);
		}
		${COPY.closeModal.text}
		${COPY.activateMenu.text}
		${COPY.save.text}
		${COPY.start.text}
		${COPY.startNewGame.text}
		${COPY.buttons.text}
		${COPY.foundText.text}
		${COPY.assetGate.text}
		function padFrame(pad) {
			${COPY.padDown.text}
			${COPY.padNotReady.text}
			if (paused) {
				${COPY.padClose.text}
				else {
					// Stand-in for the menu movement at :553-560: a d-pad press moves once.
					if (pressed(12)) moveMenu(0, -1); else if (pressed(13)) moveMenu(0, 1); else if (pressed(14)) moveMenu(-1, 0); else if (pressed(15)) moveMenu(1, 0);
					${COPY.padA.text}
				}
			}${COPY.padTitle.text}}
			${PAD_END}
			return {x: 0, y: 0};
		}
		function keydown(e) {
			${COPY.keyMods.text}
			${COPY.keyPrevent.text}
			${COPY.keyRepeat.text}
			${COPY.keyPaused.text}
			${COPY.keyTitle.text}
			return 'game';
		}
		return {
			loaded, padFrame, keydown,
			view: () => ({started, paused, menu_kind: menuKind, save_found: saveFound, assets_ready: assetsReady}),
			state: () => state, animals: () => animals,
		};`;
	return new Function('M', 'I', 'env', body);
}

// The title texts as src/index.html has them; the game shows tr() of each.
function pageSource(re) { const m = pageText.match(re); if (!m) throw new Error('index.html: ' + re); return m[1]; }
const PAGE = {
	start: pageSource(/id="startButton"[^>]*>([^<]*)</),
	new_game: pageSource(/id="newGameButton"[^>]*>([^<]*)<kbd>/),
	load_status: pageSource(/id="loadStatus">([^<]*)</),
	intro: pageSource(/<h2>[^<]*<\/h2><p>([^<]*)<\/p>/),
	start_disabled: /id="startButton"[^>]*disabled/.test(pageText),
	new_disabled: /id="newGameButton"[^>]*disabled/.test(pageText),
};

function fakeEnv(stored) {
	const store = new Map(stored == null ? [] : [['simm-save-v1', stored]]);
	const localStorage = {getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v))};
	const log = [], els = {};
	const document = {activeElement: null, querySelector: s => ({'.intro-card p': els.intro, '.game-shell': els.shell})[s]};
	function el(id, tag, props) {
		const e = {id, tagName: tag, textContent: '', disabled: false, onclick: null, dataset: {}, classes: new Set(), open: false, scrollTop: 0,
			classList: {add: c => e.classes.add(c), remove: c => e.classes.delete(c), contains: c => e.classes.has(c)},
			focus() { document.activeElement = e; }, close() { e.open = false; },
			click() { if (e.tagName === 'BUTTON' && e.disabled) return false; if (e.onclick) e.onclick(); return true; }};
		return els[id] = Object.assign(e, props || {});
	}
	el('startButton', 'BUTTON', {textContent: I18N.tr(PAGE.start), disabled: PAGE.start_disabled});
	el('newGameButton', 'BUTTON', {textContent: I18N.tr(PAGE.new_game), disabled: PAGE.new_disabled});
	el('pauseButton', 'BUTTON'); el('loadStatus', 'SMALL', {textContent: I18N.tr(PAGE.load_status)});
	el('intro', 'P', {textContent: I18N.tr(PAGE.intro)}); el('shell', 'DIV');
	el('startOverlay', 'DIV'); el('deathOverlay', 'DIV'); el('modal', 'DIALOG');
	// modalContent: innerHTML is read for its buttons, in order, as the browser would make them.
	const content = el('modalContent', 'DIV');
	let made = [];
	Object.defineProperty(content, 'innerHTML', {set(html) {
		made = [...html.matchAll(/<button id="([^"]+)"[^>]*>([^<]*)<\/button>/g)].map(m => el(m[1], 'BUTTON', {textContent: m[2]}));
		content.html = html;
	}});
	content.clear = () => { made = []; content.html = ''; };
	content.buttons = () => [...made];
	const canvas = el('canvas', 'CANVAS', {_pointer: null});
	let okGround, failGround, okDiorama;
	const groundReady = new Promise((ok, no) => { okGround = ok; failGround = no; });
	const dioramaReady = new Promise(ok => { okDiorama = ok; });
	const $ = id => els[id] || null;
	return {localStorage, store, log, document, canvas, $, els, groundReady, dioramaReady,
		art: {load: () => { okGround(); okDiorama(); }, fail: () => failGround(new Error('ground art'))}};
}

const clone = v => JSON.parse(JSON.stringify(v));
const asciiJson = v => JSON.stringify(v).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));

// ---------- The old builds and the saves they wrote ----------
function padObj(down) { return {buttons: Array.from({length: 17}, (_, i) => ({pressed: down.includes(i), value: down.includes(i) ? 1 : 0})), axes: [0, 0, 0, 0]}; }
const tick = () => new Promise(r => setTimeout(r, 0));
const OLD = [
	{version: 1, commit: 'bd6f048', build: '0.1'},
	{version: 2, commit: '2e40388', build: '0.2'},
	{version: 3, commit: 'bca36da', build: '0.3'},
	{version: 4, commit: '5686385', build: '0.4.3'},
	{version: 5, commit: 'ee44a96', build: '0.5'},
];
const git = args => execFileSync('git', args, {cwd: root, encoding: 'utf8', maxBuffer: 1 << 26});
for (const o of OLD) {
	const oldGame = git(['show', o.commit + ':src/game.js']);
	const saveLine = oldGame.match(/function save\(\)\{try\{(.*?)localStorage\.setItem\('simm-save-v1',JSON\.stringify\(\{version:(\d+),state\}\)\);\}catch\{\}\}/);
	if (!saveLine || +saveLine[2] !== o.version) throw new Error(o.commit + ' does not write version ' + o.version);
	o.writes = ['wildlife', 'depleted', 'stumpsRemoved'].filter(k => saveLine[1].includes('state.' + k + '='));
	o.player = oldGame.includes('state.player={x:base.x,y:base.y+64,face:1,walk:0};') && oldGame.includes('const base={x:31*TILE,y:29*TILE}');
	if (!o.player) throw new Error(o.commit + ' starts Simm elsewhere');
	o.M = await asModule(git(['show', o.commit + ':src/model.js']));
	o.fixed = {
		hostiles: (oldGame.match(/for\(const\[type,x,y\]of(\[\['wolf'.*?\]\])\)animals\.push/) || [])[1] || null,
		expanded: (oldGame.match(/for\(const\[type,tx,ty\]of(\[\['fox'.*?\]\])\)expandedWildlife\.push/) || [])[1] || null,
	};
}

// Stand-in for the animals an old build saved: the old build's own fixed animals
// (read from its game.js text, built in the same shape) and four prepared plains
// animals in place of its random rabbits and deer.
function wildlifeFor(o) {
	const list = [
		{type: 'rabbit', x: 900, y: 1150, dir: 0, timer: 1, step: 0, hp: 1, homeX: 900, homeY: 1150},
		{type: 'rabbit', x: 1180, y: 1100, dir: 0, timer: 1, step: 0, hp: 1, homeX: 1180, homeY: 1100},
		{type: 'deer', x: 1260, y: 820, dir: 0, timer: 1, step: 0, hp: 3, homeX: 1260, homeY: 820},
		{type: 'deer', x: 700, y: 1000, dir: 0, timer: 1, step: 0, hp: 3, homeX: 700, homeY: 1000},
	];
	const triples = t => JSON.parse(t.replace(/'/g, '"'));
	if (o.fixed.hostiles) for (const [type, x, y] of triples(o.fixed.hostiles)) list.push({type, x: x * 32, y: y * 32, homeX: x * 32, homeY: y * 32, hp: type === 'bear' ? 7 : 4, dir: 0, timer: 1, step: 0});
	if (o.fixed.expanded) for (const [type, tx, ty] of triples(o.fixed.expanded)) list.push({type, x: tx * 32 + 16, y: ty * 32 + 16, homeX: tx * 32 + 16, homeY: ty * 32 + 16, hp: o.M.creatureHealth ? o.M.creatureHealth(type) : 4, dir: 0, timer: 1, step: 0});
	return list;
}

// The save a build writes at the start of a new game: its freshState with Simm
// below the camp, plus the lists its save() adds.
function checkpoint(o) {
	const state = o.M.freshState();
	state.player = {x: 31 * 32, y: 29 * 32 + 64, face: 1, walk: 0};
	if (o.writes.includes('wildlife')) state.wildlife = wildlifeFor(o);
	if (o.writes.includes('depleted')) state.depleted = [];
	if (o.writes.includes('stumpsRemoved')) state.stumpsRemoved = [];
	return {version: o.version, state};
}
// The version 6 checkpoint is written by 0.6 itself: a new game started with Y
// on the title screen with no save, which runs startNewGame and save(). Its
// animal list is the Node one (the 14 random rabbits and deer are not in it).
async function checkpoint6() {
	const env = fakeEnv(null);
	const R = makeRunner()(M, I18N, env);
	env.art.load(); await tick(); await tick();
	R.padFrame(padObj([3])); R.padFrame(padObj([]));
	const raw = env.store.get('simm-save-v1');
	if (!raw || !R.view().started) throw new Error('no 0.6 save written');
	return JSON.parse(raw);
}
const BASE_SAVES = {};
for (const o of OLD) BASE_SAVES[o.version] = checkpoint(o);
BASE_SAVES[6] = await checkpoint6();

// ---------- Load cases ----------
function load(raw) {
	const env = fakeEnv(raw);
	const R = makeRunner()(M, I18N, env);
	return {R, env};
}
const loadCases = [];
function addLoad(id, raw, note) {
	const {R, env} = load(raw);
	const animalsByType = {};
	for (const a of R.loaded.animals) animalsByType[a.type] = (animalsByType[a.type] || 0) + 1;
	// The loaded state keeps the saved animal list as it was (Object.assign); to keep
	// this file small it is left out of 'state' when it equals the list in 'raw'.
	const state = clone(R.loaded.state);
	let savedList = null;
	try { savedList = JSON.parse(raw ?? 'null')?.state?.wildlife; } catch {}
	const wildlifeAsSaved = Array.isArray(state.wildlife) && JSON.stringify(state.wildlife) === JSON.stringify(savedList);
	if (wildlifeAsSaved) delete state.wildlife;
	loadCases.push({id, note, raw, save_found: R.loaded.save_found, save_version: R.loaded.save_version, state, wildlife_as_saved: wildlifeAsSaved,
		animals: R.loaded.animals.map(a => [a.type, a.x, a.y, a.hp]), animals_by_type: animalsByType, log: env.log});
}
const withState = (v, edit) => { const s = clone(BASE_SAVES[v]); edit(s.state, s); return JSON.stringify(s); };

// The load guard: what is a save and what is not.
addLoad('guard_no_save', null, 'nothing stored');
addLoad('guard_empty_string', '', 'an empty string is stored');
addLoad('guard_bad_json', '{"version":6,"state":{"inventory"', 'cut-off JSON; JSON.parse throws');
addLoad('guard_json_null', 'null', 'the JSON value null');
addLoad('guard_json_array', '[]', 'a JSON array');
addLoad('guard_no_state', '{"version":6}', 'no state');
addLoad('guard_no_inventory', withState(6, s => { delete s.inventory; }), 'state without inventory');
addLoad('guard_inventory_zero', withState(6, s => { s.inventory = 0; }), 'inventory is 0');
addLoad('guard_inventory_empty', withState(6, s => { s.inventory = {}; }), 'inventory is an empty object (accepted)');
addLoad('guard_no_player', withState(6, s => { delete s.player; }), 'state without player');
addLoad('guard_player_x_null', withState(6, s => { s.player.x = null; }), 'player.x is null');
addLoad('guard_player_x_string', withState(6, s => { s.player.x = '1000'; }), 'player.x is a string');
addLoad('guard_player_x_fraction', withState(6, s => { s.player.x = 1000.25; }), 'player.x is a fraction (accepted)');
addLoad('guard_version_missing', withState(6, (s, w) => { delete w.version; }), 'no version: read as 1');
addLoad('guard_version_zero', withState(6, (s, w) => { w.version = 0; }), 'version 0: read as 1');
addLoad('guard_version_seven', withState(6, (s, w) => { w.version = 7; }), 'a version newer than 6');

// Merges at :37-40.
addLoad('merge_inventory', withState(6, s => { s.inventory = {wood: 7, stone: 2, oldThing: 3}; }), 'a short inventory with one key 0.6 does not know');
addLoad('merge_skills', withState(6, s => { s.skills = {combat: 2, oldSkill: 1}; }), 'a short skills list with one unknown key');
addLoad('merge_lists_null', withState(6, s => { s.drops = null; s.stumpsRemoved = null; }), 'drops and stumpsRemoved null');
addLoad('merge_lists_missing', withState(6, s => { delete s.drops; delete s.stumpsRemoved; }), 'drops and stumpsRemoved missing');
addLoad('merge_following_false', withState(6, s => { s.alienFollowing = false; }), 'Nups told to wait');
addLoad('merge_following_null', withState(6, s => { s.alienFollowing = null; }), 'alienFollowing null');
addLoad('merge_following_missing', withState(6, s => { delete s.alienFollowing; }), 'alienFollowing missing');
for (const [id, value] of [['camera_missing', undefined], ['camera_minus_one', -1], ['camera_minus_five', -5], ['camera_two', 2], ['camera_five', 5], ['camera_nine', 9], ['camera_two_and_half', 2.5], ['camera_null', null]])
	addLoad('merge_' + id, withState(6, s => { if (value === undefined) delete s.camera; else s.camera = value; }), 'camera ' + String(value));
addLoad('merge_jump', withState(6, s => { s.jump = 3; }), 'a jump saved mid-air');
addLoad('merge_extra_field', withState(6, s => { s.oldFlag = true; }), 'a top-level field 0.6 does not use (kept)');

// Each old build's own new-game save.
for (const v of [1, 2, 3, 4, 5, 6]) addLoad('checkpoint_v' + v, JSON.stringify(BASE_SAVES[v]), 'the new-game save of build ' + (OLD.find(o => o.version === v)?.build || '0.6.0'));

// migrateWorld, on each version's own save with one prepared change.
const plotFire = s => { s.buildings = [...(s.buildings || []), {type: 'fire', x: 24, y: 32, fuel: 0}]; };
const cand = [[38, 35], [26, 40], [40, 40]];
for (let y = 22; y <= 45; y += 3) for (let x = 20; x <= 44; x += 3) cand.push([x, y]);
for (const v of [1, 2, 3, 4, 5, 6]) {
	addLoad(`home_occupied_v${v}`, withState(v, s => { plotFire(s); delete s.home; }), 'a fire on the default home plot (24, 32), no home record');
	addLoad(`home_occupied_level0_v${v}`, withState(v, s => { plotFire(s); s.home = {level: 0, x: 24, y: 33, order: null}; }), 'a fire on the plot, home level 0');
	addLoad(`home_occupied_level1_v${v}`, withState(v, s => { plotFire(s); s.home = {level: 1, x: 24, y: 33, order: null}; }), 'a fire on the plot, home level 1');
	addLoad(`home_free_v${v}`, withState(v, s => { s.buildings = [{type: 'fire', x: 30, y: 30, fuel: 0}]; s.home = {level: 0, x: 24, y: 33, order: null}; }), 'a fire off the plot');
	addLoad(`boat_boarded_v${v}`, withState(v, s => { s.buildings = [{type: 'boat', x: 104, y: 40}]; s.boatId = 'boat:104:40'; s.player.x = 104.5 * 32; s.player.y = 40.5 * 32; }), 'on board a boat at the old sea, x 104');
	addLoad(`boat_missing_v${v}`, withState(v, s => { s.buildings = []; s.boatId = 'boat:104:40'; s.player.x = 104.5 * 32; s.player.y = 40.5 * 32; }), 'boatId set, the boat not in buildings');
	addLoad(`boat_moored_v${v}`, withState(v, s => { s.buildings = [{type: 'boat', x: 57, y: 39}, {type: 'boat', x: 58, y: 44}, {type: 'boat', x: 163, y: 60}, {type: 'boat', x: 164, y: 61, id: 'b4'}]; s.boatId = null; }), 'four moored boats at x 57, 58, 163 and 164');
	addLoad(`cave_v${v}`, withState(v, s => { s.inCave = true; delete s.caveKind; s.crystalFound = true; s.caveDiscovered = false; delete s.rainbow; delete s.rainbowCheckedDay; }), 'in the cave, no caveKind, crystal found, cave not discovered, no rainbow fields');
	addLoad(`cave_kept_v${v}`, withState(v, s => { s.inCave = true; s.caveKind = 'volcano'; s.crystalFound = false; s.caveDiscovered = true; s.rainbow = {x: 40, y: 30, day: 3}; s.rainbowCheckedDay = 3; }), 'cave fields already set');
	addLoad(`outdoors_v${v}`, withState(v, s => { s.inCave = false; delete s.caveKind; delete s.caveDiscovered; s.crystalFound = false; }), 'outdoors, no caveKind or caveDiscovered');
}
// Every candidate plot occupied: the home ends on the last dry, flat candidate.
addLoad('home_all_candidates_v5', withState(5, s => { s.buildings = [{type: 'fire', x: 24, y: 32}, ...cand.map(([x, y]) => ({type: 'fire', x, y}))]; delete s.home; }), 'a fire on the default plot and on every candidate');
// Corrupt saves that pass the guard and then throw inside the try.
for (const v of [1, 2, 3, 4, 5]) addLoad(`corrupt_buildings_null_v${v}`, withState(v, s => { s.buildings = null; delete s.home; }), `buildings null, version ${v}: homePlotOccupied throws`);
addLoad('corrupt_buildings_null_v6', withState(6, s => { s.buildings = null; }), 'buildings null, version 6: the boat loop throws');

// The dry-and-flat test of migrateWorld (model.js:234), copied as text and run on
// stand-in terrains: all dry and flat except one wet or one raised point. On the
// 0.6 map the middle column never decides a candidate (checked: 0 of 75), so
// these stand-ins are what show that all nine points are read.
const DRY_TEST = '[-2,0,2].some(dx=>[-3,0,1].some(dy=>inWater((x+dx+.5)*32,(y+dy+.5)*32)||heightAt((x+dx+.5)*32,(y+dy+.5)*32)!==0))';
{
	const model = fs.readFileSync(srcPath('model.js'), 'utf8');
	if (model.split(DRY_TEST).length !== 2) throw new Error('the dry-and-flat test is not found once in model.js');
}
const dryTest = new Function('inWater', 'heightAt', 'x', 'y', 'return ' + DRY_TEST);
const dryCases = [];
for (const [x, y] of [[26, 40], [38, 35]]) {
	const points = [];
	for (const dx of [-2, -1, 0, 1, 2]) for (const dy of [-3, -2, -1, 0, 1]) points.push([(x + dx + .5) * 32, (y + dy + .5) * 32]);
	for (const [px, py] of points) for (const kind of ['wet', 'high']) {
		const at = (a, b) => a === px && b === py;
		const skipped = dryTest((a, b) => kind === 'wet' && at(a, b), (a, b) => (kind === 'high' && at(a, b) ? 1 : 0), x, y);
		dryCases.push({x, y, kind, point: [px, py], skipped});
	}
}

// The wildlife steps at :103-105.
addLoad('wildlife_v3_list', withState(3, s => {}), 'version 3 with its list (prepared plains animals)');
addLoad('wildlife_v4_list', withState(4, s => {}), 'version 4 with its list');
addLoad('wildlife_v3_no_list', withState(3, s => { delete s.wildlife; }), 'version 3 without a list');
addLoad('wildlife_water_and_unknown', withState(6, s => { s.wildlife = [{type: 'rabbit', x: 900, y: 1150}, {type: 'rabbit', x: 170 * 32, y: 40 * 32}, {type: 'dragon', x: 900, y: 1100}, {type: 'deer', x: null, y: 1100}]; }), 'one rabbit on land, one at sea, an unknown type, a deer with no x');

// ---------- Title cases ----------
const PAD_A = 0, PAD_B = 1, PAD_Y = 3, PAD_MENU = 9, PAD_RIGHT = 15, PAD_LEFT = 14, PAD_DOWN = 13;
async function runTitle(raw, lang, steps) {
	I18N.setLanguage(lang);
	const env = fakeEnv(raw);
	const R = makeRunner()(M, I18N, env);
	const frames = [];
	const snap = (label) => {
		const v = R.view(), s = R.state(), st = env.store.get('simm-save-v1');
		let stored = null;
		try { const p = JSON.parse(st ?? 'null'); stored = p ? {version: p.version, day: p.state?.day, x: p.state?.player?.x, y: p.state?.player?.y, wood: p.state?.inventory?.wood ?? null} : null; } catch { stored = 'unreadable'; }
		const e = env.els;
		frames.push({label, ...v, focus: env.document.activeElement?.id || null,
			start_text: e.startButton.textContent, start_disabled: e.startButton.disabled, new_text: e.newGameButton.textContent, new_disabled: e.newGameButton.disabled,
			load_status: e.loadStatus.textContent, intro: e.intro.textContent, overlay_hidden: e.startOverlay.classes.has('hidden'),
			modal_open: e.modal.open, modal_buttons: e.modal.open ? env.$('modalContent').buttons().map(b => [b.id, b.textContent]) : [],
			day: s.day, x: s.player.x, y: s.player.y, wood: s.inventory.wood, time: s.time,
			stored, log: env.log.splice(0)});
	};
	snap('page loaded');
	for (const st of steps) {
		if (st[0] === 'art') { env.art[st[1]](); await tick(); await tick(); }
		else if (st[0] === 'pad') R.padFrame(padObj(st[1]));
		else if (st[0] === 'key') {
			if (st[2]) env.$(st[2]).focus();
			const e = {code: st[1], repeat: false, ctrlKey: false, metaKey: false, altKey: false, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }};
			R.keydown(e);
			// The browser's own action for Enter on a focused button: a click.
			if (st[1] === 'Enter' && !e.defaultPrevented && env.document.activeElement?.tagName === 'BUTTON') env.document.activeElement.click();
		}
		else if (st[0] === 'click') env.$(st[1]).click();
		else throw new Error('step ' + st[0]);
		snap(st.join(' '));
	}
	I18N.setLanguage('et');
	return frames;
}
const press = b => [['pad', [b]], ['pad', []]];
const v6Save = JSON.stringify(BASE_SAVES[6]);
// A save from a later day has the meteor down already (game.js:509 lands it at
// once on day 2 or later), so these prepared saves say so.
const nightSave = withState(6, s => { s.time = 320; s.day = 2; s.meteorArrived = true; });
const woodSave = withState(6, s => { s.inventory.wood = 9; s.day = 4; s.player.x = 1200; s.meteorArrived = true; });
const TITLE = [
	{id: 'no_save_pad_a', raw: null, steps: [['art', 'load'], ...press(PAD_A)]},
	{id: 'no_save_held_a_through_loading', raw: null, steps: [['pad', [PAD_A]], ['art', 'load'], ['pad', [PAD_A]], ['pad', []], ...press(PAD_A)]},
	{id: 'no_save_pad_y', raw: null, steps: [['art', 'load'], ...press(PAD_Y)]},
	{id: 'before_art', raw: woodSave, steps: [...press(PAD_A), ...press(PAD_Y), ['key', 'Enter', 'canvas'], ['click', 'startButton'], ['click', 'newGameButton']]},
	{id: 'art_failed', raw: woodSave, steps: [['art', 'fail'], ...press(PAD_A), ...press(PAD_Y), ['key', 'Enter', 'canvas']]},
	{id: 'save_pad_a', raw: woodSave, steps: [['art', 'load'], ...press(PAD_A)]},
	{id: 'save_pad_y_keep', raw: woodSave, steps: [['art', 'load'], ...press(PAD_Y), ...press(PAD_A)]},
	{id: 'save_pad_y_b_menu', raw: woodSave, steps: [['art', 'load'], ...press(PAD_Y), ...press(PAD_B), ...press(PAD_Y), ...press(PAD_MENU)]},
	{id: 'save_pad_y_replace', raw: woodSave, steps: [['art', 'load'], ...press(PAD_Y), ...press(PAD_RIGHT), ...press(PAD_A)]},
	{id: 'save_pad_y_left_keep', raw: woodSave, steps: [['art', 'load'], ...press(PAD_Y), ...press(PAD_RIGHT), ...press(PAD_LEFT), ...press(PAD_DOWN), ...press(PAD_A)]},
	{id: 'night_save_pad_a', raw: nightSave, steps: [['art', 'load'], ...press(PAD_A)]},
	{id: 'keys_no_save', raw: null, steps: [['art', 'load'], ['key', 'Escape', 'canvas'], ['key', 'KeyY', 'canvas'], ['key', 'Enter', 'canvas']]},
	{id: 'keys_save_buttons', raw: woodSave, steps: [['art', 'load'], ['key', 'Enter', 'newGameButton'], ['key', 'ArrowRight'], ['key', 'ArrowLeft'], ['key', 'ArrowDown'], ['key', 'Enter'], ['key', 'Enter', 'newGameButton'], ['key', 'Escape'], ['key', 'Enter', 'newGameButton'], ['key', 'ArrowRight'], ['key', 'Enter']]},
	{id: 'keys_save_start_button', raw: woodSave, steps: [['art', 'load'], ['key', 'Enter', 'startButton']]},
	{id: 'clicks_save', raw: woodSave, steps: [['art', 'load'], ['click', 'newGameButton'], ['click', 'cancelNewGame'], ['click', 'newGameButton'], ['click', 'confirmNewGame']]},
	{id: 'clicks_no_save', raw: null, steps: [['art', 'load'], ['click', 'newGameButton']]},
	{id: 'v5_save_pad_a', raw: withState(5, s => { plotFire(s); delete s.home; s.buildings.push({type: 'boat', x: 104, y: 40}); s.boatId = 'boat:104:40'; s.player.x = 104.5 * 32; s.player.y = 40.5 * 32; }), steps: [['art', 'load'], ...press(PAD_A)]},
];
const titleCases = [];
for (const lang of ['et', 'en']) for (const c of TITLE) titleCases.push({id: c.id, lang, raw: c.raw, steps: c.steps, frames: await runTitle(c.raw, lang, c.steps)});

// Texts as tr() gives them in each language.
const texts = {};
for (const lang of ['et', 'en']) {
	I18N.setLanguage(lang);
	texts[lang] = Object.fromEntries(Object.entries({
		start: PAGE.start, new_game: PAGE.new_game, load_status: PAGE.load_status, intro: PAGE.intro,
		continue: 'J\u00e4tka seiklust \u2192', intro_found: 'Sinu mets, varud ja ehitised on alles. Versioon 0.6.0 ootab uut seiklust.',
		ready: 'WASD + hiir v\u00f5i Xboxi pult \u00b7 A alustab \u00b7 Y uus m\u00e4ng', art_failed: 'Uus kunst ei laadunud. V\u00e4rskenda lehte.',
		welcome_back: 'Tere tagasi, Simm!', welcome_new: 'Karjon teab, kus koobas peitub. A / E suhtleb v\u00f5i h\u00fcppab. View / I avab men\u00fc\u00fc.',
		new_adventure: 'Uus seiklus algab. Tere tulemast Rohelaande, Simm!',
		newgame_eyebrow: 'UUS ALGUS', newgame_title: 'Alustame uut seiklust?',
	}).map(([k, v]) => [k, I18N.tr(v)]));
}
I18N.setLanguage('et');

const fresh = M.freshState();
const out = {
	about: 'GAME-007 first slice: browser 0.6 save loading, migrateWorld, the animal version steps and the title screen, run in Node 22 from the 0.6 code and from the builds that wrote save versions 1 to 5. See the header of browser_saves.mjs for what is real and what is a stand-in.',
	sources: {game_js_sha256: sha('game.js'), model_js_sha256: sha('model.js'), i18n_js_sha256: sha('i18n.js'), index_html_sha256: sha('index.html')},
	copied: Object.fromEntries(Object.entries(COPY).map(([k, v]) => [k, v.to && v.to !== v.line ? `game.js:${v.line}-${v.to}` : `game.js:${v.line}`])),
	old_builds: OLD.map(o => ({version: o.version, commit: o.commit, build: o.build, save_writes: o.writes, fixed_animals: {hostiles: !!o.fixed.hostiles, expanded: !!o.fixed.expanded}})),
	base_saves: BASE_SAVES,
	fresh_state: fresh,
	start_player: {x: 31 * 32, y: 29 * 32 + 64, face: 1, walk: 0},
	world: {sea_x: M.WORLD.seaX},
	hostile_types: M.hostileTypes,
	creature_health: Object.fromEntries(['wolf', 'bear', 'skeleton', 'fox', 'snowHare', 'arcticFox', 'polarBear', 'ibex', 'troll', 'jaguar', 'rabbit', 'deer'].map(t => [t, M.creatureHealth(t)])),
	home_candidates: cand,
	dry_test: {source: 'model.js:234', cases: dryCases},
	page: PAGE,
	texts,
	load_cases: loadCases,
	title_cases: titleCases,
};
// The output does not depend on the time or the machine: running this file twice
// gives the same bytes (the README records the check).
const text = asciiJson(out) + '\n';
fs.writeFileSync(path.join(here, 'browser_saves.json'), text);
console.log(`browser_saves.json: ${loadCases.length} load cases, ${titleCases.length} title cases, ${text.length} bytes, sha256 ${crypto.createHash('sha256').update(text).digest('hex')}`);
