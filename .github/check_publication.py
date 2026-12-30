"""Validate public links and metadata without network access."""
from pathlib import Path
import xml.etree.ElementTree as ET
import hashlib
import re
import subprocess

base = "https://valentin-kretov.github.io/Kretov-Matrix-3.0/"
urls = [e.text for e in ET.parse("sitemap.xml").iterfind(".//{*}loc")]
expected = {base + p for p in ("", "start.html", "signed-readings.html", "pleroma/docs/")}
assert expected <= set(urls) and len(urls) == len(set(urls))
for url in urls:
    assert url.startswith(base)
    assert Path(url[len(base):] + ("index.html" if url.endswith("/") else "")).is_file()
assert base+"sitemap.xml" in Path("robots.txt").read_text()
root = Path("pleroma")
readme = (root / "README.md").read_text()
for f in ("index.html", "docs/index.html"):
    page = (root/f).read_text()
    assert "/blob/main/https:" not in page
    assert "/blob/main/pleroma/QA.md" in page
    for target in ("linux-arm64","linux-x64","windows-wsl2","macos-arm64"):
        assert target+".zip" in page and "PLEROMA-"+target+".zip" in readme
    for script in re.findall(r"<script>(.*?)</script>", page, re.S):
        subprocess.run(["node","--check"], input=script, text=True, check=True)
for line in (root/"SHA256SUMS").read_text().splitlines():
    digest, filename = line.split("  ",1)
    if filename in {"data/long.ids","llama.pt","rwkv.pt"}:
        continue
    assert hashlib.sha256((root/filename).read_bytes()).hexdigest() == digest, filename
print("Publication checks passed")
