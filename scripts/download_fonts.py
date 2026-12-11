"""Download the exact Google Fonts families required by the design into app assets.

Fonts are also embedded in index.html as data URIs, so a download problem
here must never fail the build: warn and continue instead of raising.
"""
import re
import urllib.request
from pathlib import Path

OUT = Path("app/src/main/assets/www/fonts")
OUT.mkdir(parents=True, exist_ok=True)
FAMILIES = {
    "Manrope": "https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap",
    "BricolageGrotesque": "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&display=swap",
}
for filename, css_url in FAMILIES.items():
    try:
        req = urllib.request.Request(css_url, headers={"User-Agent": "Mozilla/5.0 Chrome/120 Safari/537.36"})
        css = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
        blocks = re.findall(r"@font-face\s*\{.*?\}", css, re.S)
        latin_ext = []
        latin = []
        any_url = []
        for block in blocks:
            match = re.search(r"url\((https://[^)]+)\)", block)
            if not match:
                continue
            any_url.append(match.group(1))
            if "U+0100" in block:
                latin_ext.append(match.group(1))
            elif "U+0000" in block:
                latin.append(match.group(1))
        urls = latin_ext or latin or any_url
        if not urls:
            print(f"WARNING: no font URL found for {filename}; embedded fonts in index.html will be used")
            continue
        font_url = urls[-1]
        data = urllib.request.urlopen(font_url, timeout=30).read()
        (OUT / f"{filename}.woff2").write_bytes(data)
        print(f"Downloaded {filename}: {len(data)} bytes")
    except Exception as exc:  # never fail the build over fonts
        print(f"WARNING: could not download {filename} ({exc}); embedded fonts in index.html will be used")
