#!/usr/bin/env python3
"""Menu, rodapé, ícone do WhatsApp, 'MinC' e card de Compliance em Legislação.

- Menu: "Legislação" ganha um submenu com Compliance, Transparência e Atas das assembleias
  (páginas estáticas e páginas do Claude Design). No desktop abre ao passar o mouse ou com
  o teclado (foco); no celular aparece aberto, recuado, dentro do menu.
- Rodapé: "Compliance" e "Relatórios anuais" levam a compliance.html; "Atas e assembleias" a atas.html.
- Ícone do WhatsApp das páginas estáticas: troca o desenho deformado pelo da home.
- 'MinC' vira 'Ministério da Cultura' (minc.py).
- legislacao.html: novo card "Compliance e transparência" (com filtro próprio).

Rode depois de compliance_antigo.py e antes de i18n_build.py. Idempotente.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE, EXT, ROW_ARROW
from bundle_io import unpack, pack
import minc

BUNDLES = ["index.html", "painel.html", "blog.html", "blog-post.html"]
SUB = [("compliance.html", "Compliance"), ("transparencia.html", "Transparência"), ("atas.html", "Atas das assembleias")]


def sub_html():
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in SUB)
    return f'<span class="as-nav__sub"><span class="as-nav__panel">{links}</span></span>'


def nav(s):
    if "data-nav-sub" in s:
        return s
    m = re.search(r'<a href="legislacao\.html"[^>]*>Legislação</a>', s)
    if not m:
        return s
    return s[:m.start()] + '<span class="as-nav__item" data-nav-sub>' + m.group(0) + sub_html() + "</span>" + s[m.end():]


def footer(s):
    s = re.sub(r'href="transparencia\.html"([^>]*)>Compliance</a>', r'href="compliance.html"\1>Compliance</a>', s)
    s = re.sub(r'href="relatorio-anual\.html"([^>]*)>Relatórios anuais</a>', r'href="compliance.html"\1>Relatórios anuais</a>', s)
    s = re.sub(r'href="transparencia\.html#atas"([^>]*)>Atas e assembleias</a>', r'href="atas.html"\1>Atas e assembleias</a>', s)
    return s


def wa_icon():
    """The (correct) WhatsApp icon used on the home page: bubble + handset paths."""
    s, d = unpack(os.path.join(SITE, "index.html"))
    t = d["template"]
    i = t.index("Fale com a gente")
    j = t.index("<svg", i)
    k = t.index("</svg>", j)
    paths = re.findall(r"<path\b[^>]*>(?:</path>)?", t[j:k])
    paths = [re.sub(r'\sdata-dc-tpl="[^"]*"', "", x) for x in paths]
    return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">' + "".join(paths) + "</svg>"


FAB = re.compile(r'(<a class="as-fab"[^>]*>.*?)<svg\b.*?</svg>(</a>)', re.S)


CSS_A, CSS_B = "/* nav-sub */", "/* /nav-sub */"
CSS = CSS_A + """
.as-nav__item { position: relative; display: inline-flex; flex-direction: column; }
.as-nav__item > a::after { content: ""; display: inline-block; width: 6px; height: 6px; margin-left: 6px; border-right: 1.5px solid currentColor; border-bottom: 1.5px solid currentColor; transform: translateY(-3px) rotate(45deg); }
.as-nav__sub { position: absolute; top: 100%; left: 0; padding-top: 10px; display: none; z-index: 80; }
.as-nav__item:hover > .as-nav__sub, .as-nav__item:focus-within > .as-nav__sub { display: block; }
.as-nav__panel { display: flex; flex-direction: column; gap: 2px; min-width: 220px; padding: 8px; border-radius: var(--radius-lg); background: var(--white); box-shadow: 0 12px 30px rgba(28,32,30,.14); }
.as-nav__panel a { display: block; padding: 10px 12px !important; border-radius: var(--radius-md) !important; font-size: 14px; line-height: 20px; color: var(--ink); text-decoration: none; white-space: nowrap; }
.as-nav__panel a:hover, .as-nav__panel a[aria-current="page"] { background: var(--surface-sunken); }
@media (max-width:1100px) {
  header[data-menu="open"] .as-nav__item { display: flex; }
  header[data-menu="open"] .as-nav__item > a::after { display: none; }
  header[data-menu="open"] .as-nav__sub { position: static; display: block; padding: 0 0 4px 16px; }
  header[data-menu="open"] .as-nav__panel { min-width: 0; padding: 0; background: none; box-shadow: none; }
  header[data-menu="open"] [data-hdr-nav] .as-nav__panel a { font-size: 17px !important; line-height: 24px !important; padding: 10px 12px !important; }
}
""" + CSS_B + "\n"


def put_css(s):
    if CSS_A in s:
        a = s.index(CSS_A)
        b = s.index(CSS_B, a) + len(CSS_B) + 1
        return s[:a] + CSS + s[b:]
    return s.rstrip("\n") + "\n\n" + CSS


LEG_MARK = "<!-- leg-compliance -->"


def leg_card():
    def r(label, href, note):
        return (f'<a class="as-row" href="{href}" data-item data-tags="comp" data-text="{label} {note} Compliance e transparência">'
                f'<span class="as-row__text"><span class="as-row__label">{label}</span><span class="as-row__note">{note}</span></span>{ROW_ARROW}</a>')
    rows = (r("Compliance", "compliance.html", "As informações que a lei pede que a ASSIM publique, ano a ano")
            + r("Transparência", "transparencia.html", "Estatuto, regulamentos, relatórios e obrigações legais")
            + r("Atas das assembleias", "atas.html", "Assembleias ordinárias e extraordinárias, de 2013 a 2024"))
    return (f'{LEG_MARK}<div class="as-service" data-group data-reveal>\n'
            f'  <div class="as-service__head"><h3 class="as-service__title" style="margin:0">Compliance e transparência</h3>'
            f'<p class="as-service__desc" style="margin:0">Como a ASSIM presta contas aos associados e ao Ministério da Cultura.</p></div>\n'
            f'  <div class="as-service__list">{rows}</div>\n</div>')


def legislacao(s):
    if LEG_MARK in s:
        a = s.index(LEG_MARK)
        b = s.index("\n</div>", a) + len("\n</div>")
        s = s[:a] + leg_card() + s[b:]
    else:
        a = s.index('</div></div>\n    <p class="empty" data-empty')
        s = s[:a] + "</div>" + leg_card() + s[a + len("</div>"):]
    chip = '<button type="button" class="as-chip" data-filter="comp" aria-pressed="false">Compliance</button>'
    if chip not in s:
        s = s.replace('data-filter="org" aria-pressed="false">Órgãos e entidades</button>',
                      'data-filter="org" aria-pressed="false">Órgãos e entidades</button>' + chip)
    return s


def main():
    icon = wa_icon()
    pages = [p for p in glob.glob(os.path.join(SITE, "*.html")) if os.path.basename(p) not in BUNDLES]
    for p in pages:
        s = open(p, encoding="utf-8").read()
        o = s
        s = nav(s)
        s = footer(s)
        s = FAB.sub(lambda m: m.group(1) + icon + m.group(2), s)
        s = minc.pt(s)
        if os.path.basename(p) == "legislacao.html":
            s = legislacao(s)
        if s != o:
            open(p, "w", encoding="utf-8").write(s)
    for b in BUNDLES:
        path = os.path.join(SITE, b)
        sh, d = unpack(path)
        t = d["template"]
        o = t
        t = nav(t)
        t = footer(t)
        t = minc.pt(t)
        # CSS: inside the design-system <style> block of the template
        k = t.index("--ink-muted:")
        e = t.index("</style>", k)
        block = t[t.rindex("<style>", 0, k):e]
        nb = put_css(block)
        t = t.replace(block, nb, 1)
        if t != o:
            d["template"] = t
            pack(sh, d, path)
    css = os.path.join(SITE, "assets", "css", "assim.css")
    s = open(css, encoding="utf-8").read()
    open(css, "w", encoding="utf-8").write(put_css(s))
    left = [os.path.basename(p) for p in pages if 'class="as-fab"' in open(p, encoding="utf-8").read() and icon not in open(p, encoding="utf-8").read()]
    nosub = [os.path.basename(p) for p in pages + [os.path.join(SITE, b) for b in BUNDLES]
             if "Legislação</a>" in open(p, encoding="utf-8").read() and "nav-sub" not in open(p, encoding="utf-8").read()]
    print("ícone antigo restante:", left, "| sem submenu:", nosub)


if __name__ == "__main__":
    main()
