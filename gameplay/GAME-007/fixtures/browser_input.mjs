// GAME-007 fourth slice: the input left after G7-24 (the pointer on the canvas
// and on menu buttons, key up, blur, a hidden page and pagehide, Alt and Meta,
// the camera turn's own rule, and the keys and pad in the chest menu and the
// whale game), from the browser 0.6 code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22 from anywhere
// inside the repository:
//   node gameplay/GAME-007/fixtures/browser_input.mjs
// Output: browser_input.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported: src/i18n.js (tr, setLanguage) and src/model.js (heightAt,
//   rotateVector). Each heightAt call is listed with its point and height, so a
//   module can be run on the same heights.
// - Real, copied at run time out of src/game.js as exact text (each found exactly
//   once; the line ranges are in `copied`): everything browser_options.mjs copies
//   (the second slice's runner, unchanged in what it runs), and isOutside (:56),
//   rotateCamera (:60, renamed rotateCameraReal and run when a case asks), the
//   menu buttons' pointermove (:162), the keyup, blur, visibilitychange and
//   pagehide listeners (:534-535), pointerWorld (:536) and the canvas
//   pointermove, pointerdown, pointerup and pointercancel listeners (:539-540).
// - Stand-ins, named in the output: the same as browser_options.mjs (the DOM,
//   openModal, closeModal's callees, activateMenu and the game actions recorded
//   by name), plus place() (recorded with its point), the canvas rectangle
//   (given per case), the pointer capture (recorded) and cam (set per case, as
//   draw() would set it from the player).

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const i18nText = fs.readFileSync(srcPath('i18n.js'), 'utf8');
const pageText = fs.readFileSync(srcPath('index.html'), 'utf8');
const modelText = fs.readFileSync(srcPath('model.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
let importCount = 0;
const asModule = text => import('data:text/javascript;base64,' + Buffer.from(text + '\n// ' + (importCount++)).toString('base64'));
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
	zoomInit: line("let cameraZoom=.85;try{const z=Number(localStorage.getItem('simm-zoom'));"),
	setZoom: line('function setZoom(value){'),
	changeLanguage: line('function changeLanguage(value){'),
	assetsReady: line('let assetsReady=false;'),
	vars45: line('let started=false,paused=false,last=0,'),
	vars46: line('let cliffHintUntil=0,buildCursor=null,'),
	vars48: line('let aim={x:1,y:0},charge=null,'),
	mainTabs: line("const mainTabs=['bag','journal',"),
	changeTab: line('function changeTab(direction){'),
	audio: line("$('audioButton').onclick=async()=>{"),
	volume: line("$('volume').oninput=()=>setVolume("),
	fullscreen: line("$('fullscreenButton').onclick=async()=>{"),
	closeModal: line('function closeModal(){'),
	moveMenu: fn('function moveMenu(dx,dy){'),
	eyebrow: span("$('modalEyebrow').textContent={language:tr('Keele valik')", '[kind];'),
	title: span("$('modalTitle').textContent={language:tr('Vali m\u00e4ngu keel')", '[kind];'),
	language: span("content.innerHTML=tr('<p class=\"build-note\">Tekstid ja subtiitrid", "b.onclick=()=>changeLanguage(b.dataset.language);});"),
	pause: span("content.innerHTML=tr('<div class=\"pause-grid\"><button id=\"resumeGame\"", "$('pauseLanguage').onclick=()=>openModal('language');"),
	help: line('content.innerHTML=`<div class="help-copy">'),
	hint: span("document.querySelector('.modal-hint').textContent=workbenchKinds.includes(kind)", "tr('Vasak kang / ristnupud: vali \u00b7 A: kinnita \u00b7 B: tagasi');"),
	padReadAt: line('let padReadAt=performance.now();'),
	readPad: fn('function readPad(){'),
	keydown: span("  if(e.ctrlKey||e.metaKey||e.altKey)return;", "case'KeyQ':rotateBuild();break;}"),
	wheel: line("canvas.addEventListener('wheel',e=>{"),
	hudZoom: line("$('zoomOut').onclick=()=>setZoom(cameraZoom-.1);"),
	resize: span(' const r=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1,zoom=(r.height>=1400?3:2)*cameraZoom;', 'viewport.zoom=zoom;viewport.dpr=dpr;'),
	isOutside: line('function isOutside(){'),
	rotateCamera: line('function rotateCamera(d){'),
	menuPointer: line("  for(const button of menuCache){button.addEventListener('pointermove',"),
	keyup: line("window.addEventListener('keyup',e=>{"),
	blur: line("window.addEventListener('blur',()=>{"),
	pointerWorld: line('function pointerWorld(e){'),
	pointermove: line("canvas.addEventListener('pointermove',e=>{"),
	pointerdown: line("canvas.addEventListener('pointerdown',e=>{"),
};
if (COPY.keydown.line !== 526 || COPY.keydown.to !== 532) throw new Error('keydown body moved: ' + COPY.keydown.line + '-' + COPY.keydown.to);

// ---------- Stand-in DOM ----------
function fakeEl(id, tag, log, els) {
	const e = {id, tagName: tag, textContent: '', disabled: false, onclick: null, oninput: null, dataset: {}, attrs: {}, value: '', open: false, html: '', _scroll: 0, kids: [],
		classList: {set: new Set(), add(c) { this.set.add(c); }, remove(c) { this.set.delete(c); }, contains(c) { return this.set.has(c); }, toggle(c, on) { on ? this.set.add(c) : this.set.delete(c); }},
		setAttribute(k, v) { e.attrs[k] = String(v); }, getAttribute(k) { return k in e.attrs ? e.attrs[k] : null; },
		focus() { log.push(['focus', e.id]); }, close() { e.open = false; }, append(x) { e.kids.push(x); },
		querySelectorAll() { return e.buttons(); }};
	Object.defineProperty(e, 'scrollTop', {get() { return e._scroll; }, set(v) { e._scroll = v; log.push(['scroll', e.id, v]); }});
	// innerHTML: buttons are read out in order, with their id or data-language and their text.
	let made = [];
	Object.defineProperty(e, 'innerHTML', {get() { return e.html; }, set(html) {
		e.html = html;
		made = [...html.matchAll(/<button(?: id="([^"]+)")?(?: class="[^"]*")?(?: data-language="([^"]+)")?[^>]*>([^<]*)<\/button>/g)].map(m => {
			const b = fakeEl(m[1] || '', 'BUTTON', log, els); b.textContent = m[3]; if (m[2]) b.dataset.language = m[2]; if (m[1] && els) els[m[1]] = b; return b;
		});
	}});
	e.buttons = () => [...made, ...e.kids.flatMap(k => k.buttons ? k.buttons() : [])];
	return e;
}
function makeEnv(opts = {}) {
	const log = [], els = {};
	const store = new Map(Object.entries(opts.stored || {}));
	const localStorage = opts.storageThrows
		? {getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); }}
		: {getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => { store.set(k, String(v)); log.push(['store', k, String(v)]); }};
	for (const [id, tag] of [['zoomValue', 'SPAN'], ['zoomOut', 'BUTTON'], ['zoomIn', 'BUTTON'], ['audioButton', 'BUTTON'], ['volume', 'INPUT'], ['fullscreenButton', 'BUTTON'],
		['toast', 'DIV'], ['controllerStatus', 'SPAN'], ['modal', 'DIALOG'], ['modalContent', 'DIV'], ['modalDetail', 'DIV'], ['recipeDetail', 'DIV'], ['modalEyebrow', 'P'], ['modalTitle', 'H2'],
		['startButton', 'BUTTON'], ['loadStatus', 'SMALL'], ['intro', 'P'], ['hint', 'DIV']]) els[id] = fakeEl(id, tag, log, els);
	els.audioButton.attrs['aria-pressed'] = opts.audioPressed || 'false';
	els.volume.value = '80';
	const document = {activeElement: opts.activeElement || null, fullscreenElement: opts.fullscreenElement || null,
		querySelector: s => ({'.intro-card p': els.intro, '.modal-hint': els.hint})[s] || null, hidden: false, handlers: {}, addEventListener(k, f) { this.handlers[k] = f; },
		createElement: tag => fakeEl('', tag.toUpperCase(), log, els),
		exitFullscreen: async () => { log.push(['exit_fullscreen']); if (opts.fullscreenFails) throw new Error('no'); },
		documentElement: {requestFullscreen: async () => { log.push(['request_fullscreen']); if (opts.fullscreenFails) throw new Error('no'); }}};
	const rect = opts.rect || {left: 0, top: 0, width: 1280, height: 720};
	const canvas = {_pointer: 'p', width: 0, height: 0, dataset: {}, handlers: {}, getBoundingClientRect: () => ({...rect}),
		setPointerCapture(id) { log.push(['capture', id]); },
		addEventListener(k, f) { this.handlers[k] = f; }, focus() { log.push(['focus', 'canvas']); }};
	return {log, els, store, localStorage, document, canvas, $: id => els[id] || null,
		window: {devicePixelRatio: 1, handlers: {}, addEventListener(k, f) { this.handlers[k] = f; }}, heights: [], state: opts.state, navigator: {getGamepads: () => opts.pads ? opts.pads() : []},
		performance: {now: () => opts.now ? opts.now() : 0}};
}

