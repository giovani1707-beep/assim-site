"""Build the US English site under assim-site/en/ from the Portuguese pages.

Run after any change to the Portuguese pages:  python3 i18n_build.py
Translations live in data/en_*.tsv as "<index>\t<english>" against data/strings_pt.json.
Re-running i18n.py re-extracts strings and can shift indexes: only do that together with
re-checking the .tsv files.
"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack
import i18n

EN_DIR = os.path.join(SITE, "en")
DC_TITLES = {"ASSIM · Home": "ASSIM · Home", "ASSIM · Painel do Associado": "ASSIM · Member Dashboard",
             "ASSIM · Blog": "ASSIM · Blog", "ASSIM · Titular de direito": "ASSIM · Rights holder"}
MONTHS_EN = "const meses = ['January','February','March','April','May','June','July','August','September','October','November','December'];"


def money(s):
    """'R$ 1.260.927,87' -> 'R$1,260,927.87'."""
    m = re.fullmatch(r"R\$\s?([\d.]+)(?:,(\d+))?", s)
    if not m:
        return None
    whole = int(m.group(1).replace(".", ""))
    out = f"R${whole:,}"
    return out + "." + m.group(2) if m.group(2) else out


def dictionary():
    pt = [x["pt"] for x in json.load(open(os.path.join(HERE, "data", "strings_pt.json"), encoding="utf-8"))]
    d = {}
    for f in sorted(glob.glob(os.path.join(HERE, "data", "en_*.tsv"))):
        for line in open(f, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            i, en = line.split("\t", 1)
            d[pt[int(i)]] = en
            clean = pt[int(i)].replace("[email&#160;protected]", "").replace("[email protected]", "")
            d.setdefault(clean, en)
    # extra_en.tsv: "<portuguese>\t<english>" pairs for text added after strings_pt.json was extracted
    extra = os.path.join(HERE, "data", "extra_en.tsv")
    if os.path.exists(extra):
        for line in open(extra, encoding="utf-8"):
            line = line.rstrip("\n")
            if line.strip() and not line.startswith("#"):
                k, en = line.split("\t", 1)
                d[k] = en
    import minc  # 'MinC' became 'Ministério da Cultura' in the pages: alias the old keys
    for k, v in list(d.items()):
        if "MinC" in v:
            d[k] = v = minc.en(v)
        if "MinC" in k and minc.pt(k) not in d:
            d[minc.pt(k)] = v
    for s in pt:
        if s not in d and money(s):
            d[s] = money(s)
    return d


def translate(text, spans, d, js=()):
    """Replace each span with its translation. Spans in `js` sit inside JS string literals:
    straight apostrophes there would end the string, so they become typographic ones."""
    js = set(js)
    out, last, miss = [], 0, set()
    for a, b in spans:
        if a < last:
            continue
        k = text[a:b]
        out.append(text[last:a])
        v = d.get(k, k)
        if (a, b) in js and k in d:
            v = v.replace("'", "’").replace("`", "’")
        out.append(v)
        if k not in d:
            miss.add(k)
        last = b
    out.append(text[last:])
    return "".join(out), miss


TOGGLE_PT = '<div class="as-toggle" data-lang="pt" data-hdr-lang>'
TOGGLE_EN = '<div class="as-toggle" data-lang="en" data-hdr-lang>'


NUM_NODE = re.compile(r">(\s*)([+\-−]?\d{1,3}(?:\.\d{3})*(?:,\d+)?%?|[+\-−]?\d+,\d+%?)(\s*)<")


def us_numbers(t):
    """Text nodes that are only a Brazilian-formatted number: 6.748 -> 6,748 ; 53,8% -> 53.8%."""
    def conv(m):
        n = m.group(2)
        if "." not in n and "," not in n:
            return m.group(0)
        n = n.replace(".", "\0").replace(",", ".").replace("\0", ",")
        return f">{m.group(1)}{n}{m.group(3)}<"
    return NUM_NODE.sub(conv, t)


def static_en(name, src, d):
    t, miss = translate(src, i18n.spans_for("static", src), d)
    body = t.index("<body")
    t = t[:body] + us_numbers(t[body:])
    t = t.replace('<html lang="pt-BR">', '<html lang="en-US">', 1)
    t = re.sub(r'(src|href)="assets/', r'\1="../assets/', t)
    t = t.replace(TOGGLE_PT, TOGGLE_EN)
    t = t.replace('data-lang="pt" aria-pressed="true">BR', 'data-lang="pt" aria-pressed="false">BR')
    t = t.replace('data-lang="en" aria-pressed="false">EN', 'data-lang="en" aria-pressed="true">EN')
    return t, miss


NAV_PT = "setEN: () => this.setState({ lang: 'en' })"
NAV_PT_NEW = "setEN: () => { location.href = 'en/' + (location.pathname.split('/').pop() || 'index.html') + location.hash; }"
NAV_EN_OLD = "setPT: () => this.setState({ lang: 'pt' })"
NAV_EN_NEW = "setPT: () => { location.href = '../' + (location.pathname.split('/').pop() || 'index.html') + location.hash; }"


def dc_pt_toggle(path):
    """Make the BR/EN toggle on a Portuguese Claude Design page open the English page."""
    s, data = unpack(path)
    t = data["template"]
    t2 = set_dc_lang(t.replace(NAV_PT, NAV_PT_NEW), "pt-BR")
    if t2 != t:
        data["template"] = t2
        pack(s, data, path)


def dc_en(name, d):
    s, data = unpack(os.path.join(SITE, name))
    t = data["template"]
    (_, _), (sa, sb) = i18n.dc_parts(t)
    js = [(x + sa, y + sa) for x, y in i18n.js_strings(t[sa:sb])]
    t, miss = translate(t, i18n.spans_for("dc", t), d, js)
    for pt, en in DC_TITLES.items():
        t = t.replace(f"<title>{pt}</title>", f"<title>{en}</title>")
        s = s.replace(f"<title>{pt}</title>", f"<title>{en}</title>")
    t = re.sub(r"const meses = \[[^\]]*\];", MONTHS_EN, t)
    t = t.replace(NAV_PT_NEW, "setEN: () => {}").replace(NAV_EN_OLD, NAV_EN_NEW)
    t = re.sub(r"state = \{ menu: false, lang: 'pt'", "state = { menu: false, lang: 'en'", t)
    t = re.sub(r"state = \{ menu: false, ([^}]*?)lang: 'pt'", r"state = { menu: false, \1lang: 'en'", t)
    s = s.replace('<html lang="pt-BR">', '<html lang="en-US">').replace("<html>", '<html lang="en-US">', 1)
    data["template"] = set_dc_lang(t, "en-US")
    os.makedirs(EN_DIR, exist_ok=True)
    pack(s, data, os.path.join(EN_DIR, name))
    return miss


def fix_pt_privacy():
    p = os.path.join(SITE, "politica-de-privacidade.html")
    t = open(p, encoding="utf-8").read()
    if "[email&#160;protected]" in t or "[email protected]" in t:
        t = t.replace("[email&#160;protected]", "").replace("[email protected]", "")
        open(p, "w", encoding="utf-8").write(t)


ASSET_V = "20261122b"


def bust_cache():
    """Version the shared CSS/JS links on the Portuguese static pages so browsers fetch the new files."""
    for f in os.listdir(SITE):
        if not f.endswith(".html") or f in i18n.DC:
            continue
        p = os.path.join(SITE, f)
        t = open(p, encoding="utf-8").read()
        t2 = re.sub(r'assets/(css/assim\.css|js/site\.js)(\?v=\w+)?"', rf'assets/\1?v={ASSET_V}"', t)
        if t2 != t:
            open(p, "w", encoding="utf-8").write(t2)


LANG_HOOK = "componentDidMount() {"


def set_dc_lang(t, lang):
    marker = "document.documentElement.lang = "
    if marker in t:
        return re.sub(r"document\.documentElement\.lang = '[^']*'; ", f"document.documentElement.lang = '{lang}'; ", t)
    return t.replace(LANG_HOOK, f"{LANG_HOOK} document.documentElement.lang = '{lang}'; ", 1)


def main():
    fix_pt_privacy()
    bust_cache()
    d = dictionary()
    os.makedirs(EN_DIR, exist_ok=True)
    allmiss = {}
    for name, kind, text in i18n.page_sources():
        if kind == "static":
            t, miss = static_en(name, text, d)
            open(os.path.join(EN_DIR, name), "w", encoding="utf-8").write(t)
        else:
            dc_pt_toggle(os.path.join(SITE, name))
            miss = dc_en(name, d)
        allmiss[name] = sorted(m for m in miss if re.search(r"[A-Za-zÀ-ÿ]{3}", re.sub(r"<[^>]+>", "", m)))
        print(f"en/{name}: {len(miss)} kept as is")
    json.dump(allmiss, open(os.path.join(HERE, "data", "untranslated.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
