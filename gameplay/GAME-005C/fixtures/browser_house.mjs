// GAME-005C house, building and workbench crafting recorder.
//
// Runs the browser 0.6 code itself, frame by frame, on the scenarios in
// house_scenarios.json and writes what happened to browser_house.json next to
// this file. The Godot tests replay every scenario with house_rules.gd and
// compare each recorded frame.
//
// Read-only on src/. No packages, no network. Run with Node 22 from the
// repository root or anywhere else:
//   node gameplay/GAME-005C/fixtures/browser_house.mjs
//
// Built from the GAME-005B recorder (gameplay/GAME-005B/fixtures/
// browser_production.mjs); the page model and the harness are the same.
//
// What is real and what is a stand-in:
// - Real, imported from src/model.js: item names, tools, recipes, house plans,
//   orderHouse, completeHouse, homeState, homePlotTile, homePlotOccupied,
//   prefabHouse, prefabBlocked, houseExitPoint, findHouses, canAscend,
//   solidBuildingAt, craftItem, payNearby, availableInventory, nearbyChests,
//   addItem, usedSlots, gainXP, maxHealth, advanceTime, freshState and the rest
//   of the model functions the copied game code calls.
// - Real, copied at run time out of src/game.js as exact text (FUNCTIONS below):
//   the frame update, the key handlers, the pad reader, openModal with the
//   workbench menus (renderWorkbench, recipe detail, block reasons, filters),
//   activateRecipe, the menu cache, focus, move and activate functions,
//   closeModal, interact with getTarget, chooseTarget, interiorTarget and
//   extraInteract, the build cursor, buildPoint, placement and place,
//   rotateBuild, enterHouse, leaveHouse, the house service recipe,
//   finishHouseOrder, clearHomeSpace, blocked, shorePoint, resting until
//   morning, the defeat and the morning after it, and save. Each must be found
//   exactly once.
// - Copied statements (STATEMENTS below): the menu constants, the per-frame
//   call in frame(), the blur handler, the load merge, the bats built on load,
//   the six camp resources (game.js:91) and the clearing run after a load
//   (game.js:121).
// - Stand-ins: the page model (El below, as in GAME-005B); button positions,
//   which put every button of a menu in one column in page order; item icons
//   and menu art (empty); the terrain: the world edge, one pond, the desert
//   oasis and the sea east of WORLD.seaX for water(), and a 10 by 7 tile cave
//   room for dungeonBlocked; isSheltered and canStep; sound, toasts, refresh
//   and the HUD (logged or skipped); regrowResources and tickRainbow (no
//   regrowth or rainbow here); one extra tree in the yard of the house plot
//   (id 900) so the clearing on an order has something to clear, in place of
//   the generated forest; localStorage (an in-memory string); the 'hurt'
//   event, which sets the hearts to 0 as a hit would; the 'open' event, which
//   calls openModal(kind) as the tab bar would (changeTab itself is logged
//   only); the reload, which repeats the load steps of game.js:28-43,
//   :91 and :121 and start(); and a log line each time spawnZombies runs
//   ("unmodeled:night monsters"; the copied function still runs).

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const srcPath = f => path.join(root, 'src', f);
const model = await import('data:text/javascript;base64,' + Buffer.from(fs.readFileSync(srcPath('model.js'), 'utf8')).toString('base64'));
const gameText = fs.readFileSync(srcPath('game.js'), 'utf8');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(srcPath(f))).digest('hex');
const lineOf = (text, at) => text.slice(0, at).split('\n').length;

function matchBrace(text, open) {
	let depth = 0;
	for (let i = open; i < text.length; i++) {
		const ch = text[i];
		if (ch === '{') depth++;
		else if (ch === '}') { depth--; if (depth === 0) return i; }
	}
	throw new Error('unbalanced braces');
}
function extractFunction(name) {
	const needle = 'function ' + name + '(';
	const start = gameText.indexOf(needle);
	if (start < 0 || gameText.indexOf(needle, start + 1) >= 0) throw new Error('function not found once: ' + name);
	const end = matchBrace(gameText, gameText.indexOf('{', start));
	return {name, text: gameText.slice(start, end + 1), line: lineOf(gameText, start)};
}
function extractHandler(prefix) {
	const start = gameText.indexOf(prefix);
	if (start < 0 || gameText.indexOf(prefix, start + 1) >= 0) throw new Error('handler not found once: ' + prefix);
	const open = start + prefix.length - 1;
	const end = matchBrace(gameText, open);
	return {name: prefix, text: gameText.slice(open, end + 1), line: lineOf(gameText, start)};
}
function statement(needle) {
	const at = gameText.indexOf(needle);
	if (at < 0 || gameText.indexOf(needle, at + 1) >= 0) throw new Error('statement not found once: ' + needle);
	return {text: needle, line: lineOf(gameText, at)};
}
// A whole declaration that starts with prefix and ends at the first ';'.
function declaration(prefix) {
	const at = gameText.indexOf(prefix);
	if (at < 0 || gameText.indexOf(prefix, at + 1) >= 0) throw new Error('declaration not found once: ' + prefix);
	const end = gameText.indexOf(';', at);
	return {text: gameText.slice(at, end + 1), line: lineOf(gameText, at)};
}

