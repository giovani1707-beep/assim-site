"""Home hero (2026-12-04): logo blue instead of orange, and the ASSIM logo instead of the side photo. Idempotent."""
import base64, io, os, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack

LOGO_SRC = os.path.join(HERE, "..", "..", "Logo", "c5ec8a_761694da385c418181d9904e64d63058~mv2.png")
LOGO_ID = "a5513f00-0000-4000-8000-000000000001"   # fixed id so reruns reuse the same entry
BLUE, BLUE_DARK, WHITE = "rgb(22,148,210)", "rgb(9,59,84)", "#FFFFFF"   # blue-500 / blue-900 from the design system

REPLACE = [
    # hero card: orange-200 -> brand blue
    ('<div data-hero-card="" style="flex: 1; border-radius: 28px; background: rgb(250,211,160);',
     f'<div data-hero-card="" style="flex: 1; border-radius: 28px; background: {BLUE};'),
    # headline: ink -> white; second line and play mark: orange-700 -> blue-900
    ('letter-spacing: -0.52px; color: rgb(22,22,22)">', f'letter-spacing: -0.52px; color: {WHITE}">'),
    ('flex-wrap: wrap; color: rgb(186,120,34)">', f'flex-wrap: wrap; color: {BLUE_DARK}">'),
    ('Z" fill="rgb(186,120,34)">', f'Z" fill="{BLUE_DARK}">'),
    # lead: orange-900 -> white, 24px so white on blue-500 meets the large-text contrast
    ('<p style="margin: 0; font-size: 22px; line-height: 30px; letter-spacing: -1px; color: rgb(98,63,18); text-wrap: pretty">',
     f'<p style="margin: 0; font-size: 24px; line-height: 32px; letter-spacing: -1px; color: {WHITE}; text-wrap: pretty">'),
    # big CTA: orange-500 -> blue-900 with white text
    ('height: 96px; border-radius: 28px; background: rgb(245,158,45); padding: 16px 32px; display: flex; align-items: center; gap: 25px; text-align: left; font-family: \'Stack Sans Text\', sans-serif; color: rgb(98,63,18);',
     f'height: 96px; border-radius: 28px; background: {BLUE_DARK}; padding: 16px 32px; display: flex; align-items: center; gap: 25px; text-align: left; font-family: \'Stack Sans Text\', sans-serif; color: {WHITE};'),
]
OLD_IMG = 'background: url(&quot;370bbeac-7166-4ac9-a564-0e88f7bc550f&quot;) center / cover no-repeat">'
NEW_IMG = f'background: {WHITE} url(&quot;{LOGO_ID}&quot;) center / 78% auto no-repeat" role="img" aria-label="ASSIM, Associação de Intérpretes e Músicos">'


def logo_bytes():
    try:
        from PIL import Image
        im = Image.open(LOGO_SRC)
        im.thumbnail((1400, 1400))
        buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
        return buf.getvalue()
    except ImportError:
        return open(LOGO_SRC, "rb").read()


def main():
    p = os.path.join(SITE, "index.html")
    s, d = unpack(p)
    t = d["template"]
    for old, new in REPLACE:
        if new in t:
            continue
        assert t.count(old) == 1, old[:70]
        t = t.replace(old, new)
    if NEW_IMG not in t:
        assert t.count(OLD_IMG) == 1
        t = t.replace(OLD_IMG, NEW_IMG)
    d["manifest"][LOGO_ID] = {"mime": "image/png", "compressed": False, "data": base64.b64encode(logo_bytes()).decode()}
    old_photo = "370bbeac-7166-4ac9-a564-0e88f7bc550f"
    if old_photo in d["manifest"] and old_photo not in t and not any(e.get("uuid") == old_photo for e in d["ext_resources"]):
        del d["manifest"][old_photo]
    d["template"] = t
    print("index.html", pack(s, d, p), "bytes")


if __name__ == "__main__":
    main()