// ---------- The runner ----------
function makeRunner() {
	const body = `
		const {tr, getLanguage, setLanguage} = I;
		const realHeightAt = M.heightAt, rotateVector = M.rotateVector;
		// heightAt is model.js's own; each call is listed with its point.
		const heightAt = (x, y) => { const h = realHeightAt(x, y); env.heights.push([x, y, h]); return h; };
		const {localStorage, document, canvas, $, log, window, navigator, performance} = env;
		const call = name => (...a) => { log.push([name, ...a]); };
		const state = env.state || {level: 1, camera: 0, player: {x: 992, y: 992, face: 1}, inCave: false, interior: null};
		${COPY.zoomInit.text}
		${COPY.assetsReady.text}
		${COPY.vars45.text}
		${COPY.vars46.text}
		${COPY.vars48.text}
		${COPY.mainTabs.text}
		const menuSelections = {}; let chestOpen = null, gardenOpen = null, npcOpen = null, whaleGame = null, whaleHeld = false;
		let saveFound = !!env.saveFound, questTrackerCache = 'cached';
		const viewport = {width: 0, height: 0, zoom: 0, dpr: 1};
		const workbenchKinds = ['craft', 'build', 'fire', 'furnace'];
		const tools = [{id: 'axe'}, {id: 'bow'}];
		${COPY.isOutside.text}
		function resize() { ${COPY.resize.text} log.push(['resize', viewport.width, viewport.height, viewport.zoom]); }
		${COPY.setZoom.text}
		// Stand-ins: game actions are recorded by name.
		const refresh = call('refresh'), updateHUD = call('updateHUD'), draw = call('draw'), save = call('save');
		const applyStaticLanguage = call('applyStaticLanguage');
		const interact = call('interact'), openMain = call('openMain'), eat = call('eat'), alienCommand = call('alienCommand'), jump = call('jump'), place = call('place');
		// rotateCamera is recorded by name, as in the second slice, and run as 0.6's own copy when a case asks.
		${COPY.rotateCamera.text.replace('function rotateCamera(', 'function rotateCameraReal(')}
		const rotateCamera = d => { log.push(['rotateCamera', d]); if (env.realCamera) rotateCameraReal(d); };
		const rotateBuild = call('rotateBuild'), selectTool = call('selectTool'), beginAction = call('beginAction'), endAction = call('endAction'), cycleTool = call('cycleTool');
		const changeRecipeFilter = call('changeRecipeFilter'), transferFocusedStack = call('transferFocusedStack'), moveBuildCursor = call('moveBuildCursor'), ensureBuildCursor = call('ensureBuildCursor');
		const activateMenu = call('activateMenu'), startNewGame = call('startNewGame'), notify = t => log.push(['toast', t]);
		const toggleAudio = env.toggleAudio || (async () => true), setVolume = v => log.push(['setVolume', v]);
		function start() { log.push(['start']); started = true; }
		function focusMenu(i, scroll) { if (env.logFocus) log.push(['focusMenu', i, scroll]); menuIndex = Math.max(0, Math.min(menuCache.length - 1, i)); }
		// Stand-in for openModal: what :284-285 do to the flags, and the kind.
		function openModal(kind) {
			if (death) return;
			charge = null; fishing = null; paused = true; keys = {};
			menuKind = kind; menuDirection = null; menuRepeatAt = 0; menuCache = env.menuButtons ? env.menuButtons(kind) : []; menuIndex = 0;
			log.push(['openModal', kind]);
		}
		${COPY.changeTab.text}
		${COPY.closeModal.text}
		${COPY.changeLanguage.text}
		${COPY.moveMenu.text}
		const realMoveMenu = moveMenu;
		// Moves are recorded, then run on the stand-in buttons (with positions where a case gives them).
		moveMenu = (dx, dy) => { log.push(['moveMenu', dx, dy]); realMoveMenu(dx, dy); };
		${COPY.padReadAt.text}
		${COPY.readPad.text}
		function keydown(e) {
			${COPY.keydown.text}
		}
		${COPY.keyup.text}
		${COPY.blur.text}
		${COPY.pointerWorld.text}
		${COPY.pointermove.text}
		${COPY.pointerdown.text}
		function cacheMenuOn(buttons) { menuCache = buttons;
			${COPY.menuPointer.text}
		}
		${COPY.wheel.text}
		${COPY.hudZoom.text}
		${COPY.audio.text}
		${COPY.volume.text}
		${COPY.fullscreen.text}
		function modal(kind, content) {
			${COPY.eyebrow.text}
			${COPY.title.text}
			if (kind === 'language') { ${COPY.language.text} }
			else if (kind === 'pause') { ${COPY.pause.text} }
			else if (kind === 'help') { ${COPY.help.text} }
			${COPY.hint.text}
		}
		return {
			readPad, keydown, changeLanguage, setZoom, modal, realMoveMenu, pointerWorld, rotateCameraReal, cacheMenuOn, state,
			keyup: e => window.handlers.keyup(e), blur: () => window.handlers.blur(), pagehide: () => window.handlers.pagehide(),
			visibility: hidden => { document.hidden = hidden; document.handlers.visibilitychange(); },
			pointer: (kind, e) => canvas.handlers[kind](e), pointerAt: () => canvas._pointer,
			wheel: e => canvas.handlers.wheel(e),
			set(flags) { for (const [k, v] of Object.entries(flags)) eval(k + ' = v'); },
			get: () => ({started, paused, death: death ? 1 : 0, buildType, menuKind, menuIndex, cameraZoom, padReadAt, inputMode, whaleHeld, aimX: aim.x, aim: {...aim}, charge, last, cam: {...cam}, face: state.player.face, camera: state.camera, viewport: {...viewport}, keys: {...keys}, questTrackerCache, targetLock}),
		};`;
	// set() needs eval in the function's own scope; the body is wrapped so eval sees the lets.
	return new Function('I', 'M', 'env', body);
}

