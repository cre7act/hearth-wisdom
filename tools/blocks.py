"""Block-markup helpers for Hearth Wisdom components.

The same helpers build the theme's block patterns and the post content,
so pattern markup and real posts never drift apart.
"""
import json
from html import escape


def _attrs(d):
    return (" " + json.dumps(d, ensure_ascii=False, separators=(",", ":"))) if d else ""


def p(html, cls=None):
    a = {"className": cls} if cls else {}
    c = f' class="{cls}"' if cls else ""
    return f"<!-- wp:paragraph{_attrs(a)} -->\n<p{c}>{html}</p>\n<!-- /wp:paragraph -->"


def h2(text):
    return f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{text}</h2>\n<!-- /wp:heading -->'


def group(cls, *inner):
    a = {"className": cls}
    body = "\n".join(inner)
    return f'<!-- wp:group{_attrs(a)} -->\n<div class="wp-block-group {cls}">\n{body}\n</div>\n<!-- /wp:group -->'


def ul(cls, items):
    a = {"className": cls}
    lis = "\n".join(f"<!-- wp:list-item -->\n<li>{i}</li>\n<!-- /wp:list-item -->" for i in items)
    return f'<!-- wp:list{_attrs(a)} -->\n<ul class="wp-block-list {cls}">\n{lis}\n</ul>\n<!-- /wp:list -->'


# ---- components -------------------------------------------------------

def scripture(text, ref, closing=False):
    cls = "hw-scripture is-closing" if closing else "hw-scripture"
    return group(cls, p(text, "hw-scripture-text"), p(ref, "hw-scripture-ref"))


def defn(label, rows):
    return group("hw-defn", p(label, "hw-label"),
                 *[group("hw-defn-row", p(k, "hw-defn-key"), p(v, "hw-defn-val")) for k, v in rows])


def cards(items):
    """items: (tone, no, name, badge, body, result) — tone in bad|mid|good"""
    out = []
    for tone, no, name, badge, body, result in items:
        out.append(group(f"hw-card is-{tone}",
                         group("hw-card-head", p(no, "hw-card-no"), p(name, "hw-card-name"), p(badge, "hw-badge")),
                         group("hw-card-body", p(body), p(result, "hw-result"))))
    return group("hw-cards", *out)


def lessons(items):
    return group("hw-lessons", *[
        group("hw-lesson", p(f"{i + 1:02d}", "hw-lesson-n"),
              group("hw-lesson-body", p(t, "hw-lesson-title"), p(x, "hw-lesson-text")))
        for i, (t, x) in enumerate(items)])


def illust(n, desc):
    return group("hw-illust", p(f"Illustration {n}", "hw-label"), p(desc, "hw-illust-desc"))


def history(label, items):
    return group("hw-history", p(label, "hw-label"), *[p(i, "hw-history-item") for i in items])


def reflection(title, qs):
    """The closing questions. Since 11-30 the section h2 carries the heading, so title is usually empty."""
    parts = ([p(title, "hw-reflection-title")] if title else []) + [ul("hw-reflection-list", qs)]
    return group("hw-reflection", *parts)


def related(label, links):
    """links: (title, href, note)"""
    return group("hw-related", p(label, "hw-label"),
                 ul("hw-related-list", [f'<a href="{h}">{t}</a> <em>{n}</em>' if n else f'<a href="{h}">{t}</a>'
                                        for t, h, n in links]))


def disclaimer():
    return p("This blog explores economic history and timeless wisdom through the lens of ancient texts. "
             "It is not financial advice and does not recommend any company or security. "
             "Scripture quotations are from the NIV (New International Version) unless otherwise noted. "
             "Scripture taken from the Holy Bible, New International Version®, NIV® Copyright ©1973, 1978, 1984, 2011 "
             "by Biblica, Inc.® Used by permission. All rights reserved worldwide.", "hw-disclaimer")


def spectrum(label, rows):
    """rows: (tone, tag, desc) — tone in good|mid|bad"""
    return group("hw-spectrum", p(label, "hw-label"),
                 *[group("hw-spectrum-row", p(tag, f"hw-spectrum-tag is-{tone}"), p(desc, "hw-spectrum-desc"))
                   for tone, tag, desc in rows])


def image(key, alt, caption, align="wide"):
    """Image block. {{media:KEY:id}} / {{media:KEY:url}} are filled in by playground/import.php."""
    attrs = '{"id":{{media:%s:id}},"sizeSlug":"large","linkDestination":"none","align":"%s","className":"hw-figure"}' % (key, align)
    cap = f'<figcaption class="wp-element-caption">{caption}</figcaption>' if caption else ""
    return (f"<!-- wp:image {attrs} -->\n"
            f'<figure class="wp-block-image align{align} size-large hw-figure"><img src="{{{{media:{key}:url}}}}" alt="{escape(alt)}" class="wp-image-{{{{media:{key}:id}}}}"/>{cap}</figure>\n'
            "<!-- /wp:image -->")
