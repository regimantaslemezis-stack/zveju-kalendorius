"""Download the exact Google Fonts families required by the design into app assets."""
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
    req = urllib.request.Request(css_url, headers={"User-Agent": "Mozilla/5.0 Chrome/120 Safari/537.36"})
    css = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    blocks = re.findall(r"@font-face\s*\{.*?\}", css, re.S)
    urls = []
    for block in blocks:
        if "U+0100" in block or "U+1E00" in block:
            match = re.search(r"url\((https://[^)]+)\)", block)
            if match:
                urls.append(match.group(1))
    if not urls:
        raise RuntimeError(f"Google Fonts CSS did not contain a latin-ext font for {filename}")
    # Google Fonts returns the same variable font URL for the requested weight range.
    font_url = urls[-1]
    data = urllib.request.urlopen(font_url, timeout=30).read()
    (OUT / f"{filename}.woff2").write_bytes(data)
    print(f"Downloaded {filename}: {len(data)} bytes")
