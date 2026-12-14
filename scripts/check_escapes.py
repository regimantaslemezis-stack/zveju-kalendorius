#!/usr/bin/env python3
"""Ieško neescapintų telkinio laukų innerHTML šablonuose.

Telkinio duomenys ateina iš ALIS/UETK/BĮIP, todėl kiekvienas laukas
(name, municipality, tenant, type, code, leaseValidUntil) prieš dedant
į innerHTML turi eiti per escHtml(). Šis testas pagauna pamirštą vietą.
"""
import re
import sys
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "app/src/main/assets/www/index.html"
FIELDS = ["name", "municipality", "tenant", "type", "code", "leaseValidUntil"]
# ${w.name}, ${it.w.name}, '+w.name+' ir pan. be escHtml(
OBJ = r"(?:[\w]+\.)?w|p\.water"
PATTERN = re.compile(
    r"(?:\$\{\s*(?!escHtml\()(?:" + OBJ + r")\.(?:" + "|".join(FIELDS) + r")\s*\}"
    r"|\+\s*(?!escHtml\()(?:" + OBJ + r")\.(?:" + "|".join(FIELDS) + r")\s*\+)"
)

def main() -> int:
    text = HTML.read_text(encoding="utf-8")
    bad = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if "function permitLabel" in line:
            continue  # tekstas, veliau escapinamas kaip reason
        if "innerHTML" not in line and "${" not in line and "return" not in line:
            continue
        for m in PATTERN.finditer(line):
            # escHtml(w.name) jau filtruojamas; praleidžiam palyginimus ir priskyrimus
            snippet = line[max(0, m.start() - 30):m.end() + 30]
            if any(op in snippet for op in ("===", "!==", "=>", ".value", "textContent")):
                continue
            bad.append((lineno, snippet.strip()))
    if bad:
        print("Neescapinti telkinio laukai:")
        for lineno, snippet in bad:
            print(f"  {lineno}: {snippet}")
        return 1
    print("check_escapes: OK, neescapintų telkinio laukų nerasta")
    return 0

if __name__ == "__main__":
    sys.exit(main())
