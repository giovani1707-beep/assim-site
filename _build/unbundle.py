"""Turn the four Claude Design bundles (home, blog, blog post, painel) into plain static pages.

Sources: _build/originais/bundles/<page>.html (PT) and _build/originais/bundles/en/<page>.html
(EN, written there by i18n_build.py). Older scripts still edit those sources through bundle_io.

For each page:
  1. the template is patched so a static render holds every state the page needs
     (all FAQ answers, every blog post, the "nothing found" message), with data-* hooks
     on the elements site.js drives; componentDidMount is switched off;
  2. images referenced by the template are written to assets/ (R('assets/v2/x.png') keeps
     its path; bare resource ids get assets/img/bundle/<id>.<ext>);
  3. Chromium renders it (unbundle_render.js) at 1366px;
  4. the page sections are cut out, the engine's attributes and wrappers removed, style-hover
     classes renamed to stable h-<hash> classes (rules kept in data/estilos.json), and the
     result is wrapped in the shared header/footer/FAB/modal of faq.html (or en/faq.html).
Inline styles left in the output are turned into classes by webflow_prep.py, which runs next.

Run from the repository root with the local server up:  python3 -m http.server 8765
"""
import base64, gzip, hashlib, html, json, os, re, subprocess, sys

from bs4 import BeautifulSoup, NavigableString

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, ".."))
SRC = os.path.join(HERE, "originais", "bundles")
sys.path.insert(0, HERE)
from bundle_io import unpack, pack  # noqa: E402
import estilos  # noqa: E402

PORT = 8765
PAGES = ["index.html", "blog.html", "blog-post.html", "painel.html"]
META = {
    "index.html": {"pt": ("Associação de Intérpretes e Músicos", "Gestão coletiva de direitos autorais e conexos para quem vive de música: filiação, cadastro de obras e fonogramas, repasses e atendimento."),
                   "en": ("Association of Performers and Musicians", "Collective management of copyright and related rights for people who make a living from music: membership, registration of works and recordings, payouts and support.")},
    "blog.html": {"pt": ("Blog", "Notícias e artigos da ASSIM sobre direito autoral, distribuição e mercado da música."),
                  "en": ("Blog", "ASSIM news and articles on copyright, distribution and the music market.")},
    "blog-post.html": {"pt": ("Titular de direito: o que você precisa saber antes de assinar", "Cessão, licença, percentuais e exclusividade: os pontos do contrato que definem quem recebe pela sua música."),
                       "en": ("Rights holder: what you need to know before you sign", "Assignment, licence, percentages and exclusivity: the contract terms that decide who gets paid for your music.")},
    "painel.html": {"pt": ("Painel do Associado", "Formulários, cadastros, repasses e contatos para quem já é associado da ASSIM."),
                    "en": ("Member Dashboard", "Forms, registrations, payouts and contacts for ASSIM members.")},
}
# Pages whose page background is grey (the bundle container was rgb(245,245,245)).
GREY = {"index.html", "blog.html", "blog-post.html"}


def _bytes(entry):
    raw = base64.b64decode(entry["data"])
    return gzip.decompress(raw) if entry.get("compressed") else raw


EXT = {"image/svg+xml": "svg", "image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif"}


