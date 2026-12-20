// GAME-007 second slice: the pause menu, the language picker and the options
// (zoom, sound, fullscreen, help), from the browser 0.6 code itself.
//
// Read-only on src/. No packages, no network. Run with Node 22 from anywhere
// inside the repository, after options_route.cjs (this file reads the button
// positions and the pad reads that the browser recorded):
//   node gameplay/GAME-007/fixtures/browser_options.mjs
// Output: browser_options.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported from src/i18n.js: tr, getLanguage, setLanguage, and the
//   language read at load (i18n.js:523-524), imported once per stored value with
//   a stand-in localStorage.
// - Real, copied at run time out of src/game.js as exact text (each found exactly
//   once; the line ranges are in `copied`): the zoom read at load (:11), setZoom
//   (:12), changeLanguage (:23), the module variables (:44-46, :48), mainTabs
//   (:51), changeTab (:58), the sound button, the volume slider and the
//   fullscreen button (:128-130), closeModal (:132), moveMenu (:173-188), the
//   menu heading lines (:287-288), the language list (:289), the pause menu
//   (:290), the help page (:310), the menu hint (:338), padReadAt and readPad (:541-575), the
//   keydown listener's body (:526-532), the wheel listener (:537), the HUD zoom
//   buttons (:538) and the first two lines of resize (:872-873). They run inside
//   one function with the names they read declared there.
// - Stand-ins, named in the output: the DOM (a few fake elements; buttons are
//   read out of innerHTML in order), openModal (it does what :284-285 do to the
//   flags and records the kind; the menus' contents are run separately),
//   focusMenu (sets the index), activateMenu and every game action the inputs
//   call (recorded by name, not run), toggleAudio and the fullscreen calls
//   (resolve or throw as each case says), the canvas size (1280 x 720, as in the
//   browser route) and the button positions (from the browser route).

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
const route = JSON.parse(fs.readFileSync(path.join(here, 'options_route.json'), 'utf8'));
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
		querySelector: s => ({'.intro-card p': els.intro, '.modal-hint': els.hint})[s] || null,
		createElement: tag => fakeEl('', tag.toUpperCase(), log, els),
		exitFullscreen: async () => { log.push(['exit_fullscreen']); if (opts.fullscreenFails) throw new Error('no'); },
		documentElement: {requestFullscreen: async () => { log.push(['request_fullscreen']); if (opts.fullscreenFails) throw new Error('no'); }}};
	const canvas = {_pointer: 'p', width: 0, height: 0, dataset: {}, handlers: {}, getBoundingClientRect: () => ({width: 1280, height: 720}),
		addEventListener(k, f) { this.handlers[k] = f; }, focus() { log.push(['focus', 'canvas']); }};
	return {log, els, store, localStorage, document, canvas, $: id => els[id] || null,
		window: {devicePixelRatio: 1}, navigator: {getGamepads: () => opts.pads ? opts.pads() : []},
		performance: {now: () => opts.now ? opts.now() : 0}};
}

