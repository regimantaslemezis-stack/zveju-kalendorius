# Žvejų kalendorius — Android programėlės paketas

Paruošta 2026-12-11. Prototipas: Muse Space „Žvejų kalendorius“ (slug `zveju-kalendorius`).
**Dizainas atkuriamas identiškai pagal atskirą specifikaciją:**
`Zveju-kalendorius-dizaino-specifikacija.md` (spalvos, šriftai, hero fonas,
komponentai, tekstai pažodžiui). DeepSeek duoti abu failus kartu.
Šis failas — viskas, ko reikia Android versijai pagaminti su DeepSeek Harness / ChatGPT:
patikrinti duomenys, architektūra ir paruoštas promptas.

## Idėja vienu sakiniu

Įvedi vandens telkinį → programėlė pasako, ar jis išnuomotas, kokio leidimo reikia,
kiek kainuoja ir kur pirkti. Plius draudimų kalendorius, dydžiai ir normos.
Be paskyrų, be prisijungimų — atidarei ir naudoji. Veikia offline prie ežero.

## Pagrindinė logika

1. Telkinys yra ALIS išnuomotų sąraše → reikia leidimo L05.2 (arba kortelės L06.1, jei limituota žvejyba).
2. Telkinio sąraše nėra ir jis valstybinis → užtenka žvejo mėgėjo bilieto L05.1.
3. Privatus telkinys → savininko leidimas; nuosavybė tikrinama geoportal.lt / TPVC žemėlapyje (sluoksnis „Valstybinė žemė“).

## Patikrinti duomenys (2026-12-11)

### Leidimai ir kainos

| Kodas | Kas | Kaina | Kur pirkti |
|---|---|---|---|
| L05.1 | Žvejo mėgėjo bilietas — neišnuomoti valstybiniai telkiniai be limituotos žvejybos | 3 € / 2 paros, 10 € / mėnuo, 30 € / metai | ALIS (alisas.lt), Perlo terminalai, Maximos kasos |
| L05.2 | Leidimas žvejoti išnuomotame telkinyje (konkrečiam telkiniui) | 3 € / 2 paros, 10 € / mėnuo, 30 € / metai | ALIS, telkinio nuomininkas |
| L06.1 | Žvejo mėgėjo kortelė — limituota žvejyba | kaina priklauso nuo telkinio | ALIS |
| L06.2 | Lašišų ir šlakių kortelė (nurodytiems ruožams) | 5 € (paleidžiant) / 15 € (1 žuvis ≥65 cm, sausio 1 – balandžio 30 d.) | ALIS |

Nemokamos žvejybos dienos valstybiniuose telkiniuose be limituotos žvejybos:
vasario 16 d., kovo 11 d., liepos 6 d., rugpjūčio 15 d.

### Draudimai (Mėgėjų žvejybos vidaus vandenyse taisyklės, redakcija nuo 2026-05-14)

| Rūšis | Draudžiama gaudyti |
|---|---|
| Lydeka | vasario 1 – balandžio 30 d. |
| Sterkas | kovo 1 – gegužės 31 d. |
| Salatis | balandžio 1 – gegužės 15 d. |
| Kiršlys | kovo 1 – gegužės 15 d. |
| Margasis upėtakis | spalio 1 – gruodžio 31 d. |
| Sykas | spalio 1 – gruodžio 31 d. |
| Vėgėlė | gruodžio 15 – sausio 31 d. |
| Žiobris | gegužės 15 – birželio 15 d. |
| Šamas | lapkričio 1 – balandžio 1 d. |
| Siauražnypliai vėžiai | spalio 15 – liepos 15 d. |
| Karšiai (Nemuno deltos regioninis parkas) | balandžio 20 – gegužės 20 d. |

Draudimo pirmoji ir paskutinė dienos įskaičiuojamos.

### Leistini dydžiai (pasiimti galima tik tokius)

- Lydeka 50–80 cm; sterkas 50–65 cm
- Šamas nuo 75 cm; lašiša ir šlakis nuo 65 cm; salatis nuo 55 cm
- Vėgėlė ir ūsorius nuo 45 cm; kiršlys, šapalas, meknė nuo 30 cm
- Lynas nuo 25 cm; karpis nuo 40 cm

### Kiekiai per vieną žvejybą

- Šamas — 1 vnt.; lydeka, sterkas, kiršlys, salatis, ūsorius — po 2 vnt.
- Bendras svoris — iki 5 kg (Kuršių mariose 7 kg), paskutinė sugauta žuvis neskaičiuojama.

### Telkinių pavyzdžiai (patikrinta ALIS L03, 2026-12-11)

- **Rėkyva** (Šiaulių m.) — neišnuomota, limituotos žvejybos nėra → bilietas L05.1.
- **Talkša** (kodas 41040010) — išnuomota Šiaulių Karpininkų Klubui iki 2033-07-18, limituota: ne → L05.2.
- **Ginkūnų ežeras** (kodas 41040011) — išnuomotas tam pačiam klubui iki 2033-07-17, limituota: ne → L05.2.

### Duomenų šaltinis telkiniams

ALIS viešoji informacija, ataskaita **L03 „Leidimų naudoti žvejybos plotą duomenys“**:
https://alisas.lt/public-info/L03
Filtruojama pagal savivaldybę ir būseną („Galiojantis“). Laukai: telkinio kodas,
pavadinimas, limituota (taip/ne), leidimo galiojimo data iki, nuomininkas.
Jei telkinio sąraše nėra — jis neišnuomotas (jei ne privatus).

## Architektūra

- **Kotlin + Jetpack Compose**, minSdk 26, viena Activity, apatinė navigacija.
- **Be paskyrų, be prisijungimų, be reklamų** (bent v1).
- **Offline-first**: taisyklės ir telkinių sąrašas — JSON failai programėlėje.
- **Duomenų atnaujinimas be programėlės atnaujinimo**: paleidžiant programėlė
  parsisiunčia naują telkinių JSON iš nemokamo hostingo (pvz. GitHub raw /
  Cloudflare Pages) ir išsaugo lokaliai; be interneto naudoja paskutinę kopiją.
  Ekrane rodoma duomenų data.