def prepare(name, lang):
    """Patch the bundle template and pack it as _render_<lang>_<name> at the site root."""
    src = os.path.join(SRC, "en", name) if lang == "en" else os.path.join(SRC, name)
    s, d = unpack(src)
    t = d["template"]
    ids = {r["id"]: r["uuid"] for r in d["ext_resources"]}
    files = {}  # asset path -> bytes, written only if the final page uses it

    def r_sub(m):
        path, rid = m.group(1), m.group(2)
        if rid in ids and ids[rid] in d["manifest"]:
            files[path] = _bytes(d["manifest"][ids[rid]])
        return "'" + path + "'"
    t = re.sub(r"R\('([^']+)', '(r\d+)'\)", r_sub, t)

    def u_sub(m):
        u = m.group(2)
        e = d["manifest"].get(u)
        if not e or e["mime"] not in EXT:
            return m.group(0)
        path = f"assets/img/bundle/{u[:8]}.{EXT[e['mime']]}"
        files[path] = _bytes(e)
        return m.group(1) + path + m.group(3)
    t = re.sub(r'(src="|url\(\')([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})("|\'\))', u_sub, t)

    t = t.replace("componentDidMount() {", "componentDidMount() { return;", 1)
    # hooks for site.js
    t = t.replace('sc-camel-on-click="{{ abrirFiliacao }}"', 'data-open-filiacao="" sc-camel-on-click="{{ abrirFiliacao }}"')
    t = t.replace('sc-camel-on-click="{{ f.toggle }}"', 'data-acc-btn="" sc-camel-on-click="{{ f.toggle }}"')
    t = t.replace('sc-camel-on-click="{{ c.pick }}"', 'data-chip="" sc-camel-on-click="{{ c.pick }}"')
    t = t.replace('sc-camel-on-click="{{ carregarMais }}"', 'data-more="" sc-camel-on-click="{{ carregarMais }}"')
    t = t.replace('sc-camel-on-change="{{ onBusca }}"', 'data-search="" sc-camel-on-change="{{ onBusca }}"')
    t = t.replace("{{ repasse.mes }}", '<span data-repasse-mes="">{{ repasse.mes }}</span>')
    t = t.replace("{{ repasse.faltam }}", '<span data-repasse-faltam="">{{ repasse.faltam }}</span>')
    # every state in one render
    t = t.replace("const open = this.state.faq === i;", "const open = true;")
    t = re.sub(r"const filtrados = this\.state\.cat === [^;]+;", "const filtrados = posts;", t)
    t = re.sub(r"lista: filtrados\.slice\(0, this\.state\.n\)", "lista: filtrados", t)
    t = re.sub(r"temMais: filtrados\.length > this\.state\.n", "temMais: true", t)
    t = re.sub(r'<sc-if value="\{\{ vazio \}\}"[^>]*>\s*<p ', '<sc-if value="{{ true }}"><p data-empty="" ', t)
    d["template"] = t
    out = os.path.join(SITE, f"_render_{lang}_{name}")
    pack(s, d, out)
    return out, files