// ---------- The runner ----------
function makeRunner() {
	const body = `
		const {tr, getLanguage, setLanguage} = I;
		const {localStorage, document, canvas, $, log, window, navigator, performance} = env;
		const call = name => (...a) => { log.push([name, ...a]); };
		const state = {level: 1, camera: 0, player: {face: 1}, inCave: false, interior: null};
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
		const rotateVector = (x, y) => ({x, y}), isOutside = () => true;
		function resize() { ${COPY.resize.text} log.push(['resize', viewport.width, viewport.height, viewport.zoom]); }
		${COPY.setZoom.text}
		// Stand-ins: game actions are recorded by name.
		const refresh = call('refresh'), updateHUD = call('updateHUD'), draw = call('draw'), save = call('save');
		const applyStaticLanguage = call('applyStaticLanguage');
		const interact = call('interact'), openMain = call('openMain'), eat = call('eat'), alienCommand = call('alienCommand'), rotateCamera = call('rotateCamera'), jump = call('jump');
		const rotateBuild = call('rotateBuild'), selectTool = call('selectTool'), beginAction = call('beginAction'), endAction = call('endAction'), cycleTool = call('cycleTool');
		const changeRecipeFilter = call('changeRecipeFilter'), transferFocusedStack = call('transferFocusedStack'), moveBuildCursor = call('moveBuildCursor'), ensureBuildCursor = call('ensureBuildCursor');
		const activateMenu = call('activateMenu'), startNewGame = call('startNewGame'), notify = t => log.push(['toast', t]);
		const toggleAudio = env.toggleAudio || (async () => true), setVolume = v => log.push(['setVolume', v]);
		function start() { log.push(['start']); started = true; }
		function focusMenu(i) { menuIndex = Math.max(0, Math.min(menuCache.length - 1, i)); }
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
			readPad, keydown, changeLanguage, setZoom, modal, realMoveMenu,
			wheel: e => canvas.handlers.wheel(e),
			set(flags) { for (const [k, v] of Object.entries(flags)) eval(k + ' = v'); },
			get: () => ({started, paused, death: death ? 1 : 0, buildType, menuKind, menuIndex, cameraZoom, padReadAt, inputMode, whaleHeld, aimX: aim.x, viewport: {...viewport}, keys: {...keys}, questTrackerCache, targetLock}),
		};`;
	// set() needs eval in the function's own scope; the body is wrapped so eval sees the lets.
	return new Function('I', 'env', body);
}

// Godot's string-to-number parse is off by one bit for some 16- and 17-digit
// numbers, so every number here that is not a whole number is also listed in
// f64 with its exact 64-bit pattern (little-endian hex); the tests read numbers
// through that table.
function withF64(obj) {
	const f64 = {};
	const walk = v => { if (typeof v === 'number') { if (!Number.isInteger(v) && Number.isFinite(v)) { const b = Buffer.alloc(8); b.writeDoubleLE(v); f64[String(v)] = b.toString('hex'); } } else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
	walk(obj);
	return {...obj, f64};
}
const clone = v => JSON.parse(JSON.stringify(v));
const asciiJson = v => JSON.stringify(v).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
const stripTags = h => h.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();

// ---------- i18n: one copy per stored language value ----------
async function freshI18n(stored, throws) {
	const prev = globalThis.localStorage;
	const store = new Map(stored === undefined ? [] : [['simm-language', stored]]);
	globalThis.localStorage = throws ? {getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); }} : {getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v))};
	const I = await asModule(i18nText);
	const out = {I, store};
	globalThis.localStorage = prev;
	return out;
}
const out = {
	about: 'GAME-007 second slice golden file: the pause menu, the language picker, zoom, sound, fullscreen and help, from 0.6 code copied out of src/game.js and src/i18n.js imported. See the head of browser_options.mjs for what is real and what is a stand-in.',
	sources: {'src/game.js': sha('game.js'), 'src/i18n.js': sha('i18n.js'), 'src/index.html': sha('index.html'), 'src/audio.js': sha('audio.js')},
	route_json_sha256: crypto.createHash('sha256').update(fs.readFileSync(path.join(here, 'options_route.json'))).digest('hex'),
	copied: Object.fromEntries(Object.entries(COPY).map(([k, v]) => [k, [v.line, v.to]])),
	node: process.version,
};

// The language read at load, and setLanguage.
out.language_load = [];
for (const v of [undefined, 'et', 'en', 'EN', 'Et', 'fr', '', ' et', 'et ', 'eesti', 'null']) {
	const {I} = await freshI18n(v, false);
	out.language_load.push({stored: v === undefined ? null : v, language: I.getLanguage()});
}
{ const {I} = await freshI18n('et', true); out.language_load.push({stored: 'et', storage_throws: true, language: I.getLanguage()}); }
out.set_language = [];
{
	const {I, store} = await freshI18n(undefined, false);
	for (const v of ['et', 'en', 'EN', 'Eesti', '', null, undefined, 1, 'et']) {
		globalThis.localStorage = {getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, val) => store.set(k, String(val))};
		I.setLanguage(v);
		globalThis.localStorage = undefined;
		out.set_language.push({value: v === undefined ? '(undefined)' : v, language: I.getLanguage(), stored: store.get('simm-language')});
	}
}

// One i18n copy for everything below, switched with its own setLanguage.
const {I: I18N} = await freshI18n(undefined, false);
const inLang = (lang, f) => { I18N.setLanguage(lang); try { return f(); } finally { I18N.setLanguage('en'); } };