const FUNCTIONS = ['rand', 'isOutside', 'save', 'selectTool', 'cycleTool', 'closeModal', 'respawnWildlife', 'showPickup', 'addOrDrop',
	'beginAction', 'endAction', 'attack', 'dropLoot', 'hitEntity', 'damagePlayer', 'beginDeath', 'updateDeath', 'spawnZombies',
	'slowed', 'moveEnemy', 'scaredByFire', 'moveAlienScene', 'updateAlien', 'updateArrows', 'update', 'readPad', 'updatePredator',
	'start', 'eat', 'sleepUntilMorning', 'finishHouseOrder', 'clearHomeSpace', 'lakeWaterNear',
	// GAME-005B: menus, recipes, the garden and interaction
	'openModal', 'drawTabs', 'renderWorkbench', 'recipeBlock', 'recipeOwned', 'activateRecipe', 'showRecipeDetail', 'recipeDescription',
	'inventoryPanel', 'recipeGroup', 'filterOptions', 'filterLabel', 'changeRecipeFilter', 'cacheMenu', 'focusMenu', 'moveMenu',
	'activateMenu', 'updateMenuDetail', 'costFor', 'nearStation', 'nearFire', 'nearBench', 'canPayLocal', 'missingMaterials',
	'gardenDescription', 'extraMenu', 'getTarget', 'chooseTarget', 'interiorTarget', 'interact', 'extraInteract', 'worldItems',
	'houseServiceRecipe', 'shorePoint',
	// GAME-005C: build mode, the prefab house and terrain blocking
	'rotateBuild', 'ensureBuildCursor', 'moveBuildCursor', 'buildPoint', 'placement', 'place', 'enterHouse', 'leaveHouse', 'blocked',
	'clearNPCSpace'].map(extractFunction);
const KEYDOWN = extractHandler("window.addEventListener('keydown',e=>{");
const KEYUP = extractHandler("window.addEventListener('keyup',e=>{");
const STATEMENTS = {
	workbench_kinds: declaration('const workbenchKinds='),
	recipe_filters: declaration('const recipeFilters='),
	basic_recipe_order: declaration('const basicRecipeOrder='),
	focused_recipe: declaration('let focusedRecipe='),
	recipe_actions: declaration('const recipeActions='),
	interior_build_ids: declaration('const interiorBuildIds='),
	main_tabs: declaration('const mainTabs='),
	tab_names: declaration('const tabNames='),
	menu_selections: statement('const menuSelections={};let chestOpen=null,gardenOpen=null,npcOpen=null,whaleGame=null,whaleHeld=false,worldTick=0;'),
	blur: statement("window.addEventListener('blur',()=>{keys={};charge=null;save();});"),
	frame_update: statement('if(!paused&&started&&assetsReady){update(dt,pad);'),
	bats_near: statement('for(let i=0;i<3;i++)bats.push({x:(29+i*2)*TILE,y:(21+i%3)*TILE,hp:1,phase:rand()*6.28,hit:0});'),
	bats_deep: statement('for(const [tx,ty]of[[14,29],[19,46],[46,46],[58,28],[54,12],[62,12]])bats.push({x:tx*32,y:ty*32,hp:2,phase:rand()*6.28,hit:0});'),
	bats_volcano: statement("for(const b of [...bats])bats.push({...b,caveKind:'volcano'});"),
	camp_resources: statement("for(const [id,x,y,type]of[[500,-95,60,'wood'],[501,98,45,'stone'],[502,-65,110,'berries'],[503,130,-35,'wood'],[504,-120,-45,'stone'],[505,65,150,'herbs']])resources.push({id,x:base.x+x,y:base.y+y,type,hp:3,alive:!state.depleted?.includes(id),removed:state.stumpsRemoved.includes(id)});"),
	load_clearing: statement('clearNPCSpace();clearHomeSpace();\n'),
	load_merge: statement("saveVersion=saved.version||1;Object.assign(state,saved.state);\n    state.inventory={...freshState().inventory,...saved.state.inventory};\n    state.skills={...freshState().skills,...saved.state.skills};\n    state.drops=state.drops||[];state.stumpsRemoved=state.stumpsRemoved||[];"),
};

