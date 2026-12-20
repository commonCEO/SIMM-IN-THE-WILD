// GAME-007 eighth slice: the 12 tr calls whose argument is not a fixed text,
// run through the game's own tr in the page, and the pad's scroll of the
// paused menus: the right stick, the d-pad on pages with no pad button, and a
// menu that opens again at the scroll it was left at.
//
// Run with Node 22 from the repository root (needs the pre-installed Playwright
// and Chromium; no network):
//   node gameplay/GAME-007/fixtures/scroll_route.cjs
// Output: scroll_route.json next to this file and screenshots in
// gameplay/GAME-007/evidence/.
//
// Serving, the synthetic pad and the reading are those of menus_route.cjs, with
// two more things: the scroll of #modalContent, #recipeList, #recipeDetail and
// #modalDetail at each record, and a frame log. The frame log is a
// requestAnimationFrame callback started from the page after the game's own
// frame callback is queued, so each entry is read after the game's frame: the
// stick, the d-pad buttons, the open menu and the four scrolls.
//
// The tr runs import src/i18n.js and src/model.js in the page by the same URLs
// game.js uses, so tr is the game's own function with the game's own language.
// The arguments of each call come from the source text (read here in Node) and
// the data, as listed in each call's record. Every tr evaluation is kept as a
// pair: the text in and the text out. Nothing is written through the modules.
// For the notify calls whose text depends on the game's state (recipeBlock and
// placement), each fixed text in those functions is used; numbers are 7, as in
// browser_i18n.mjs. Each static text and attribute of src/index.html is read
// with a DOMParser and the same walker as captureStaticCopy (game.js:15 to 20),
// then found again in the live page by its path.
//
// The save edits set interior to null, as model.js:9 and leaveHouse do.

const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const {chromium} = require('playwright');

const root = path.resolve(__dirname, '../../..');
const shotDir = path.join(__dirname, '../evidence');
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg'};
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex');
const READER = '\n;window.__simm={get state(){return state},get started(){return started},get paused(){return paused},get menuKind(){return menuKind},get death(){return death},get buildType(){return buildType},' +
	'get toastTime(){return toastTime},get tool(){return tool},get language(){return getLanguage()},get inputMode(){return inputMode},get aim(){return aim},get cam(){return cam},get viewport(){return viewport},' +
	'get charge(){return charge},get keys(){return keys},get whaleHeld(){return whaleHeld},get whaleGame(){return whaleGame},get actionCooldown(){return actionCooldown},get menuIndex(){return menuIndex},get last(){return last},get menuIds(){return menuCache.map(b=>b.id||b.dataset.language||b.dataset.key||b.dataset.skill||b.textContent.trim().slice(0,40))}};\n';
const PAD = {a: 0, b: 1, x: 2, y: 3, lb: 4, rb: 5, lt: 6, rt: 7, view: 8, menu: 9, up: 12, down: 13, left: 14, right: 15};
const golden = JSON.parse(fs.readFileSync(path.join(__dirname, 'browser_saves.json'), 'utf8'));
const baseRaw = golden.title_cases.find(c => c.id === 'save_pad_a').raw;

function prepared(change) {
	const save = JSON.parse(baseRaw);
	change(save.state);
	return JSON.stringify(save);
}

const D = {page: null, browser: null, ctx: null, server: null, errors: [], t0: 0, down: new Set()};
const wait = ms => D.page.waitForTimeout(ms);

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

async function open(stored, reducedMotion, viewport = {width: 1280, height: 720}) {
	D.errors = [];
	D.server = await serve();
	D.browser = await chromium.launch(); D.browserVersion = D.browser.version();
	D.ctx = await D.browser.newContext({viewport, deviceScaleFactor: 1, reducedMotion});
	await D.ctx.addInitScript(stored => {
		localStorage.clear();
		for (const [k, v] of Object.entries(stored)) localStorage.setItem(k, v);
		const buttons = Array.from({length: 17}, () => ({pressed: false, touched: false, value: 0}));
		window.__pad = {id: 'synthetic standard pad', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons};
		navigator.getGamepads = () => [window.__pad, null, null, null];
	}, stored);
	D.page = await D.ctx.newPage();
	D.page.on('pageerror', e => D.errors.push(String(e)));
	await D.page.goto(`http://127.0.0.1:${D.server.address().port}/src/index.html`, {waitUntil: 'load'});
	await D.page.waitForSelector('#startButton:not([disabled])', {timeout: 30000});
	D.t0 = Date.now();
}
async function close() { await D.browser.close(); D.server.close(); }