// ---------- Texts ----------
function pageSource(re) { const m = pageText.match(re); if (!m) throw new Error('index.html: ' + re); return m[1]; }
const PAGE = {
	zoomOut: pageSource(/id="zoomOut"[^>]*>([^<]*)</), zoomOut_label: pageSource(/id="zoomOut" aria-label="([^"]*)"/),
	zoomIn: pageSource(/id="zoomIn"[^>]*>([^<]*)</), zoomIn_label: pageSource(/id="zoomIn" aria-label="([^"]*)"/),
	zoomValue: pageSource(/id="zoomValue">([^<]*)</), audioButton: pageSource(/id="audioButton"[^>]*>([^<]*)</),
	volume_label: pageSource(/id="volume"[^>]*aria-label="([^"]*)"/), volume_text: pageSource(/<label class="volume">([^<]*)</),
	fullscreenButton: pageSource(/id="fullscreenButton">([^<]*)</), helpButton: pageSource(/id="helpButton">([^<]*)</),
	languageButton: pageSource(/id="languageButton"[^>]*>([^<]*)</), languageButton_label: pageSource(/id="languageButton" aria-label="([^"]*)"/),
	pauseButton: pageSource(/id="pauseButton">([^<]*)</), closeModal_label: pageSource(/id="closeModal" aria-label="([^"]*)"/),
	modal_hint: pageSource(/class="modal-hint">([^<]*)</), controllerStatus: pageSource(/id="controllerStatus">([^<]*)</),
	title_en: pageSource(/<button data-language="en">([^<]*)</), title_et: pageSource(/<button data-language="et">([^<]*)</),
	volume_default: pageSource(/id="volume" type="range" min="0" max="100" value="(\d+)"/),
};
out.page = PAGE;
out.texts = {};
for (const lang of ['et', 'en']) inLang(lang, () => {
	const T = {};
	for (const [k, v] of Object.entries(PAGE)) if (typeof v === 'string' && k !== 'volume_default') T['page_' + k] = I18N.tr(v);
	for (const k of ['\u266b Heli sees', '\u266b Heli v\u00e4ljas', 'Brauser ei saanud heli k\u00e4ivitada.', 'Kasuta brauseri t\u00e4isekraani klahvi F11.', 'KLAVIATUUR + HIIR', 'XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST'])
		T[k] = I18N.tr(k);
	out.texts[lang] = T;
});

// The three menus of this slice, run through the copied branches.
out.menus = {};
for (const lang of ['et', 'en']) {
	out.menus[lang] = {};
	for (const kind of ['pause', 'language', 'help', 'newgame', 'skills', 'journal', 'bag', 'craft']) inLang(lang, () => {
		const env = makeEnv({});
		const R = makeRunner()(I18N, env);
		const content = env.els.modalContent;
		env.log.length = 0;
		R.modal(kind, content);
		const buttons = content.buttons();
		const actions = {};
		for (const b of buttons) {
			// Each button is pressed with the menu open, one after the other on the same page.
			R.set({paused: true, menuKind: kind});
			env.log.length = 0;
			if (b.onclick) b.onclick();
			const g = R.get();
			actions[b.id || b.dataset.language] = [...clone(env.log.filter(l => l[0] !== 'resize' && l[0] !== 'focus')), ['after', g.paused, g.menuKind, g.cameraZoom]];
		}
		out.menus[lang][kind] = {
			eyebrow: env.els.modalEyebrow.textContent ?? null, title: env.els.modalTitle.textContent ?? null, hint: env.els.hint.textContent,
			buttons: buttons.map(b => [b.id || b.dataset.language, b.textContent, b.getAttribute('aria-pressed')]),
			notes: [...(content.html + content.kids.map(k => k.html).join('')).matchAll(/<p[^>]*>(.*?)<\/p>/g)].map(m => stripTags(m[1])),
			text: kind === 'help' ? stripTags(content.html) : null,
			paragraphs: kind === 'help' ? [...content.html.matchAll(/<p>(.*?)<\/p>/g)].map(m => stripTags(m[1])) : null,
			actions: ['pause', 'language'].includes(kind) ? actions : null,
		};
	});
}

