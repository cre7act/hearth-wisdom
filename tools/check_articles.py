"""Check article pages before they are shared or imported.

usage: python3 tools/check_articles.py [articles]
Fails (exit 1) when a page has:
  - no <html lang>, no <title>, or not exactly one <h1>
  - no <meta name="description">, or the same description as another page
    (a copied description shows the wrong summary when the link is shared)
  - an <img> without alt text, or an image file that does not exist
  - an approved article whose words or pictures changed after approval
    (articles/status.json, tools/approval.py) — it needs Soon's confirmation again
Warns (no failure) when a page has no illustration yet.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from approval import load as load_status, state as approval_state  # noqa: E402

src = Path(sys.argv[1] if len(sys.argv) > 1 else "articles")
errors, warnings = [], []
seen = defaultdict(list)

for page in sorted(src.glob("*.html")):
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    name = page.name
    if not (soup.html and soup.html.get("lang")):
        errors.append(f"{name}: <html lang> missing")
    if not (soup.title and soup.title.get_text(strip=True)):
        errors.append(f"{name}: <title> missing")
    if len(soup.find_all("h1")) != 1:
        errors.append(f"{name}: needs exactly one <h1> (found {len(soup.find_all('h1'))})")
    meta = soup.find("meta", attrs={"name": "description"})
    desc = re.sub(r"\s+", " ", meta.get("content", "")).strip() if meta else ""
    if not desc:
        errors.append(f"{name}: <meta name=\"description\"> missing")
    else:
        seen[desc].append(name)
    imgs = soup.find_all("img")
    if not imgs:
        warnings.append(f"{name}: no illustration yet")
    for img in imgs:
        if not img.get("alt", "").strip():
            errors.append(f"{name}: <img src=\"{img.get('src')}\"> has no alt text")
        s = img.get("src", "")
        if s and not s.startswith(("http:", "https:", "data:")) and not (src / s).exists():
            errors.append(f"{name}: image file not found: {s}")

status = load_status(src)
for page in sorted(src.glob("*.html")):
    code, label = approval_state(src, page.name, status)
    if code == "changed":
        errors.append(f"{page.name}: {label} — 리모컨에서 다시 확인받은 뒤 tools/approval.py --stamp")

for desc, pages in seen.items():
    if len(pages) > 1:
        errors.append(f"same description on {', '.join(pages)}: \"{desc[:60]}…\"")

for w in warnings:
    print("warn ", w)
for e in errors:
    print("ERROR", e)
print(f"{len(list(src.glob('*.html')))} pages checked — {len(errors)} errors, {len(warnings)} warnings")
sys.exit(1 if errors else 0)
