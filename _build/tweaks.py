"""Round of adjustments (2026-11-22). Idempotent: safe to run again.

1. Painel overview page gets the same Painel sub-menu as the service pages.
2. Normas gerais de cadastro: section chips replaced by the side menu used on the privacy policy.
3. Legislação: remove the "N links" chips above each group.
4. Quem somos: value chips at the mission/vision text size.
5. Header menu pills get a shadow (4px 4px 12px #00000015).
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack
import pages3

CSS_PATH = os.path.join(SITE, "assets/css/assim.css")
MARK = "/* Tweaks 2026-11-22 */"
SHADOW = "4px 4px 12px #00000015"

MENU_SHADOW_CSS = f"""
[data-hdr-brand],[data-hdr-lang],[data-hdr-cta],[data-hdr-burger]{{box-shadow:{SHADOW} !important}}
header[data-menu="open"] [data-hdr-brand],header[data-menu="open"] [data-hdr-lang],header[data-menu="open"] [data-hdr-cta]{{box-shadow:none !important}}
"""

STATIC_CSS = MARK + MENU_SHADOW_CSS + """
.as-card .chips .as-chip--tag { height: auto; padding: 2px 12px; font-size: 16px; line-height: 24px; letter-spacing: -0.3px; }
.doc--normas .doc__toc { top: 150px; }
.doc--normas .normas { max-width: 760px; }
"""

SUB_CHIP = ("flex: none; display: inline-flex; align-items: center; height: 33px; padding: 0 12px; border-radius: 999px; "
            "box-shadow: inset 0 0 0 1px #161616; font-size: 14px; letter-spacing: -0.2px; white-space: nowrap; text-decoration: none; ")


def painel_subnav():
    links = []
    for href, label in pages3.SUBNAV:
        if href == "painel.html":
            links.append(f'<a href="{href}" aria-current="page" style="{SUB_CHIP}background: #161616; color: #FFFFFF">{label}</a>')
        else:
            links.append(f'<a href="{href}" style="{SUB_CHIP}color: #161616" style-hover="background: #EEEEEE; color: #161616">{label}</a>')
    return ('  <nav data-subnav="" aria-label="Páginas do Painel do Associado" style="position: sticky; top: 78px; z-index: 20; '
            'background: #FFFFFF; padding: 8px 24px; display: flex; justify-content: center">\n'
            '    <div style="width: 100%; max-width: 1200px; display: flex; gap: 8px; overflow-x: auto; scrollbar-width: none; padding: 4px 2px">'
            + "".join(links) + "</div>\n  </nav>\n\n")


def tweak_dc():
    for f in ("index.html", "painel.html", "blog.html", "blog-post.html"):
        p = os.path.join(SITE, f)
        s, d = unpack(p)
        t = d["template"]
        if MARK not in t:
            t = t.replace("</style>\n</helmet>", MARK + MENU_SHADOW_CSS + "</style>\n</helmet>", 1)
        if f == "painel.html" and "data-subnav" not in t:
            anchor = '  <section data-screen-label="Serviços"'
            t = t.replace(anchor, painel_subnav() + anchor, 1)
        if t != d["template"]:
            d["template"] = t
            pack(s, d, p)
            print("patched", f)


def normas_page():
    html_, toc = pages3.normas_parse.render(pages3.normas_parse.normas())
    lis = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)
    side = pages3.side_box("Prazo de resposta", """<span class="display-n">60</span><span class="h3" style="margin-top:-8px">dias</span>
      <p class="small">É o prazo para a ASSIM responder pedidos sobre inconsistências no cadastro e na prestação de contas, conforme a IN do Ministério da Cultura nº 7/2023.</p>""")
    body = f"""
<section class="section"><div class="wrap"><div class="doc doc--normas">
  <nav class="doc__toc" aria-label="Seções das normas"><span class="panel__title">Nesta página</span><ol>{lis}</ol></nav>
  <div class="normas" data-reveal>{html_}</div>
</div></div></section>"""
    h = pages3.svc_page("normas-gerais-de-cadastro.html", "Normas gerais de cadastro",
                        "As regras que a ASSIM segue para cadastrar obras e fonogramas e para liberar créditos retidos. Confira antes de enviar seu pedido.",
                        ("Baixar regras cadastrais (PDF)", pages3.U + "c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf"),
                        side, body, ["cadastro", "audiovisual"], "Normas da ASSIM para cadastro de obras, fonogramas e liberação de crédito retido.")
    a = h.index('<section class="wrap hero"'); b = h.index("</section>", a)
    h = h[:a] + h[a:b].replace(" data-reveal", "") + h[b:]
    open(os.path.join(SITE, "normas-gerais-de-cadastro.html"), "w", encoding="utf-8").write(h)
    print("rebuilt normas-gerais-de-cadastro.html")


def legislacao():
    p = os.path.join(SITE, "legislacao.html")
    t = open(p, encoding="utf-8").read()
    t2 = re.sub(r'<span class="as-chip as-chip--tag" style="color:[^"]*">\d+ links</span>\s*', "", t)
    if t2 != t:
        open(p, "w", encoding="utf-8").write(t2)
        print("legislacao.html: removed link counters")


def css():
    c = open(CSS_PATH, encoding="utf-8").read()
    if MARK in c:
        c = c[:c.index(MARK)].rstrip() + "\n"
    open(CSS_PATH, "w", encoding="utf-8").write(c + "\n" + STATIC_CSS)


if __name__ == "__main__":
    css()
    tweak_dc()
    normas_page()
    legislacao()