function withF64(obj) {
	const f64 = {};
	const walk = v => { if (typeof v === 'number') { if (!Number.isInteger(v) && Number.isFinite(v)) { const b = Buffer.alloc(8); b.writeDoubleLE(v); f64[String(v)] = b.toString('hex'); } } else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
	walk(obj);
	return {...obj, f64};
}
const clone = v => JSON.parse(JSON.stringify(v));
const asciiJson = v => JSON.stringify(v).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));

globalThis.localStorage = {getItem: () => null, setItem() {}};
const I18N = await asModule(i18nText);
const M = await asModule(modelText);
const inLang = (lang, f) => { I18N.setLanguage(lang); try { return f(); } finally { I18N.setLanguage('en'); } };
const runner = makeRunner();
const page = (opts = {}) => { const env = makeEnv(opts); const R = runner(I18N, M, env); return {env, R}; };
const keyEvent = (code, mods = {}) => ({code, repeat: !!mods.repeat, ctrlKey: !!mods.ctrlKey, metaKey: !!mods.metaKey, altKey: !!mods.altKey, prevented: false, preventDefault() { this.prevented = true; }});
const calls = (env, drop = ['store', 'resize', 'focus', 'scroll']) => clone(env.log.filter(l => !drop.includes(l[0])));

const out = {
	about: 'GAME-007 fourth slice golden file: the pointer, key up, blur and a hidden page, Alt and Meta, the camera turn, and the keys and pad in the chest menu and the whale game, from 0.6 code copied out of src/game.js with src/i18n.js and src/model.js imported. See the head of browser_input.mjs for what is real and what is a stand-in.',
	sources: Object.fromEntries(['game.js', 'i18n.js', 'model.js', 'index.html'].map(f => ['src/' + f, sha(f)])),
	copied: Object.fromEntries(Object.entries(COPY).map(([k, v]) => [k, [v.line, v.to]])),
	node: process.version,
};