- Paieška nejautri diakritikams (įvedus „rekyva“ randa „Rėkyva“), filtras pagal savivaldybę.
- Ekranai: **Šiandien** (kas draudžiama/leidžiama šiandien, artimiausi pasikeitimai),
  **Telkiniai** (paieška → statusas, leidimas, kaina, kur pirkti),
  **Kalendorius** (metų draudimų juostos), **Leidimai** (rūšys, kainos, kur pirkti),
  **Apie** (duomenų data, šaltiniai, atsakomybės ribojimas).
- v2 idėjos: priminimai apie draudimų pradžią/pabaigą (WorkManager), mėgstami telkiniai.
- Atsakomybės ribojimas programėlėje: informacija informacinio pobūdžio,
  prieš žvejybą pasitikrinti ALIS.

## Promptas DeepSeek Harness / ChatGPT (kopijuoti visą)

```text
Build an Android app "Žvejų kalendorius" (Lithuanian fishing calendar) in Kotlin
with Jetpack Compose. minSdk 26, single Activity, bottom navigation, Material 3.
No accounts, no login, no ads, no analytics. UI language: Lithuanian.
The app must work fully offline; all data is bundled as JSON in assets, plus an
optional remote JSON refresh for the water-body list.

Screens:
1. "Šiandien" — for today's date (with a date picker to preview other days):
   list of fish species grouped into "Galima gaudyti", "Draudžiama gaudyti",
   "Reikia kortelės / specialios sąlygos", each with allowed size range and
   catch limit; show the next upcoming ban changes.
2. "Telkiniai" — search water bodies by name (diacritics-insensitive, so
   "rekyva" finds "Rėkyva") with a municipality filter. Each result shows:
   leased or not, limited fishing yes/no, tenant and lease expiry if leased,
   which permit is required (code + name), price options, and where to buy.
   Include a step-by-step wizard for an unknown water body:
   not in the leased list + state-owned -> ticket L05.1; leased -> L05.2;
   limited fishing -> card L06.1; private -> owner's permission, with a link
   to check ownership on geoportal.lt.
3. "Kalendorius" — year view: one horizontal bar per species showing its
   closed season, with a today marker.
4. "Leidimai" — permit types L05.1, L05.2, L06.1, L06.2 with prices and
   where to buy; free fishing days (Feb 16, Mar 11, Jul 6, Aug 15).
5. "Apie" — data date, sources (ALIS, Aplinkos apsaugos departamentas),
   disclaimer that information is indicative and must be verified in ALIS
   before fishing.

Data model (JSON in assets):
- species.json: name, closed season start/end (month-day, may wrap over
  New Year), min/max size cm, daily limit, notes.
- permits.json: code, name, description, prices, where to buy.
- waters.json: code, name, municipality, leased (bool), limited (bool),
  tenant, lease valid until. Seed it with these verified examples:
  Rėkyva (Šiaulių m. sav., not leased, not limited);
  Talkša (code 41040010, Šiaulių m. sav., leased to "Šiaulių Karpininkų
  Klubas" until 2033-07-18, not limited);
  Ginkūnų ežeras (code 41040011, Šiaulių m. sav., leased to the same club
  until 2033-07-17, not limited).
  Structure the code so waters.json can later be replaced by a full list
  exported from ALIS report L03 (https://alisas.lt/public-info/L03) and
  refreshed from a remote JSON URL with local caching and a visible
  "data updated" date; if offline, use the cached/bundled copy.

Species data (closed seasons, sizes, limits):
- Lydeka: banned Feb 1-Apr 30, size 50-80 cm, limit 2
- Sterkas: banned Mar 1-May 31, size 50-65 cm, limit 2
- Salatis: banned Apr 1-May 15, size from 55 cm, limit 2
- Kiršlys: banned Mar 1-May 15, size from 30 cm, limit 2
- Margasis upėtakis: banned Oct 1-Dec 31
- Sykas: banned Oct 1-Dec 31
- Vėgėlė: banned Dec 15-Jan 31, size from 45 cm
- Žiobris: banned May 15-Jun 15
- Šamas: banned Nov 1-Apr 1, size from 75 cm, limit 1
- Siauražnypliai vėžiai: banned Oct 15-Jul 15
- Ūsorius: size from 45 cm, limit 2
- Lašiša / Šlakis: size from 65 cm, card L06.2 required on listed stretches
- Total catch weight limit 5 kg (7 kg in Curonian Lagoon)

Permits:
- L05.1 Žvejo mėgėjo bilietas (unleased state waters): 3 EUR/2 days,
  10 EUR/month, 30 EUR/year; buy in ALIS, Perlas terminals, Maxima checkouts
- L05.2 Leidimas žvejoti išnuomotame telkinyje: same prices; buy in ALIS
  or from the tenant
- L06.1 Žvejo mėgėjo kortelė (limited fishing): price depends on water body
- L06.2 Lašišų ir šlakių kortelė: 5 EUR catch-and-release / 15 EUR keep one

Keep the code clean and modular (data / ui / domain), add unit tests for the
closed-season logic (including seasons wrapping over New Year) and for the
permit decision logic. Do not invent additional water bodies or rules beyond
the data given above.
```

## Kitas žingsnis — pilna telkinių bazė (API rastas 2026-12-11)

ALIS turi viešą JSON API, prisijungimo nereikia:

- `GET https://alisas.lt/api/public/v1/cl/savivaldybes` — 60 savivaldybių sąrašas
- `GET https://alisas.lt/api/public/v1/cl/vandensTelkiniai?savivaldybe={id}` —
  **visi** savivaldybės telkiniai iš ALIS klasifikatoriaus (ne tik išnuomoti)
