"""Refresh waters.json from ALIS public API; no login or third-party packages required.

Koordinatės ir plotas ežerams/tvenkiniams pridedami iš UETK kadastro
(data.gov.lt, CC BY 4.0) pagal tą patį 8 skaitmenų kodą:
1) bandoma parsisiųsti šviežius duomenis iš data.gov.lt Spinta API
   (centro koordinatė LKS94 + paviršiaus plotas ha);
2) jei API nepasiekiama, naudojamas repozitorijoje esantis statinis
   scripts/uetk_coords.json (UETK poligonų centroidai, WGS84);
3) jei nėra ir jo, buildas vis tiek veikia - telkiniai tiesiog neturi
   koordinačių, GPS funkcija jų nerodo.
Upėms koordinačių nededame: UETK upių koordinatė yra tik žiočių.
"""
import json
import math
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://alisas.lt/api/public/v1"
OUT = Path("app/src/main/assets/waters.json")
COORDS_FILE = Path(__file__).resolve().parent / "uetk_coords.json"
SHORELINE_FILE = Path(__file__).resolve().parent / "uetk_shoreline.json"
STOCKING_FILE = Path(__file__).resolve().parent / "stocking.json"
STOCKING_API = "https://maps.biip.lt/proxy/zuvinimas/public/uetk/statistics/byYear"
UETK_API = ("https://get.data.gov.lt/datasets/gov/aaa/ezerai_tvenkiniai"
            "/EzerasTvenkinys")
# Baltijos jūra (00090001) - ne ežeras, centro taškas būtų jūroje.
SKIP_CODES = {"00090001"}

def get(url):
    # ALIS kartais trumpam neatsako; bandome kelis kartus, kad build nekristų.
    last_exc = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ZvejuKalendorius/1.0"})
            with urllib.request.urlopen(req, timeout=40) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            last_exc = exc
            time.sleep(5 * (attempt + 1))
    raise last_exc


# --- LKS94 (EPSG:3346) -> WGS84 -------------------------------------------
# Transverse Mercator, GRS80, centrinis meridianas 24°, k0=0.9998,
# false easting 500000. Patikrinta su UETK pavyzdžiais (Rėkyva, Talkša...).
_A = 6378137.0
_F = 1 / 298.257222101
_E2 = _F * (2 - _F)
_EP2 = _E2 / (1 - _E2)
_K0 = 0.9998
_LON0 = math.radians(24)
_FE = 500000.0


def lks94_to_wgs84(northing, easting):
    x = easting - _FE
    m = northing / _K0
    mu = m / (_A * (1 - _E2 / 4 - 3 * _E2 ** 2 / 64 - 5 * _E2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - _E2)) / (1 + math.sqrt(1 - _E2))
    fp = (mu
          + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu)
          + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
          + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
          + (1097 * e1 ** 4 / 512) * math.sin(8 * mu))
    sinfp, cosfp, tanfp = math.sin(fp), math.cos(fp), math.tan(fp)
    c1 = _EP2 * cosfp ** 2
    t1 = tanfp ** 2
    n1 = _A / math.sqrt(1 - _E2 * sinfp ** 2)
    r1 = _A * (1 - _E2) / (1 - _E2 * sinfp ** 2) ** 1.5
    d = x / (n1 * _K0)
    lat = fp - (n1 * tanfp / r1) * (
        d ** 2 / 2
        - (5 + 3 * t1 + 10 * c1 - 4 * c1 ** 2 - 9 * _EP2) * d ** 4 / 24
        + (61 + 90 * t1 + 298 * c1 + 45 * t1 ** 2 - 252 * _EP2 - 3 * c1 ** 2) * d ** 6 / 720)
    lon = _LON0 + (d - (1 + 2 * t1 + c1) * d ** 3 / 6
                   + (5 - 2 * c1 + 28 * t1 - 8 * c1 ** 2 + 8 * _EP2
                      + 24 * t1 ** 2) * d ** 5 / 120) / cosfp
    return math.degrees(lat), math.degrees(lon)


def _valid(lat, lon):
    return 53.8 <= lat <= 56.5 and 20.9 <= lon <= 26.9