// ---------- stand-in terrain, as in GAME-005 ----------
const ARENA = {
	pond: {x0: 1504, y0: 1088, x1: 1696, y1: 1280},
	oasis: {x: 110 * 32, y: 65 * 32, r: 56},
	cave_room: {x0: 64, y0: 64, x1: 2240, y1: 1600},
	pillar: {x0: 1152, y0: 768, x1: 1216, y1: 832},
	room: {x0: 64, y0: 64, x1: 320, y1: 256},
	sea_x: 164 * 32,
	yard_tree: {id: 900, x: 820, y: 1160, type: 'wood'},
};

// ---------- stand-in page model ----------
// Enough of a page for the menus: HTML strings are parsed into elements, the
// selectors the menu code uses are answered, and every button of the open menu
// gets a position in one column in page order (the button layout stand-in).
const pageText = String.raw`
const VOID=new Set(['br','img','input','hr','meta','link','source','wbr','area','col','embed','param','track']);
let activeEl=null;
class El{
 constructor(tag){this.tag=tag.toLowerCase();this.tagName=this.tag.toUpperCase();this.id='';this.attrs={};this.dataset={};this.classes=new Set();this.children=[];this.parent=null;this.disabled=false;this.onclick=null;this.open=false;this.scrollTop=0;this.style={};this.value=null;
  const el=this;this.classList={add:(...c)=>c.forEach(x=>el.classes.add(x)),remove:(...c)=>c.forEach(x=>el.classes.delete(x)),contains:c=>el.classes.has(c),toggle:(c,f)=>{const on=f===undefined?!el.classes.has(c):!!f;if(on)el.classes.add(c);else el.classes.delete(c);return on;}};}
 get className(){return [...this.classes].join(' ');} set className(v){this.classes=new Set(String(v).split(/\s+/).filter(Boolean));}
 setAttribute(k,v){v=String(v);if(k==='id')this.id=v;else if(k==='class')this.className=v;else if(k==='disabled')this.disabled=true;else if(k.startsWith('data-'))this.dataset[k.slice(5).replace(/-([a-z])/g,(m,c)=>c.toUpperCase())]=v;else if(k==='value')this.value=v;else this.attrs[k]=v;}
 getAttribute(k){return k==='id'?this.id:this.attrs[k]??null;}
 append(...nodes){for(const n of nodes){const node=typeof n==='string'?{text:n,parent:null}:n;if(node.parent&&node.parent.children)node.parent.children.splice(node.parent.children.indexOf(node),1);node.parent=this;this.children.push(node);}}
 appendChild(n){this.append(n);return n;}
 replaceChildren(...nodes){for(const c of this.children)c.parent=null;this.children=[];this.append(...nodes);}
 remove(){if(this.parent){this.parent.children.splice(this.parent.children.indexOf(this),1);this.parent=null;}}
 get textContent(){return this.children.map(c=>c instanceof El?c.textContent:c.text).join('');}
 set textContent(v){this.replaceChildren(String(v));}
 get innerHTML(){return this.children.map(serialize).join('');}
 set innerHTML(html){this.replaceChildren();parseInto(this,String(html));}
 *walk(){for(const c of this.children)if(c instanceof El){yield c;yield* c.walk();}}
 querySelectorAll(sel){const parts=parseSelector(sel);return [...this.walk()].filter(e=>parts.some(p=>matches(e,p)));}
 querySelector(sel){return this.querySelectorAll(sel)[0]||null;}
 closest(sel){const parts=parseSelector(sel);for(let e=this;e instanceof El;e=e.parent)if(parts.some(p=>matches(e,p)))return e;return null;}
 focus(){activeEl=this;}
 click(){if(!this.disabled&&this.onclick)this.onclick({preventDefault(){}});}
 addEventListener(){}
 getContext(){return CTX;}
 showModal(){this.open=true;}
 close(){this.open=false;}
 getBoundingClientRect(){const content=pageRoot.querySelector('#modalContent');if(this===content||this.dataset.menuScroll)return {top:-1e6,bottom:1e6,left:0,right:1e6,width:1e6,height:2e6};const all=content?content.querySelectorAll('button'):[];const i=all.indexOf(this);const top=i<0?-1000:i*40;return {top,bottom:top+32,left:0,right:300,width:300,height:32};}
}
const CTX=new Proxy({},{get:()=>()=>({addColorStop(){}}),set:()=>true});
function serialize(n){if(!(n instanceof El))return n.text;const a=[];if(n.id)a.push('id="'+n.id+'"');if(n.classes.size)a.push('class="'+n.className+'"');for(const[k,v]of Object.entries(n.dataset))a.push('data-'+k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase())+'="'+v+'"');for(const[k,v]of Object.entries(n.attrs))a.push(k+'="'+v+'"');if(n.value!==null)a.push('value="'+n.value+'"');if(n.disabled)a.push('disabled');const open='<'+n.tag+(a.length?' '+a.join(' '):'')+'>';return VOID.has(n.tag)?open:open+n.children.map(serialize).join('')+'</'+n.tag+'>';}
function parseInto(rootEl,html){const stack=[rootEl];const re=/<!--[\s\S]*?-->|<\/([a-zA-Z][\w-]*)\s*>|<([a-zA-Z][\w-]*)((?:[^>"']|"[^"]*"|'[^']*')*)>|[^<]+/g;let m;
 while((m=re.exec(html))){const top=stack[stack.length-1];
  if(m[0].startsWith('<!--'))continue;
  if(m[1]){const tag=m[1].toLowerCase();for(let i=stack.length-1;i>0;i--)if(stack[i].tag===tag){stack.length=i;break;}continue;}
  if(m[2]){const el=new El(m[2]);const attr=/([^\s=\/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g;let a;let rest=m[3]||'';const selfClose=/\/\s*$/.test(rest);while((a=attr.exec(rest)))el.setAttribute(a[1],a[2]??a[3]??a[4]??'');top.append(el);if(!VOID.has(el.tag)&&!selfClose)stack.push(el);continue;}
  top.append(m[0]);}
}
function parseSelector(sel){return sel.split(',').map(s=>{s=s.trim();const m=/^([a-z]+)?(?:\.([\w-]+))?(?:#([\w-]+))?(?:\[([\w-]+)\])?(:not\(:disabled\))?$/.exec(s);if(!m)throw new Error('selector not in the stand-in: '+s);return {tag:m[1],cls:m[2],id:m[3],attr:m[4],enabled:!!m[5]};});}
function matches(e,p){if(p.tag&&e.tag!==p.tag)return false;if(p.cls&&!e.classes.has(p.cls))return false;if(p.id&&e.id!==p.id)return false;if(p.attr){if(p.attr.startsWith('data-')){const k=p.attr.slice(5).replace(/-([a-z])/g,(x,c)=>c.toUpperCase());if(e.dataset[k]===undefined)return false;}else if(e.getAttribute(p.attr)===null)return false;}if(p.enabled&&e.disabled)return false;return true;}
const pageRoot=new El('body');
pageRoot.innerHTML='<dialog id="modal"><div id="modalEyebrow"></div><h2 id="modalTitle"></h2><div id="menuTabs"></div><div id="modalContent"></div><aside id="modalDetail" class="hidden"></aside><button id="closeModal">x</button><p class="modal-hint"></p></dialog><div id="deathOverlay" class="hidden"></div><div id="toast" class="hidden"></div><div id="controllerStatus"></div>';
const detached={};
const MISSING=new Set();
const $=id=>pageRoot.querySelector('#'+id)||(MISSING.add(id),detached[id]??=new El('div'));
const document={hidden:false,get activeElement(){return activeEl;},createElement:t=>new El(t),querySelector:s=>pageRoot.querySelector(s),querySelectorAll:s=>pageRoot.querySelectorAll(s)};
`;

