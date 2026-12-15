#!/usr/bin/env node
/* Struktūros pergrupavimo patikros: viena „Ar galiu“ kortelė, skirtukų tvarka,
   Žuvys|Metai perjungiklis, 3 rankinės varnelės, Mano/nustatymų dubliai.
   Paleidimas: node scripts/check_restructure.js [kelias iki index.html]
   Axe paleidžiama, jei pasiekiami jsdom ir axe-core (NODE_PATH). */
const fs = require('fs');
const path = process.argv[2] || 'app/src/main/assets/www/index.html';
const html = fs.readFileSync(path, 'utf8');
let pass = 0, fail = 0;
function check(name, cond, extra) {
  if (cond) { pass++; console.log('OK   ' + name); }
  else { fail++; console.log('FAIL ' + name + (extra ? ' — ' + extra : '')); }
}
const count = (re) => (html.match(re) || []).length;
const idx = (s) => html.indexOf(s);

/* Viena „Ar galiu“ kortelė, hero be CTA dublių */
check('nėra namų kortelės dubliavimo', !html.includes('id="homeCard"') && !html.includes('id="homeWrap"'));
check('nėra hero CTA mygtukų', !html.includes('ctaPermitBtn') && !html.includes('class="cta"'));
check('viena argaliu kortelė', count(/class="card argaliu/g) === 1);
check('preBtn prieš shoreBtn Šiandien', idx('id="preBtn"') > 0 && idx('id="preBtn"') < idx('id="shoreBtn"'));
check('firstBtn Šiandien po preCard', idx('id="firstBtn"') > idx('id="preCard"'));

/* Skirtukų tvarka navigacijoje */
const nav = html.slice(idx('<nav class="nav">'), idx('</nav>'));
const tabs = [...nav.matchAll(/data-tab="(\w+)"/g)].map(m => m[1]);
check('skirtukai Šiandien→Telkinys→Žuvys→Mano',
  JSON.stringify(tabs.filter(t => ['siandien','telkinys','zuvys','mano'].includes(t))
    .filter((t,i,a) => a.indexOf(t) === i)) === JSON.stringify(['siandien','telkinys','zuvys','mano']),
  tabs.join(','));

/* Žuvys|Metai perjungiklis, įrankių mygtukas viršuje */
check('perjungiklis abiejose sekcijose', count(/data-viewtab="metai"/g) === 2 && count(/data-viewtab="zuvys"/g) === 2);
const zuv = html.slice(idx('<section id="zuvys"'), idx('<section id="metai"'));
check('Įrankiai ir masalai Žuvys viršuje', zuv.includes('id="gearJumpBtn"') &&
  zuv.indexOf('gearJumpBtn') < zuv.indexOf('fishFilters'));
check('Pirmas kartas ne Žuvys sekcijoje', !zuv.includes('firstBtn'));

/* Mano tvarka ir dubliai */
const mano = html.slice(idx('<section id="mano"'), idx('<footer'));
const cards = [...mano.matchAll(/class="card" id="(\w+)"/g)].map(m => m[1]);
check('Mano: leidimai, mėgstami, vietos, atvirkštinė, priminimai',
  JSON.stringify(cards) === JSON.stringify(['ticketCard','setFreeCard','favCard','spotCard','revCard','remCard']),
  cards.join(','));
const lei = html.slice(idx('<section id="leidimai"'), idx('<section id="mano"'));
check('atvirkštinė paieška tik Mano', !lei.includes('revCard') && mano.includes('revCard'));
check('kainų mygtukas Mano', mano.includes('id="pricesBtnMano"'));
const settings = html.slice(idx('id="settingsOverlay"'), idx('id="inspOverlay"'));
check('nustatymuose nėra priminimų varnelės', !settings.includes('id="remEnabled"'));
check('nustatymuose tik nuoroda į priminimus', settings.includes('id="setRemGo"'));
check('priminimų varnelė Mano', mano.includes('id="remEnabled"'));
check('nemokama teisė prie Mano leidimų', mano.includes('id="freeRight"') && !settings.includes('id="freeRight"'));

/* 3 rankinės varnelės kode */
check('3 rankinės varnelės', html.includes("'permitCarry'") && html.includes("'gearOk'") && html.includes("'baitOk'"));
check('senų varnelių migravimas', html.includes("['gear1','gear2','gear3']") && html.includes("['bait1','bait2']"));
check('progresas x/3 (manual.length)', html.includes('let total=manual.length'));

(async () => {
  let JSDOM, axeSource;
  try {
    ({ JSDOM } = require('jsdom'));
    axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
  } catch (e) {
    console.log('SKIP jsdom/axe nepasiekiami: ' + e.message);
    console.log('\n' + pass + ' OK, ' + fail + ' FAIL');
    process.exit(fail ? 1 : 0);
  }
  const errors = [];
  const { VirtualConsole } = require('jsdom');
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => { if (!/Could not load|fetch|Not implemented/.test(String(e.message))) errors.push(String(e.message)); });
  const dom = new JSDOM(html, { url: 'https://appassets.androidplatform.net/', runScripts: 'dangerously',
    pretendToBeVisual: true, virtualConsole: vc });
  await new Promise(r => setTimeout(r, 800));
  const d = dom.window.document;
  check('jsdom: viena argaliu kortelė DOM', d.querySelectorAll('.card.argaliu').length === 1);
  check('jsdom: nav tvarka DOM',
    [...d.querySelectorAll('.nav [data-tab]')].map(b => b.dataset.tab).join(',') ===
    'siandien,siandien,telkinys,leidimai,zuvys,metai,mano');
  const pre = d.querySelectorAll('#preList [data-pre]');
  check('jsdom: 3 varnelės DOM', pre.length === 3, String(pre.length));
  check('jsdom: progresas /3', /\/3/.test(d.getElementById('preProgress').textContent),
    d.getElementById('preProgress').textContent);
  /* perjungiklis veikia */
  d.querySelector('#zuvys [data-viewtab="metai"]').click();
  check('jsdom: perjungiklis atidaro Metai', !d.getElementById('metai').classList.contains('tab-hidden'));
  d.querySelector('#metai [data-viewtab="zuvys"]').click();
  check('jsdom: perjungiklis grąžina Žuvys', !d.getElementById('zuvys').classList.contains('tab-hidden'));
  check('jsdom: konsolės klaidų nėra', errors.length === 0, errors.join(' | ').slice(0, 300));
  /* senų varnelių migravimas: pažymėta, atžymėjus neprisikelia */
  const today = new Date(); const iso = today.getFullYear() + '-' +
    String(today.getMonth()+1).padStart(2,'0') + '-' + String(today.getDate()).padStart(2,'0');
  const dom2 = new JSDOM(html, { url: 'https://appassets.androidplatform.net/', runScripts: 'dangerously',
    pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) { w.localStorage.setItem('zveju-v2-lang','lt');
      w.localStorage.setItem('zveju-v2-pre-' + iso + '---Lydeka',
        JSON.stringify(['gear1','gear2','gear3','bait1','bait2'])); } });
  await new Promise(r => setTimeout(r, 800));
  const d2 = dom2.window.document;
  const gear = d2.querySelector('[data-pre="gearOk"]');
  check('migravimas: gearOk pažymėta iš senų', !!gear && gear.checked);
  if (gear) { gear.click(); }
  const gear2 = d2.querySelector('[data-pre="gearOk"]');
  check('migravimas: atžymėjus neprisikelia', !!gear2 && !gear2.checked);
  dom2.window.close();
  dom.window.eval(axeSource);
  const res = await dom.window.axe.run(d, { resultTypes: ['violations'] });
  check('axe: 0 pažeidimų', res.violations.length === 0,
    res.violations.map(v => v.id + ':' + v.nodes.length).join(','));
  console.log('\n' + pass + ' OK, ' + fail + ' FAIL');
  process.exit(fail ? 1 : 0);
})();