// ---------- Zoom ----------
out.zoom_load = [];
for (const v of [null, '', '0.85', '0.55', '1.5', '1.51', '0.549', '0.5499999999999999', 'abc', '0x1', '0X1', '0b1', '0o1', '1e0', ' 1.2 ', '\t1.2\n', '1.2abc', 'Infinity', '-1', '1.', '.9', '+1', '-0', '1_0', '0.9500000000000001', '[1]', '1,2', '\u00a01.1']) {
	const env = makeEnv({stored: v === null ? {} : {'simm-zoom': v}});
	const R = makeRunner()(I18N, env);
	out.zoom_load.push({stored: v, zoom: R.get().cameraZoom});
}
{ const env = makeEnv({storageThrows: true}); const R = makeRunner()(I18N, env); out.zoom_load.push({stored: null, storage_throws: true, zoom: R.get().cameraZoom}); }

// setZoom from the HUD buttons, the keys, the wheel and the pause menu's reset, in sequences.
const zoomText = env => env.els.zoomValue.textContent;
out.zoom_sequences = [];
for (const [name, ops] of [
	['in to the top', Array(9).fill(['in'])],
	['out to the bottom', Array(9).fill(['out'])],
	['in, out, reset', [['in'], ['in'], ['out'], ['reset'], ['out'], ['out']]],
	['wheel', [['wheel', -100], ['wheel', -100], ['wheel', 100], ['wheel', 3], ['wheel', -0.5], ['wheel', 0], ['wheel', -1e9]]],
	['set outside', [['set', 2], ['set', 0], ['set', -1], ['set', 1.4999999], ['set', 0.55000001]]],
]) {
	const env = makeEnv({});
	const R = makeRunner()(I18N, env);
	R.set({started: true});
	const steps = [];
	for (const op of ops) {
		env.log.length = 0;
		if (op[0] === 'in') env.els.zoomIn.onclick();
		else if (op[0] === 'out') env.els.zoomOut.onclick();
		else if (op[0] === 'reset') R.setZoom(.85);
		else if (op[0] === 'set') R.setZoom(op[1]);
		else if (op[0] === 'wheel') R.wheel({deltaY: op[1], preventDefault() {}});
		const g = R.get();
		steps.push({op, zoom: g.cameraZoom, text: zoomText(env), stored: env.store.get('simm-zoom') ?? null, viewport: g.viewport, pointer_cleared: env.canvas._pointer === null});
	}
	out.zoom_sequences.push({name, steps});
}
{ const env = makeEnv({}); makeRunner()(I18N, env); out.zoom_text_at_load = zoomText(env); }

// The wheel's gate.
out.wheel_gate = [];
for (const flags of [{started: false}, {started: true}, {started: true, paused: true}, {started: true, death: {}}, {started: true, buildType: 'lamp'}]) {
	const env = makeEnv({});
	const R = makeRunner()(I18N, env);
	R.set(flags);
	let prevented = false;
	R.wheel({deltaY: -100, preventDefault() { prevented = true; }});
	out.wheel_gate.push({flags: Object.keys(flags), zoom: R.get().cameraZoom, prevented});
}