// ---------- The states: G7-24's nine, and three it does not have ----------
const STATES = {
	title: {},
	playing: {started: true},
	pause: {started: true, paused: true, menuKind: 'pause'},
	help: {started: true, paused: true, menuKind: 'help'},
	bag: {started: true, paused: true, menuKind: 'bag'},
	craft: {started: true, paused: true, menuKind: 'craft'},
	building: {started: true, buildType: 'lamp'},
	dead: {started: true, death: {t: 0}},
	not_ready: {assetsReady: false},
	chest: {started: true, paused: true, menuKind: 'chest'},
	whale_ready: {started: true, paused: true, menuKind: 'whale', whaleGame: {status: 'ready'}},
	whale_playing: {started: true, paused: true, menuKind: 'whale', whaleGame: {status: 'playing'}},
};
const NEW_STATES = ['chest', 'whale_ready', 'whale_playing'];
const CODES = ['Equal', 'NumpadAdd', 'Minus', 'NumpadSubtract', 'Escape', 'Enter', 'Space', 'ArrowRight', 'ArrowDown', 'KeyS', 'KeyW', 'KeyA', 'KeyD', 'KeyE', 'KeyI', 'KeyB', 'KeyC', 'KeyK', 'KeyJ', 'KeyR', 'KeyT', 'KeyZ', 'KeyV', 'KeyF', 'KeyQ', 'Digit1', 'Digit6', 'Digit7', 'BracketLeft', 'BracketRight', 'Tab', 'PageUp', 'PageDown'];
out.states = STATES;
out.codes = CODES;

