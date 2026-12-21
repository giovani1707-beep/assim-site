"""Last build step: leave every page ready to move to Webflow, then export webflow/.

Run after unbundle.py (order in README.md). It is idempotent.

1. Footer: real CNPJ, no placeholder Spotify link.
2. Inline styles (style="...") become x-<hash> classes (estilos.py); no <style> in the pages.
3. Shared components are copied from faq.html (en/faq.html for /en) to every page, so the
   header, footer, WhatsApp button and filiação modal are byte-identical everywhere and carry
   nothing page-specific (site.js marks the current link).
4. assets/css/assim.css: generated blocks (Inter, classes, old bundle rules) rebuilt between
   markers; every breakpoint mapped to Webflow's desktop-first ones: 991, 767, 479.
5. webflow/ (Portuguese only) is exported by webflow_export.py: readable classes, no !important,
   one file per section with its CSS, components, tokens.json, classes-map.json, verificar.py.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import estilos  # noqa: E402

CNPJ_OLD, CNPJ = "00.000.000/0000-00", "43.985.563/0001-99"
ASSET_V = "20261220a"
CSS = os.path.join(SITE, "assets", "css", "assim.css")
OUT = os.path.join(SITE, "webflow")
BREAK = {1100: 991, 900: 991, 860: 991, 760: 767}
TYPES = {"index.html": "home", "blog.html": "listagem do blog", "blog-post.html": "template do blog"}

HEADER = re.compile(r'<header class="as-header site-header"[\s\S]*?</header>')
TAIL = re.compile(r"</main>[\s\S]*?(?=<script src=\"(?:\.\./)?assets/js/site\.js)")
FOOTER = re.compile(r'<div class="wrap[^"]*"><div class="[^"]*"></div></div>\s*<footer[\s\S]*?</footer>')
FAB = re.compile(r'<div class="fab-wrap">[\s\S]*?</a></div>')
MODAL = re.compile(r'<div class="as-scrim" id="filiacao"[\s\S]*?\n</div>')


def pages(lang):
    d = os.path.join(SITE, "en") if lang == "en" else SITE
    return sorted(p for p in glob.glob(os.path.join(d, "*.html")) if not os.path.basename(p).startswith("_"))


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, t):
    if not os.path.exists(p) or read(p) != t:
        open(p, "w", encoding="utf-8").write(t)


def footer_fix(t):
    t = t.replace(CNPJ_OLD, CNPJ)
    return t.replace('<a href="#">Spotify</a>', "")


def components(master):
    head = HEADER.search(master).group(0).replace(' aria-current="page"', "")
    tail = TAIL.search(master).group(0).replace(' aria-current="page"', "")
    return head, tail


def step_pages():
    for lang in ("pt", "en"):
        files = pages(lang)
        for p in files:
            t = footer_fix(read(p))
            t = estilos.clean_inline(t)
            if "site-footer-wrap" not in t:   # one root for the footer component: separator line + footer
                t = FOOTER.sub(lambda m: '<div class="site-footer-wrap">\n' + m.group(0) + "\n</div>", t, count=1)
            t = re.sub(r"(assets/(?:css/assim\.css|js/site\.js))(\?v=\w+)?\"", rf'\1?v={ASSET_V}"', t)
            write(p, t)
        master = read(os.path.join(SITE, "en" if lang == "en" else "", "faq.html"))
        head, tail = components(master)
        for p in files:
            t = read(p)
            if "<style" in t:
                raise SystemExit(f"{p}: <style> in the page")
            t2 = HEADER.sub(lambda m: head, t, count=1)
            t2 = TAIL.sub(lambda m: tail, t2, count=1)
            write(p, t2)


def _mq(pre):
    def f(m):
        v = int(m.group(1))
        return f"max-width: {BREAK.get(v, v)}px"
    return re.sub(r"max-width:\s*(\d+)px", f, pre)


def _used_classes():
    used = set()
    for lang in ("pt", "en"):
        for p in pages(lang):
            for c in re.findall(r'class="([^"]*)"', read(p)):
                used.update(c.split())
    return used


GEN_A, GEN_B = "/* gerado:webflow_prep */", "/* /gerado:webflow_prep */"


def step_css():
    css = read(CSS)
    if GEN_A in css:
        a, b = css.index(GEN_A), css.index(GEN_B) + len(GEN_B)
        css = css[:a].rstrip() + "\n" + css[b:].lstrip()
    gen = "\n".join([
        GEN_A,
        read(os.path.join(HERE, "css", "legacy-fonts.css")).strip(),
        "/* Estilos que estavam inline nas páginas (style=\"...\"), um por classe. Gerado por webflow_prep.py a partir de _build/data/estilos.json. */",
        estilos.css(_used_classes()),
        read(os.path.join(HERE, "css", "legacy.css")).strip(),
        GEN_B,
    ])
    css = css.rstrip() + "\n\n" + gen + "\n"
    css = re.sub(r"@media[^{]*\{", lambda m: _mq(m.group(0)), css)
    if "@keyframes" in css:
        raise SystemExit("assim.css: @keyframes")
    bad = sorted(set(int(x) for x in re.findall(r"max-width:\s*(\d+)px\)", css)) - {991, 767, 479})
    if bad:
        raise SystemExit(f"assim.css: breakpoints left {bad}")
    if re.search(r"min-width:\s*\d+px\)", css):
        raise SystemExit("assim.css: min-width media query")
    write(CSS, css)


def step_export():
    """webflow/ is built by webflow_export.py (semantic classes, one file per section) and checked."""
    import subprocess
    import webflow_export
    webflow_export.main()
    r = subprocess.run([sys.executable, os.path.join(OUT, "verificar.py")])
    if r.returncode:
        raise SystemExit("webflow/verificar.py falhou")


def main():
    step_pages()
    estilos.save()
    step_css()
    step_export()


if __name__ == "__main__":
    main()
