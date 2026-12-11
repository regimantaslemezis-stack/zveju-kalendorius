"""Refresh waters.json from ALIS public API; no login or third-party packages required."""
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://alisas.lt/api/public/v1"
OUT = Path("app/src/main/assets/waters.json")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ZvejuKalendorius/1.0"})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))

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
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({"generated": date.today().isoformat(), "source": "ALIS L03", "waters": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Telkinių: {len(rows)}, išnuomotų: {sum(bool(x['leased']) for x in rows)}, limituotų: {sum(bool(x['limited']) for x in rows)}")