// Every input is also logged in run.inputs: ['pad', [held buttons]],
// ['press', keys], ['click', selector], ['record', label].
function input(x) { if (run) run.inputs.push(x); }
async function setPad() {
	input(['pad', [...D.down].sort((a, b) => a - b)]);
	await D.page.evaluate(down => {
		window.__pad.buttons.forEach((b, i) => { b.pressed = down.includes(i); b.value = b.pressed ? 1 : 0; });
		window.__pad.timestamp = performance.now();
	}, [...D.down]);
}
async function button(i, down) { if (down) D.down.add(i); else D.down.delete(i); await setPad(); }
async function tap(i) { await button(i, true); await wait(120); await button(i, false); await wait(250); }
async function press(keys) { input(['press', keys]); await D.page.keyboard.press(keys); await wait(250); }
async function click(selector) { input(['click', selector]); await D.page.click(selector); await wait(300); }

async function read(statics) {
	return D.page.evaluate(statics => {
		const S = window.__simm;
		const shown = el => !el.closest('.hidden') && el.getClientRects().length > 0;
		const cs = el => { const c = getComputedStyle(el); return {outline: [c.outlineStyle, c.outlineWidth, c.outlineColor, c.outlineOffset], shadow: c.boxShadow}; };
		const desc = el => ({
			tag: el.tagName.toLowerCase(), id: el.id || null, cls: typeof el.className === 'string' ? el.className : null, key: el.dataset?.key || null,
			language: el.dataset?.language || null, skill: el.dataset?.skill || null, filter: el.dataset?.filter || null, recipe: el.dataset?.recipe || null,
			role: el.getAttribute('role'), label: el.getAttribute('aria-label'), title: el.getAttribute('title'), pressed: el.getAttribute('aria-pressed'),
			selected: el.getAttribute('aria-selected'), aria_disabled: el.getAttribute('aria-disabled'), aria_hidden: el.getAttribute('aria-hidden'), live: el.getAttribute('aria-live'),
			tabindex: el.getAttribute('tabindex'), tab_index: el.tabIndex, disabled: !!el.disabled, available: el.dataset?.available ?? null,
			text: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 120), shown: shown(el),
		});
		const sel = '[role],[aria-label],[aria-pressed],[aria-selected],[aria-disabled],[aria-hidden],[aria-live],[tabindex],[title]';
		const all = [...document.querySelectorAll(sel)];
		const svgs = [...document.querySelectorAll('svg')];
		const elements = all.filter(el => el.tagName.toLowerCase() !== 'svg').map(desc);
		const act = document.activeElement;
		const out = {
			started: S.started, paused: S.paused, menu: S.menuKind, language: S.language, tool: S.tool, menu_index: S.menuIndex,
			lang: document.documentElement.lang, title: document.title,
			elements,
			svg: {all: svgs.length, item_icons: svgs.filter(s => s.classList.contains('item-icon')).length, hidden: svgs.filter(s => s.getAttribute('aria-hidden') === 'true').length},
			canvases: [...document.querySelectorAll('canvas')].map(c => ({id: c.id || null, cls: c.className || null, label: c.getAttribute('aria-label'), aria_hidden: c.getAttribute('aria-hidden'), tabindex: c.getAttribute('tabindex'), shown: shown(c)})),
			focus: act ? {...desc(act), ...cs(act)} : null,
			pad_focused: [...document.querySelectorAll('.pad-focused')].map(el => ({...desc(el), ...cs(el)})),
			motion: {reduce: matchMedia('(prefers-reduced-motion: reduce)').matches, title_art: [...document.querySelectorAll('.intro-art canvas')].map(c => getComputedStyle(c).animationName)},
			fuel: document.getElementById('fuelButton') ? document.getElementById('fuelButton').textContent : null,
			modal: (() => { const m = document.getElementById('modal'); return {open: m.open, kind: m.dataset.kind || null, eyebrow: (document.getElementById('modalEyebrow').textContent || '').trim(), title: (document.getElementById('modalTitle').textContent || '').trim()}; })(),
			menu_ids: S.menuIds,
			scroll: (() => {
				const m = document.getElementById('modal'), c = document.getElementById('modalContent');
				if (!m.open || !c) return null;
				const f = document.querySelector('#modal .pad-focused');
				const cont = f ? (f.closest('[data-menu-scroll]') || c) : c;
				const b = cont.getBoundingClientRect(), box = f ? f.getBoundingClientRect() : null;
				return {container: cont.id || cont.className || cont.tagName.toLowerCase(), scroll_top: cont.scrollTop, scroll_height: cont.scrollHeight, client_height: cont.clientHeight,
					bounds: [b.top, b.bottom], focus_box: box ? [box.top, box.bottom] : null, focus: f ? (f.id || f.dataset.language || f.dataset.key || null) : null};
			})(),
			window: [innerWidth, innerHeight],
			panels: Object.fromEntries(['modalContent', 'recipeList', 'recipeDetail', 'modalDetail'].map(id => { const e = document.getElementById(id); return [id, e ? {scroll_top: e.scrollTop, scroll_height: e.scrollHeight, client_height: e.clientHeight} : null]; })),
		};
		if (statics) {
			const texts = [];
			const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement.closest('script,style,canvas') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
			while (walker.nextNode()) { const t = walker.currentNode.textContent; if (t.trim()) texts.push(t); }
			out.texts = texts;
		}
		return out;
	}, statics);
}

