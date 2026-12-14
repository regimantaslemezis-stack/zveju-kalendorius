"""Static integrity checks for the supplied data and app source."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
waters_path = root / "app/src/main/assets/waters.json"
waters_data = json.loads(waters_path.read_text(encoding="utf-8"))
rows = waters_data["waters"]
assert len(rows) > 5000, f"ALIS rows suspiciously few: {len(rows)}"
assert sum(bool(x["leased"]) for x in rows) >= 100, "Leased count suspiciously low"
assert sum(bool(x["limited"]) for x in rows) >= 10, "Limited count suspiciously low"
assert waters_data.get("generated"), "Missing generated date"

by_name = {}
for row in rows:
    by_name.setdefault(row["name"], []).append(row)
assert any(x["leased"] for x in by_name.get("Talkša", [])), "Talkša lease record missing"
assert any(x["leased"] for x in by_name.get("Ginkūnų ežeras", [])), "Ginkūnų ežeras lease record missing"
assert any(not x["leased"] for x in by_name.get("Rėkyva", [])), "Rėkyva unleased record missing"

image = root / "app/src/main/assets/ezeras.webp"
sha = hashlib.sha256(image.read_bytes()).hexdigest()
assert sha == "c97cf6b63c931ac0bb3ca1539f42f297550ef1168b3e31597c171c7e64d63125", sha

html = (root / "app/src/main/assets/www/index.html").read_text(encoding="utf-8")
script = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
subprocess.run(["node", "--check"], input=script, text=True, check=True)
for required in ["Šiandien", "Žuvys ir dydžiai", "Metų kalendorius", "Telkinys ir leidimas", "Leidimų kainos", "ALIS L03"]:
    assert required in html, f"Missing section/text: {required}"
# Verify the date rules on the exact reference day from the design spec.
rule_test = r"""
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync('app/src/main/assets/www/index.html','utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const a=js.indexOf('const species='),b=js.indexOf('function dateLong');
const ctx={};vm.createContext(ctx);
vm.runInContext(js.slice(a,b)+';globalThis.__data={species,status};',ctx);
const {species,status}=ctx.__data;
const tally=d=>species.reduce((acc,f)=>{acc[status(f,new Date(...d))[0]]++;return acc},{ok:0,bad:0,special:0});
const ref=tally([2026,11,11]);
if(ref.ok!==15||ref.bad!==5||ref.special!==0)throw new Error('2026-12-11 expected 15/5/0, got '+JSON.stringify(ref));
const eel=species.find(x=>x.name==='Vėgėlė');
if(status(eel,new Date(2026,11,15))[0]!=='bad')throw new Error('Vėgėlė ban must include 15 December');
const catfish=species.find(x=>x.name==='Šamas');
if(status(catfish,new Date(2027,0,1))[0]!=='bad')throw new Error('Cross-year ban must include 1 January');
"""
subprocess.run(["node", "-e", rule_test], cwd=root, check=True)
print("OK: ALIS data counts, key waters, exact hero image, required sections, JS syntax and date-rule checks.")
