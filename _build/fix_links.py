"""Point every link at the new Painel service pages and legal pages. Idempotent."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell import SITE, ROW_ARROW, EXT
from bundle_io import unpack, pack

O = "https://www.assim.org.br"
MAP = {
    O + "/cadastrodeobras": "cadastro-de-obras.html",
    O + "/cadastrodefonogramas": "cadastro-de-fonogramas.html",
    O + "/cadastroemaudiovisual": "cadastro-audiovisual.html",
    O + "/isrcdeagregadora": "isrc-de-agregadora.html",
    O + "/liberacaodeshowseeventos": "liberacao-de-shows.html#normas",
    O + "/cronogramaderepasses": "cronograma-de-repasses.html",
    O + "/normasgeraisdecadastro": "normas-gerais-de-cadastro.html",
    O + "/politica-de-privacidade": "politica-de-privacidade.html",
}
FOOTER_HASH = {"Termos de uso": "termos-de-uso.html", "Canal de denúncias": "canal-de-denuncias.html",
               "Trabalhe com a gente": "trabalhe-conosco.html"}
DC = ["index.html", "painel.html", "blog.html", "blog-post.html"]


def fix_static(t):
    n = 0
    for old, new in MAP.items():
        # whole anchor: retarget, drop new-tab attrs, swap the external icon for the arrow
        def rep(m):
            body = m.group(2).replace(EXT, ROW_ARROW)
            return f'<a{m.group(1)}href="{new}"{m.group(3)}>{body}</a>'
        pat = r'<a([^>]*?)href="' + re.escape(old) + r'"([^>]*)>'
        for m in list(re.finditer(pat, t)):
            pass
        t, k = re.subn(r'<a([^>]*?)href="' + re.escape(old) + r'"((?: target="_blank" rel="noopener")?)([^>]*)>(.*?)</a>',
                       lambda m: f'<a{m.group(1)}href="{new}"{m.group(3)}>{m.group(4).replace(EXT, ROW_ARROW)}</a>', t, flags=re.S)
        n += k
    for label, href in FOOTER_HASH.items():
        t, k = re.subn(r'<a href="#">' + re.escape(label) + "</a>", f'<a href="{href}">{label}</a>', t)
        n += k
    return t, n


def fix_dc(t, page):
    n = 0
    # footer (inline-styled anchors)
    t, k = re.subn(r'<a href="' + re.escape(O + "/politica-de-privacidade") + r'" target="_blank" rel="noopener"( style=)',
                   r'<a href="politica-de-privacidade.html"\1', t)
    n += k
    for label, href in FOOTER_HASH.items():
        t, k = re.subn(r'<a href="#"( style="font-size: 14px[^"]*"[^>]*>)' + re.escape(label) + "</a>", f'<a href="{href}"\\1{label}</a>', t)
        n += k
    if page == "painel.html":
        for old, new in MAP.items():
            k = t.count(f"S + '{old[len(O):]}'")
            t = t.replace(f"S + '{old[len(O):]}'", f"'{new}'")
            n += k
        if "normas-gerais-de-cadastro.html', 'Regras" not in t:
            anchor = "['Regras cadastrais', 'Download',"
            i = t.index(anchor)
            t = t[:i] + "['Normas gerais de cadastro', 'Página', 'normas-gerais-de-cadastro.html', 'Regras para obras e fonogramas'],\n        " + t[i:]
            n += 1
    if page == "index.html":
        for label, href in [("Cadastre obra ou fonograma", "cadastro-de-obras.html"), ("Consultar repasses", "cronograma-de-repasses.html"),
                            ("Liberação de shows e eventos", "liberacao-de-shows.html")]:
            t, k = re.subn(r'<a href="painel.html"([^>]*>' + re.escape(label) + "</a>)", f'<a href="{href}"\\1', t)
            n += k
    return t, n


def main():
    for f in sorted(os.listdir(SITE)):
        if not f.endswith(".html"):
            continue
        p = os.path.join(SITE, f)
        if f in DC:
            s, d = unpack(p)
            d["template"], n = fix_dc(d["template"], f)
            if n:
                pack(s, d, p)
        else:
            t = open(p, encoding="utf-8").read()
            t, n = fix_static(t)
            if n:
                open(p, "w", encoding="utf-8").write(t)
        print(f"{f}: {n} links")


if __name__ == "__main__":
    main()
