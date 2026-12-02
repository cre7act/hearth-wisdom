"""Convert finished article pages (articles/*.html, layout v2) into WordPress
block content that the theme's patterns understand.

usage: python3 tools/convert.py articles content
  -> content/<slug>.html        block markup for post_content
  -> content/media/<key>.webp   images the posts use
  -> content/posts.json         manifest read by playground/import.php
"""
import json
import re
import shutil
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent))
from blocks import (cards, defn, h2, history, illust, image, lessons, p,  # noqa: E402
                    reflection, related, scripture, spectrum)

src, out = Path(sys.argv[1]), Path(sys.argv[2])
(out / "media").mkdir(parents=True, exist_ok=True)

MONTHS = {m: i for i, m in enumerate(
    "January February March April May June July August September October November December".split(), 1)}
TONE = {"flat": "bad", "mid": "mid", "up": "good"}
SPECTRUM_TONE = {"tag-green": "good", "tag-yellow": "mid", "tag-red": "bad"}
DAY = {"parable-of-the-talents": 1, "borrower-is-slave-to-the-lender": 16, "whoever-serves-is-the-greatest": 30}
SMALL = {"Of", "The", "And", "To", "A", "In"}


def inner(el):
    return el.decode_contents().strip()


def text(el):
    return re.sub(r"\s+", " ", el.get_text(" ")).strip()


def slugify(s):
    s = re.sub(r"^the ", "", s.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def tag_name(t):
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Za-z])(?=[0-9])", " ", t.lstrip("#")).split()
    return " ".join(w.lower() if i and w in SMALL else w for i, w in enumerate(words))


posts = []
for page in sorted(src.glob("*-en.html")):
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    hero = soup.select_one("section.hero")
    title = text(hero.select_one("h1.art-title")).replace(" :", ":")
    eyebrow = text(hero.select_one(".art-eyebrow"))
    meta = [text(s) for s in hero.select(".art-meta span")]
    verse = next((m.lstrip("✝ ").strip() for m in meta if m.startswith("✝")), "")
    when = next((m for m in meta if m.startswith("📅")), "").lstrip("📅 ").split()
    slug = slugify(title.split(":")[0])
    date = f"{when[1]}-{MONTHS[when[0]]:02d}-{DAY.get(slug, 1):02d} 09:00:00" if len(when) == 2 else ""

    featured = None
    hf = hero.select_one("figure.hero-figure img")
    if hf:
        featured = Path(hf["src"]).stem
        shutil.copy(src / hf["src"], out / "media" / f"{featured}.webp")

    blocks, tags, media = [], [], [featured] if featured else []
    for el in soup.select_one(".body-text").find_all(recursive=False):
        cls = el.get("class") or []
        if el.name == "p" and not cls:
            blocks.append(p(inner(el)))
        elif el.name == "h2":
            blocks.append(h2(inner(el)))
        elif "scripture" in cls or "closing-scripture" in cls:
            blocks.append(scripture(inner(el.select_one(".scripture-text")), text(el.select_one(".scripture-ref")),
                                    closing="closing-scripture" in cls))
        elif "defn-box" in cls:
            blocks.append(defn(text(el.select_one(".defn-label")),
                               [(inner(r.select_one(".defn-key")), inner(r.select_one(".defn-val")))
                                for r in el.select(".defn-row")]))
        elif "servant-cards" in cls:
            items = []
            for c in el.select(".servant-card"):
                ch = c.select_one(".servant-change")
                tone = next((TONE[k] for k in ch.get("class", []) if k in TONE), "mid")
                items.append((tone, text(c.select_one(".servant-no")), text(c.select_one(".servant-name")), text(ch),
                              inner(c.select_one(".servant-body p")), inner(c.select_one(".servant-result"))))
            blocks.append(cards(items))
        elif "debt-spectrum" in cls:
            rows = []
            for r in el.select(".spectrum-row"):
                t = r.select_one(".spectrum-tag")
                tone = next((SPECTRUM_TONE[k] for k in t.get("class", []) if k in SPECTRUM_TONE), "mid")
                rows.append((tone, text(t), inner(r.select_one(".spectrum-desc"))))
            blocks.append(spectrum(text(el.select_one(".spectrum-label")), rows))
        elif "lessons" in cls:
            blocks.append(lessons([(inner(l.select_one(".lesson-title")), inner(l.select_one(".lesson-text")))
                                   for l in el.select(".lesson")]))
        elif el.name == "figure" and "illust" in cls:
            img = el.select_one("img")
            key = Path(img["src"]).stem
            shutil.copy(src / img["src"], out / "media" / f"{key}.webp")
            media.append(key)
            cap = el.select_one("figcaption")
            blocks.append(image(key, img.get("alt", ""), inner(cap) if cap else ""))
        elif "illust-slot" in cls:
            n = text(el.select_one(".illust-label")).split()[-1]
            blocks.append(illust(n, inner(el.select_one(".illust-desc"))))
        elif "history" in cls:
            blocks.append(history(text(el.select_one(".history-label")),
                                  [inner(i.select_one("span") or i) for i in el.select(".history-item")]))
        elif "reflection" in cls:
            t = el.select_one(".reflection-title")
            blocks.append(reflection(text(t) if t else "",
                                     [inner(q) for q in el.select(".reflection-q")]))
        elif "related" in cls:
            blocks.append(related(text(el.select_one(".related-label")),
                                  [(text(a.select_one(".related-name")), "#", text(a.select_one(".related-cat")))
                                   for a in el.select(".related-item")]))
        elif "tags" in cls:
            tags = [tag_name(text(a)) for a in el.select(".tag")]
        elif "disclaimer" in cls:
            continue  # the template adds it
        else:
            raise SystemExit(f"{page.name}: unknown block <{el.name} class={cls}>")

    (out / f"{slug}.html").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    posts.append({
        "slug": slug, "file": f"{slug}.html", "title": title,
        "excerpt": text(soup.select_one(".lead-box")),
        "category": eyebrow.split("·")[0].strip(), "verse": verse, "tags": tags,
        "date": date, "featured": featured, "media": sorted(set(media)),
    })
    print(f"{page.name} -> {slug}.html  blocks={len(blocks)} media={media}")

(out / "posts.json").write_text(json.dumps(posts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