def render(path):
    url = f"http://localhost:{PORT}/{os.path.basename(path)}"
    r = subprocess.run(["node", os.path.join(HERE, "unbundle_render.js"), url], capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise SystemExit(r.stderr)
    out = json.loads(r.stdout)
    if out["errors"]:
        raise SystemExit(f"{path}: {out['errors']}")
    return out


def _attr_clean(tag, hover):
    for a in list(tag.attrs):
        if a == "data-dc-tpl" or a.startswith("sc-") or a.startswith("hint-"):
            del tag[a]
    cls = tag.get("class")
    if cls:
        new = []
        for c in cls:
            if c in hover:
                new.append(estilos.hover_class(hover[c]))
            elif c.startswith("sc-") or re.fullmatch(r"scp\w+", c):
                continue
            else:
                new.append(c)
        if new:
            tag["class"] = new
        else:
            del tag["class"]


def convert(name, lang, rendered):
    soup = BeautifulSoup(rendered["container"], "html.parser")
    box = soup.find()
    for t in soup.find_all(["sc-for", "sc-if"]):
        t.unwrap()
    for t in soup.select("span.sc-interp"):
        t.unwrap()
    for t in box.find_all(True):
        _attr_clean(t, rendered["hover"])
    kept = []
    for ch in box.children:
        if getattr(ch, "name", None) in ("header",):
            continue
        if getattr(ch, "name", None) == "footer":
            break
        kept.append(ch)
    # the shared footer brings its own separator line: drop the bundle's trailing ones
    while kept and (isinstance(kept[-1], NavigableString) or (kept[-1].name == "div" and not kept[-1].get_text(strip=True)
                                                               and "height: 1px" in str(kept[-1]))):
        kept.pop()
    wrap = soup.new_tag("div")
    wrap["style"] = box.get("style", "")
    wrap["class"] = ["as-legacy"]
    for ch in kept:
        wrap.append(ch.extract())

    special = {"index.html": _home, "blog.html": _blog, "painel.html": _painel}.get(name)
    if special:
        special(wrap, soup, lang)
    for t in wrap.find_all(True):
        if not t.get("style"):
            t.attrs.pop("style", None)
    body = str(wrap)
    body = re.sub(r"\n\s*\n+", "\n", body)
    body = body.replace(" viewbox=", " viewBox=")
    return body


def _icon(soup, cls_style, kind):
    s = soup.new_tag("span")
    s["data-ico"] = kind
    s["style"] = cls_style
    s["aria-hidden"] = "true"
    return s


def _home(wrap, soup, lang):
    # FAQ accordion: one open at a time, handled by site.js ([data-faq])
    btns = wrap.find_all(attrs={"data-acc-btn": True})
    if btns:
        lst = btns[0].parent.parent
        lst["data-faq"] = ""
        for i, b in enumerate(btns):
            del b["data-acc-btn"]
            b["class"] = (b.get("class") or []) + ["as-faq__q"]
            b["aria-expanded"] = "true" if i == 0 else "false"
            b["aria-controls"] = f"faq-{i + 1}"
            ans = b.find_next_sibling("p")
            ans["id"] = f"faq-{i + 1}"
            if i:
                ans["hidden"] = ""
            ico = b.find(attrs={"role": "img"})
            st = ico.get("style", "")
            plus = re.sub(r"url\(\"?[^)\"]*icon-remove\.svg\"?\)", 'url("assets/v2/icon-plus.svg")', st)
            rem = st
            new_p, new_r = _icon(soup, plus, "plus"), _icon(soup, rem, "remove")
            (new_p if i == 0 else new_r)["hidden"] = ""
            ico.replace_with(new_p)
            new_p.insert_after(new_r)
    # hero video, static
    hero = wrap.find(attrs={"data-hero-img": True})
    if hero and not hero.find("video"):
        v = soup.new_tag("video")
        for k, val in (("muted", ""), ("loop", ""), ("playsinline", ""), ("autoplay", ""), ("preload", "auto"),
                       ("aria-hidden", "true"), ("poster", "assets/video/hero-desktop.jpg"), ("data-hero-video", "")):
            v[k] = val
        v["style"] = "position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 45%; display: block"
        s1 = soup.new_tag("source", attrs={"src": "assets/video/hero-mobile.mp4", "type": "video/mp4", "media": "(max-width: 767px)"})
        s2 = soup.new_tag("source", attrs={"src": "assets/video/hero-desktop.mp4", "type": "video/mp4"})
        v.append(s1)
        v.append(s2)
        hero.append(v)


def _slug(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")


def _blog(wrap, soup, lang):
    chips = wrap.find_all(attrs={"data-chip": True})
    if not chips:
        return
    sec = chips[0].find_parent("section")
    sec["data-filterable"] = ""
    sec["data-page"] = "6"
    sec["data-step"] = "3"
    on = chips[0].get("style", "")
    off = chips[1].get("style", "")
    for i, c in enumerate(chips):
        del c["data-chip"]
        c["data-filter"] = "todos" if i == 0 else _slug(c.get_text(strip=True))
        c["aria-pressed"] = "true" if i == 0 else "false"
        c["style"] = off
    estilos.pressed(off, on)
    grid = sec.find("a", href=re.compile(r"blog-post")).parent
    for i, a in enumerate(grid.find_all("a", recursive=False)):
        tag = a.find("span").get_text(strip=True)
        a["data-item"] = ""
        a["data-tags"] = _slug(tag)
        if i == 0:
            a["data-not-all"] = ""   # the featured post is left out of "Todas"
    more = wrap.find(attrs={"data-more": True})
    if more:
        more["hidden"] = ""


def _painel(wrap, soup, lang):
    q = wrap.find(attrs={"data-search": True})
    if not q:
        return
    q.attrs.pop("value", None)
    sec = q.find_parent("section")
    sec["data-filterable"] = ""
    empty = sec.find(attrs={"data-empty": True})
    if empty:
        empty["hidden"] = ""
        txt = re.sub(r"(“|>&quot;)\s*(”|&quot;)", r"\1<span data-term></span>\2", str(empty), count=1)
        empty.replace_with(BeautifulSoup(txt, "html.parser"))
    grid = None
    for card in sec.find_all("div", attrs={"data-reveal": True}):
        if card.find("a") and card.find("span") and card.parent.name == "div" and len(card.find_all("a")) >= 1 and not card.find("input"):
            grid = card.parent
            break
    for card in grid.find_all("div", recursive=False):
        card["data-group"] = ""
        title = card.find("span").get_text(" ", strip=True)
        for a in card.find_all("a"):
            a["data-item"] = ""
            a["data-text"] = (a.get_text(" ", strip=True) + " " + title)


def page_shell(name, lang, body):
    faq = os.path.join(SITE, "en", "faq.html") if lang == "en" else os.path.join(SITE, "faq.html")
    src = open(faq, encoding="utf-8").read()
    a = src.index('<main id="conteudo">') + len('<main id="conteudo">')
    b = src.index("</main>")
    head, foot = src[:a], src[b:]
    title, desc = META[name][lang]
    full = title if name == "index.html" else f"{title} · ASSIM"
    if name == "index.html":
        full = f"ASSIM · {title}"
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(full)}</title>", head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', head, count=1)
    head = head.replace(' aria-current="page"', "")
    if name in GREY:
        head = head.replace('<div class="frame">', '<div class="frame frame--grey">', 1)
    if lang == "en":
        body = re.sub(r'(src|href|poster)="assets/', r'\1="../assets/', body)
        body = re.sub(r'url\((&quot;|")assets/', r'url(\1../assets/', body)
    return head + "\n" + body + "\n" + foot


FONT_SUBSETS = {"U+0000-00FF": "latin", "U+0100-02BA": "latin-ext"}


def fonts(used_families=("Inter",)):
    """Write the bundle's woff2 files for the families the static pages still use (latin subsets)
    to assets/fonts and return their @font-face rules (they go to _build/css/legacy-fonts.css)."""
    s, d = unpack(os.path.join(SRC, "index.html"))
    block = next(m.group(1) for m in re.finditer(r"<style[^>]*>(.*?)</style>", d["template"], re.S) if "@font-face" in m.group(1))
    faces = {}  # (family, subset) -> [weights, bytes, unicode-range]
    for ff in re.findall(r"@font-face\s*\{(.*?)\}", block, re.S):
        fam = re.search(r"font-family:\s*'?([^;']+)", ff).group(1).strip()
        w = re.search(r"font-weight:\s*([^;]+)", ff).group(1).strip()
        ur = re.search(r"unicode-range:\s*([^;]+)", ff)
        sub = next((v for k, v in FONT_SUBSETS.items() if ur and ur.group(1).startswith(k)), None)
        u = re.search(r'url\("?([0-9a-f-]{36})', ff)
        if fam not in used_families or not sub or not u:
            continue
        data = _bytes(d["manifest"][u.group(1)])
        f = faces.setdefault((fam, sub), [[], data, ur.group(1).strip()])
        if f[1] != data:
            raise SystemExit(f"{fam} {sub}: weights are separate files")
        f[0] += [int(x) for x in w.split()]
    css = []
    for (fam, sub), (ws, data, ur) in faces.items():
        fn = f"{fam.replace(' ', '')}-{sub}-{min(ws)}-{max(ws)}.woff2"
        full = os.path.join(SITE, "assets", "fonts", fn)
        if not os.path.exists(full) or open(full, "rb").read() != data:
            open(full, "wb").write(data)
        css.append(f'@font-face {{ font-family: "{fam}"; font-style: normal; font-weight: {min(ws)} {max(ws)}; font-display: swap; '
                   f'src: url("../fonts/{fn}") format("woff2"); unicode-range: {ur}; }}')
    open(os.path.join(HERE, "css", "legacy-fonts.css"), "w", encoding="utf-8").write(
        "/* Fontes que as páginas vindas do Claude Design usam e que o design system não carrega (gerado por unbundle.py) */\n" + "\n".join(css) + "\n")


def main(langs=("pt", "en")):
    fonts()
    used_files = {}
    for lang in langs:
        for name in PAGES:
            path, files = prepare(name, lang)
            try:
                out = render(path)
            finally:
                os.remove(path)
            body = convert(name, lang, out)
            for p, data in files.items():
                if p in body:
                    used_files[p] = data
            dest = os.path.join(SITE, "en", name) if lang == "en" else os.path.join(SITE, name)
            open(dest, "w", encoding="utf-8").write(page_shell(name, lang, body))
            print(f"{'en/' if lang == 'en' else ''}{name}: {len(body)} chars")
    for p, data in sorted(used_files.items()):
        full = os.path.join(SITE, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        if not os.path.exists(full) or open(full, "rb").read() != data:
            open(full, "wb").write(data)
    estilos.save()
    print(f"{len(used_files)} images in assets/")


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("pt", "en"))