// ---------- The keyboard ----------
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
};
out.key_cases = [];
const CODES = ['Equal', 'NumpadAdd', 'Minus', 'NumpadSubtract', 'Escape', 'Enter', 'Space', 'ArrowRight', 'ArrowDown', 'KeyS', 'KeyW', 'KeyA', 'KeyD', 'KeyE', 'KeyI', 'KeyB', 'KeyC', 'KeyK', 'KeyJ', 'KeyR', 'KeyT', 'KeyZ', 'KeyV', 'KeyF', 'KeyQ', 'Digit1', 'Digit6', 'Digit7', 'BracketLeft', 'BracketRight', 'Tab', 'PageUp', 'PageDown'];
for (const [sname, flags] of Object.entries(STATES)) for (const code of CODES) for (const mod of [null, 'repeat', 'ctrlKey']) {
	if (mod && !['Equal', 'Escape', 'ArrowRight'].includes(code)) continue;
	const env = makeEnv({activeElement: {tagName: 'CANVAS'}});
	const R = makeRunner()(I18N, env);
	R.set({assetsReady: true, ...flags});
	env.log.length = 0;
	let prevented = false;
	const e = {code, repeat: mod === 'repeat', ctrlKey: mod === 'ctrlKey', metaKey: false, altKey: false, preventDefault() { prevented = true; }};
	R.keydown(e);
	const g = R.get();
	out.key_cases.push({state: sname, code, mod, calls: clone(env.log.filter(l => !['store', 'resize', 'focus', 'scroll'].includes(l[0]))), zoom: g.cameraZoom, paused: g.paused, menu: g.menuKind, started: g.started, build: g.buildType, prevented, key_held: !!g.keys[code]});
}
// Enter on the title while a button has the focus is the button's own (a click), not start().
{
	const env = makeEnv({activeElement: {tagName: 'BUTTON'}});
	const R = makeRunner()(I18N, env); R.set({assetsReady: true}); env.log.length = 0;
	R.keydown({code: 'Enter', repeat: false, ctrlKey: false, metaKey: false, altKey: false, preventDefault() {}});
	out.enter_on_a_title_button = {calls: clone(env.log), started: R.get().started};
}

// ---------- The pad ----------
function padObj(down, axes = [0, 0, 0, 0]) { return {connected: true, buttons: Array.from({length: 17}, (_, i) => ({pressed: down.includes(i), value: down.includes(i) ? 1 : 0})), axes}; }
out.pad_cases = [];
const PRESSES = [[[0]], [[1]], [[2]], [[3]], [[4]], [[5]], [[6]], [[7]], [[8]], [[9]], [[10]], [[12]], [[13]], [[14]], [[15]], [[11], [0, 0, 0, -1]], [[11], [0, 0, 0, 0.2]], [[], [0, 0, 0, -1]], [[], [0, 0.6, 0, 0]], [[], [0.5, 0, 0, 0]], [[11, 12]]];
for (const [sname, flags] of Object.entries(STATES)) for (const [down, axes] of PRESSES) {
	let now = 1000;
	const pad = padObj(down, axes || [0, 0, 0, 0]);
	const env = makeEnv({pads: () => [pad], now: () => now});
	const R = makeRunner()(I18N, env);
	R.set({assetsReady: true, padReadAt: 980, ...flags});
	env.log.length = 0;
	const ret = R.readPad();
	const g = R.get();
	out.pad_cases.push({state: sname, down, axes: axes || [0, 0, 0, 0], calls: clone(env.log.filter(l => !['store', 'resize', 'focus'].includes(l[0]))), zoom: g.cameraZoom, paused: g.paused, menu: g.menuKind, started: g.started, build: g.buildType, input_mode: g.inputMode, ret});
}
// The pad's frame time is held to 50 ms: R3 with the stick full up on the title after gaps of 0 ms to 100 s.
out.pad_dt_cases = [];
for (const gap of [0, 16, 33.3, 49, 50, 51, 400, 100000]) {
	const pad = padObj([11], [0, 0, 0, -1]);
	const env = makeEnv({pads: () => [pad], now: () => 200000});
	const R = makeRunner()(I18N, env);
	R.set({assetsReady: true, padReadAt: 200000 - gap});
	R.readPad();
	out.pad_dt_cases.push({gap, zoom: R.get().cameraZoom, pad_read_at: R.get().padReadAt});
}
// A held button acts once; a d-pad held in a menu repeats after 260 ms, then every 85 ms.
{
	let now = 1000;
	const pad = padObj([13]);
	const env = makeEnv({pads: () => [pad], now: () => now});
	const R = makeRunner()(I18N, env);
	R.set({assetsReady: true, started: true, paused: true, menuKind: 'pause', padReadAt: 980});
	const two = [0, 1].map(i => ({dataset: {}, getBoundingClientRect: () => ({left: 0, top: i * 120, width: 200, height: 100})}));
	R.set({menuCache: two, menuIndex: 0});
	const frames = [];
	// performance.now() inside readPad also feeds the menu repeat; step it by 16 ms.
	for (let f = 0; f < 40; f++) {
		env.log.length = 0;
		R.readPad();
		frames.push({t: now, moves: env.log.filter(l => l[0] === 'moveMenu').length});
		now += 16;
	}
	out.dpad_repeat = {frame_ms: 16, frames, note: 'menuRepeatAt uses performance.now(); the stand-in now() returns the frame time for both reads in a frame.'};
}

