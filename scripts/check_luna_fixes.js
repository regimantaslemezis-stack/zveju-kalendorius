#!/usr/bin/env node
/* Patikros Luna radinių pataisymams (2026-12-15):
   1) leidimo galiojimo valanda ir atsargus verdiktas pabaigos dieną;
   2) „bet kuri žuvis“ antraštė, kai yra draudžiamų rūšių;
   3) GPS vietos amžius ir senos vietos įspėjimas;
   5) šamo draudimo riba: balandžio 1 d. draudžiama, balandžio 2 d. galima
      (D1-14: draudimas galioja ir pirmąją, ir paskutiniąją dieną imtinai).
   Paleidimas: node scripts/check_luna_fixes.js [kelias iki index.html] */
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
    disabled: false, options: [], selectedIndex: 0, files: [] };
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
globalThis.__api = { argVerdict, status, species, findPermit, permitStateOn,
  normalizePermit, gpsAgeHtml, T,
  setChosen: d => { chosen = d; }, setFish: f => { _argFish = f; },
  setWaters: w => { waters = w; }, setLang: l => { LANG = l; } };`;
eval(code);
const api = global.__api;

let pass = 0, fail = 0;
function check(name, cond, extra) {
  if (cond) { pass++; console.log('OK   ' + name); }
  else { fail++; console.log('FAIL ' + name + (extra ? ' — ' + extra : '')); }
}
const iso = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') +
                 '-' + String(d.getDate()).padStart(2, '0');
const today = new Date(); today.setHours(12, 0, 0, 0);
const tomorrow = new Date(today); tomorrow.setDate(tomorrow.getDate() + 1);
const yesterday = new Date(today); yesterday.setDate(yesterday.getDate() - 1);
const lake = { code: 'TEST1', name: 'Testinis ežeras', municipality: 'Testo r.',
               type: 'Ežerai/tvenkiniai', leased: false, limited: false, lat: 55.9, lon: 23.3 };
api.setWaters([lake]);

function setPermits(list) {
  store['zveju-v2-permits'] = JSON.stringify(list);
  store['zveju-v2-permits-migrated'] = '1';
  delete store['zveju-v2-free-right'];
}
const permit = (exp, expHour) => ({ id: 'p-' + exp + '-' + expHour, type: 'L05.1', exp, expHour, water: null });

/* --- 5) šamo riba --- */
const samas = api.species.find(f => f.name === 'Šamas');
check('šamas balandžio 1 d. draudžiamas',
  api.status(samas, new Date(2027, 3, 1, 12))[0] === 'bad');
check('šamas balandžio 2 d. galima',
  api.status(samas, new Date(2027, 3, 2, 12))[0] !== 'bad');
check('šamas spalio 31 d. galima',
  api.status(samas, new Date(2027, 9, 31, 12))[0] !== 'bad');
check('šamas lapkričio 1 d. draudžiamas',
  api.status(samas, new Date(2027, 10, 1, 12))[0] === 'bad');

/* --- 1) leidimo valanda --- */
check('normalizePermit atmeta expHour=24',
  api.normalizePermit(permit(iso(today), 24)).expHour === null);
check('normalizePermit atmeta expHour="14"',
  api.normalizePermit(permit(iso(today), '14')).expHour === null);
check('normalizePermit senas įrašas be valandos',
  api.normalizePermit({ id: 'x', type: 'L05.1', exp: iso(today), water: null }).expHour === null);
check('pabaiga rytoj be valandos = valid',
  api.permitStateOn(permit(iso(tomorrow), null), iso(today)) === 'valid');
check('pabaiga vakar = expired',
  api.permitStateOn(permit(iso(yesterday), 23), iso(today)) === 'expired');
check('pabaiga šiandien be valandos = uncertain',
  api.permitStateOn(permit(iso(today), null), iso(today)) === 'uncertain');
const nowH = new Date().getHours();
if (nowH < 23) check('pabaiga šiandien vėlesnę valandą = valid',
  api.permitStateOn(permit(iso(today), nowH + 1), iso(today)) === 'valid');
if (nowH > 0) check('pabaiga šiandien ankstesnę valandą = expired',
  api.permitStateOn(permit(iso(today), nowH - 1), iso(today)) === 'expired');
check('pabaigos diena ateityje su valanda = uncertain',
  api.permitStateOn(permit(iso(tomorrow), 10), iso(tomorrow)) === 'uncertain');

/* verdiktas: pabaiga šiandien be valandos -> caution, ne good */
api.setChosen(today); api.setFish('Karšis');
setPermits([permit(iso(today), null)]);
let v = api.argVerdict(lake);
check('verdiktas pabaigos dieną be valandos = caution', v.cls === 'caution', v.cls + ' ' + v.verdict);
check('verdikto antraštė apie valandą', /valand/.test(v.verdict), v.verdict);
/* galiojantis leidimas rytoj -> good (karšis be draudimo; jei draudimas, praleidžiame) */
if (api.status(api.species.find(f => f.name === 'Karšis'), today)[0] === 'ok') {
  setPermits([permit(iso(tomorrow), null)]);
  v = api.argVerdict(lake);
  check('verdiktas su galiojančiu leidimu = good', v.cls === 'good', v.cls + ' ' + v.verdict);
  /* keli įrašai: pasibaigęs + galiojantis -> good */
  setPermits([permit(iso(yesterday), null), permit(iso(tomorrow), null)]);
  v = api.argVerdict(lake);
  check('pasibaigęs + galiojantis leidimas = good', v.cls === 'good', v.cls + ' ' + v.verdict);
}

/* --- 2) bet kuri žuvis --- */
api.setChosen(new Date(2027, 1, 1, 12)); /* vasario 1 d.: lydekų draudimas */
api.setFish('__any__');
setPermits([permit('2027-12-31', null)]);
v = api.argVerdict(lake);
check('bet kuri žuvis vasario 1 d. = caution', v.cls === 'caution', v.cls + ' ' + v.verdict);
check('antraštė „Galima, bet ne visas rūšis“',
  v.verdict.includes('Galima, bet ne visas rūšis'), v.verdict);
check('priežastyje išvardytos draudžiamos rūšys', /Lydeka/.test(v.reason), v.reason);
/* diena be draudžiamų rūšių -> good (specialios lieka priežastyje) */
let cleanDay = null;
for (let m = 0; m < 12 && !cleanDay; m++) for (let d = 1; d <= 28; d++) {
  const dt = new Date(2027, m, d, 12);
  if (['02-16', '03-11', '07-06', '08-15'].includes(iso(dt).slice(5))) continue;
  if (!api.species.some(f => f.special !== 'protected' && api.status(f, dt)[0] === 'bad')) cleanDay = dt;
}
if (cleanDay) {
  api.setChosen(cleanDay);
  v = api.argVerdict(lake);
  check('bet kuri žuvis švarią dieną = good (' + iso(cleanDay) + ')',
    v.cls === 'good', v.cls + ' ' + v.verdict);
} else console.log('SKIP dienos be draudžiamų rūšių nėra');
/* visos kalbos turi anyYesBut */
for (const lang of ['lt', 'uk', 'en', 'ru', 'pl']) {
  api.setLang(lang);
  const t = api.T();
  check(lang + ': anyYesBut + hourVerdict + gpsOld',
    !!(t.arg.anyYesBut && t.pakB.hourVerdict && t.pakB.hourLabel && t.gpsOld && t.gpsAge));
}
api.setLang('lt');

/* --- 3) GPS amžius --- */
global.onLocationResult(55.9, 23.3, 3600);
let ageHtml = api.gpsAgeHtml(api.T());
check('GPS prieš 60 min. = įspėjimas apie seną vietą',
  /sena/.test(ageHtml) && /60/.test(ageHtml), ageHtml);
global.onLocationResult(55.9, 23.3, 120);
ageHtml = api.gpsAgeHtml(api.T());
check('GPS prieš 2 min. = amžius be įspėjimo',
  /2 min/.test(ageHtml) && !/sena/.test(ageHtml), ageHtml);
global.onLocationResult(55.9, 23.3, undefined);
ageHtml = api.gpsAgeHtml(api.T());
check('GPS amžius nežinomas = įspėjimas', /nežinomas/.test(ageHtml), ageHtml);
global.onLocationResult(55.9, 23.3, -5);
ageHtml = api.gpsAgeHtml(api.T());
check('GPS neigiamas amžius = nežinomas', /nežinomas/.test(ageHtml), ageHtml);

console.log('\n' + pass + ' OK, ' + fail + ' FAIL');
process.exit(fail ? 1 : 0);