// ---------- the harness: browser module scope rebuilt around the real text ----------
const IMPORTS = ['freshState', 'gainXP', 'addItem', 'maxHealth', 'bowStats', 'advanceTime', 'tickEffects', 'predatorIntent', 'creatureLoot',
	'creatureHealth', 'resetHostilesAfterDefeat', 'hostileTypes', 'rotateVector', 'dungeonSpawn', 'WORLD', 'STACK_SIZE', 'usePotion',
	'biomeAt', 'lavaAt', 'eruptionPhase', 'homeState', 'completeHouse', 'useInventoryItem', 'recipes', 'crops', 'plantCrop', 'cropProgress',
	'harvestCrop', 'craftItem', 'payNearby', 'availableInventory', 'nearbyChests', 'canPay', 'usedSlots', 'skills', 'canUpgrade', 'npcData',
	'prefabHouse', 'heightAt', 'forageDefs', 'homePlotOccupied', 'orderHouse', 'findHouses', 'canAscend', 'sceneBuildings', 'sameScene',
	'transferItem', 'dropItem', 'housePlans', 'houseExitPoint', 'homePlotTile', 'solidBuildingAt', 'prefabBlocked'];
for (const k of IMPORTS) if (!(k in model)) throw new Error('model.js does not export ' + k);