def load_static_coords():
    try:
        data = json.loads(COORDS_FILE.read_text(encoding="utf-8"))
        coords = {}
        for code, v in data.items():
            if code in SKIP_CODES or not isinstance(v, list) or len(v) < 2:
                continue
            lat, lon = float(v[0]), float(v[1])
            area = float(v[2]) if len(v) > 2 and v[2] is not None else None
            if _valid(lat, lon):
                coords[str(code)] = (lat, lon, area)
        return coords
    except Exception as exc:
        print(f"WARNING: static coords not loaded ({exc})")
        return {}


def fetch_uetk_coords():
    """Šviežios UETK koordinatės iš data.gov.lt Spinta API.

    Grąžina {code: (lat, lon, area_ha)} arba {} jei nepavyko.
    """
    coords = {}
    offset = 0
    limit = 1000
    while True:
        query = urllib.parse.quote(
            f"select(kadastroid,koord,pav_plotas)&limit({limit})&offset({offset})",
            safe="(),&=")
        req = urllib.request.Request(
            f"{UETK_API}?{query}",
            headers={"User-Agent": "ZvejuKalendorius/1.0",
                     "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=40) as response:
            payload = json.loads(response.read().decode("utf-8"))
        rows = payload.get("_data") if isinstance(payload, dict) else payload
        if not isinstance(rows, list) or not rows:
            break
        for row in rows:
            if not isinstance(row, dict):
                continue
            code = str(row.get("kadastroid") or "").strip()
            if not code or code in SKIP_CODES:
                continue
            nums = re.findall(r"-?\d+(?:\.\d+)?", str(row.get("koord") or ""))
            if len(nums) < 2:
                continue
            first, second = float(nums[0]), float(nums[1])
            # UETK koord = POINT (šiaurė rytai): pirmas skaičius - northing.
            northing, easting = (first, second) if first > 1000000 else (second, first)
            lat, lon = lks94_to_wgs84(northing, easting)
            if not _valid(lat, lon):
                continue
            try:
                area = float(row.get("pav_plotas"))
            except (TypeError, ValueError):
                area = None
            coords[code] = (round(lat, 6), round(lon, 6),
                            round(area, 1) if area is not None else None)
        if len(rows) < limit:
            break
        offset += limit
        time.sleep(0.5)
    return coords


def load_coords():
    coords = load_static_coords()
    try:
        fresh = fetch_uetk_coords()
        # Tik pilnas rinkinys keičia statinį; dalinis atsakymas ignoruojamas.
        if len(fresh) >= 3000:
            print(f"UETK koordinatės iš data.gov.lt: {len(fresh)}")
            coords.update(fresh)
        else:
            print(f"WARNING: UETK API grąžino tik {len(fresh)} įrašų, "
                  f"naudojamas statinis failas ({len(coords)})")
    except Exception as exc:
        print(f"WARNING: UETK API nepasiekiama ({exc}), "
              f"naudojamas statinis failas ({len(coords)})")
    return coords


def load_shoreline():
    """Pakrantės ilgis km pagal kodą (UETK WFS, statinis failas)."""
    try:
        return {str(k): float(v) for k, v in
                json.loads(SHORELINE_FILE.read_text(encoding="utf-8")).items()}
    except Exception as exc:
        print(f"WARNING: shoreline not loaded ({exc})")
        return {}


def _compact_stocking(data):
    out = {}
    for code, v in (data or {}).items():
        rows = []
        for year, yv in sorted((v.get("byYear") or {}).items(),
                                reverse=True)[:4]:
            for fv in (yv.get("byFish") or {}).values():
                if fv.get("count"):
                    rows.append([int(year), fv["fishType"]["label"],
                                 fv["count"]])
        rows.sort(key=lambda r: (-r[0], -r[2]))
        if rows:
            out[str(code)] = rows[:6]
    return out


def load_stocking():
    """Įžuvinimas iš BĮIP viešo API; nepavykus - statinis failas."""
    try:
        req = urllib.request.Request(
            STOCKING_API, headers={"User-Agent": "ZvejuKalendorius/1.0"})
        with urllib.request.urlopen(req, timeout=40) as response:
            fresh = _compact_stocking(
                json.loads(response.read().decode("utf-8")))
        if len(fresh) >= 500:
            print(f"Įžuvinimas iš BĮIP: {len(fresh)} telkinių")
            return fresh
        print(f"WARNING: BĮIP grąžino tik {len(fresh)}, statinis failas")
    except Exception as exc:
        print(f"WARNING: BĮIP nepasiekiama ({exc}), statinis failas")
    try:
        return json.loads(STOCKING_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


try:
    municipalities = get(f"{BASE}/cl/savivaldybes")
    waters = []
    for municipality in municipalities:
        mid = municipality["id"]
        all_waters = get(f"{BASE}/cl/vandensTelkiniai?savivaldybe={mid}")
        leased = get(f"{BASE}/stats/l03/{mid}/true")
        leased_by_id = {row["vandensTelkinys"]["id"]: row for row in leased}
        for water in all_waters:
            row = leased_by_id.get(water["id"])
            waters.append({
                "code": water.get("kodas"),
                "name": water.get("pavadinimas"),
                "type": (water.get("telkinioTipas") or {}).get("pavadinimas"),
                "municipality": municipality.get("pavadinimas"),
                "leased": row is not None,
                "limited": bool(row and row.get("licenzine")),
                "tenant": row.get("imonesPavadinimas") if row else None,
                "leaseValidUntil": row.get("galiojaIki") if row else None,
            })
        time.sleep(0.5)

    # Keep duplicates across municipalities: a lease may cover only one part of a water body.
    best = {}
    for row in waters:
        key = (row["code"], row["municipality"])
        if key not in best or (row["leased"] and not best[key]["leased"]):
            best[key] = row
    rows = list(best.values())

    # UETK koordinatės/plotas tik ežerams ir tvenkiniams (ne upėms).
    coords = load_coords()
    lake_codes = {r["code"] for r in rows if r["type"] == "Ežerai/tvenkiniai"}
    for row in rows:
        if row["type"] != "Ežerai/tvenkiniai":
            continue
        hit = coords.get(str(row["code"]))
        if hit:
            row["lat"], row["lon"], row["area"] = hit[0], hit[1], hit[2]
    shoreline = load_shoreline()
    stocking = load_stocking()
    for row in rows:
        code = str(row["code"])
        if code in shoreline:
            row["shoreline"] = shoreline[code]
        if code in stocking:
            row["stocking"] = stocking[code]
    print(f"Pakrantė: {sum(1 for r in rows if 'shoreline' in r)} įrašų, "
          f"įžuvinimas: {sum(1 for r in rows if 'stocking' in r)} įrašų")
    covered = len([c for c in lake_codes if str(c) in coords])
    print(f"Koordinatės: {covered}/{len(lake_codes)} unikalių ežerų/tvenkinių kodų")
    # Apsauga nuo tuščio/dalinio ALIS atsakymo: jei išnuomotų skaičius
    # įtartinai mažas arba krito daugiau nei perpus, senas failas lieka.
    new_leased = sum(bool(x['leased']) for x in rows)
    old_leased = None
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding="utf-8"))
            old_leased = sum(bool(x.get('leased')) for x in old.get('waters', []))
        except Exception:
            old_leased = None
    if new_leased < 100 or (old_leased and new_leased < old_leased * 0.5):
        print(f"WARNING: ALIS grąžino tik {new_leased} išnuomotų "
              f"(buvo {old_leased}); waters.json neperrašomas")
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps({"generated": date.today().isoformat(), "source": "ALIS L03", "waters": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Telkinių: {len(rows)}, išnuomotų: {sum(bool(x['leased']) for x in rows)}, limituotų: {sum(bool(x['limited']) for x in rows)}")
except Exception as exc:
    # Jei ALIS nepasiekiama, build neturi kristi: lieka repozitorijoje esanti
    # paskutinė gera waters.json kopija.
    if OUT.exists():
        print(f"WARNING: ALIS data refresh failed ({exc}); keeping existing {OUT}")
    else:
        raise