// Alt and Meta: every code in every state.
out.modifier_cases = [];
for (const [sname, flags] of Object.entries(STATES)) for (const code of CODES) for (const mod of ['altKey', 'metaKey']) {
	const {env, R} = page({activeElement: {tagName: 'CANVAS'}});
	R.set({assetsReady: true, ...flags});
	env.log.length = 0;
	const e = keyEvent(code, {[mod]: true});
	R.keydown(e);
	const g = R.get();
	out.modifier_cases.push({state: sname, code, mod, calls: calls(env), prevented: e.prevented, key_held: !!g.keys[code], paused: g.paused, menu: g.menuKind, started: g.started});
}

// The keys in the chest menu and the whale game, in G7-24's format, plus the whale's hold.
out.menu_key_cases = [];
for (const sname of NEW_STATES) for (const code of CODES) for (const mod of [null, 'repeat']) {
	const {env, R} = page({activeElement: {tagName: 'CANVAS'}});
	R.set({assetsReady: true, ...STATES[sname]});
	env.log.length = 0;
	const e = keyEvent(code, {repeat: mod === 'repeat'});
	R.keydown(e);
	const g = R.get();
	out.menu_key_cases.push({state: sname, code, mod, calls: calls(env), zoom: g.cameraZoom, paused: g.paused, menu: g.menuKind, started: g.started, build: g.buildType, prevented: e.prevented, key_held: !!g.keys[code], whale_held: g.whaleHeld});
}