const harnessText = `
const {${IMPORTS.join(',')}}=M;
${pageText}
const TILE=32, W=WORLD.width, H=WORLD.height;
const base={x:31*TILE,y:29*TILE}, cave=WORLD.cave, meteor={x:45*TILE,y:27*TILE};
let seed=1742;
let state=freshState();
let saveFound=false,saveVersion=6;
let assetsReady=true;
let started=false,paused=false,last=0,elapsed=0,keys={},tool=0,buildType=null,rotation='auto',toastTime=0,actionCooldown=0,autosave=0,padPrevious={},menuIndex=0,menuKind=null,menuCache=[],menuDirection=null,menuRepeatAt=0;
let cliffHintUntil=0,buildCursor=null,buildDirection=null,buildRepeatAt=0,inputMode='mouse',targetLock=null;
const pickups=[];
let aim={x:1,y:0},charge=null,invulnerable=0,damageFlash=0,death=null,fishing=null,meteorFall=null;
const particles=[],resources=[],animals=[],zombies=[],bats=[],arrows=[];
${STATEMENTS.main_tabs.text}
${STATEMENTS.tab_names.text}
${STATEMENTS.menu_selections.text}
${STATEMENTS.workbench_kinds.text}
${STATEMENTS.recipe_filters.text}
${STATEMENTS.basic_recipe_order.text}
${STATEMENTS.focused_recipe.text}
${STATEMENTS.recipe_actions.text}
${STATEMENTS.interior_build_ids.text}
const canvas={_pointer:null,focus(){}};
let sheltered=false, nowMs=0, padState=null, stored=null, padReadAt=0;
const log=[];
const performance={now:()=>nowMs};
const navigator={getGamepads:()=>padState?[padState]:[]};
const localStorage={setItem(k,v){stored=v;log.push(['save']);},getItem(){return stored;}};
function water(x,y){if(x>=ARENA.sea_x)return true;if(x>=ARENA.pond.x0&&x<ARENA.pond.x1&&y>=ARENA.pond.y0&&y<ARENA.pond.y1)return true;const cx=(Math.floor(x/32)+.5)*32,cy=(Math.floor(y/32)+.5)*32;return Math.sqrt((cx-ARENA.oasis.x)*(cx-ARENA.oasis.x)+(cy-ARENA.oasis.y)*(cy-ARENA.oasis.y))<ARENA.oasis.r;}
function dungeonBlocked(x,y){const r=ARENA.cave_room,p=ARENA.pillar;return x<r.x0||y<r.y0||x>r.x1||y>r.y1||(x>=p.x0&&x<p.x1&&y>=p.y0&&y<p.y1);}
function isSheltered(){return sheltered;}
function canStep(){return true;}
function tr(s,...v){return Array.isArray(s)?s.reduce((a,p,i)=>a+p+(i<v.length?v[i]:''),''):s;}
function notify(m){log.push(['notify',m]);}
function sound(id){log.push(['sound',id]);}
function burst(){}
function refresh(){}
function updateHUD(){}
function updateQuestTracker(){}
function regrowResources(){}
function tickRainbow(){return false;}
function ensureDungeonChests(){return [];}
function recoverShorePosition(){}
function itemIcon(){return '';}
function paintMenuArt(){}
function paintDioramaIcons(){}
function openMain(){log.push(['openMain']);}
let bagFeedback='';
function alienCommand(){log.push(['alien']);}
function jump(){log.push(['jump']);}
function rotateCamera(){}
function setZoom(){}
function changeTab(){log.push(['changeTab']);}
function transferFocusedStack(){}
function beginFishing(){log.push(['fishing']);}
function collect(){log.push(['collect']);}
function changeLanguage(){}
let cameraZoom=1;
const names=localNames, tools=localTools;
${FUNCTIONS.map(f => f.text).join('\n')}
// spawnZombies runs as copied; the call is also logged, as the module logs it
// (zombies belong to GAME-005, not to this slice).
const copiedSpawnZombies=spawnZombies;spawnZombies=function(){log.push(['unmodeled','night monsters']);return copiedSpawnZombies();};
function buildResources(){resources.length=0;${STATEMENTS.camp_resources.text}resources.push({...ARENA.yard_tree,hp:3,alive:!state.depleted?.includes(ARENA.yard_tree.id),removed:state.stumpsRemoved.includes(ARENA.yard_tree.id)});}
const keydown=e=>${KEYDOWN.text};
const keyup=e=>${KEYUP.text};
const blurHandler=()=>{${STATEMENTS.blur.text.replace("window.addEventListener('blur',()=>{", '').replace('});', '')}};
function frameStandIn(dt){const pad=readPad();${STATEMENTS.frame_update.text}}}
function buildBats(){bats.length=0;${STATEMENTS.bats_near.text}${STATEMENTS.bats_deep.text}${STATEMENTS.bats_volcano.text}}
function reload(){
 const saved=JSON.parse(stored);const fresh=freshState();for(const k of Object.keys(state))delete state[k];Object.assign(state,fresh);
 state.player={x:base.x,y:base.y+64,face:1,walk:0};
 ${STATEMENTS.load_merge.text}
 if($('modal').open)$('modal').close();
 saveFound=true;started=false;paused=false;elapsed=0;keys={};tool=0;buildType=null;actionCooldown=0;autosave=0;padPrevious={};menuKind=null;menuCache=[];menuIndex=0;
 rotation='auto';buildCursor=null;buildDirection=null;buildRepeatAt=0;inputMode='mouse';menuDirection=null;menuRepeatAt=0;focusedRecipe=null;
 for(const k of Object.keys(recipeFilters))recipeFilters[k]='all';
 buildResources();${STATEMENTS.load_clearing.text}
 aim={x:1,y:0};charge=null;invulnerable=0;damageFlash=0;death=null;fishing=null;canvas._pointer=null;worldTick=0;targetLock=null;
 chestOpen=null;gardenOpen=null;npcOpen=null;for(const key of Object.keys(menuSelections))delete menuSelections[key];
 zombies.length=0;arrows.length=0;pickups.length=0;animals.length=0;
 seed=1742;buildBats();
 start();
}
// What the open menu shows: notes, progress bars, buttons, recipe rows and
// the recipe detail, read off the page model in page order.
function view(){
 if(!$('modal').open)return null;
 const content=$('modalContent'),out=[];
 for(const e of content.walk()){
  if(e.closest('.inventory-panel'))continue;
  if(e.tag==='p'&&(e.classes.has('build-note')||e.classes.has('recipe-state')||e.classes.has('recipe-location')||e.classes.has('recipe-capacity')||e.classes.has('recipe-description')||e.parent?.id==='recipeList'))out.push(['p',e.className,e.textContent]);
  else if(e.tag==='progress')out.push(['progress',Number(e.attrs.value??e.value)]);
  else if(e.tag==='h3'&&e.parent?.id==='recipeDetail')out.push(['h3',e.textContent]);
  else if(e.classes.has('material-line'))out.push(['m',e.querySelector('span').textContent,e.querySelector('b').textContent,e.classes.has('enough')?'enough':'missing']);
  else if(e.tag==='button'&&!e.dataset.pointerOnly){
   if(e.classes.has('recipe-choice'))out.push(['r',e.dataset.key,e.querySelector('strong').textContent,e.querySelector('small').textContent,e.querySelector('.recipe-indicator').textContent,e.dataset.available]);
   else out.push(['b',e.dataset.key??e.id,e.textContent,e.disabled?1:0]);
  }
 }
 return out;
}
function menuInfo(){
 const modal=$('modal');
 return {open:modal.open,kind:menuKind,cache:menuCache.map(b=>b.dataset.key??b.id),index:modal.open&&menuCache.length?menuIndex:null,
  active:!modal.open?null:activeEl===$('closeModal')?'close':activeEl?(activeEl.dataset.key??activeEl.id):null,
  eyebrow:modal.open?$('modalEyebrow').textContent:null,title:modal.open?$('modalTitle').textContent:null,hint:modal.open?document.querySelector('.modal-hint').textContent:null,
  filter:workbenchKinds.includes(menuKind)?recipeFilters[menuKind]:null,selections:Object.fromEntries(Object.entries(menuSelections).map(([k,v])=>[k,v.key??null]))};
}
return {
 get state(){return state;}, set state(v){state=v;},
 animals, zombies, bats, arrows, log, view, menuInfo, missing:MISSING,
 get aim(){return aim;}, set aim(v){aim=v;}, get death(){return death;}, get paused(){return paused;}, get autosave(){return autosave;},
 set started(v){started=v;}, set sheltered(v){sheltered=v;}, set nowMs(v){nowMs=v;}, set padState(v){padState=v;},
 set seed(v){seed=v;}, get gardenOpen(){return gardenOpen;},
 get buildType(){return buildType;}, get rotation(){return rotation;}, get buildCursor(){return buildCursor;}, get inputMode(){return inputMode;},
 resources, buildResources, placement, clearNPCSpace, clearHomeSpace, buildTypeSet(v){buildType=v;rotation='auto';},
 keydown, keyup, blurHandler, frameStandIn, reload, closeModal, openModal, buildBats, start, save, gardenDescription, cropProgress,
};`;

