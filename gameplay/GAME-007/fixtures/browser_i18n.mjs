// GAME-007 fifth slice: localization, from the browser 0.6 code itself.
// tr and localizedData (src/i18n.js), the whole phrase table, every text that
// src/game.js passes to tr as a literal, and every string that localizedData
// translates from src/model.js.
//
// Read-only on src/. No packages, no network. Run with Node 22 from anywhere
// inside the repository:
//   node gameplay/GAME-007/fixtures/browser_i18n.mjs
// Output: browser_i18n.json next to this file (ASCII, non-ASCII escaped).
//
// What is real and what is a stand-in:
// - Real, imported: src/i18n.js (tr, setLanguage, getLanguage, localizedData)
//   and src/model.js (the data that src/game.js hands to localizedData).
// - Real, read as text: the phrase table, evaluated from the part of
//   src/i18n.js before "let language='en';" (the table is not exported), and
//   the tr calls in src/game.js, found by pattern with their line numbers.
// - Stand-in: localStorage, a plain object that records each write. For a
//   tagged template tr`...${x}...`, each ${...} is filled with "7", since the
//   real values are only known in play; the parts are listed as they stand.

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const i18nText = fs.readFileSync(srcPath('i18n.js'), 'utf8');
const modelText = fs.readFileSync(srcPath('model.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
let importCount = 0;
const asModule = text => import('data:text/javascript;base64,' + Buffer.from(text + '\n// ' + (importCount++)).toString('base64'));
const lineOf = (text, at) => text.slice(0, at).split('\n').length;
const asciiJson = v => JSON.stringify(v).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));

const writes = [];
globalThis.localStorage = {getItem: k => (k === 'simm-language' ? null : null), setItem(k, v) { writes.push([k, v]); }};
const I18N = await asModule(i18nText);
const M = await asModule(modelText);
const inLang = (lang, f) => { const was = I18N.getLanguage(); I18N.setLanguage(lang); try { return f(); } finally { I18N.setLanguage(was); } };
const en = v => inLang('en', () => I18N.tr(v));

// ---------- The table ----------
const tableEnd = i18nText.indexOf("let language='en';");
if (tableEnd < 0 || i18nText.indexOf("let language='en';", tableEnd + 1) >= 0) throw new Error('table end not found once');
const english = new Function(i18nText.slice(0, tableEnd).replace('const english', 'var english') + '\nreturn english;')();
const keys = Object.keys(english);
const order = [...keys].sort((a, b) => b.length - a.length);

// Keys written twice (a later Object.assign over an earlier key keeps the first place and the last value).
const literalKeys = [];
for (const m of i18nText.slice(0, tableEnd).matchAll(/"((?:[^"\\]|\\.)*)"\s*:/g)) literalKeys.push(JSON.parse('"' + m[1] + '"'));
const seen = new Map();
for (const k of literalKeys) seen.set(k, (seen.get(k) || 0) + 1);
const repeated = [...seen].filter(([, n]) => n > 1).map(([k, n]) => [k, n]);

const letter = /\p{L}/u;
const etLetters = /[\u00f5\u00e4\u00f6\u00fc\u0161\u017e\u00d5\u00c4\u00d6\u00dc\u0160\u017d]/u;
const englishWords = new Set();
for (const v of Object.values(english)) for (const w of v.match(/\p{L}+/gu) || []) englishWords.add(w.toLowerCase());
function judge(source, result) {
	const left = [];
	const sourceWords = new Set((source.replace(/<[^>]*>/g, ' ').match(/\p{L}+/gu) || []));
	for (const w of (result.replace(/<[^>]*>/g, ' ').match(/\p{L}+/gu) || [])) {
		if (w.length >= 3 && sourceWords.has(w) && !englishWords.has(w.toLowerCase()) && !left.includes(w)) left.push(w);
	}
	return {same: result === source && letter.test(source), et_letters: etLetters.test(result), left_words: left};
}

// Each key on its own, and which other keys a key contains.
const tableCases = keys.map(k => {
	const r = en(k);
	return [k, r, r === english[k]];
});
const contains = [];
for (const a of keys) for (const b of keys) if (a !== b && a.includes(b)) contains.push([a, b]);