// The pad in the same three states.
function padObj(down, axes = [0, 0, 0, 0]) { return {connected: true, buttons: Array.from({length: 17}, (_, i) => ({pressed: down.includes(i), value: down.includes(i) ? 1 : 0})), axes}; }
const PRESSES = [[[0]], [[1]], [[2]], [[3]], [[4]], [[5]], [[6]], [[7]], [[8]], [[9]], [[10]], [[12]], [[13]], [[14]], [[15]], [[11], [0, 0, 0, -1]], [[11], [0, 0, 0, 0.2]], [[], [0, 0, 0, -1]], [[], [0, 0.6, 0, 0]], [[], [0.5, 0, 0, 0]], [[11, 12]], [[]]];
out.menu_pad_cases = [];
for (const sname of NEW_STATES) for (const [down, axes] of PRESSES) for (const spaceHeld of [false, true]) {
	if (spaceHeld && down.length) continue;
	const pad = padObj(down, axes || [0, 0, 0, 0]);
	const {env, R} = page({pads: () => [pad], now: () => 1000});
	R.set({assetsReady: true, padReadAt: 980, ...STATES[sname]});
	if (spaceHeld) R.set({keys: {Space: true}});
	env.log.length = 0;
	const ret = R.readPad();
	const g = R.get();
	out.menu_pad_cases.push({state: sname, down, axes: axes || [0, 0, 0, 0], space_held: spaceHeld, calls: calls(env, ['store', 'resize', 'focus']), zoom: g.cameraZoom, paused: g.paused, menu: g.menuKind, started: g.started, build: g.buildType, input_mode: g.inputMode, whale_held: g.whaleHeld, ret});
}
// RT let go during the whale game: whaleHeld follows the button on every read.
{
	let down = [7];
	const {env, R} = page({pads: () => [padObj(down)], now: () => 1000});
	R.set({assetsReady: true, padReadAt: 980, ...STATES.whale_playing});
	const reads = [];
	for (const d of [[7], [7], [], [7], []]) { down = d; env.log.length = 0; R.readPad(); reads.push({down: d, whale_held: R.get().whaleHeld, calls: calls(env, ['store', 'resize', 'focus'])}); }
	out.whale_rt_reads = reads;
}

// ---------- Key up, blur, a hidden page, pagehide ----------
out.keyup_cases = [];
for (const code of ['Space', 'KeyW', 'KeyQ', 'Escape']) for (const sname of ['playing', 'whale_playing', 'title']) {
	const {env, R} = page({});
	R.set({assetsReady: true, ...STATES[sname], keys: {Space: true, KeyW: true}, whaleHeld: true, charge: {time: 0.3}});
	env.log.length = 0;
	R.keyup({code});
	const g = R.get();
	out.keyup_cases.push({state: sname, code, calls: calls(env), keys: g.keys, whale_held: g.whaleHeld, charge: g.charge});
}
out.focus_cases = [];
for (const kind of ['blur', 'hidden', 'shown', 'pagehide']) for (const sname of ['playing', 'pause', 'title']) {
	const {env, R} = page({});
	R.set({assetsReady: true, ...STATES[sname], keys: {Space: true, KeyD: true}, charge: {time: 0.3}, last: 1234.5});
	env.log.length = 0;
	if (kind === 'blur') R.blur(); else if (kind === 'pagehide') R.pagehide(); else R.visibility(kind === 'hidden');
	const g = R.get();
	out.focus_cases.push({state: sname, kind, calls: calls(env), keys: g.keys, charge: g.charge, last: g.last, paused: g.paused});
}

// ---------- The camera turn ----------
out.camera_cases = [];
// 1.5: a save keeps a fractional camera (G7-02).
for (const lang of ['et', 'en']) for (const place of ['outside', 'cave', 'interior']) for (const camera of [0, 1, 2, 3, 1.5]) for (const d of [-1, 1]) inLang(lang, () => {
	const state = {level: 1, camera, player: {x: 992, y: 992, face: 1}, inCave: place === 'cave', interior: place === 'interior' ? {id: 'home'} : null};
	const {env, R} = page({state});
	env.realCamera = true;
	env.log.length = 0;
	R.rotateCameraReal(d);
	out.camera_cases.push({lang, place, camera, d, camera_after: state.camera, calls: calls(env), pointer_cleared: R.pointerAt() === null});
});