const localNames = model.names, localTools = model.tools;
const makeHarness = () => new Function('M', 'localNames', 'localTools', 'ARENA', harnessText)(model, localNames, localTools, ARENA);

// ---------- scenario runner ----------
const R = v => Math.round(v * 1e9) / 1e9;
const ITEMS = Object.keys(model.names);
function setup(h, s) {
	const st = h.state;
	st.player = {x: s.player[0], y: s.player[1], face: 1, walk: 0};
	st.meteorArrived = true; st.shelterFound = true; st.caveDiscovered = true;
	st.tools = s.tools || ['hand', 'axe'];
	Object.assign(st.skills, s.skills || {});
	for (const k of ['time', 'worldAge', 'day', 'bagSlots', 'hunger', 'xp', 'health']) if (s[k] !== undefined) st[k] = s[k];
	if (s.gear) st.gear = Object.assign({}, s.gear);
	if (s.home) st.home = {level: s.home.level, x: 24, y: 33, order: s.home.order ? Object.assign({}, s.home.order) : null};
	for (const [k, v] of Object.entries(s.inventory || {})) st.inventory[k] = v;
	for (const b of s.buildings || []) {
		const item = {type: b.type, x: b.x, y: b.y};
		if (b.fuel !== undefined) item.fuel = b.fuel;
		if (b.items) item.items = Object.assign({}, b.items);
		if (b.room) { item.room = b.room; item.level = b.level || 0; st.roomItems.push(item); } else st.buildings.push(item);
	}
	if (s.interior) st.interior = {id: s.interior.id, level: s.interior.level || 0, outside: model.houseExitPoint(model.prefabHouse(st))};
	if (s.inCave) { st.inCave = true; st.caveKind = 'forest'; }
	// The page load builds the resources and clears around the NPCs and the home (game.js:91, :121).
	h.buildResources();
	h.clearNPCSpace();
	h.clearHomeSpace();
	h.animals.length = 0;
	h.zombies.length = 0;
	h.seed = 1742;
	h.buildBats();
	h.seed = 1742;
	if (s.aim) h.aim = {x: s.aim[0], y: s.aim[1]};
	h.sheltered = !!s.sheltered;
	h.started = true;
}
function building(b) {
	const out = [b.type, b.x, b.y];
	const extra = {};
	if (b.room !== undefined) { extra.room = b.room; extra.level = b.level; }
	if (b.fuel !== undefined) extra.fuel = R(b.fuel);
	if (b.items !== undefined) extra.items = Object.fromEntries(Object.entries(b.items).filter(([, n]) => n));
	if (b.paidWood !== undefined) extra.paidWood = b.paidWood;
	if (b.rotation !== undefined) extra.rotation = b.rotation;
	if (b.open !== undefined) extra.open = b.open;
	out.push(extra);
	return out;
}
function snapshot(h, f, events) {
	const st = h.state;
	const home = model.homeState(st);
	return {
		f, p: [R(st.player.x), R(st.player.y)], paused: h.paused, dead: h.death ? R(h.death.time) : null, hp: st.health,
		maxhp: model.maxHealth(st), day: st.day, time: R(st.time), age: R(st.worldAge), nights: st.nightsSurvived,
		xp: st.xp, level: st.level, points: st.points,
		inv: Object.fromEntries(ITEMS.map(k => [k, st.inventory[k]])), slots: model.usedSlots(st), bag: st.bagSlots,
		tools: [...st.tools], gear: Object.assign({}, st.gear || {}),
		home: {level: home.level, order: home.order ? {level: home.order.level, readyDay: home.order.readyDay} : null},
		buildings: st.buildings.map(building), roomItems: st.roomItems.map(building),
		interior: st.interior ? {id: st.interior.id, level: st.interior.level, outside: [R(st.interior.outside.x), R(st.interior.outside.y)]} : null,
		build: h.buildType, rotation: h.rotation, cursor: h.buildCursor ? [h.buildCursor.x, h.buildCursor.y] : null, input: h.inputMode,
		res: h.resources.map(r => [r.id, r.alive, r.removed, st.regrowth[r.id] === undefined ? null : R(st.regrowth[r.id])]),
		beacon: !!st.beaconBuilt, autosave: R(h.autosave),
		menu: h.menuInfo(), view: h.view(),
		ev: events,
	};
}
function runScenario(s) {
	const h = makeHarness();
	setup(h, s.setup);
	const dt = 1 / (s.fps || 60);
	const every = s.every || 6;
	const frames = [];
	let pad = null;
	const byFrame = new Map();
	for (const e of s.events || []) { if (!byFrame.has(e.f)) byFrame.set(e.f, []); byFrame.get(e.f).push(e); }
	for (let f = 0; f < s.frames; f++) {
		h.log.length = 0;
		h.nowMs = f * dt * 1000;
		for (const e of byFrame.get(f) || []) {
			h.log.push(['input', e.do + (e.code ? ':' + e.code : '') + (e.kind ? ':' + e.kind : '') + (e.buttons ? ':' + e.buttons.join('+') : '') + (e.axes ? ':' + e.axes.join('/') : '')]);
			if (e.do === 'keydown') h.keydown({code: e.code, repeat: !!e.repeat, ctrlKey: false, metaKey: false, altKey: false, preventDefault() {}});
			else if (e.do === 'keyup') h.keyup({code: e.code});
			else if (e.do === 'pad') pad = {buttons: e.buttons || [], axes: e.axes || [0, 0, 0, 0]};
			else if (e.do === 'nopad') pad = null;
			else if (e.do === 'blur') h.blurHandler();
			else if (e.do === 'reload') h.reload();
			else if (e.do === 'hurt') h.state.health = 0;
			else if (e.do === 'open') h.openModal(e.kind);
			else throw new Error('unknown event ' + e.do);
		}
		h.padState = pad ? {connected: true, buttons: Array.from({length: 17}, (_, i) => ({pressed: pad.buttons.includes(i), value: pad.buttons.includes(i) ? 1 : 0})), axes: pad.axes} : null;
		h.frameStandIn(dt);
		const events = h.log.map(x => x.join(':'));
		if (f % every === 0 || f === s.frames - 1 || events.length) frames.push(snapshot(h, f, events));
	}
	for (const id of h.missing) offPage.add(id);
	return {id: s.id, frames: compact(frames)};
}
const offPage = new Set();
// Fields that rarely change are written as "=" when they equal the previous
// recorded frame's value; the Godot runner compacts its frames the same way.
const COMPACT = ['inv', 'tools', 'gear', 'home', 'buildings', 'roomItems', 'interior', 'res', 'menu', 'view'];
function compact(frames) {
	const prev = {};
	for (const f of frames) for (const k of COMPACT) {
		const s = JSON.stringify(f[k]);
		if (prev[k] === s) f[k] = '='; else prev[k] = s;
	}
	return frames;
}