const runs = [];
let run = null;
async function record(label, statics = false) {
	input(['record', label]);
	const r = await read(statics);
	const entry = {label, at_s: Math.round((Date.now() - D.t0) / 100) / 10, ...r};
	run.steps.push(entry);
	console.log(`  ${entry.at_s}s ${label}: lang ${r.lang} menu ${r.menu} focus ${r.focus ? (r.focus.id || r.focus.tag) : null} modal ${r.modal.kind} ${r.modal.open} ids ${JSON.stringify((r.menu_ids || []).slice(0, 8))} scroll ${JSON.stringify(r.scroll)}`);
	return entry;
}
async function shot(name) { fs.mkdirSync(shotDir, {recursive: true}); await D.page.screenshot({path: path.join(shotDir, name + '.png')}); run.shots.push(name + '.png'); }
function begin(id, about, lang, change, viewport = [1280, 720]) {
	run = {id, about, lang, viewport, inputs: [], steps: [], shots: []}; runs.push(run); D.down = new Set();
	run.stored = {};
	if (lang) run.stored['simm-language'] = lang;
	if (change) run.stored['simm-save-v1'] = prepared(change);
	console.log(`run ${id}`);
}
function end() { run.page_errors = [...D.errors]; }
const atBench = s => { s.player = {...s.player, x: 1027, y: 952}; s.effects = {}; s.inCave = false; s.interior = null; s.inventory.herbs = 2; };
const atBronkings = s => { s.player = {...s.player, x: 1120, y: 995}; s.effects = {}; s.inCave = false; s.interior = null; };
const atCaveChest = s => { s.inCave = true; s.caveDiscovered = true; s.player = {...s.player, x: 752, y: 1596}; s.camera = 1; s.effects = {}; s.inventory.wood = 12; s.inventory.stone = 5; };
const inBoat = s => { const bx = Math.floor(5660 / 32), by = Math.floor(2096 / 32); s.buildings.push({type: 'boat', x: bx, y: by, id: 'boat-route'}); s.boatId = 'boat-route'; s.player = {...s.player, x: 5660, y: 2096}; s.effects = {}; };