// ---------- The pointer ----------
// Places: the camp, three hills, the snow peak, the volcano and the desert; then a cave and a room.
const PLACES = [['camp', 992, 992], ['hill_23_28', 752, 912], ['hill_39_36', 1264, 1168], ['snow_peak', 3024, 336], ['volcano', 4240, 3472], ['desert', 3536, 2064], ['shore', 5200, 1600]];
const CLIENTS = [[640, 360], [0, 0], [1279, 719], [101.25, 333.5], [900.75, 120.125], [320, 600], [1100, 400], [17, 700]];
const VIEWS = [{zoom: 0.85, rect: {left: 0, top: 0, width: 1280, height: 720}}, {zoom: 1.37, rect: {left: 7.5, top: 3, width: 1100.8, height: 619.2}}];
const camFor = (x, y, camera, vw, vh) => { const v = M.rotateVector(x, y, camera); return {x: Math.round(v.x - vw / 2), y: Math.round(v.y - vh / 2 + 20)}; };
out.pointer_world_cases = [];
for (const [name, px, py] of PLACES) for (const camera of [0, 1, 2, 3]) for (const view of VIEWS) for (const [cx, cy] of CLIENTS) {
	const state = {level: 1, camera, player: {x: px, y: py, face: 1}, inCave: false, interior: null};
	const {env, R} = page({state, rect: view.rect});
	R.set({cameraZoom: view.zoom}); R.setZoom(view.zoom);
	const vp = R.get().viewport, cam = camFor(px, py, camera, vp.width, vp.height);
	R.set({cam});
	env.heights.length = 0;
	const pos = R.pointerWorld({clientX: cx, clientY: cy});
	out.pointer_world_cases.push({place: name, camera, outside: true, client: [cx, cy], rect: view.rect, zoom: view.zoom, viewport: [vp.width, vp.height], cam: [cam.x, cam.y], heights: clone(env.heights), pos: [pos.x, pos.y]});
}
for (const where of ['cave', 'interior']) for (const camera of [0, 1, 2, 3]) for (const [cx, cy] of CLIENTS.slice(0, 4)) {
	const state = {level: 1, camera, player: {x: 192, y: 240, face: 1}, inCave: where === 'cave', interior: where === 'interior' ? {id: 'home'} : null};
	const view = VIEWS[0];
	const {env, R} = page({state, rect: view.rect});
	R.setZoom(view.zoom);
	const vp = R.get().viewport, cam = {x: Math.round(192 - vp.width / 2), y: Math.round(240 - vp.height / 2 + 20)};
	R.set({cam});
	env.heights.length = 0;
	const pos = R.pointerWorld({clientX: cx, clientY: cy});
	out.pointer_world_cases.push({place: where, camera, outside: false, client: [cx, cy], rect: view.rect, zoom: view.zoom, viewport: [vp.width, vp.height], cam: [cam.x, cam.y], heights: clone(env.heights), pos: [pos.x, pos.y]});
}

// pointermove: the aim, the face, the pointer and the input mode; no movement does nothing.
// model.js's rotateVector itself, for whole and part turns, either sign.
out.rotate_cases = [];
for (const q of [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 8, 1.5, -0.5, 2.25, 3.75]) for (const [x, y] of [[3, -7], [0.5, 2.25], [-1216.75, 333.125]]) {
	const v = M.rotateVector(x, y, q);
	out.rotate_cases.push({x, y, quarter: q, out: [v.x, v.y]});
}

out.pointer_move_cases = [];
const MOVES = [[1, 0], [0, -1], [0, 0], [3, 2]];
// [640, 320] is Simm's own point in this room. [664, 520], [670, 520] and
// [672, 520] aim 0.119, 0.148 and 0.158 to the right: either side of the 0.15
// that turns Simm.
for (const [cx, cy] of [...CLIENTS, [640, 320], [664, 520], [670, 520], [672, 520]]) for (const face of [1, -1]) for (const [mx, my] of MOVES) {
	if ((mx || my) && face === -1 && cx === 0) continue;
	// A room at zoom 1: 640 x 360 view, so a client pixel is half a world pixel.
	const state = {level: 1, camera: 0, player: {x: 192, y: 240, face}, inCave: false, interior: {id: 'home'}};
	const {env, R} = page({state});
	R.setZoom(1);
	R.set({cam: {x: -128, y: 80}, inputMode: 'pad'});
	env.log.length = 0; env.heights.length = 0;
	R.pointer('pointermove', {clientX: cx, clientY: cy, movementX: mx, movementY: my});
	const g = R.get(), p = R.pointerAt();
	out.pointer_move_cases.push({client: [cx, cy], movement: [mx, my], face_before: face, cam: [-128, 80], viewport: [g.viewport.width, g.viewport.height], aim: [g.aim.x, g.aim.y], face: g.face, pointer: p === 'p' ? 'unchanged' : (p ? [p.x, p.y] : null), input_mode: g.inputMode, calls: calls(env)});
}
// Outdoors with heights: the camp, camera 1.
for (const [cx, cy] of CLIENTS.slice(0, 5)) {
	const state = {level: 1, camera: 1, player: {x: 752, y: 912, face: 1}, inCave: false, interior: null};
	const {env, R} = page({state});
	R.setZoom(0.85);
	const vp = R.get().viewport, cam = camFor(752, 912, 1, vp.width, vp.height);
	R.set({cam});
	env.log.length = 0; env.heights.length = 0;
	R.pointer('pointermove', {clientX: cx, clientY: cy, movementX: 2, movementY: 0});
	const g = R.get(), p = R.pointerAt();
	out.pointer_move_cases.push({client: [cx, cy], movement: [2, 0], face_before: 1, outside: true, camera: 1, player: [752, 912], cam: [cam.x, cam.y], viewport: [vp.width, vp.height], heights: clone(env.heights), aim: [g.aim.x, g.aim.y], face: g.face, pointer: [p.x, p.y], input_mode: g.inputMode, calls: calls(env)});
}