// Placement probes: placement(x, y) asked directly for a list of tiles from one
// setup, without pressing anything. Each answer is the reason text ('' = valid).
function runProbe(pr) {
	const h = makeHarness();
	setup(h, pr.setup);
	const out = [];
	for (const type of pr.types) {
		h.buildTypeSet(type);
		for (const [gx, gy] of pr.tiles) out.push([type, gx, gy, h.placement((gx + .5) * 32, (gy + .5) * 32).reason]);
	}
	return {id: pr.id, answers: out};
}

const scenarios = JSON.parse(fs.readFileSync(path.join(here, 'house_scenarios.json'), 'utf8'));
const out = {
	about: 'Browser 0.6 house, building and workbench crafting, recorded by running the real src/ code frame by frame. Written by fixtures/browser_house.mjs.',
	node: process.version,
	sources: {'src/game.js': sha('game.js'), 'src/model.js': sha('model.js')},
	scenarios_sha256: crypto.createHash('sha256').update(fs.readFileSync(path.join(here, 'house_scenarios.json'))).digest('hex'),
	functions: FUNCTIONS.map(f => ({name: f.name, line: f.line, sha256: crypto.createHash('sha256').update(f.text).digest('hex')}))
		.concat([KEYDOWN, KEYUP].map(f => ({name: f.name.includes('keydown') ? 'keydown handler' : 'keyup handler', line: f.line, sha256: crypto.createHash('sha256').update(f.text).digest('hex')}))),
	statements: Object.fromEntries(Object.entries(STATEMENTS).map(([k, v]) => [k, {line: v.line}])),
	arena: ARENA,
	dt_note: 'Each scenario runs at a fixed frame time 1/fps. Inputs listed for a frame arrive before that frame.',
	names: model.names,
	recipes: model.recipes.map(r => Object.assign({}, r, {icon: undefined})),
	house_plans: model.housePlans,
	npcs: model.npcData.map(n => ({id: n.id, x: n.x, y: n.y})),
	results: scenarios.scenarios.map(runScenario),
	probes: (scenarios.probes || []).map(runProbe),
};
out.ids_off_page = [...offPage].sort();
// Escape every non-ASCII character so the file stays plain ASCII.
const json = JSON.stringify(out).replace(/[\u007f-\uffff]/g, c => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
fs.writeFileSync(path.join(here, 'browser_house.json'), json + '\n');
console.log('scenarios', out.results.length, 'frames', out.results.reduce((n, r) => n + r.frames.length, 0), 'probes',
	out.probes.reduce((n, p) => n + p.answers.length, 0), 'bytes', json.length,
	'sha256', crypto.createHash('sha256').update(json + '\n').digest('hex'));