// The arguments of the 12 calls, from the source text of src/game.js.
const vm = require('vm');
const gameText = fs.readFileSync(path.join(root, 'src/game.js'), 'utf8');
const lineOf = i => gameText.slice(0, i).split('\n').length;
const literal = s => vm.runInNewContext('(' + s + ')');
// The text inside the bracket that opens at index open, with quotes, templates
// and nesting skipped.
function inside(open) {
	const closeOf = {'(': ')', '[': ']', '{': '}'};
	const stack = [closeOf[gameText[open]]];
	let i = open + 1;
	while (i < gameText.length) {
		const c = gameText[i], top = stack[stack.length - 1];
		if (top === "'" || top === '"') { if (c === '\\') { i += 2; continue; } if (c === top) stack.pop(); i++; continue; }
		if (top === '`') { if (c === '\\') { i += 2; continue; } if (c === '`') stack.pop(); else if (c === '$' && gameText[i + 1] === '{') { stack.push('}'); i += 2; continue; } i++; continue; }
		if (c === "'" || c === '"' || c === '`') { stack.push(c); i++; continue; }
		if (closeOf[c]) { stack.push(closeOf[c]); i++; continue; }
		if (c === top) { stack.pop(); if (!stack.length) return gameText.slice(open + 1, i); i++; continue; }
		i++;
	}
	throw new Error('unbalanced at ' + open);
}
const quoted = t => [...t.matchAll(/'((?:[^'\\]|\\.)*)'/g)].map(m => literal("'" + m[1] + "'"));
const trTexts = t => [...t.matchAll(/\btr\('((?:[^'\\]|\\.)*)'\)/g)].map(m => literal("'" + m[1] + "'"));
const bodyOf = name => { const i = gameText.indexOf('function ' + name + '('); return inside(gameText.indexOf('{', gameText.indexOf(')', i))); };
const argOfCallAtLine = (line, head) => { let i = -1; for (const m of gameText.matchAll(new RegExp(head.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'))) if (lineOf(m.index) === line) { i = m.index; break; } if (i < 0) throw new Error('no ' + head + ' at ' + line); return inside(i + 2); }; // every head starts with tr(
function templateParts(t) { // t is the text between the backticks
	const parts = [], exprs = []; let last = 0;
	for (const m of t.matchAll(/\$\{([^}]*)\}/g)) { parts.push(t.slice(last, m.index)); exprs.push(m[1]); last = m.index + m[0].length; }
	parts.push(t.slice(last)); return {parts: parts.map(p => literal('`' + p + '`')), exprs};
}
function spec() {
	const descArg = argOfCallAtLine(262, 'tr(');
	const descObj = descArg.slice(descArg.indexOf('{'), descArg.indexOf('})[r.id]') + 1);
	const fallback = descArg.slice(descArg.indexOf('||') + 2);
	const notify = [];
	for (const m of gameText.matchAll(/\bnotify\(/g)) {
		if (gameText.slice(m.index - 9, m.index) === 'function ') continue;
		const arg = inside(m.index + 6), line = lineOf(m.index);
		let kind = 'expression', parts = null;
		if (/^tr\('((?:[^'\\]|\\.)*)'\)$/.test(arg)) kind = 'tr_text';
		else if (/^tr`[^`]*`$/.test(arg)) { kind = 'tr_template'; parts = templateParts(arg.slice(3, -1)); }
		else if (/^`[\s\S]*`$/.test(arg)) kind = 'template';
		notify.push({line, kind, arg, texts: trTexts(arg), parts});
	}
	return {
		tab_names: literal(/const tabNames=(\[[^\]]*\])/.exec(gameText)[1]),
		audio: {line: 23, arg: argOfCallAtLine(23, "tr($('audioButton')"), texts: null},
		filters: {line: 228, object: literal(/function filterLabel\(id\)\{return tr\(\((\{[^}]*\})\)/.exec(gameText)[1])},
		descriptions: {line: 262, object: literal(descObj), fallbacks: quoted(fallback)},
		volcano_hud: {line: 480, texts: quoted(argOfCallAtLine(480, 'tr(eruptionPhase(')).filter(s => s !== 'warning')},
		cave_label: {line: 826, texts: quoted(argOfCallAtLine(826, 'tr(lava?'))},
		volcano_world: {line: 828, texts: quoted(argOfCallAtLine(828, "tr(phase==='warning'?")).filter(s => s !== 'warning')},
		foods: literal(/const value=(\{banana:[^}]*\})\[food\]/.exec(gameText)[1]),
		block_texts: trTexts(bodyOf('recipeBlock')),
		placement_texts: trTexts(bodyOf('placement')),
		notify,
	};
}

const SPEC = spec();
SPEC.audio.texts = quoted(SPEC.audio.arg).filter(x => !['audioButton', 'aria-pressed', 'true'].includes(x));

// The 12 calls, run in the page. With full false only the static copy and the
// live page are read.
async function evalCalls(full) {
	return D.page.evaluate(async ({spec, full}) => {
		const m = await import('/src/i18n.js'), model = await import('/src/model.js');
		const pairs = new Map();
		const T = x => { const y = m.tr(x); pairs.set(x, y); return y; };
		const html = await (await fetch('/src/index.html')).text();
		const doc = new DOMParser().parseFromString(html, 'text/html');
		const pathOf = el => {
			const steps = [];
			while (el && el !== doc.body) {
				if (el.id) { steps.unshift('#' + CSS.escape(el.id)); return steps.join(' > '); }
				steps.unshift(el.tagName.toLowerCase() + ':nth-child(' + ([...el.parentElement.children].indexOf(el) + 1) + ')');
				el = el.parentElement;
			}
			steps.unshift('body'); return steps.join(' > ');
		};
		const texts = [], attrs = [];
		const walker = doc.createTreeWalker(doc.body, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement.closest('script,style,canvas') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
		while (walker.nextNode()) {
			const n = walker.currentNode;
			if (n.textContent.trim()) { const p = n.parentElement; texts.push({path: pathOf(p), index: [...p.childNodes].filter(c => c.nodeType === 3).indexOf(n), source: n.textContent}); }
		}
		for (const node of doc.querySelectorAll('[aria-label],[title]')) for (const attribute of ['aria-label', 'title']) if (node.hasAttribute(attribute)) attrs.push({path: pathOf(node), attribute, source: node.getAttribute(attribute)});
		const liveText = t => { const p = document.querySelector(t.path); const n = p ? [...p.childNodes].filter(c => c.nodeType === 3)[t.index] : null; return n ? n.textContent : null; };
		const liveAttr = a => { const e = document.querySelector(a.path); return e ? e.getAttribute(a.attribute) : null; };
		const out = {
			language: m.getLanguage(), lang: document.documentElement.lang,
			title: {source: doc.title, live: document.title},
			static_texts: texts.map(t => ({...t, live: liveText(t)})),
			static_attributes: attrs.map(a => ({...a, live: liveAttr(a)})),
			audio: {live: document.getElementById('audioButton').textContent, pressed: document.getElementById('audioButton').getAttribute('aria-pressed')},
		};
		if (!full) { out.static_texts.forEach(t => { t.expected = m.tr(t.source); }); out.static_attributes.forEach(a => { a.expected = m.tr(a.source); }); out.title.expected = m.tr(doc.title); return out; }
		const names = Object.fromEntries(Object.entries(model.names).map(([k, v]) => [k, T(v)]));
		const recipeNames = [...new Set(model.recipes.map(r => T(r.name)))];
		const item = (from, arg) => ({from, arg, out: T(arg)});
		const calls = [];
		calls.push({call: 1, line: 22, what: 'static attribute (aria-label, title)', items: attrs.map(a => item(a.path + ' [' + a.attribute + ']', a.source))});
		calls.push({call: 2, line: 22, what: 'static text and the page title', items: [...texts.map(t => item(t.path + ' text ' + t.index, t.source)), item('title', doc.title)]});
		calls.push({call: 3, line: 23, what: 'the sound button after a language change', items: spec.audio.texts.map(x => item('literal', x))});
		calls.push({call: 4, line: 59, what: 'tab names', items: spec.tab_names.map(x => item('tabNames', x))});
		const sites = [];
		for (const s of spec.notify) {
			const items = [];
			const add = (from, a) => items.push(item(from, a));
			if (s.kind === 'tr_text') add('tr text', T(s.texts[0]));
			else if (s.kind === 'tr_template') {
				const fill = vals => s.parts.parts.reduce((acc, p, i) => acc + p + (i < vals.length ? vals[i] : ''), '');
				const key = s.parts.exprs.join(',');
				if (key === 'r.name') for (const v of recipeNames) add('recipe ' + v, T(fill([v])));
				else if (key === 'names[id]') for (const [k, v] of Object.entries(names)) add('names.' + k, T(fill([v])));
				else if (key === 'names[food],value[0]') for (const [k, v] of Object.entries(spec.foods)) add('food ' + k, T(fill([names[k], String(v[0])])));
				else throw new Error('template ' + s.line + ' ' + key);
			} else if (s.kind === 'template' && s.line === 352) {
				for (const [k, v] of Object.entries(names)) { const base = '+7 ' + v.toLowerCase(); add('names.' + k, base); add('names.' + k + ' and a new skill point', base + T(s.texts[0])); }
			} else if (s.line === 60) {
				const t = s.texts; for (let c = 0; c < 4; c++) add('camera ' + c, T(t[0]) + T(t[1 + c]) + T(t[5]));
			} else if ([125, 349, 423, 631, 808].includes(s.line)) for (const x of s.texts) add('tr text', T(x));
			else if (s.line === 265) {
				for (const x of spec.block_texts) add('recipeBlock', x === 'Ehitus valmib p\u00e4eval' ? T(x) + ' 7' : x === 'Puudu: ' ? T(x) + '7 ' + names.wood : T(x));
				add('recipeBlock template, one missing', T('Puudu: 7 ' + names.wood));
				add('recipeBlock template, two missing', T('Puudu: 7 ' + names.wood + ', 7 ' + names.stone));
			} else if (s.line === 347) for (const [k, d] of Object.entries(model.forageDefs)) add('forage ' + k, '+' + d.quantity + ' ' + names[d.item].toLowerCase());
			else if (s.line === 451) for (const x of spec.placement_texts) add('placement', T(x));
			else if (s.line === 633) for (const L of [1, 2, 3]) add('floor ' + L, T(s.texts[0]) + L);
			else throw new Error('notify ' + s.line + ' ' + s.kind);
			sites.push({line: s.line, kind: s.kind, source: s.arg.slice(0, 160), items});
		}
		calls.push({call: 5, line: 123, what: 'notify: every call site', sites});
		calls.push({call: 6, line: 228, what: 'filter labels', items: Object.entries(spec.filters.object).map(([k, v]) => item('filter ' + k, v))});
		const desc = spec.descriptions, fb = desc.fallbacks;
		const descArg = r => desc.object[r.id] || (r.service ? fb[0] : r.build ? fb[1] : r.gear ? fb[2] : r.hand ? fb[3] : fb[4]);
		calls.push({call: 7, line: 262, what: 'recipe descriptions', items: [...model.recipes.map(r => item('recipe ' + r.id, descArg(r))), item('house service', descArg({id: 'house', service: true})),
			...Object.keys(desc.object).filter(k => !model.recipes.some(r => r.id === k)).map(k => item('description only ' + k, desc.object[k]))]});
		calls.push({call: 8, line: 480, what: 'volcano line in the HUD', items: spec.volcano_hud.texts.map(x => item('literal', x))});
		calls.push({call: 9, line: 605, what: 'NPC role, already through localizedData', items: model.npcData.map(n => item('npc ' + n.id, T(n.role)))});
		calls.push({call: 10, line: 809, what: 'house plan names', items: model.housePlans.map(p => item('level ' + p.level, p.name))});
		calls.push({call: 11, line: 826, what: 'cave label in the world', items: spec.cave_label.texts.map(x => item('literal', x))});
		calls.push({call: 12, line: 828, what: 'volcano label in the world', items: spec.volcano_world.texts.map(x => item('literal', x))});
		out.calls = calls;
		out.pairs = [...pairs.entries()];
		out.static_texts.forEach(t => { t.expected = pairs.get(t.source); }); out.static_attributes.forEach(a => { a.expected = pairs.get(a.source); }); out.title.expected = pairs.get(doc.title);
		return out;
	}, {spec: SPEC, full});
}

// The stick and the frame log.
async function axes(a) { input(['axes', a]); await D.page.evaluate(a => { window.__pad.axes = a.slice(); window.__pad.timestamp = performance.now(); }, a); }
async function hold(i, ms) { await button(i, true); await wait(ms); await button(i, false); await wait(250); }
async function stick(a, ms) { await axes(a); await wait(ms); await axes([0, 0, 0, 0]); await wait(200); }
async function logOn() {
	await D.page.evaluate(() => {
		window.__frames = []; window.__logging = true;
		const ids = ['modalContent', 'recipeList', 'recipeDetail', 'modalDetail'];
		const f = t => {
			const S = window.__simm, p = window.__pad, r = {t: Math.round(t * 10) / 10, lx: p.axes[0], ly: p.axes[1], ay: p.axes[3], up: p.buttons[12].pressed, down: p.buttons[13].pressed, menu: S.menuKind, index: S.menuIndex};
			for (const id of ids) { const e = document.getElementById(id); r[id] = e ? e.scrollTop : null; }
			window.__frames.push(r);
			if (window.__logging) requestAnimationFrame(f);
		};
		requestAnimationFrame(f);
	});
}
async function logOff() { run.frames = await D.page.evaluate(() => { window.__logging = false; return window.__frames; }); }
async function openPause() { await tap(PAD.menu); await wait(250); }

(async () => {
	// Runs 1 and 2: the 12 calls. English from the start; then Estonian from
	// the start, switched to English by the pad in the pause menu's language list.
	for (const lang of ['en', 'et']) {
		begin('tr_calls_' + lang, (lang === 'et' ? 'Estonian from the start, then English by the pad' : 'English from the start') + '. The save_pad_a save at the camp bench (1027, 952). The pad is in from the start; A continues.', lang, atBench);
		await open(run.stored, 'no-preference');
		await tap(PAD.a); await wait(600); await record('A: the save continues');
		run.boot = await evalCalls(true);
		console.log('  calls', run.boot.calls.length, 'pairs', run.boot.pairs.length);
		if (lang === 'et') {
			await openPause(); await tap(PAD.down); await tap(PAD.down); await tap(PAD.right); await tap(PAD.a); await wait(250);
			let r = await record('Menu, down, down, right, A: the language list');
			if (!r.focus || r.focus.language !== 'en') { await tap(PAD.down); r = await record('down to English'); }
			await tap(PAD.a); await wait(300); await record('A: English');
			await tap(PAD.b); await wait(250); await record('B');
			run.after_switch = await evalCalls(false);
		}
		end(); await close();
	}

	// Run 3: the right stick in the paused menus, English.
	begin('stick_en', 'English. The save_pad_a save at the camp bench (1027, 952) with 2 herbs added. The pad is in from the start; A continues. The right stick is held at 1, 0.5, 0.35, 0.3, 0.26, 0.25, 0.2, -0.35 and -1 in the journal, and at 1 and -1 in the other menus.', 'en', atBench);
	await open(run.stored, 'no-preference');
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.view); await wait(250); await record('View: the bag');
	await logOn();
	for (const name of ['journal', 'craft', 'build', 'skills', 'map']) {
		await tap(PAD.rb); await wait(300); await record('RB: ' + name);
		const values = name === 'journal' ? [1, 0.5, 0.35, 0.3, 0.26, 0.25, 0.2, -0.35] : [1];
		for (const ay of values) { await stick([0, 0, 0, ay], 500); await record(name + ': right stick ' + ay + ' for 500 ms'); }
		await stick([0, 0, 0, -1], 1500); await record(name + ': right stick -1 for 1500 ms');
		if (name === 'journal') { await stick([0, 0, 0, 1], 500); await shot('g7_42_journal_right_stick'); await record(name + ': right stick 1 again'); }
	}
	await logOff();
	await tap(PAD.b); await record('B');
	end(); await close();

	// Run 4: the d-pad and the left stick on the pages with no pad button.
	begin('pages_en', 'English. The save_pad_a save at the camp bench (1027, 952). The pad is in from the start; A continues. The d-pad and the left stick on the help page, the journal and the map.', 'en', atBench);
	await open(run.stored, 'no-preference');
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await logOn();
	await openPause(); await tap(PAD.down); await tap(PAD.a); await wait(300); await record('Menu, down, A: the help page');
	await tap(PAD.down); await record('help: down'); await tap(PAD.down); await record('help: down again');
	await hold(PAD.down, 1000); await record('help: down held 1000 ms');
	await tap(PAD.up); await record('help: up');
	await stick([0, -0.6, 0, 0], 600); await record('help: left stick up 0.6 for 600 ms');
	await stick([0, 0.35, 0, 0], 600); await record('help: left stick down 0.35 for 600 ms');
	await hold(PAD.up, 3000); await record('help: up held 3000 ms');
	await tap(PAD.b); await record('B');
	await tap(PAD.view); await wait(250); await tap(PAD.rb); await wait(300); await record('View, RB: the journal');
	await tap(PAD.down); await record('journal: down'); await hold(PAD.down, 600); await record('journal: down held 600 ms');
	await tap(PAD.lb); await tap(PAD.lb); await wait(300); await record('LB, LB: the map');
	await tap(PAD.down); await record('map: down'); await tap(PAD.up); await record('map: up');
	await logOff();
	await tap(PAD.b); await record('B');
	end(); await close();

	// Run 5: menus closed and opened again at a scroll above 0.
	begin('remember_en', 'English. The save_pad_a save at the camp bench (1027, 952) with 2 herbs added. The pad is in from the start; A continues. Crafting, building and the pause menu are left at a scroll above 0 and opened again.', 'en', atBench);
	await open(run.stored, 'no-preference');
	await tap(PAD.a); await wait(600); await record('A: the save continues');
	await tap(PAD.view); await wait(250); await tap(PAD.rb); await tap(PAD.rb); await wait(300); await record('View, RB, RB: crafting');
	for (let i = 1; i <= 8; i++) await tap(PAD.down);
	await record('crafting: down 8 times');
	await tap(PAD.b); await record('B: closed');
	await tap(PAD.view); await wait(250); await record('View: the bag');
	await tap(PAD.rb); await tap(PAD.rb); await wait(300); await record('RB, RB: crafting again');
	await shot('g7_43_crafting_opened_again');
	await tap(PAD.rb); await wait(300); await record('RB: building');
	for (let i = 1; i <= 6; i++) await tap(PAD.down);
	await record('building: down 6 times');
	await tap(PAD.lb); await wait(300); await record('LB: crafting from building');
	await tap(PAD.rb); await wait(300); await record('RB: building from crafting');
	await tap(PAD.b); await record('B: closed');
	await openPause(); await record('Menu: the pause menu');
	for (let i = 1; i <= 4; i++) await tap(PAD.down);
	await record('pause: down 4 times');
	await tap(PAD.b); await record('B: closed');
	await openPause(); await record('Menu: the pause menu again');
	await shot('g7_44_pause_opened_again');
	await tap(PAD.b); await record('B');
	end(); await close();

	const out = {
		about: 'GAME-007 eighth slice: the 12 tr calls whose argument is not a fixed text, run through the game\'s own tr in the page, and the pad\'s scroll of the paused menus, read from browser 0.6 (src/index.html served from this checkout) in headless Chromium by a synthetic pad.',
		chromium: D.browserVersion,
		sources: {'src/game.js': sha('src/game.js'), 'src/model.js': sha('src/model.js'), 'src/i18n.js': sha('src/i18n.js'), 'src/index.html': sha('src/index.html'), 'src/style.css': sha('src/style.css'), 'gameplay/GAME-007/fixtures/browser_saves.json': sha('gameplay/GAME-007/fixtures/browser_saves.json')},
		spec: SPEC,
		runs,
	};
	const ascii = JSON.stringify(out, null, 1).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
	fs.writeFileSync(path.join(__dirname, 'scroll_route.json'), ascii + '\n');
	console.log('wrote scroll_route.json', runs.length, 'runs', runs.reduce((n, r) => n + r.steps.length, 0), 'steps');
})().catch(e => { console.error(e); process.exit(1); });