- `GET https://alisas.lt/api/public/v1/stats/l03/{savivaldybesId}/true` —
  išnuomoti telkiniai su galiojančiais leidimais; laukai: `vandensTelkinys`
  (kodas, pavadinimas, tipas, savivaldybė, `isnuomotas`), `licenzine`
  (limituota žvejyba), `galiojaIki`, `imonesPavadinimas` (nuomininkas)
- Puslapiavimo nėra, atsakymas — paprastas JSON masyvas.
- Visų savivaldybių vienu kartu negalima — reikia iteruoti per 60 savivaldybių
  (~120 užklausų pilnai bazei).

Pastaba: API nedokumentuotas (vidinis viešos ataskaitos API), gali pasikeisti
be įspėjimo. Asmens vardą/pavardę iš atsakymo į programėlę nedėti — užtenka
įmonės/organizacijos pavadinimo.

**Gatava bazė jau surinkta 2026-12-11:** `waters.json` (2,2 MB) —
10 896 įrašai iš 60 savivaldybių (9 503 unikalūs telkiniai), iš jų
586 išnuomoti, 75 su limituota žvejyba. Atnaujinimo skriptas —
`atnaujinti_telkinius.py`. Svarbu: tas pats telkinys gali būti keliose
savivaldybėse ir išnuomotas tik vienoje jų (27 tokie atvejai), todėl
paieškos rezultatuose būtina rodyti savivaldybę, o įrašų pagal kodą
nejungti. 305 išnuomotų telkinių nuomininkas bazėje tuščias — tai
privatūs asmenys, kurių vardų sąmoningai nededame.

### Skriptas pilnai bazei (Python, be papildomų bibliotekų)

Išsaugoti kaip `atnaujinti_telkinius.py` ir paleisti: `python atnaujinti_telkinius.py`.
Sukuria `waters.json` su visais telkiniais ir jų statusu. Tą patį skriptą galima
leisti periodiškai (pvz. GitHub Actions kartą per savaitę) ir talpinti JSON
nemokamame hostinge — programėlė jį parsisiųs paleidžiant.

```python
import json, time, urllib.request
from datetime import date

BASE = "https://alisas.lt/api/public/v1"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ZvejuKalendorius/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

municipalities = get(f"{BASE}/cl/savivaldybes")
waters = []

for m in municipalities:
    mid = m["id"]
    all_waters = get(f"{BASE}/cl/vandensTelkiniai?savivaldybe={mid}")
    leased = get(f"{BASE}/stats/l03/{mid}/true")
    leased_by_id = {r["vandensTelkinys"]["id"]: r for r in leased}
    for w in all_waters:
        rec = leased_by_id.get(w["id"])
        waters.append({
            "code": w.get("kodas"),
            "name": w.get("pavadinimas"),
            "type": (w.get("telkinioTipas") or {}).get("pavadinimas"),
            "municipality": m.get("pavadinimas"),
            "leased": rec is not None,
            "limited": bool(rec and rec.get("licenzine")),
            "tenant": rec.get("imonesPavadinimas") if rec else None,
            "leaseValidUntil": rec.get("galiojaIki") if rec else None,
        })
    time.sleep(0.3)  # mandagus tempas

# Dublikatų (kodas + savivaldybė) šalinimas, pirmenybė išnuomotam;
# skirtingų savivaldybių įrašų nejungti — žr. pastabą aukščiau.
best = {}
for x in waters:
    k = (x["code"], x["municipality"])
    if k not in best or (x["leased"] and not best[k]["leased"]):
        best[k] = x
waters = list(best.values())

out = {"generated": date.today().isoformat(), "source": "ALIS L03", "waters": waters}
with open("waters.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"Telkinių: {len(waters)}, išnuomotų: {sum(1 for w in waters if w['leased'])}")
```

### Pilna bazė jau surinkta ir patikrinta (2026-12-11)

Skriptas paleistas Muse aplinkoje per visas 60 savivaldybių — veikia:
**10 904 įrašai, 586 išnuomoti, 75 su limituota žvejyba** (`waters.json`, ~2,2 MB).
Patikra: Rėkyva — neišnuomota; Talkša ir Ginkūnų ežeras — išnuomoti Šiaulių
Karpininkų Klubui iki 2033 m. Trys duomenų niuansai, kuriuos programėlė
privalo apdoroti:

1. **Dublikatai per savivaldybes:** tas pats telkinio kodas gali kartotis
   keliose savivaldybėse (1 231 kodas; unikalūs kodai — 9 503), nes telkinys
   kerta savivaldybių ribas. Paieškoje grupuoti pagal `code` ir rodyti vieną
   rezultatą su visomis savivaldybėmis.
2. **Prieštaringas statusas:** 27 dublikatų grupėse viena savivaldybė rodo
   „išnuomota“, kita — ne (nuomojama tik dalis). Saugi taisyklė: jei bent
   vienas įrašas `leased=true`, rodyti „išnuomota / pasitikrink ALIS“, o ne
   klaidingai siūlyti bilietą L05.1.
3. **Tuščias nuomininkas:** 305 išnuomotiems įrašams `tenant=null` (tikėtina,
   fiziniai asmenys — įmonės pavadinimo laukas tuščias). UI nerodyti tuščios
   eilutės; rodyti tik nuomos pabaigą ir leidimo tipą.

## Paskelbimas / pardavimas

- Google Play: kūrėjo paskyra 25 $ vienkartinai; programėlė nemokama,
  vėliau galimas Pro atrakinimas (priminimai, mėgstami telkiniai).
- Arba parduoti su visom teisėm be palaikymo (kaip kolegos ecollect už 200 €) —
  tada svarbu: veikianti programėlė + duomenų atnaujinimo būdas + trumpa dokumentacija.

## Instrukcija ChatGPT (turi prieigą prie GitHub)

Darbo tvarka:
1. Sukurk naują repozitoriją `zveju-kalendorius` (privati arba vieša —
   kaip patogiau savininkui; jei negali kurti repozitorijos, dirbk naujoje
   šakoje esamoje ir pasakyk, kurioje).