// The pad's zoom, run on the browser's own pad reads.
out.pad_zoom_logs = [];
const logFlags = [{}, {}, {started: true}, {started: true}, {started: true}, {started: true, paused: true, menuKind: 'pause'}];
let li = 0;
for (const run of route.runs) for (const inp of run.inputs) if (inp[0] === 'pad_log') {
	const log = inp[1], flags = logFlags[li++];
	let k = 1;
	const pad = padObj([]);
	const env = makeEnv({pads: () => [pad], now: () => log[k][0]});
	const R = makeRunner()(I18N, env);
	R.set({assetsReady: true, ...flags, padReadAt: log[0][0], cameraZoom: log[1][1]});
	const zooms = [];
	for (k = 1; k < log.length - 1; k++) {
		pad.buttons[11].pressed = log[k][2]; pad.buttons[11].value = log[k][2] ? 1 : 0; pad.axes[3] = log[k][3];
		R.readPad();
		zooms.push(R.get().cameraZoom);
	}
	const browser = log.slice(2).map(l => l[1]);
	out.pad_zoom_logs.push({run: run.id, flags: Object.keys(flags), reads: log.length, zooms, same_as_browser: zooms.every((z, i) => z === browser[i])});
}
if (li !== logFlags.length) throw new Error('pad logs: ' + li);

// ---------- Menu moves on the browser's button positions ----------
function rectsAt(runId, label) { const s = route.runs.find(r => r.id === runId).steps.find(s => s.label === label); return {ids: s.modal.buttons.map(b => b[0]), rects: s.modal.rects}; }
out.moves = {};
for (const [name, runId, label] of [['pause', 'pad_pause_menu', 'Menu: pause menu'], ['language', 'pad_pause_menu', 'A: language list'], ['newgame', 'pause_buttons', 'A: new game question']]) {
	const {ids, rects} = rectsAt(runId, label);
	const table = {};
	for (let i = 0; i < ids.length; i++) for (const [dname, dx, dy] of [['up', 0, -1], ['down', 0, 1], ['left', -1, 0], ['right', 1, 0]]) {
		const env = makeEnv({});
		const R = makeRunner()(I18N, env);
		const cache = rects.map((r, j) => ({id: ids[j], dataset: {}, getBoundingClientRect: () => ({left: r[0], top: r[1], width: r[2], height: r[3]})}));
		R.set({menuCache: cache, menuIndex: i, menuKind: name});
		R.realMoveMenu(dx, dy);
		table[ids[i] + ' ' + dname] = ids[R.get().menuIndex];
	}
	out.moves[name] = {ids, rects, table};
}

// moveMenu on made-up layouts, so the weights are tested beyond the three real menus:
// seeded random buttons, and buttons 1 px off the focused one's centre.
out.move_probes = [];
{
	let seed = 20261220;
	const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
	const layouts = [];
	for (let l = 0; l < 4; l++) layouts.push(Array.from({length: 12}, () => [Math.floor(rnd() * 900), Math.floor(rnd() * 600), 60 + Math.floor(rnd() * 140), 30 + Math.floor(rnd() * 60)]));
	layouts.push([[100, 100, 100, 50], [101, 160, 100, 50], [201, 101, 100, 50], [100, 99, 100, 50], [103, 100, 100, 50], [96, 102, 100, 50]]);
	layouts.push([[0, 0, 100, 100], [100, 40, 100, 100], [180, 0, 100, 100], [0, 100, 100, 100], [40, 180, 100, 100]]);
	for (const rects of layouts) {
		const moves = [];
		for (let i = 0; i < rects.length; i++) for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) {
			const env = makeEnv({});
			const R = makeRunner()(I18N, env);
			const cache = rects.map(r => ({dataset: {}, getBoundingClientRect: () => ({left: r[0], top: r[1], width: r[2], height: r[3]})}));
			R.set({menuCache: cache, menuIndex: i, menuKind: 'pause'});
			R.realMoveMenu(dx, dy);
			moves.push([i, dx, dy, R.get().menuIndex]);
		}
		out.move_probes.push({rects, moves});
	}
}

