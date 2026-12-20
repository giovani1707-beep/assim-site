"""Home, dez/2026 (2): "Últimas notícias" in a single row (idempotent).

- Only the 3 newest posts (posts.slice(0, 3)).
- Desktop: 3 columns. Mobile (<=760px): one horizontal row that scrolls sideways.
Run i18n_build.py afterwards.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack

OLD_GRID = '<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(420px,1fr)); gap: 8px">'
NEW_GRID = '<div data-news-row="" style="display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 8px">'
MOBILE = ("  [data-news-row]{grid-template-columns:none !important;grid-auto-flow:column;grid-auto-columns:88%;"
          "overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin:0 -16px;padding:0 16px}\n"
          "  [data-news-row]>*{scroll-snap-align:start;min-height:0 !important;padding:8px !important;gap:12px !important}\n"
          "  [data-news-row]>a>div:first-child{width:88px !important}\n"
          "  [data-news-row]>a>img{display:none !important}\n"
          "  [data-news-row]>a>div:nth-child(2)>span:first-child{white-space:nowrap;align-self:flex-start}\n"
          "  [data-news-row]>a>div:nth-child(2)>span:nth-child(2){font-size:17px !important;line-height:20px !important}")
ANCHOR = '  section[data-screen-label="Números"]{'

p = os.path.join(SITE, "index.html")
s, d = unpack(p)
t = d["template"]
t = t.replace(OLD_GRID, NEW_GRID)
t = t.replace('hint-placeholder-count="4"', 'hint-placeholder-count="3"')
i = t.index("      posts: [")
j = t.index("\n      ]", i)
if not t[j:j + 30].startswith("\n      ].slice(0, 3),"):
    t = t[:j] + "\n      ].slice(0, 3)," + t[j + len("\n      ],"):]
t = "\n".join(l for l in t.split("\n") if not l.startswith("  [data-news-row]"))
if True:
    k = t.index(ANCHOR)
    t = t[:k] + MOBILE + "\n" + t[k:]
d["template"] = t
print("index.html", pack(s, d, p), "bytes")
