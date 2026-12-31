"""Build the design preview site (GitHub Pages) from articles/.

usage: python3 tools/build_site.py articles _site [label]
  -> _site/index.html        list of every article (newest number first)
  -> _site/<article>.html    the article pages as they are
  -> _site/img/              illustrations
The site is published by .github/workflows/pages.yml:
  main          -> https://cre7act.github.io/hearth-wisdom/
  pull request  -> https://cre7act.github.io/hearth-wisdom/pr-<number>/
"""
import html
import re
import shutil
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from approval import load as load_status, state as approval_state  # noqa: E402

src, out = Path(sys.argv[1]), Path(sys.argv[2])
label = sys.argv[3] if len(sys.argv) > 3 else "main"
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
if (src / "img").exists():
    shutil.copytree(src / "img", out / "img")

status = load_status(src)
items = []
for page in sorted(src.glob("*.html"), reverse=True):
    # preview copies stay out of search results until the real blog publishes them
    raw = page.read_text(encoding="utf-8")
    if 'name="robots"' not in raw:
        raw = raw.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
    (out / page.name).write_text(raw, encoding="utf-8")
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    t = soup.select_one("h1.art-title")
    eb = soup.select_one(".art-eyebrow")
    lead = soup.select_one(".lead-box")
    fig = soup.select_one("figure.hero-figure img")
    lang = "KO" if (soup.html and soup.html.get("lang") == "ko") else "EN"
    items.append({
        "file": page.name, "lang": lang,
        "no": page.name.split("-")[0],
        "title": re.sub(r"\s+", " ", t.get_text(" ")).replace(" :", ":").strip() if t else page.stem,
        "eyebrow": re.sub(r"\s+", " ", eb.get_text(" ")).strip() if eb else "",
        "lead": re.sub(r"\s+", " ", lead.get_text(" ")).strip() if lead else "",
        "img": fig["src"] if fig else "",
        "state": approval_state(src, page.name, status),
    })

cards = "\n".join(f"""  <a class="card" href="{html.escape(i['file'])}">
    {f'<img src="{html.escape(i["img"])}" alt="" loading="lazy">' if i['img'] else '<span class="ph">일러스트 준비 중</span>'}
    <span class="meta"><b>{i['no']}</b> · {i['lang']}{(' · ' + html.escape(i['eyebrow'])) if i['eyebrow'] else ''}</span>
    <span class="st st-{i['state'][0]}">{html.escape(i['state'][1])}</span>
    <span class="t">{html.escape(i['title'])}</span>
    <span class="l">{html.escape(i['lead'][:140])}{'…' if len(i['lead']) > 140 else ''}</span>
  </a>""" for i in items)

count = {c: sum(1 for i in items if i["state"][0] == c) for c in ("approved", "waiting", "changed", "none")}
summary = f"발행 승인 {count['approved']} · 확인 대기 {count['waiting']}" + (
    f" · 다시 확인 {count['changed']}" if count["changed"] else "") + f" · 요청 전 {count['none']}"

(out / "index.html").write_text(f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex">
<title>Hearth Wisdom 미리보기</title>
<style>
:root{{--bg:#FFFFFF;--fg:#2A1F12;--muted:#7A6A55;--card:#fff;--line:#E8E6E1;--band:#FFFFFF;--band-fg:#1A1208;--gold:#C9A24A;color-scheme:light}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14100A;--fg:#EFE6D6;--muted:#A8987A;--card:#1E170E;--line:#33291B;--band:#1A1208;--band-fg:#F3ECDD;color-scheme:dark}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 Georgia,"Noto Serif KR",serif}}
header{{background:var(--band);color:var(--band-fg);border-bottom:1px solid var(--line);padding:28px max(16px,env(safe-area-inset-left)) 24px}}
header h1{{margin:0;font-size:1.4rem}} header p{{margin:4px 0 0;color:var(--muted);font:13px/1.5 system-ui,sans-serif}}
main{{max-width:780px;margin:0 auto;padding:20px max(16px,env(safe-area-inset-left)) 60px;display:grid;gap:16px}}
.card{{display:flex;flex-direction:column;gap:6px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;color:inherit;text-decoration:none}}
.card img{{width:100%;border-radius:6px;background:#fff}}
.ph{{display:grid;place-items:center;height:72px;border:1px dashed var(--line);border-radius:6px;color:var(--muted);font:13px system-ui,sans-serif}}
.meta{{font:12px system-ui,sans-serif;color:var(--gold);letter-spacing:.04em}}
.st{{align-self:flex-start;font:12px/1 system-ui,sans-serif;padding:5px 8px;border-radius:99px;border:1px solid var(--line);color:var(--muted)}}
.st-approved{{background:#E7F3EA;border-color:#B9DCC2;color:#1F5A2E}}
.st-changed{{background:#FDECEA;border-color:#F2BDB6;color:#8A2318}}
.st-waiting{{background:#FBF4E4;border-color:#EBD9AE;color:#6B4E12}}
@media (prefers-color-scheme:dark){{.st-approved{{background:#183022;border-color:#2C5A3B;color:#BFE6CB}}.st-changed{{background:#3A1A16;border-color:#6E2E26;color:#F6C9C2}}.st-waiting{{background:#2E2513;border-color:#5A4720;color:#F0DDB0}}}}
.t{{font-size:1.1rem;font-weight:700;line-height:1.35}} .l{{color:var(--muted);font-size:.9rem}}
</style></head><body>
<header><h1>🔥 Hearth Wisdom</h1><p>디자인 미리보기 · {html.escape(label)} · 글 {len(items)}편 · {html.escape(summary)}</p></header>
<main>
{cards}
</main></body></html>
""", encoding="utf-8")
print(f"{len(items)} articles -> {out}")