2. Sukurk Android projektą pagal šį paketą: Kotlin + Jetpack Compose,
   minSdk 26, dizainas **identiškai** pagal dizaino specifikaciją
   (antroje šio failo dalyje), duomenys iš `waters.json` (įdėti į
   `app/src/main/assets/`).
3. Hero fono nuotrauka `ezeras.webp` yra šiame zip pakete (1500×2000,
   tas pats failas kaip prototipe). Įdėk ją į projektą ir naudok hero
   fone pagal dizaino specifikaciją (kadravimas center 62%, gradientas).
4. Pridėk GitHub Actions workflow (`.github/workflows/android-apk.yml`):
   kiekvienas push į pagrindinę šaką surenka APK ir įkelia kaip artifact,
   kad savininkas galėtų parsisiųsti ir testuoti telefone.
   versionName: `1.0.<run_number>`.
5. Po kiekvieno reikšmingo žingsnio: commit su aiškia žinute ir savininkui
   pateik nuorodas į commit'ą ir Actions paleidimą.
6. Duomenų atnaujinimas: `atnaujinti_telkinius.py` paleidžiamas periodiškai
   (pvz. GitHub Actions kartą per savaitę) ir atnaujina `waters.json`
   repozitorijoje; programėlė naudoja įdėtą kopiją + nuotolinį JSON.

### Žinutė ChatGPT (kopijuoti kartu su zip failu)

```text
Pridedu zip paketą „Žvejų kalendorius“. Viduje: pilna specifikacija
(duomenys, architektūra, dizainas pikselis į pikselį), waters.json su
10 896 telkiniais iš ALIS ir duomenų atnaujinimo skriptas.

Užduotis: sukurk Android programėlę pagal paketą — Kotlin + Jetpack
Compose, be paskyrų, offline, dizainas identiškai kaip specifikacijoje
(spalvos, šriftai, tekstai, skyrių tvarka — nieko „nepagerink“).
Dirbk GitHub: nauja repozitorija zveju-kalendorius, GitHub Actions
workflow APK surinkimui, po kiekvieno žingsnio duok commit ir Actions
nuorodas, kad galėčiau parsisiųsti APK ir testuoti telefone.
Hero nuotrauka ezeras.webp yra zip pakete — naudok ją pagal
specifikaciją.
```


---

# ANTRA DALIS — DIZAINO SPECIFIKACIJA (atkurti identiškai)

# Žvejų kalendorius — dizaino specifikacija tiksliam atkartojimui

**Užduotis kitam LLM:** atkurti Android programėlę **identiškai** pagal šią
specifikaciją — pikselis į pikselį, o ne „panašiai“. Šaltinis tiesos yra
Muse prototipas „Žvejų kalendorius“ (vieno puslapio web prototipas).
Bet koks nukrypimas nuo čia nurodytų spalvų, dydžių, tekstų ar skyrių tvarkos
laikomas klaida.

## Griežtos taisyklės

- **Nekeisti** fono nuotraukos kita ežero/stock nuotrauka. Naudoti tą patį
  failą `ezeras.webp` (žr. skyrių „Hero fonas“).
- **Nekeisti** spalvų, šriftų, skyrių tvarkos, tekstų. Jokių „pagerinimų“.
- **Nepridėti** ikonų ar emoji — dizaine jų nėra, tik tipografija, spalva
  ir pill formos.
- Visa kalba — lietuvių, tonas tiesioginis, „tu“ forma.
- Semantika visur ta pati: **žalia = galima, raudona = draudžiama,
  gintarinė/geltona = specialios sąlygos / kortelė**.
- Saugiausias variantas: vienas slenkamas puslapis su tais pačiais skyriais
  ta pačia tvarka. Jei skyriai tampa atskirais ekranais, hero su ta pačia
  nuotrauka, gradientu ir badge lieka pirmajame ekrane, navigacijos
  pavadinimai ir pill stilius išlaikomi.

## Struktūra (tvarka griežtai tokia)

1. Hero su fono nuotrauka
2. Lipni (sticky) skyrių navigacija
3. `#siandien` — datos kortelė su suvestine ir artimiausiais pasikeitimais
4. `#zuvys` — „Žuvys ir dydžiai“: filtrai, paieška, rūšių kortelės,
   bendrų taisyklių kortelė
5. `#metai` — „Metų kalendorius“ su draudimų juostomis
6. `#telkinys` — „Telkinys ir leidimas“: kairėje telkinio tikrintuvas,
   dešinėje klausimų vedlys
7. `#leidimai` — „Leidimų kainos“ (6 kortelės)
8. Footeris „Šaltiniai“ + raudonas įspėjimo langelis

## Hero fonas (vartotojui ypač patiko — atkurti pažodžiui)

- Nuotrauka `ezeras.webp`: vertikalus kadras — rūkas virš ežero auštant,
  ramus vanduo su medžių atspindžiu, dešinėje tamsios nendrės, apačioje
  krante du meškerių laikikliai su žaliais akcentais, dangus blyškiai
  persikinis/pilkas. Alt tekstas: „Rūkas virš ežero auštant, krante —
  meškerių laikikliai ir nendrės“. Failas 230 780 B,
  sha256 `c97cf6b63c931ac0bb3ca1539f42f297550ef1168b3e31597c171c7e64d63125`.
  Naudoti tą patį failą baitas į baitą; iš anksto neapkarpyti.
- Hero konteineris: `position: relative`, `border-radius: 0 0 28px 28px`
  (apvalinti **tik apatiniai** kampai), `overflow: hidden`,
  fonas po nuotrauka `#083f39`.
- Nuotrauka: absolute inset 0, `object-fit: cover`,
  `object-position: center 62%` (kadras nuleistas žemyn — matosi nendrės
  ir vanduo, ne dangus). Android: `ContentScale.Crop` su atitinkamu alignment.
