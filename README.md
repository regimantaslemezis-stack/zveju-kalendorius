# Žvejų kalendorius (Android)

Offline-first Android programėlė lietuvių kalba. Pagrindinė sąsaja įdėta kaip vietinis HTML/CSS/JS turinys, rodomas Kotlin + Jetpack Compose `AndroidView` WebView apvalkale. Ji nenaudoja paskyrų, prisijungimo ar reklamų.

## Kas įdėta

- 20 žuvų rūšių būsenos pasirinktai datai, įskaitant per Naujuosius metus kertančius draudimus ir specialias lašišų / upėtakių / syko sąlygas.
- Metų draudimų juostos, datų pasirinkimas, artimiausi pasikeitimai ir nemokamos žvejybos dienos.
- Telkinių paieška visoje pridėtoje ALIS bazėje (10 896 įrašai, duomenų data 2026-12-11), nejautri lietuviškiems diakritiniams ženklams.
- Leidimų vedlys ir kainų kortelės.
- Ežero nuotrauka iš pateikto paketo.
- Automatinis savaitinis ALIS duomenų atnaujinimas GitHub Actions, kai projektas įkeltas į GitHub.
- APK surinkimas kiekvieno `main` / `master` push metu ir rankiniu būdu per Actions.

## Surinkimas

Reikalinga JDK 17, Android SDK (API 35) ir Gradle 8.9.

```bash
python scripts/download_fonts.py
gradle assembleDebug
```

APK: `app/build/outputs/apk/debug/app-debug.apk`.

GitHub Actions workflow `Android APK` surenka APK ir paskelbia jį kaip 30 dienų artifact. Versija nustatoma `1.0.<run_number>`.

## Duomenų atnaujinimas

`scripts/update_waters.py` parsisiunčia savivaldybių, telkinių ir galiojančių L03 leidimų duomenis iš viešo ALIS API. Workflow `Update ALIS waters` vykdomas kiekvieną pirmadienį ir rankiniu būdu.

Programėlė visada turi įdėtą JSON kopiją. Ji taip pat bando patikrinti nuotolinę kopiją iš numatyto GitHub raw URL ir išsaugo naujesnę versiją vietinėje WebView saugykloje. Kad nuotolinis atnaujinimas veiktų, repozitorija turi būti paskelbta adresu `regimantaslemezis-stack/zveju-kalendorius` su `main` šaka; kol tokios repozitorijos nėra, programėlė tiesiog naudoja įdėtą ALIS duomenų kopiją.

## Svarbu dėl duomenų

ALIS API yra viešas, bet nedokumentuotas ir gali pasikeisti. ALIS duomenys atspindi surinkimo datą, o ne realaus laiko teisinę garantiją. Prieš žvejybą būtina pasitikrinti ALIS ir AAD šaltinius. Programėlė nėra oficialus teisės aktų šaltinis.

## Greita peržiūra telefone arba kompiuteryje

Atidaryk `PERZIURA.html` naršyklėje. Tai vieno failo peržiūra su įterpta telkinių baze ir hero nuotrauka; veikia be interneto. Ji skirta funkcijų ir dizaino peržiūrai, o ne APK diegimui.
