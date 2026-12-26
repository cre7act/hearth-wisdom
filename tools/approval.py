"""Which articles Soon has approved, and whether they changed after approval.

usage:
  python3 tools/approval.py [articles]              list each page: approved / waiting / no decision
  python3 tools/approval.py articles --stamp FILE KIND DATE DECISION
                                                    record an approval Soon gave in the remote
                                                    (KIND = Go | 컨펌, DATE = YYYY-MM-DD)

articles/status.json keeps one entry per page. An approved entry keeps the hash of what
the reader reads (body text, image files and alt text) at approval time. Changes outside
that — the <head>, share description, styles — do not undo an approval. A change to the
words or the pictures does: the page shows as "다시 확인 필요" until Soon confirms again.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup


def body_hash(page: Path) -> str:
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    body = soup.body or soup
    for tag in body.find_all(["script", "style"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", body.get_text(" ")).strip()
    imgs = [f"{i.get('src', '')}|{re.sub(r'\s+', ' ', i.get('alt', '')).strip()}" for i in body.find_all("img")]
    return hashlib.sha256((text + "\n" + "\n".join(imgs)).encode("utf-8")).hexdigest()


def load(src: Path) -> dict:
    f = src / "status.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"articles": {}}


def state(src: Path, name: str, status: dict) -> tuple[str, str]:
    """-> (code, label) with code in approved | changed | waiting | none"""
    e = status.get("articles", {}).get(name)
    if not e:
        return "none", "확인 요청 전"
    if e.get("state") == "approved":
        if e.get("body_sha256") != body_hash(src / name):
            return "changed", f"다시 확인 필요 (승인 {e.get('at', '')} 뒤 본문 바뀜)"
        return "approved", f"{e.get('kind', '승인')} {e.get('at', '')}"
    return "waiting", "확인 대기"


if __name__ == "__main__":
    args = sys.argv[1:]
    src = Path(args[0] if args and not args[0].startswith("--") else "articles")
    status = load(src)
    if "--stamp" in args:
        i = args.index("--stamp")
        name, kind, date, decision = args[i + 1:i + 5]
        status.setdefault("articles", {})[name] = {
            "state": "approved", "kind": kind, "at": date, "decision": decision,
            "body_sha256": body_hash(src / name),
        }
        (src / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"stamped {name}: {kind} {date}")
        sys.exit(0)
    changed = 0
    for page in sorted(src.glob("*.html")):
        code, label = state(src, page.name, status)
        changed += code == "changed"
        print(f"{code:9} {page.name:22} {label}")
    sys.exit(1 if changed else 0)