- Tamsinantis gradientas ant nuotraukos:
  `linear-gradient(180deg, rgba(4,32,28,.18) 0%, rgba(4,32,28,.42) 52%, rgba(4,32,28,.88) 100%)`
  — viršus beveik skaidrus, apačia beveik juodai žalia.
- Turinys: max-width 1120px, padding 22px 16px 26px, min-height 340px
  (mobile ≤560px: 300px), flex column, justify flex-end (tekstas apačioje),
  badge viršuje per `margin-bottom: auto`.
- Hero abiejose temose (šviesi/tamsi) vienodas.

### Hero tekstai ir mygtukai (pažodžiui)

- Badge: permatomas „stiklinis“ pill — background `rgba(255,255,255,.16)`,
  border 1px `rgba(255,255,255,.35)`, backdrop-filter blur(4px),
  radius 999px, padding 6px 12px, 0.8rem, weight 700.
  Tekstas: **„Prototipas · duomenys patikrinti 2026-12-11“**
- H1: **„Ką šiandien galima gaudyti?“** — Bricolage Grotesque 800,
  clamp(2.1rem, 6vw, 3.6rem), max-width 14ch (lūžta į 2 eilutes),
  text-shadow `0 2px 18px rgba(0,0,0,.35)`, balta.
- Paantraštė: „Draudimų kalendorius, dydžiai ir leidimai vienoje vietoje —
  kad prie ežero nebereikėtų spėlioti, ar gausi baudą.“
  (max 56ch, spalva `#e6f2ee`, 1.02rem)
- CTA eilė (gap 10px, wrap):
  - Pagrindinis: gintarinis `#e8a33d`, tekstas `#2b1c04`,
    **„Kokio leidimo reikia mano ežerui?“** → #telkinys
  - Antrinis ghost: `rgba(255,255,255,.14)` + border `rgba(255,255,255,.45)`,
    baltas tekstas, **„Šiandienos draudimai“** → #siandien
- Mygtukai: radius 999px, padding 12px 20px, min-height 48px, weight 800,
  :active scale(.98).

## Spalvų sistema

### Šviesi tema

| Kintamasis | Hex | Paskirtis |
|---|---|---|
| --bg | `#e9f1ee` | puslapio fonas (blyškiai mėtinis — NE baltas, NE pilkas) |
| --surface | `#ffffff` | kortelės |
| --surface2 | `#f2f7f4` | įvestys, antriniai fonai |
| --ink | `#10231f` | pagrindinis tekstas (beveik juoda žalia) |
| --muted | `#55706a` | antrinis tekstas |
| --line | `#cfded8` | linijos, borderiai |
| --teal | `#0d5c52` | pagrindinė |
| --teal-deep | `#083f39` | tamsi pagrindinė |
| --accent | `#e8a33d` | gintarinė |
| --accent-ink | `#7a4a08` | tekstas ant gintarinio fono |
| --ok / --ok-bg | `#177245` / `#e2f2e7` | galima |
| --bad / --bad-bg | `#b42318` / `#fbe7e4` | draudžiama |
| --warn / --warn-bg | `#9a6206` / `#fbf0d7` | specialios sąlygos |
| --shadow | `0 10px 30px rgba(8,63,57,.10)` | kortelių šešėlis |
| --radius | `18px` | kortelių kampai |

### Tamsi tema (prefers-color-scheme: dark)

--bg `#0a1715`, --surface `#122420`, --surface2 `#162c27`, --ink `#e8f2ee`,
--muted `#9db8b0`, --line `#27443c`, --teal `#2ea892`, --teal-deep `#0d2f2a`,
--accent tas pats `#e8a33d`, --accent-ink `#f5c877`,
--ok `#5fce8f` / --ok-bg `#14301f`, --bad `#ff9a8f` / --bad-bg `#3a1a16`,
--warn `#f0c169` / --warn-bg `#372a10`, shadow `rgba(0,0,0,.35)`.

## Tipografija

- Antraštės (h1, h2, h3, didelė data, skaičiai, kainos, vedlio klausimas):
  **„Bricolage Grotesque“** (Google Fonts, svoriai 500/700/800),
  line-height 1.08.
- Tekstas: **„Manrope“** (400/500/600/700/800), line-height 1.5,
  fallback system-ui.
- Abu šriftai palaiko lietuviškus rašmenis (ąčęėįšųūž); Android'e įdėti
  kaip font resource. Sisteminis šriftas vietoj jų = nuokrypis.
- Skyrių H2: clamp(1.5rem, 4vw, 2.1rem), weight 800; šalia (flex,
  align end, gap 8px 18px) muted paaiškinimas, max 62ch.
- Mažos etiketės: 0.85rem, weight 800, letter-spacing .04em, UPPERCASE, muted.
- Nuorodos: teal, weight 700.
- Svoris apskritai sunkus: beveik viskas 700–800, įprasto 400 beveik nėra.

## Bendras išdėstymas

- Turinys: max-width 1120px, centras, padding 0 16px 56px.
- Skyriai: padding-top 34px, scroll-margin-top 118px.
- Kortelė: surface fonas, 1px border --line, radius 18px, šešėlis --shadow.
- Visi interaktyvūs elementai min-height 44px (mygtukai 48px).
- Įvestys: radius 12px, border 1.5px --line, fonas surface2,
  focus outline 2px teal.
- Smooth scroll; prefers-reduced-motion išjungia animacijas.
- Responsive lūžiai: 820px (telkinio paneliai į vieną stulpelį),
  560px (hero 300px, metų kalendoriaus etiketės siauresnės).
- Mobile 390px — jokio horizontalaus overflow.

## Lipni navigacija

- Sticky top 0, z 20, fonas `color-mix(in srgb, var(--bg) 88%, transparent)`
  + backdrop-filter blur(10px), apatinė 1px linija.
- Viduje pill nuorodos: surface fonas, 1px border, radius 999px,
  padding 9px 16px, min-height 40px, 0.92rem, weight 700,
  hover border teal; mobile wrap į kelias eilutes.