// pointerdown, pointerup, pointercancel in each state.
out.pointer_button_cases = [];
for (const [sname, flags] of Object.entries({title: {}, playing: {started: true}, pause: STATES.pause, dead: STATES.dead, building: {started: true, buildType: 'wall'}, not_ready: {assetsReady: false, started: false}})) {
	const state = {level: 1, camera: 0, player: {x: 192, y: 240, face: 1}, inCave: false, interior: {id: 'home'}};
	const {env, R} = page({state});
	R.setZoom(1);
	R.set({assetsReady: true, ...flags, cam: {x: -128, y: 80}, inputMode: 'pad'});
	const row = {state: sname};
	for (const kind of ['pointerdown', 'pointerup', 'pointercancel']) {
		R.set({charge: {time: 0.4}});
		env.log.length = 0;
		R.pointer(kind, {clientX: 700, clientY: 300, pointerId: 7});
		const g = R.get();
		row[kind] = {calls: calls(env, ['store', 'resize', 'scroll']), input_mode: g.inputMode, charge: g.charge};
	}
	out.pointer_button_cases.push(row);
}

// The menu buttons' pointermove: moving over a button that is not the focused one focuses it, without scrolling.
out.menu_pointer_cases = [];
for (const [index, mx, my] of [[0, 1, 0], [1, 1, 0], [2, 0, -2], [2, 0, 0], [0, 0, 0]]) {
	const {env, R} = page({});
	env.logFocus = true;
	const buttons = [0, 1, 2].map(() => ({listeners: {}, addEventListener(k, f) { this.listeners[k] = f; }}));
	R.set({assetsReady: true, started: true, paused: true, menuKind: 'pause'});
	R.cacheMenuOn(buttons);
	R.set({menuIndex: 1});
	env.log.length = 0;
	buttons[index].listeners.pointermove({movementX: mx, movementY: my});
	out.menu_pointer_cases.push({button: index, movement: [mx, my], focused_before: 1, calls: calls(env), focused: R.get().menuIndex});
}

// The camera turn's texts.
out.texts = {};
for (const lang of ['et', 'en']) inLang(lang, () => { out.texts[lang] = Object.fromEntries(['Vaade: ', 'P\u00d5HI', 'IDA', 'L\u00d5UNA', 'L\u00c4\u00c4S', ' \u00b7 Z/V v\u00f5i D-pad \u2190/\u2192'].map(k => [k, I18N.tr(k)])); });

const text = asciiJson(withF64(out));
fs.writeFileSync(path.join(here, 'browser_input.json'), text + '\n');
console.log('modifier', out.modifier_cases.length, 'menu keys', out.menu_key_cases.length, 'menu pad', out.menu_pad_cases.length, 'keyup', out.keyup_cases.length, 'focus', out.focus_cases.length, 'camera', out.camera_cases.length, 'pointer world', out.pointer_world_cases.length, 'rotate', out.rotate_cases.length, 'pointer move', out.pointer_move_cases.length, 'buttons', out.pointer_button_cases.length, 'menu pointer', out.menu_pointer_cases.length, 'bytes', text.length + 1);
