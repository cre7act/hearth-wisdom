"""Build the WordPress Playground blueprint for the PR preview / main link.

It installs the theme straight from GitHub, downloads content/ (posts.json,
post HTML, media) and runs playground/import.php — the same importer that
`npm run dev` uses locally.

usage:
  python3 tools/make_blueprint.py OWNER/REPO REF            -> prints JSON
  python3 tools/make_blueprint.py OWNER/REPO main > playground/blueprint.json
"""
import json
import sys
from pathlib import Path

repo, ref = sys.argv[1], sys.argv[2]
raw = f"https://raw.githubusercontent.com/{repo}/{ref}"
root = Path(__file__).resolve().parent.parent
posts = json.loads((root / "content/posts.json").read_text(encoding="utf-8"))

files = ["posts.json"] + [p["file"] for p in posts]
files += sorted({f"media/{m}.webp" for p in posts for m in p["media"] + ([p["featured"]] if p["featured"] else [])})

steps = [
    {"step": "login", "username": "admin"},
    {"step": "installTheme",
     "themeData": {"resource": "git:directory", "url": f"https://github.com/{repo}", "ref": ref, "path": "theme/hearth-wisdom"},
     "options": {"activate": True}},
    {"step": "mkdir", "path": "/hw/content/media"},
    {"step": "mkdir", "path": "/hw/playground"},
]
steps += [{"step": "writeFile", "path": f"/hw/content/{f}", "data": {"resource": "url", "url": f"{raw}/content/{f}"}} for f in files]
steps += [
    {"step": "writeFile", "path": "/hw/playground/import.php", "data": {"resource": "url", "url": f"{raw}/playground/import.php"}},
    {"step": "runPHP", "code": "<?php define( 'HW_CONTENT_DIR', '/hw/content' ); require '/hw/playground/import.php';"},
]

print(json.dumps({
    "$schema": "https://playground.wordpress.net/blueprint-schema.json",
    "landingPage": f"/{posts[0]['slug']}/",
    "preferredVersions": {"php": "8.3", "wp": "latest"},
    "steps": steps,
}, indent=2, ensure_ascii=False))