- Punktai pažodžiui: **„Šiandien“**, **„Žuvys ir dydžiai“**,
  **„Metų kalendorius“**, **„Telkinys ir leidimas“**, **„Leidimų kainos“**.
- Aktyvaus punkto žymėjimo NĖRA.

## „Šiandien“ kortelė

- Padding 20px. Viršus flex space-between: kairėje etiketė „ŠIANDIEN“
  (arba „PASIRINKTA DATA“, jei data ne šiandienos) + didelė data
  Bricolage clamp(1.6rem, 5vw, 2.3rem) 800, formatas
  „Penktadienis, gruodžio 11 d.“; dešinėje „PASIRINK DATĄ“ + date input +
  mygtukas „Grįžti į šiandien“ (surface2, border 1.5px, radius 999px).
- Suvestinė: 3 stulpelių grid (gap 10px; mobile lieka 3 stulpeliai, tik
  mažesni) — spalvoti langeliai radius 14px, padding 14px 16px: didelis
  skaičius Bricolage 1.9rem + etiketė 0.88rem 700:
  žalias „{n} galima gaudyti“, raudonas „{n} draudžiama“,
  gintarinis „{n} tik su kortele / specialios sąlygos“.
  (2026-12-11 reikšmės: 15 / 5 / 0.)
- Nemokamos dienos pranešimas (paslėptas; rodomas tik 02-16, 03-11,
  07-06, 08-15): warn-bg langelis, radius 12px.
- „Artimiausi pasikeitimai“ H3 1rem, viršuje dashed linija; 3 eilutės:
  teal 800 data („gruodžio 15 d.“) + „Vėgėlė — prasideda draudimas
  (po 4 dienų)“. Skaičiuojami artimiausi draudimų pradžios/paskutinės
  dienos įvykiai; formuluotės „po 1 dienos / po N dienų“.

## „Žuvys ir dydžiai“

- Paantraštė: „Bendrosios vidaus vandenų taisyklės pasirinktai datai.
  Limituotos žvejybos ir kai kuriuose telkiniuose sąlygos gali būti
  griežtesnės.“
- Filtrai: chip mygtukai „Visos / Galima / Draudžiama / Specialios“
  (radius 999px, border 1.5px, min-height 44px; pasirinktas — teal fonas,
  baltas tekstas) + paieška „Ieškoti žuvies…“ (flex 1 1 180px; ieško be
  diakritikų: ą→a, č→c, ę/ė→e, į→i, š→s, ų/ū→u, ž→z).
- Tinklelis: repeat(auto-fill, minmax(240px, 1fr)), gap 12px.
- Žuvies kortelė padding 16px: viršuje pavadinimas H3 1.2rem 800 +
  statuso pill (0.78rem 800, radius 999px, padding 5px 11px:
  ok-bg/ok „Galima“, bad-bg/bad „Draudžiama“, warn-bg/warn
  „Tik su kortele“ / „Tik paleisti“ / „Kortelė, tik paleisti“).
  Po to dl dviejų stulpelių: kairėje muted etiketės
  „Pasilikti / Dydis / Draudimas“, dešinėje reikšmės 700, lygiuotos
  į dešinę. Pastaba po apačia 0.88rem muted.
- Tuščias rezultatas: kortelė „Pagal šį filtrą žuvų nerasta.“
- Po tinkleliu taisyklių kortelė (padding 16px 18px), 3 pastraipos:
  „Bendras limitas: … 5 žuvis … 5 kg (Kuršių mariose — 7 kg…)“;
  „Matavimas: nuo snukio pradžios iki uodegos peleko galo…“;
  „Visus metus draudžiama gaudyti: skersnukius, vijūnus, jūrines ir
  mažąsias nėges, nėgių vingilius, aštriašnipius eršketus, sterles ir
  plačiažnyplius vėžius.“

### Rūšių duomenys (20, eilės tvarka svarbi)

Limitas / dydis / draudimas (imtinai, gali kirsti Naujuosius metus):

| Rūšis | Pasilikti | Dydis | Draudimas |
|---|---|---|---|
| Lydeka | iki 2 | 50–80 cm | 02-01 – 04-30 |
| Sterkas (starkis) | iki 2 | 50–65 cm | 03-01 – 05-31 |
| Šamas | 1 | nuo 75 cm | 11-01 – 04-01 |
| Salatis | iki 2 | nuo 55 cm | 04-01 – 05-15 |
| Kiršlys | iki 2 | nuo 30 cm | 03-01 – 05-15 (+ pastaba apie Vilnią/Žeimeną — paleisti) |
| Vėgėlė | iki 3 | nuo 45 cm | 12-15 – 01-31 |
| Žiobris | neribojama* | — | 05-15 – 06-15 |
| Siauražnyplis vėžys | iki 50 | nuo 10 cm | 10-15 – 07-15 (+ „tik bučiukais ir samteliais, turint leidimą“) |
| Ūsorius | iki 2 | nuo 45 cm | nėra |
| Šapalas | iki 5 | nuo 30 cm | nėra |
| Meknė | iki 5 | nuo 30 cm | nėra |
| Ungurys | iki 3 | — | nėra (+ Kuršių marių pastaba) |
| Karšis | neribojama* | — | nėra (+ Nemuno deltos 04-20 – 05-20 pastaba) |
| Lynas | neribojama* | nuo 25 cm | nėra |
| Karpis | neribojama* | nuo 40 cm | nėra |
| Baltasis amūras | neribojama* | nuo 40 cm | nėra |
| Margasis plačiakaktis | neribojama* | nuo 40 cm | nėra |
| Lašiša ir šlakis (speciali) | 1 | nuo 65 cm | žr. specialią logiką |
| Margasis upėtakis (speciali) | iki 2 | 30–40 cm | žr. specialią logiką |
| Sykas (speciali) | pagal kortelę | — | žr. specialią logiką |

