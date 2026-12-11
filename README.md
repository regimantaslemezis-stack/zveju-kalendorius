# Žvejų kalendorius

Lietuviška Android programėlė, kurios sąsaja veikia vietiniame WebView. Projekto pagrindas – žvejybos draudimų kalendorius, žuvų dydžių / kiekių atmintinė ir ALIS telkinių paieška.

## Dabartinė versija

- Kotlin + Jetpack Compose Android apvalkalas.
- Vietinis HTML/CSS/JavaScript ekranas.
- 20 žuvų įrašų ir datos pasirinkimas.
- ALIS L03 telkinių duomenys parsisiunčiami prieš APK surinkimą.
- GitHub Actions automatiškai surenka debug APK ir pateikia jį kaip 30 dienų artifact.

## APK surinkimas

Kiekvienas main šakos pakeitimas paleidžia workflow Android APK. APK rasite GitHub repo skiltyje Actions → pasirinktas sėkmingas paleidimas → Artifacts. Reikalinga JDK 17, Android SDK API 35 ir Gradle 8.9.

## Duomenys ir teisinė pastaba

Telkinių sąrašas atnaujinamas iš viešo ALIS API. API nėra oficialiai dokumentuota ir gali keistis. Programėlės pateikiama informacija yra pagalbinė atmintinė, ne teisės akto ar ALIS patvirtinimo pakaitalas. Prieš žvejybą būtina patikrinti galiojančias taisykles ir konkretaus telkinio sąlygas oficialiuose šaltiniuose.

## Nuorodos

- https://m.alisas.lt/permits
- https://alisas.lt/public-info/L03
- https://aad.lrv.lt/
