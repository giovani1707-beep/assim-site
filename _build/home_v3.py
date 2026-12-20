"""Home, round 4 (2026-12-20), from the 04/12 meeting and the client's answers:

1. "28 anos" -> "48 anos" (ASSIM was founded in 1978).
2. "Membro ECAD" -> "Membro CISAC", linked to https://www.cisac.org/.
3. The Blog block moves up, right after the numbers strip under the hero, titled "Últimas notícias".
4. Benefícios (green): no more sticky scroll. Static section, all green, centered: the phrase
   "Você cria. A gente cuida do resto." on the left and the 6 cards in 2 columns x 3 rows on the right.
   On phones: phrase on top, cards in 1 column. The phrase keeps its rise-in animation (data-rise).
Idempotent. Run i18n_build.py afterwards.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack

NUM = '<span style="font-family: Oswald, sans-serif; font-weight: 700; font-size: 30px; line-height: 30px">'
CISAC = ('<div style="flex: 1 1 180px; display: flex; flex-direction: column; gap: 4px">'
         '<a href="https://www.cisac.org/" target="_blank" rel="noopener" style="font-family: Oswald, sans-serif; font-weight: 700; '
         'font-size: 30px; line-height: 30px; color: #161616; text-decoration: none" style-hover="color: rgb(22,148,210)">Membro CISAC</a>'
         '<span style="font-size: 12px">confederação internacional de sociedades de autores</span></div>')

BEN = '''<section data-screen-label="Benefícios" data-ben-section="" style="padding: 96px 40px; background: rgb(196,219,142)">
    <div data-ben-wrap="" style="max-width: 1200px; margin: 0 auto; display: flex; gap: 56px; align-items: center; justify-content: center">
      <div style="flex: 0 1 360px; min-width: 0">
        <h2 data-rise="300" style="margin: 0; font-family: Oswald, sans-serif; font-weight: 700; text-transform: uppercase; font-size: 48px; line-height: 52px; letter-spacing: -1px; color: rgb(68,82,37)">Você cria.<br>A gente cuida do resto.</h2>
      </div>
      <div data-ben-grid="" style="flex: 0 1 760px; min-width: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px">
        <sc-for list="{{ beneficios }}" as="b" hint-placeholder-count="6">
          <div data-ben-item="" style="border-radius: 24px; background: #ABCC5D; padding: 24px; display: flex; flex-direction: column; gap: 8px">
            <div style="display: flex; align-items: center; gap: 8px; min-height: 40px">
              <span style="width: 40px; height: 40px; flex: none; display: flex; align-items: center; justify-content: center"><div role="img" style="{{ b.bg }}"></div></span>
              <span style="font-family: Oswald, sans-serif; font-weight: 700; text-transform: uppercase; font-size: 24px; line-height: 28px; letter-spacing: -0.5px; color: rgb(68,82,37)">{{ b.t }}</span>
            </div>
            <span style="font-size: 16px; line-height: 24px; letter-spacing: -0.3px; color: rgb(68,82,37)">{{ b.d }}</span>
          </div>
        </sc-for>
      </div>
    </div>
  </section>'''

OLD_CSS = ["[data-ben-sticky]", "[data-ben-track]", "[data-ben-item]"]
NEW_CSS = ('  [data-ben-section]{padding:56px 16px !important}\n'
           '  [data-ben-wrap]{flex-direction:column !important;align-items:stretch !important;gap:24px !important}\n'
           '  [data-ben-wrap]>*{flex:none !important}\n'
           '  [data-ben-wrap] h2{font-size:34px !important;line-height:38px !important}\n'
           '  [data-ben-grid]{grid-template-columns:1fr !important}\n'
           '  [data-ben-item]{padding:20px !important}')


def section(t, label):
    a = t.index(f'<section data-screen-label="{label}"')
    return a, t.index("</section>", a) + len("</section>")


def main():
    p = os.path.join(SITE, "index.html")
    s, d = unpack(p)
    t = d["template"]

    t = t.replace(NUM + "28 anos</span>", NUM + "48 anos</span>")
    t = re.sub(r'<div style="flex: 1 1 180px; display: flex; flex-direction: column; gap: 4px"><span [^>]*>Membro ECAD</span>'
               r'<span style="font-size: 12px">[^<]*</span></div>', CISAC, t, count=1)

    a, b = section(t, "Benefícios")
    t = t[:a] + BEN + t[b:]

    # mobile CSS: drop the sticky/track rules, add the static layout ones (once)
    lines = [l for l in t.split("\n") if l in NEW_CSS.split("\n") or not any(l.strip().startswith(k) for k in OLD_CSS)]
    t = "\n".join(lines)
    if "[data-ben-wrap]{" not in t:
        k = t.index("  [data-ben-sticky]") if "  [data-ben-sticky]" in t else None
        anchor = "  section[data-screen-label=\"Números\"]{"
        i = t.index(anchor)
        t = t[:i] + NEW_CSS + "\n" + t[i:]
    FIX = "  [data-ben-wrap]>*{flex:none !important}"
    if FIX not in t:
        w = t.index("  [data-ben-wrap]{")
        e = t.index("\n", w) + 1
        t = t[:e] + FIX + "\n" + t[e:]

    # Blog -> "Últimas notícias", right after the numbers strip
    t = t.replace('letter-spacing: -1px">Blog</h2>', 'letter-spacing: -1px">Últimas notícias</h2>', 1)
    a, b = section(t, "Blog")
    n0, n1 = section(t, "Números")
    if a > n1 and t[n1:a].strip() == "":
        pass  # already right after the numbers strip
    else:
        blog = t[a:b]
        t = t[:a].rstrip(" ") + t[b:].lstrip("\n")
        n0, n1 = section(t, "Números")
        t = t[:n1] + "\n\n  " + blog + t[n1:]

    d["template"] = t
    order = re.findall(r'<section data-screen-label="([^"]+)"', t)
    print("index.html", pack(s, d, p), "bytes | ordem:", " > ".join(order))


if __name__ == "__main__":
    main()