- „Bendro draudimo nėra“ rašoma vietoj datų.
- Speciali logika:
  - Lašiša/šlakis: draudžiama 05-01 – 08-31 ir nuo 10-16;
    09-01 – 09-15 „Tik paleisti“; 09-16 – 10-15 „Kortelė, tik paleisti“;
    kitaip „Tik su kortele“. Draudimo eilutė: „gegužės 1 d. – rugpjūčio
    31 d. ir spalio 16 d. – gruodžio 31 d.“
  - Margasis upėtakis ir sykas: nuo 10-01 „Draudžiama“, kitaip
    „Tik su kortele“; eilutė „spalio 1 d. – gruodžio 31 d.“
- Datų formatas visur: „{mėnuo kilmininku} {diena} d.“
  (sausio, vasario, kovo, balandžio, gegužės, birželio, liepos,
  rugpjūčio, rugsėjo, spalio, lapkričio, gruodžio).

## „Metų kalendorius“

- Paantraštė: „Raudona — draudimo laikotarpis (imtinai). Geltona linija —
  pasirinkta data.“
- Kortelė padding 18px. Mėnesių eilutė: 64px etiketės stulpelis + 12 lygių
  stulpelių „Sau Vas Kov Bal Geg Bir Lie Rgp Rgs Spa Lap Gru“
  (0.72rem, 800, muted, centras; mobile ≤560px: 52px ir 0.6rem).
- Eilutės tik 8 rūšims su draudimu (be specialiųjų); pavadinimas
  0.9rem 800 („Sterkas“ be „(starkis)“). Juosta (track) height 16px,
  radius 6px, fonas ok-bg; draudimo segmentas bad spalva, opacity .75,
  radius 3px, pozicija pagal metų dieną / 365 (kertantys metus —
  du segmentai). Pasirinktos datos linija 3px accent, išsikiša 2px
  virš/po. Eilutės atskirtos 1px linija, padding 5px 0.
- Legenda: „Galima / Draudžiama / Pasirinkta data“ su 22×12px pavyzdžiais.
- Kiekviena juosta turi aria-label „{rūšis}: draudžiama {laikotarpis}“.

## „Telkinys ir leidimas“

- Paantraštė su paryškinta logika: „Visa logika vienu sakiniu: neradai
  telkinio ALIS išnuomotų sąraše ir jis ne privatus → užtenka bilieto
  L05.1. Radai — reikia leidimo tam telkiniui arba kortelės.“
- Du paneliai grid 1fr 1fr, gap 14px; ≤820px — vienas stulpelis.
  Panelis padding 20px, H3 1.25rem, sub muted 0.95rem.

### Kairysis panelis „Patikrinti telkinį“

- Sub: „Prototipe įvesti trys Šiaulių telkiniai, patikrinti ALIS
  2026-12-11. Pilnai versijai sąrašas būtų atnaujinamas iš ALIS
  automatiškai.“
- Paieška placeholder „Pvz., Rėkyva“ + teal mygtukas „Tikrinti“;
  greiti mygtukai pill „Rėkyva / Talkša / Ginkūnų ežeras“
  (surface2, border 1.5px, min-height 40px).
- Rezultatas: radius 14px, padding 16px, fonas pagal statusą
  (ok-bg / warn-bg / surface2 neutraliam), H4 Bricolage 1.15rem.
  Kainų eilė: balti langeliai radius 12px „3 € / 2 paros“,
  „10 € / mėnuo“, „30 € / metai“ (kaina 800, po ja muted mažas užrašas).
  Apačioje smulki muted eilutė „Statusas patikrintas ALIS 2026-12-11…“.
- Telkiniai:
  - Rėkyvos ežeras (Šiauliai) — ok: „Neišnuomotas, limituotos žvejybos
    nėra“, bilietas L05.1, pirkti ALIS / Perlo terminaluose / Maximos kasose.
  - Talkšos ežeras ir Ginkūnų ežeras — warn: „Išnuomotas — paprastas
    bilietas negalioja“, nuomininkas Šiaulių Karpininkų Klubas iki
    2033 m., leidimas telkiniui arba iš nuomininko; jei limituota → L06.1.
- Nerastas telkinys: neutralus rezultatas „Šio telkinio prototipo bazėje
  dar nėra“ + 3 žingsnių instrukcija + nuoroda į ALIS L03. Sąžiningai
  NEteigia, kad neišnuomotas.
- Paieška be diakritikų, dalinis atitikimas (rekyva/rekyvos,
  talksa/talksos, ginkunu/ginkunai). Tuščia įvestis: „Įvesk telkinio
  pavadinimą“.

### Dešinysis panelis — klausimų vedlys

- H3 „Nežinai statuso? Atsakyk į klausimus“,
  sub „Trys žingsniai — ir žinosi, kokį leidimą pirkti.“
- Klausimas Bricolage 1.15rem 800, hint muted 0.93rem su nuoroda.
  Atsakymai: pilno pločio mygtukai surface2, border 1.5px, radius 14px,
  padding 13px 16px, min-height 52px, tekstas kairėje, galima antra
  muted eilutė (small), hover border teal.
- Apačioje žingsnių indikatorius: 3 brūkšneliai 26×6px, radius 3px
  (aktyvūs teal, kiti line) + „Pradėti iš naujo“ teal link-mygtukas.
