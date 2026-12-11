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
    time.sleep(0.5)  # mandagus tempas

# ALIS klasifikatoriuje pasitaiko dublikatų (tas pats kodas + savivaldybė);
# paliekame vieną įrašą, pirmenybė išnuomotam (saugiau leidimo požiūriu).
# Tas pats telkinys skirtingose savivaldybėse NEjungiamas — nuoma gali
# galioti tik vienos savivaldybės daliai, todėl programėlė paieškoje
# turi rodyti savivaldybę.
best = {}
for x in waters:
    k = (x["code"], x["municipality"])
    if k not in best or (x["leased"] and not best[k]["leased"]):
        best[k] = x
waters = list(best.values())

out = {"generated": date.today().isoformat(), "source": "ALIS L03", "waters": waters}
with open("waters.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"Telkinių: {len(waters)}, išnuomotų: {sum(1 for w in waters if w['leased'])}, limituotų: {sum(1 for w in waters if w['limited'])}")