// ---------- Designed cases for tr ----------
const T = (label, value, ...args) => ({label, value, args});
const designed = [
	T('empty', ''), T('null', null), T('undefined', undefined), T('a number', 5), T('zero', 0), T('false', false),
	T('a key', 'SELJAKOTT'), T('a key with punctuation', 'Tere tagasi, Simm!'),
	T('a key inside a text', 'Vaade: IDA \u00b7 Z/V v\u00f5i D-pad \u2190/\u2192'),
	T('a letter after the key', 'IDAS'), T('a letter before the key', 'xIDA'), T('an Estonian letter before the key', '\u00d5IDA'),
	T('an Estonian letter after the key', 'IDA\u00e4'), T('a digit after the key', 'IDA1'), T('a digit before the key', '1IDA'),
	T('an underscore next to the key', '_IDA_'), T('a hyphen next to the key', '-IDA-'),
	T('lower case', 'ida'), T('the key twice', 'IDA IDA'), T('the key twice with no space', 'IDAIDA'),
	T('two keys', 'P\u00d5HI v\u00f5i L\u00d5UNA'),
	T('a tag kept', '<b class="IDA">IDA</b>'), T('a title in a tag kept', '<span title="Sulge">Sulge</span>'),
	T('a tag between two keys', 'IDA<br>L\u00d5UNA'), T('a lone < before a key', 'a < IDA'),
	T('a text that starts with < and has no >', '<3 IDA'), T('a > with no <', 'IDA > L\u00d5UNA'),
	T('an empty tag', '<>IDA'), T('a tag with a key as its name', '<IDA>'),
	T('a newline', 'IDA\nL\u00d5UNA'), T('an emoji before a key', '\u{1F600}IDA'), T('a non-breaking space', 'IDA\u00a0L\u00d5UNA'),
	T('an array with arguments', ['Sul on ', ' ja ', ''], 3, 'IDA'), T('an array with too few arguments', ['IDA ', ' L\u00d5UNA ', ''], 1),
	T('an array with an argument that is a key', ['', ''], 'IDA'), T('an array with null', ['x', ''], null),
];
// Longest first: pairs where one key holds another, checked inside a longer text.
for (const [a, b] of contains.slice(0, 40)) designed.push(T('longer key ' + JSON.stringify(a).slice(0, 30) + ' holds ' + JSON.stringify(b).slice(0, 20), '\u00bb' + a + '\u00ab'));
const trCases = designed.map(c => {
	const run = lang => inLang(lang, () => (Array.isArray(c.value) ? I18N.tr(c.value, ...c.args) : I18N.tr(c.value)));
	// The golden file's look at each result, from the text tr joins first.
	const source = Array.isArray(c.value) ? c.value.reduce((s, part, i) => s + part + (i < c.args.length ? c.args[i] : ''), '') : String(c.value ?? '');
	return {label: c.label, value: c.value === undefined ? {undefined: true} : c.value, args: c.args, et: run('et'), en: run('en'), look: judge(source, run('en'))};
});

