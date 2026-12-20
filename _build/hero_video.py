"""Home hero, round 3 (2026-12-20): the side tile plays the hero video instead of the logo on a gradient.

Video files (made from the client's video-hero.mp4, HEVC 10-bit 1248x1664, 12 s, no audio):
  assets/video/hero-desktop.mp4 / .jpg   900x1200, full portrait frame
  assets/video/hero-mobile.mp4  / .jpg   720x630, crop 1248x1092 from y=236 (the tile is wider than tall on phones)
H.264 High, yuv420p, +faststart, so it plays in every browser. Posters are the first frame.

The <video> is created in componentDidMount (not in the template), so React never touches it and
muted/playsinline are set as real properties (needed for autoplay on iOS). The file is chosen once,
at load, by the same breakpoint the page uses for the mobile hero (max-width: 760px).
With prefers-reduced-motion the poster is shown and the video does not autoplay.
Idempotent. Run i18n_build.py afterwards so /en gets the same hero.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack

SVG_ID = "a5513f00-0000-4000-8000-000000000002"
MARK = "/* hero-video */"
JS = MARK + """
    const heroImg = document.querySelector('[data-hero-img]');
    if (heroImg && !heroImg.querySelector('video')) {
      const base = /\\/en\\//.test(location.pathname) ? '../' : '';
      const size = window.matchMedia('(max-width: 760px)').matches ? 'mobile' : 'desktop';
      const v = document.createElement('video');
      v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true;
      v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
      v.preload = 'auto';
      v.poster = base + 'assets/video/hero-' + size + '.jpg';
      v.src = base + 'assets/video/hero-' + size + '.mp4';
      v.style.cssText = 'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 45%; display: block';
      heroImg.appendChild(v);
      if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) { v.autoplay = true; v.play().catch(() => {}); }
    }
"""


def main():
    p = os.path.join(SITE, "index.html")
    s, d = unpack(p)
    t = d["template"]

    # tile: brand blue behind the video (shows only until the poster loads), clip the video to the radius
    t = re.sub(r'(<div data-hero-img="" style="[^"]*?)background: [^"]*?(" role="img")',
               r'\1position: relative; overflow: hidden; background: rgb(22,148,210)\2', t, count=1)
    t = t.replace('position: relative; overflow: hidden; position: relative; overflow: hidden; ', 'position: relative; overflow: hidden; ')

    if MARK not in t:
        a = t.index("componentDidMount() {") + len("componentDidMount() {")
        t = t[:a] + " " + JS + t[a:]

    if SVG_ID in d["manifest"] and SVG_ID not in t:
        del d["manifest"][SVG_ID]

    d["template"] = t
    print("index.html", pack(s, d, p), "bytes")
    print(re.findall(r'<div data-hero-img="" style="[^"]*"', t)[0])


if __name__ == "__main__":
    main()
