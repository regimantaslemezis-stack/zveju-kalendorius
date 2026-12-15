#!/usr/bin/env node
/* Patikros funkcijoms „Prieš užmesdamas“ ir „Pirmas kartas žvejyboje“.
   Paleidimas: node scripts/check_pre_first.js [kelias iki index.html] */
const fs = require('fs');
const path = process.argv[2] || 'app/src/main/assets/www/index.html';
const html = fs.readFileSync(path, 'utf8');
let code = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)]
  .map(m => m[1]).sort((a, b) => b.length - a.length)[0];
function makeEl() {
  const el = { children: [], style: {}, dataset: {},
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    setAttribute() {}, getAttribute() { return null; }, addEventListener() {},
    querySelectorAll() { return []; }, querySelector() { return null; },
    appendChild() {}, scrollIntoView() {}, focus() {}, click() {},
    textContent: '', innerHTML: '', value: '', placeholder: '', checked: false,
    disabled: false, options: [], selectedIndex: 0, files: [], hidden: false };
  return new Proxy(el, { get(t, p) { return p in t ? t[p] : undefined; },
                         set(t, p, v) { t[p] = v; return true; } });
}
const els = {};
global.document = { getElementById: id => els[id] || (els[id] = makeEl()),
  querySelectorAll: () => [], querySelector: () => null, addEventListener() {},
  createElement: () => makeEl(), activeElement: null, body: makeEl(),
  documentElement: makeEl(), visibilityState: 'visible' };
const store = { 'zveju-v2-lang': 'lt' };
global.localStorage = { getItem: k => k in store ? store[k] : null,
  setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
global.window = global; global.addEventListener = () => {};
global.removeEventListener = () => {}; global.scrollTo = () => {};
global.matchMedia = () => ({ matches: false, addEventListener() {} });
global.IntersectionObserver = class { observe() {} disconnect() {} };
global.navigator = { language: 'lt' };
global.fetch = () => Promise.reject(new Error('offline'));
global.requestAnimationFrame = f => f();
code += `
globalThis.__api = { renderPreCheck, renderFirst, T,
  setChosen: d => { chosen = d; }, setFish: f => { _argFish = f; },
  setWater: w => { _argWater = w; }, setWaters: w => { waters = w; },
  setLang: l => { LANG = l; } };`;
eval(code);
const api = global.__api;
let pass = 0, fail = 0;
function check(name, cond, extra) {
  if (cond) { pass++; console.log('OK   ' + name); }
  else { fail++; console.log('FAIL ' + name + (extra ? ' — ' + extra : '')); }
}
const lake = { code: 'TEST1', name: 'Testinis ežeras', municipality: 'Testo r.',
               type: 'Ežerai/tvenkiniai', leased: false, limited: false, lat: 55.9, lon: 23.3 };
const leased = { ...lake, code: 'TEST2', name: 'Išnuomotas ežeras', leased: true };
api.setWaters([lake, leased]);
store['zveju-v2-permits'] = JSON.stringify(
  [{ id: 'a', type: 'L05.1', exp: '2027-12-31', expHour: null, water: null }]);
store['zveju-v2-permits-migrated'] = '1';

/* vasario 1 d., lydeka draudžiama, žuvelė masalui draudžiama */
api.setWater(lake); api.setFish('Lydeka'); api.setChosen(new Date(2027, 1, 1, 12));
api.renderPreCheck();
let list = els.preList.innerHTML;
check('sąraše telkinys, data, žuvis, leidimas, masalas, įrankiai',
  ['Telkinys', 'Data', 'Žuvis', 'Leidimas', 'Masalas', 'Įrankiai'].every(x => list.includes(x)));
check('lydeka vasarį pažymėta ❌', list.includes('❌'));
check('žuvelės masalo įspėjimas vasarį', list.includes('Žuvelė masalui draudžiama'));
check('leidimas L05.1 galioja ✅', list.includes('L05.1 galioja iki 2027-12-31'));
check('rankiniai punktai su varnelėmis', (list.match(/data-pre=/g) || []).length === 5);
check('progresas rodomas', /Paruošta \d+\/\d+/.test(els.preProgress.textContent),
  els.preProgress.textContent);

/* išnuomotas telkinys be nuomininko leidimo */
api.setWater(leased); api.setFish('Karšis'); api.setChosen(new Date(2027, 6, 1, 12));
api.renderPreCheck();
list = els.preList.innerHTML;
check('išnuomotas: nuomininko taisyklių įspėjimas', list.includes('nuomininko taisyklės'));
check('išnuomotas: trūksta L05.2 ❌', list.includes('Trūksta leidimo L05.2'));
check('liepą žuvelės įspėjimo nėra', !list.includes('Žuvelė masalui draudžiama'));

/* bet kuri žuvis vasarį: draudžiamos išvardytos, natūralūs masalai */
api.setWater(lake); api.setFish('__any__'); api.setChosen(new Date(2027, 1, 1, 12));
api.renderPreCheck();
list = els.preList.innerHTML;
check('bet kuri žuvis: draudžiamos rūšys sąraše', list.includes('Draudžiamos rūšys'));
check('bet kuri žuvis: natūralių masalų įspėjimas', list.includes('natūralūs masalai draudžiami'));

/* be telkinio */
api.setWater(null); api.renderPreCheck();
check('be telkinio prašo pasirinkti', els.preList.innerHTML.includes('Pasirink telkinį'));

/* vedlys visomis kalbomis */
for (const lang of ['lt', 'uk', 'en', 'ru', 'pl']) {
  api.setLang(lang);
  const t = api.T();
  check(lang + ': pre + first tekstai',
    !!(t.pre && t.pre.h && t.pre.baitCheck && t.first && t.first.steps.length === 6 &&
       t.first.steps.every(s => s[0] && s[1].length > 30)));
  api.renderFirst();
  check(lang + ': vedlio žingsniai atvaizduoti',
    (els.firstSteps.innerHTML.match(/firststep/g) || []).length === 6);
  api.setWater(lake); api.setFish('Karšis'); api.setChosen(new Date(2027, 6, 1, 12));
  api.renderPreCheck();
  check(lang + ': patikros sąrašas atvaizduotas', els.preList.innerHTML.includes('data-pre='));
}
api.setLang('lt');
console.log('\n' + pass + ' OK, ' + fail + ' FAIL');
process.exit(fail ? 1 : 0);