// ---------- changeLanguage ----------
out.change_language = [];
for (const c of [
	{value: 'et', saveFound: false, assetsReady: true, menuKind: null, audioPressed: 'false'},
	{value: 'en', saveFound: true, assetsReady: true, menuKind: 'language', audioPressed: 'true'},
	{value: 'et', saveFound: true, assetsReady: false, menuKind: 'pause', audioPressed: 'false'},
	{value: 'fr', saveFound: false, assetsReady: true, menuKind: null, audioPressed: 'true'},
]) {
	I18N.setLanguage('en');
	const env = makeEnv({audioPressed: c.audioPressed, stored: {}});
	env.saveFound = c.saveFound;
	const R = makeRunner()(I18N, env);
	R.set({assetsReady: c.assetsReady, menuKind: c.menuKind, targetLock: {id: 'tree-1'}, started: true});
	env.log.length = 0;
	R.changeLanguage(c.value);
	const g = R.get();
	out.change_language.push({...c, language: I18N.getLanguage(), stored: env.store.get('simm-language') ?? null,
		calls: clone(env.log.filter(l => l[0] !== 'focus')),
		audio_text: env.els.audioButton.textContent, start_text: env.els.startButton.textContent, intro: env.els.intro.textContent, load_status: env.els.loadStatus.textContent,
		quest_tracker_cache: g.questTrackerCache, target_lock: g.targetLock});
}
I18N.setLanguage('en');

// ---------- Sound and fullscreen ----------
out.audio_cases = [];
for (const [name, toggle, lang] of [['turns on', async () => true, 'et'], ['turns off', async () => false, 'et'], ['throws', async () => { throw new Error('blocked'); }, 'et'], ['turns on', async () => true, 'en'], ['throws', async () => { throw new Error('blocked'); }, 'en']]) {
	I18N.setLanguage(lang);
	const env = makeEnv({}); env.toggleAudio = toggle;
	const R = makeRunner()(I18N, env);
	env.els.volume.value = '30'; env.log.length = 0;
	await env.els.audioButton.onclick();
	out.audio_cases.push({name, lang, text: env.els.audioButton.textContent, pressed: env.els.audioButton.getAttribute('aria-pressed'), calls: clone(env.log.filter(l => l[0] !== 'focus'))});
}
I18N.setLanguage('en');
out.volume_cases = [];
for (const v of ['0', '30', '80', '100', '55']) {
	const env = makeEnv({}); const R = makeRunner()(I18N, env);
	env.els.volume.value = v; env.log.length = 0; env.els.volume.oninput();
	out.volume_cases.push({value: v, calls: clone(env.log)});
}
out.fullscreen_cases = [];
for (const [name, opts, lang] of [['enter', {}, 'et'], ['leave', {fullscreenElement: {}}, 'et'], ['enter fails', {fullscreenFails: true}, 'et'], ['leave fails', {fullscreenElement: {}, fullscreenFails: true}, 'en']]) {
	I18N.setLanguage(lang);
	const env = makeEnv(opts); const R = makeRunner()(I18N, env); env.log.length = 0;
	await env.els.fullscreenButton.onclick();
	out.fullscreen_cases.push({name, lang, calls: clone(env.log)});
}
I18N.setLanguage('en');

// Exact patterns of the constants the module uses.
out.constants = {min: .55, max: 1.5, default: .85, step: .1, wheel: .075, stick: .6, dt_max: .05, dead: .25, menu_stick: .4, move_stick: .18, aim: .2};
const text = asciiJson(withF64(out));
fs.writeFileSync(path.join(here, 'browser_options.json'), text + '\n');
console.log('wrote browser_options.json', text.length, 'bytes; sha256', crypto.createHash('sha256').update(text + '\n').digest('hex'));
console.log('pad zoom logs same as the browser:', out.pad_zoom_logs.map(l => l.same_as_browser).join(' '));
console.log('key cases', out.key_cases.length, 'pad cases', out.pad_cases.length, 'moves', Object.values(out.moves).map(m => Object.keys(m.table).length).join('+'));
