"""Page shell for new static ASSIM pages, reused from an already-built page (faq.html).

The built pages share one header, footer, FAB and filiação modal (ASSIM Design System).
Instead of keeping a separate template, we cut them out of faq.html, so every new page
stays identical to the published ones.
"""
import html, os, re

E = html.escape
_HERE = os.path.dirname(os.path.abspath(__file__))
# Inside the repository (assim-site/_build) the site is the parent folder;
# in the old Drive layout (Site/_build next to Site/assim-site) it is ../assim-site.
SITE = os.path.join(_HERE, "..") if os.path.exists(os.path.join(_HERE, "..", "index.html")) else os.path.join(_HERE, "..", "assim-site")

ARROW = ('<svg class="arrow" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
         '<path d="M 12.175 9 L 0 9 L 0 7 L 12.175 7 L 6.575 1.4 L 8 0 L 16 8 L 8 16 L 6.575 14.6 L 12.175 9 Z" transform="translate(4 4)"/></svg>')
ROW_ARROW = ARROW.replace(' class="arrow"', "")
EXT = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 3h7v7h-2V6.4l-9.3 9.3-1.4-1.4L17.6 5H14V3ZM5 5h6v2H5v12h12v-6h2v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z"/></svg>')


def _template():
    src = open(os.path.join(SITE, "faq.html"), encoding="utf-8").read()
    a = src.index('<main id="conteudo">') + len('<main id="conteudo">')
    b = src.index("</main>")
    return src[:a], src[b:]


def page(title, desc, active, body):
    head, foot = _template()
    head = re.sub(r"<title>.*?</title>", f"<title>{E(title)} · ASSIM</title>", head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(desc)}">', head, count=1)
    head = head.replace(' aria-current="page"', "")
    if active:
        head = head.replace(f'<a href="{active}">', f'<a href="{active}" aria-current="page">', 1)
    return head + "\n" + body + "\n" + foot


def row(label, href, note=None, tags=None):
    n = f'<span class="as-row__note">{note}</span>' if note else ""
    ext = href.startswith("http")
    attrs = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<a class="as-row" href="{href}"{attrs}><span class="as-row__text">'
            f'<span class="as-row__label">{label}</span>{n}</span>{EXT if ext else ROW_ARROW}</a>')