- Srautas:
  - Q1 „Ar radai telkinį ALIS išnuomotų sąraše?“ (hint + nuoroda
    „Atidaryti ALIS L03 sąrašą“ https://alisas.lt/public-info/L03)
    - „Taip, ir pažymėta limituota žvejyba“ → kortelė L06.1
    - „Taip, limituotos žvejybos nėra“ → leidimas L05.2
    - „Ne, telkinio sąraše nėra“ (small: „Kad ir kaip keista — tai gera
      žinia“) → Q2
  - Q2 „Ar telkinys privatus?“ (hint apie 100 ha ir geoportal.lt)
    - „Ne, valstybinis“ → bilietas L05.1
    - „Taip, privatus“ → savininkas
    - „Nežinau“ (small: „Parodysiu, kaip patikrinti“) → Q2b
  - Q2b „Kaip patikrinti, ar privatus?“ — 3 žingsniai + Aplinkos
    ministerijos nuoroda → valstybinis / privatus
- Rezultatai tokie patys langeliai kaip tikrintuve:
  „Tau reikia bilieto L05.1“ (ok, kainos),
  „Tau reikia leidimo šiam telkiniui (L05.2)“ (warn, kainos),
  „Tau reikia žvejo mėgėjo kortelės (L06.1)“ (warn, be kainų, iki
  15 €/para), „Leidimą išduoda tik savininkas“ (warn).

## „Leidimų kainos“

- Paantraštė apie kainas nuo 2024 m., nemokamą žvejybą jaunesniems nei
  18 m. / pensininkams / neįgaliesiems ir 4 nemokamas dienas.
- Tinklelis auto-fill minmax(240px, 1fr), gap 12px, 6 kortelės
  padding 18px: viršuje kodo pill (teal-deep fonas, baltas tekstas,
  0.8rem 800, letter-spacing .03em; tamsioje temoje teal fonas,
  tekstas `#06231f`), H3 1.15rem, aprašymas muted 0.94rem (raktiniai
  žodžiai paryškinti), kaina Bricolage 1.35rem 800 su muted small,
  apačioje (margin-top auto) „Pirkti: …“.
- Kortelės:
  1. ALIS L05.1 „Žvejo mėgėjo bilietas“ — 3 €/2 paros · 10 €/mėnuo ·
     30 €/metai; ALIS https://m.alisas.lt/permits + Perlo terminalai +
     Maximos kasos; „Spausdinti nebūtina — užtenka numerio ir asmens
     dokumento“.
  2. ALIS L05.2 „Leidimas išnuomotam telkiniui“ — tos pačios kainos;
     ALIS pasirinkus savivaldybę/telkinį arba iš nuomininko.
  3. ALIS L06.1 „Žvejo mėgėjo kortelė“ — „pagal telkinį, išnuomotuose —
     iki 15 € / para“.
  4. ALIS L06.2 „Kortelė lašišoms ir šlakiams“ — „5 € / para paleidžiant
     · 15 € / para su teise pasilikti“; pranešti per 10 min.
  5. PRIVATUS „Privatus telkinys“ — „savininko kaina“; geoportal.lt +
     nuoroda https://am.lrv.lt/lt/naujienos/megeju-zvejybos-leidimai-kas-ir-koki-turi-isigyti
  6. ALIS L03 „Kur patikrinti statusą?“ — „nemokamai“;
     nuoroda https://alisas.lt/public-info/L03

## Footeris

- Viršutinė 1px linija, muted 0.92rem, „Šaltiniai“ paryškinta, sąrašas
  su 3 nuorodomis:
  - „AAD žvejybos atmintinė“
    https://aad.lrv.lt/public/canonical/1792996063/5620/Zvejybos-atmintine-AAD-koreguota-2026-10-26.pdf
    (atnaujinta 2026-05-15)
  - „ALIS viešoji informacija L03“ https://alisas.lt/public-info/L03
    (Šiaulių telkiniai patikrinti 2026-12-11)
  - „AAD: žvejybos sąlygos konkrečiuose telkiniuose“
    https://aad.lrv.lt/lt/konsultacijos/atmintines/zvejyba/zvejybos-draudimai-upiu-ruozuose/
- Įspėjimo langelis: bad-bg fonas, bad tekstas, radius 14px,
  padding 14px 18px, weight 700:
  „Tai prototipas, o ne oficialus šaltinis. Nuomininkai ir taisyklės
  keičiasi — prieš žvejybą statusą ir sąlygas visada pasitikrink ALIS.
  Klaidinga data ar leidimas gali reikšti baudą.“

## Logika ir elgsena

- Data pagal nutylėjimą — šiandien. Keičiant datą perskaičiuojama viskas:
  etiketė, suvestinė, nemokamos dienos, artimiausi pasikeitimai, rūšių
  statusai, metų juostų linija.
- Draudimas imtinai abiejuose galuose; palyginimas pagal
  mėnuo*100 + diena; kertantis metus: `cur >= start || cur <= end`.
- Jokių paskyrų, jokio saugojimo. Nuorodos atidaromos išorėje.
- lang=lt, pavadinimas „Žvejų kalendorius“, color-scheme light dark.

## Android vertimo pastabos (rekomendacijos, ne šaltinio faktai)

Web reikšmės aukščiau yra pirminis šaltinis tiesos. Android vertimui:
- px traktuoti kaip dp 1:1 (padding 16, radius 18/28/14/12, pill = 999).
- clamp šriftai fiksuoti: H1 ~34sp mobile / 57sp didelis ekranas,
  H2 ~24–34sp, didelė data ~26–37sp, suvestinės skaičius ~30sp
  (mobile 24sp).
- Hero nuotrauka: ContentScale.Crop, alignment atitinkantis
  object-position center 62%; gradientas tas pats.
- Pilna telkinių bazė iš ALIS API keičia tik tikrintuvo duomenis, ne
  dizainą: paieškos laukas, greiti mygtukai, rezultato langeliai ir
  vedlys lieka identiški.

## Priėmimo patikra

Palyginti rezultatą šalia prototipo 390px ir 1440px pločiuose:
hero (nuotrauka, gradientas, badge, H1, abu CTA), navigacijos pill'ai ant
mėtinio fono, šiandienos kortelė (2026-12-11: 15 / 5 / 0), rūšių
kortelės su statusų pill'ais, metų juostos su geltona linija,
Rėkyvos (ok) ir Talkšos (warn) rezultatai su kainų langeliais, vedlio
4 baigtys (L05.1 / L05.2 / L06.1 / savininkas), 6 leidimų kortelės,
footeris su raudonu įspėjimu. Patikrinti ir tamsią temą.
Bet koks nukrypimas nuo hex, radius ar tekstų = neatitikimas.