// ---------- Every literal text src/game.js passes to tr ----------
const gameTexts = [];
for (const m of gameText.matchAll(/\btr\('((?:[^'\\]|\\.)*)'\)/g)) {
	const source = new Function("return '" + m[1] + "';")();
	gameTexts.push({line: lineOf(gameText, m.index), kind: 'literal', source});
}
function templateParts(at) {
	// at points at the backtick after tr. Split on ${...} with nested braces.
	const parts = [];
	let cur = '', i = at + 1;
	while (i < gameText.length) {
		const ch = gameText[i];
		if (ch === '\\') { cur += gameText.slice(i, i + 2); i += 2; continue; }
		if (ch === '`') break;
		if (ch === '$' && gameText[i + 1] === '{') {
			parts.push(cur); cur = '';
			let depth = 1; i += 2;
			while (depth > 0) { if (gameText[i] === '{') depth++; else if (gameText[i] === '}') depth--; i++; }
			continue;
		}
		cur += ch; i++;
	}
	parts.push(cur);
	return parts.map(p => new Function('return `' + p + '`;')());
}
for (const m of gameText.matchAll(/\btr`/g)) {
	const parts = templateParts(m.index + 2);
	gameTexts.push({line: lineOf(gameText, m.index), kind: 'template', parts, filled: '7'});
}
const otherCalls = [];
for (const m of gameText.matchAll(/\btr\((?!')/g)) otherCalls.push({line: lineOf(gameText, m.index), text: gameText.slice(m.index, m.index + 50)});
for (const g of gameTexts) {
	const source = g.kind === 'literal' ? g.source : g.parts.reduce((s, p, i) => s + p + (i < g.parts.length - 1 ? '7' : ''), '');
	g.en = g.kind === 'literal' ? en(g.source) : inLang('en', () => I18N.tr(g.parts, ...g.parts.slice(1).map(() => '7')));
	g.et = g.kind === 'literal' ? inLang('et', () => I18N.tr(g.source)) : inLang('et', () => I18N.tr(g.parts, ...g.parts.slice(1).map(() => '7')));
	Object.assign(g, judge(source, g.en));
}

// ---------- The data that localizedData translates ----------
const dataSets = {
	names: M.names, tools: M.tools, recipes: M.recipes, skills: M.skills,
	crops: Object.values(M.crops), npcData: M.npcData, forageDefs: Object.values(M.forageDefs),
	questSteps: M.questSteps(M.freshState()), firstPickaxeStep: [M.firstPickaxeStep(M.freshState())],
};
const cropIds = Object.keys(M.crops), forageIds = Object.keys(M.forageDefs);
const dataTexts = [];
const nested = [];
for (const [set, value] of Object.entries(dataSets)) {
	const rows = Array.isArray(value) ? value : [value];
	rows.forEach((row, i) => {
		const id = set === 'crops' ? cropIds[i] : set === 'forageDefs' ? forageIds[i] : (row.id ?? i);
		for (const [field, item] of Object.entries(row)) {
			if (typeof item === 'string') {
				const r = en(item);
				dataTexts.push({set, id, field, source: item, en: r, ...judge(item, r)});
			} else if (item && typeof item === 'object') {
				const strings = JSON.stringify(item).match(/"(?:[^"\\]|\\.)*"/g) || [];
				const texts = strings.map(s => JSON.parse(s)).filter(s => letter.test(s) && !Object.keys(item).includes(s));
				if (texts.length) nested.push({set, id, field, texts: texts.slice(0, 6)});
			}
		}
	});
}

// ---------- localizedData's behaviour ----------
const ld = [];
{
	const source = {id: 'x', name: 'IDA', count: 3, cost: {wood: 2}, list: ['IDA'], inner: {name: 'IDA'}};
	const out = I18N.localizedData(source);
	const reads = [];
	for (const lang of ['et', 'en', 'et']) inLang(lang, () => reads.push([lang, out.name, out.id, out.count]));
	ld.push({label: 'a getter per string, read again in each language', reads,
		keys: Object.keys(out), cost_same_object: out.cost === source.cost, list_same_object: out.list === source.list,
		inner_name_en: inLang('en', () => out.inner.name), list_en: inLang('en', () => out.list[0]),
		enumerable: Object.keys(out).includes('name'), writable: (() => { try { out.name = 'y'; return out.name === 'y'; } catch { return 'throws'; } })()});
	const arr = I18N.localizedData([{name: 'IDA'}, {name: 'L\u00d5UNA'}]);
	ld.push({label: 'an array is mapped item by item', is_array: Array.isArray(arr), en: inLang('en', () => arr.map(a => a.name)), et: inLang('et', () => arr.map(a => a.name))});
	const names = I18N.localizedData({a: 'IDA', b: 'Kirves'});
	ld.push({label: 'an object of strings', en: inLang('en', () => [names.a, names.b]), et: inLang('et', () => [names.a, names.b])});
}

// ---------- The cache ----------
const cache = {};
{
	// Results with the cache warm equal the first results; after 1,501 new texts the cache is cleared and the results are the same.
	const firstPass = gameTexts.filter(g => g.kind === 'literal').map(g => en(g.source));
	const secondPass = gameTexts.filter(g => g.kind === 'literal').map(g => en(g.source));
	for (let i = 0; i < 1601; i++) en('IDA ' + i);
	const thirdPass = gameTexts.filter(g => g.kind === 'literal').map(g => en(g.source));
	cache.same_with_cache = JSON.stringify(firstPass) === JSON.stringify(secondPass);
	cache.same_after_clear = JSON.stringify(firstPass) === JSON.stringify(thirdPass);
	cache.limit_in_source = /translations\.size>1500\)translations\.clear\(\)/.test(i18nText);
}

// ---------- The stored language ----------
const language = [];
for (const v of ['et', 'en', 'EN', 'fr', '', null]) {
	writes.length = 0;
	I18N.setLanguage(v);
	language.push({set: v, language: I18N.getLanguage(), stored: [...writes]});
}
I18N.setLanguage('en');

const sum = (rows, f) => rows.filter(f).length;
const out = {
	about: 'GAME-007 fifth slice golden file: tr and localizedData from src/i18n.js, the phrase table, every literal text src/game.js passes to tr and every string localizedData translates from src/model.js, run in Node.',
	sources: Object.fromEntries(['game.js', 'i18n.js', 'model.js', 'index.html'].map(f => ['src/' + f, sha(f)])),
	node: process.version,
	table: keys.map(k => [k, english[k]]),
	order,
	repeated_keys: repeated,
	table_cases: tableCases,
	contains,
	tr_cases: trCases,
	game_texts: gameTexts,
	other_calls: otherCalls,
	data_texts: dataTexts,
	nested_strings: nested,
	localized_data: ld,
	cache,
	language,
	counts: {
		table: keys.length, literal_calls: sum(gameTexts, g => g.kind === 'literal'), template_calls: sum(gameTexts, g => g.kind === 'template'), other_calls: otherCalls.length,
		game_same: sum(gameTexts, g => g.same), game_et_letters: sum(gameTexts, g => g.et_letters), game_left_words: sum(gameTexts, g => g.left_words.length > 0),
		data_texts: dataTexts.length, data_same: sum(dataTexts, g => g.same), data_et_letters: sum(dataTexts, g => g.et_letters), data_left_words: sum(dataTexts, g => g.left_words.length > 0),
		table_self: sum(tableCases, t => t[2]), contains: contains.length,
	},
};
fs.writeFileSync(path.join(here, 'browser_i18n.json'), asciiJson(out) + '\n');
console.log(JSON.stringify(out.counts));
