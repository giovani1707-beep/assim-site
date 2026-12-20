"""Home hero, round 2 (2026-12-04). Idempotent; run after hero_blue.py.

1. The big "Quero me filiar" bar under the card becomes a Design System button inside the blue card
   (as-btn--white: white pill, blue-900 label, trailing arrow, 10% press on hover).
2. The side tile: the white ASSIM symbol (Logo-negative.svg) centered on an angular (conic) gradient,
   green 0%, orange 40%, blue 80%, back to green at 100% so the seam is invisible.
   The logo is sized by the tile's height (auto 55%), so it scales with the tile on every screen.
"""
import base64, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack

SVG_SRC = os.path.join(HERE, "..", "..", "Logo", "Logo-negative.svg")
SVG_ID = "a5513f00-0000-4000-8000-000000000002"
OLD_PNG_ID = "a5513f00-0000-4000-8000-000000000001"
GRADIENT = "conic-gradient(from 90deg at 50% 50%, #ABCC5D 0%, #F59E2D 40%, #1694D2 80%, #ABCC5D 100%)"

ARROW = ('<svg sc-camel-view-box="0 0 24 24" width="24" height="24" fill="currentColor" style="flex: none; display: block">'
         '<path d="M 12.175 9 L 0 9 L 0 7 L 12.175 7 L 6.575 1.4 L 8 0 L 16 8 L 8 16 L 6.575 14.6 L 12.175 9 Z" fill="currentColor" '
         'fill-rule="nonzero" transform="matrix(1 0 0 1 4 4)"></path></svg>')
BUTTON = ('<button type="button" data-hero-btn="" sc-camel-on-click="{{ abrirFiliacao }}" style="align-self: flex-start; border: 0; cursor: pointer; '
          'height: 37px; border-radius: 999px; background: #FFFFFF; padding: 8px 8px 8px 16px; display: inline-flex; align-items: center; gap: 4px; '
          "font-family: 'Stack Sans Text', sans-serif; font-size: 16px; font-weight: 700; line-height: 24px; letter-spacing: -0.3px; "
          'color: rgb(9,59,84); white-space: nowrap; transition: box-shadow 0.2s" style-hover="box-shadow: inset 0 0 0 999px rgba(0,0,0,0.1)">'
          'Quero me filiar' + ARROW + '</button>')
LEAD_OPEN = '<p style="margin: 0; font-size: 24px; line-height: 32px; letter-spacing: -1px; color: #FFFFFF; text-wrap: pretty">'


def main():
    p = os.path.join(SITE, "index.html")
    s, d = unpack(p)
    t = d["template"]

    # 1. drop the big CTA bar, put the DS button inside the card after the lead paragraph
    t, n = re.subn(r'\s*<button type="button" data-hero-cta=""[\s\S]*?</button>', "", t, count=1)
    if "data-hero-btn" not in t:
        a = t.index(LEAD_OPEN)
        b = t.index("</p>", a) + len("</p>")
        t = t[:b] + "\n          " + BUTTON + t[b:]

    # 2. gradient tile with the white logo
    t = re.sub(r'(<div data-hero-img="" style="[^"]*?)background: [^"]*?(" role="img")',
               rf'\1background: url(&quot;{SVG_ID}&quot;) center / auto 55% no-repeat, {GRADIENT}\2', t, count=1)
    d["manifest"][SVG_ID] = {"mime": "image/svg+xml", "compressed": False,
                             "data": base64.b64encode(open(SVG_SRC, "rb").read()).decode()}
    if OLD_PNG_ID in d["manifest"] and OLD_PNG_ID not in t:
        del d["manifest"][OLD_PNG_ID]

    d["template"] = t
    print("removed big CTA:", n, "| index.html", pack(s, d, p), "bytes")
    a = t.index('<section data-screen-label="Hero"'); b = t.index("</section>", a)
    print(re.findall(r'<div data-hero-img="" style="[^"]*"', t[a:b])[0][:260])


if __name__ == "__main__":
    main()
