"""Webflow export with readable classes (called by webflow_prep.py; also runs on its own).

The production pages keep their classes (assets/css/assim.css). For webflow/ the cascade of every
element is computed in Chromium (webflow_analyze.js) and rewritten as simple classes:

- one class per distinct style (same declarations = same class across the whole site),
  named from the design-system class, the data-* hook or the section + role of the element;
- small variations of a class become base + modifier (combo class `.card.card-blue`);
- no !important, no var(--…), no descendant / attribute selectors: rules are `.class`,
  `.class:hover|:focus|:focus-visible|:focus-within|:active` and state combos
  (`.class.is-open`, `.is-hidden`, `.is-pressed`, `.is-current`, `.is-visible`, `.is-en`, `.is-on`)
  that site.js toggles next to the data-* / aria-* attributes it already sets;
- what cannot be a simple class goes to css/custom-code.css and NAO-CONVERTIDOS.md.

Output: webflow/{pages.json, paginas/<slug>/NN-*.html, css/<slug>/NN-*.css, css/_shared.css,
css/_tags.css, css/custom-code.css, components/*.html|css, tokens.json, classes-map.json,
NAO-CONVERTIDOS.md, verificar.py, site.js, README.md}.
"""
import collections, glob, hashlib, html as H, json, os, re, shutil, subprocess, sys, tempfile

from bs4 import BeautifulSoup, Comment, NavigableString

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(SITE, "webflow")
CSS_SRC = os.path.join(SITE, "assets", "css", "assim.css")
BASE_URL = "http://localhost:8765/"
BUCKETS = ["base", "991", "767", "479"]
MEDIA = {"991": "@media (max-width: 991px)", "767": "@media (max-width: 767px)", "479": "@media (max-width: 479px)"}
STATE_ORDER = ["hover", "focus", "focus-visible", "focus-within", "active"]
FAMS = ["is-hidden", "is-visible", "is-pressed", "is-current", "is-open", "is-en", "is-on"]
MAX_BLOCK = 8 * 1024
TYPES = {"index.html": "home", "blog.html": "listagem do blog", "blog-post.html": "template do blog"}
HASH = re.compile(r"^[xh]-[0-9a-f]{6}$")
# class-based JS hooks of the production pages -> data-* hooks added in the export
JS_HOOKS = {"as-toggle": "data-lang-toggle", "as-option": "data-option", "as-faq": "data-faq",
            "as-faq__q": "data-faq-q", "toc": "data-toc"}
COMPONENTS = ["header", "footer", "whatsapp", "filiacao"]


# ---------------------------------------------------------------- CSS with literal values
def root_tokens(css):
    tok = {}
    for m in re.finditer(r":root[^{]*\{([^}]*)\}", css):
        for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", m.group(1)):
            tok[k] = v.strip()
    return tok


def resolve(text, tok):
    for _ in range(6):
        text = re.sub(r"var\((--[\w-]+)(?:,\s*([^()]*))?\)",
                      lambda m: m.group(0) if m.group(1) == "--z" else tok.get(m.group(1), m.group(2) or m.group(0)), text)
    for k in tok:                      # token values that refer to other tokens
        pass
    return text


def flat_css():
    css = open(CSS_SRC, encoding="utf-8").read()
    tok = root_tokens(css)
    tok = {k: resolve(v, tok) for k, v in tok.items()}
    flat = resolve(css, tok)
    return re.sub(r'url\("\.\./', 'url("/assets/', flat), tok, css


# ---------------------------------------------------------------- analysis
def analyze(pages, flat):
    tmp = tempfile.mkdtemp(prefix="wf-")
    cf = os.path.join(tmp, "flat.css")
    open(cf, "w", encoding="utf-8").write(flat)
    r = subprocess.run(["node", os.path.join(HERE, "webflow_analyze.js"), BASE_URL, cf, tmp] + pages,
                       capture_output=True, text=True, timeout=1800)
    if r.returncode:
        raise SystemExit(r.stderr)
    out = {p: json.load(open(os.path.join(tmp, p.replace("/", "__") + ".json"), encoding="utf-8")) for p in pages}
    shutil.rmtree(tmp)
    return out


def compose(dicts):
    """Longhand dicts -> cssText with shorthands recomposed by Chromium."""
    tmp = tempfile.mkdtemp(prefix="wfc-")
    fi, fo = os.path.join(tmp, "in.json"), os.path.join(tmp, "out.json")
    json.dump(dicts, open(fi, "w"))
    subprocess.run(["node", os.path.join(HERE, "webflow_compose.js"), fi, fo], check=True, timeout=600)
    res = json.load(open(fo))
    shutil.rmtree(tmp)
    return res


# ---------------------------------------------------------------- naming helpers
ROLE = {"h1": "title", "h2": "title", "h3": "subtitle", "h4": "heading", "h5": "heading", "p": "text", "a": "link",
        "button": "button", "img": "image", "span": "label", "b": "label", "strong": "strong", "small": "small",
        "ul": "list", "ol": "list", "li": "item", "svg": "icon", "path": "icon-path", "circle": "icon-shape",
        "rect": "icon-shape", "input": "input", "label": "field", "video": "video", "source": "source",
        "section": "section", "nav": "nav", "header": "header", "footer": "footer", "main": "main",
        "table": "table", "thead": "table-head", "tbody": "table-body", "tr": "table-row", "th": "table-cell",
        "td": "table-cell", "details": "details", "summary": "summary", "figure": "figure", "figcaption": "caption",
        "blockquote": "quote", "em": "em", "i": "em", "time": "date", "dl": "list", "dt": "term", "dd": "definition",
        "aside": "aside", "article": "article", "form": "form", "select": "select", "textarea": "textarea", "hr": "rule",
        "br": "break", "g": "icon-group", "line": "icon-shape", "polyline": "icon-shape", "polygon": "icon-shape"}
HDR = {"hdr": "header", "ben": "benefit", "hscroll": "carousel", "faq": "faq", "nav": "nav", "ico": "icon"}


def kebab(s):
    s = s.replace("__", "-").replace("--", "-")
    s = re.sub(r"[^a-z0-9-]+", "-", s.lower())
    return re.sub(r"-+", "-", s).strip("-")


def from_class(c):
    c = re.sub(r"^as-", "", c)
    return kebab(c)


def slugify(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return kebab(s)[:24].strip("-")


def layout_word(sig):
    b = sig["base"]["base"]
    if b.get("position") == "absolute" or b.get("position") == "fixed":
        return "layer"
    d = b.get("display", "")
    if "grid" in d:
        return "grid"
    if "flex" in d:
        return "stack" if b.get("flex-direction", "row").startswith("column") else "row"
    return "box"


# ---------------------------------------------------------------- emission
def diff_from(want, eff):
    return {p: v for p, v in want.items() if eff.get(p) != v}


def emit(sig):
    """[(bucket, suffix, decls)] for one class signature. suffix: '' | ':hover' | '.is-open' | '.is-open:hover'."""
    out, base_eff = [], {}
    prev = {}
    for b in BUCKETS:
        want = sig["base"][b]
        d = diff_from(want, prev)
        gone = [p for p in prev if p not in want]
        for p in gone:
            d[p] = "initial"
        if d:
            out.append((b, "", d))
        prev = dict(want)
        base_eff[b] = prev
    st_cum = {}
    for s in STATE_ORDER:
        if s not in sig["states"]:
            continue
        cum = {}
        for b in BUCKETS:
            eff = {**base_eff[b], **cum}
            d = diff_from(sig["states"][s][b], eff)
            if d:
                out.append((b, ":" + s, d))
                cum.update(d)
        st_cum[s] = cum
    for f in FAMS:
        if f not in sig["fam"]:
            continue
        cum = {}
        for b in BUCKETS:
            eff = {**base_eff[b], **cum}
            d = diff_from(sig["fam"][f][b], eff)
            if d:
                out.append((b, "." + f, d))
                cum.update(d)
        for s, maps in sig["fam"].get(f + ":states", {}).items():
            cum2 = {}
            for b in BUCKETS:
                eff = {**base_eff[b], **st_cum.get(s, {}), **cum, **cum2}
                d = diff_from(maps[b], eff)
                if d:
                    out.append((b, "." + f + ":" + s, d))
                    cum2.update(d)
    return out


def sig_of(r):
    s = {"base": r["base"], "states": r["states"], "fam": {k: v for k, v in r["fam"].items()}}
    if r.get("xr"):
        # rules that stay in custom code (pseudo-elements, parent states) are part of the identity,
        # so an element they target never shares its class with one they don't
        s["xr"] = r["xr"]
    if not any(s["base"][b] for b in BUCKETS) and not s["states"] and not s["fam"] and not r.get("xr"):
        return None
    return s


def key(s):
    return hashlib.md5(json.dumps(s, sort_keys=True).encode()).hexdigest()


# ---------------------------------------------------------------- main build
class Export:
    def __init__(self, pages):
        self.pages = pages
        self.flat, self.tok, self.orig_css = flat_css()
        self.data = analyze(["faq.html"] + [p for p in pages if p != "faq.html"], self.flat)
        for d in self.data.values():
            rec = {r["i"]: r for r in d["records"]}
            for h in d["pseudo"] + d["anc"] + d["zHits"]:
                r = rec.get(h["i"])
                if r is not None:
                    m = json.dumps([h["sel"], h.get("pe", ""), h.get("mw"), h.get("decls", h.get("raw"))], sort_keys=True)
                    if m not in r.setdefault("xr", []):
                        r["xr"].append(m)
            for r in d["records"]:
                if "xr" in r:
                    r["xr"].sort()
        self.sigs = {}          # key -> signature
        self.uses = collections.defaultdict(list)   # key -> [(page, i)]
        self.cands = collections.defaultdict(collections.Counter)
        self.ctx = collections.defaultdict(set)
        self.oldmap = collections.defaultdict(collections.Counter)
        self.soups = {}

    # ---- element info
    def load(self):
        for p, d in self.data.items():
            soup = BeautifulSoup(d["html"], "html.parser")
            idx = {int(e["data-wf-i"]): e for e in soup.find_all(attrs={"data-wf-i": True})}
            self.soups[p] = (soup, idx, {r["i"]: r for r in d["records"]})
            for r in d["records"]:
                s = sig_of(r)
                e = idx.get(r["i"])
                if s is None or e is None:
                    continue
                k = key(s)
                self.sigs[k] = s
                self.uses[k].append((p, r["i"]))
                name, ctx = self.candidate(e, s)
                self.cands[k][name] += 1
                self.ctx[k].add(ctx)

    def own_name(self, e):
        cls = [c for c in (e.get("class") or []) if not HASH.match(c) and c not in ("in", "is-now", "wrap", "stack", "section")]
        if cls:
            bem = [c for c in cls if "__" in c or "--" in c]
            return from_class((bem or cls)[-1])
        for a in e.attrs:
            if a.startswith("data-") and a not in ("data-wf-i", "data-reveal", "data-item", "data-tags", "data-text",
                                                    "data-tip", "data-filter", "data-not-all", "data-i", "data-ico",
                                                    "data-lang", "data-menu", "data-term", "data-empty", "data-more",
                                                    "data-group", "data-search", "data-page", "data-step", "data-filterable",
                                                    "data-screen-label", "data-close", "data-open-filiacao"):
                n = a[5:]
                for k, v in HDR.items():
                    n = re.sub(rf"^{k}(-|$)", v + r"\1", n)
                return kebab(n)
        return None

    def context(self, e):
        p = e.parent
        while p is not None and getattr(p, "name", None) and p.name != "[document]":
            if p.get("data-screen-label"):
                return slugify(p["data-screen-label"])
            if p.name in ("section", "header", "footer", "nav", "aside") or p.get("id"):
                n = self.own_name(p) or (slugify(p.get("id")) if p.get("id") else None) or ROLE.get(p.name)
                if n:
                    return n
            p = p.parent
        return "page"

    def candidate(self, e, sig):
        own = self.own_name(e)
        ctx = self.context(e)
        if own:
            return own, ctx
        role = ROLE.get(e.name, e.name)
        if e.name in ("div", "section", "span", "a", "label") and role in ("box", "label", "link", "field", "section") or e.name == "div":
            if e.name == "div":
                role = layout_word(sig)
        if e.name == "section":
            n = slugify(e.get("data-screen-label") or e.get("id") or "") or ctx
            return f"{n}-section", ctx
        return f"{ctx}-{role}", ctx

    # ---- names
    def name_all(self):
        used = set()
        self.name = {}
        first = {}
        holder = {}
        order = sorted(self.sigs, key=lambda k: (-len(self.uses[k]), k))
        for k in order:
            want = self.cands[k].most_common(1)[0][0]
            if len(self.ctx[k]) >= 3 and want.split("-", 1)[0] in self.ctx[k] and "-" in want:
                want = want.split("-", 1)[1]
            n = want
            if n in used:
                d = diff_from(self.sigs[k]["base"]["base"], self.sigs[first[want]]["base"]["base"]) or \
                    diff_from(self.sigs[k]["base"].get("767", {}), self.sigs[first[want]]["base"].get("767", {}))
                if d:
                    n = f"{want}-{self.variant(d)}"
                elif self.sigs[k].get("xr") and not self.sigs[first[want]].get("xr"):
                    xr = " ".join(self.sigs[k]["xr"])
                    n = f"{want}-" + ("dropdown" if "nav__item" in xr and "::after" in xr else
                                      "zoom" if "--z" in xr else "arrow" if "::after" in xr or "::before" in xr else "parent")
            if n in used:
                n = f"{n}-{self.why(k, holder[n])}" if self.why(k, holder[n]) else n
            i = 2
            base = n
            while n in used:
                n = f"{base}-{i}"
                i += 1
            used.add(n)
            holder[n] = k
            first.setdefault(want, k)
            self.name[k] = n
        self.pref = {k: self.cands[k].most_common(1)[0][0] for k in self.sigs}

    def why(self, k, other):
        """A readable suffix saying how signature k differs from the one already holding the name."""
        a, b = self.sigs[other], self.sigs[k]
        for bk in BUCKETS:
            d = diff_from(b["base"].get(bk, {}), a["base"].get(bk, {}))
            if d:
                v = self.variant(d)
                return v if bk == "base" else {"991": "tablet", "767": "mobile", "479": "mobile-sm"}[bk] + "-" + v
        for st in ("hover", "focus-visible", "focus", "active"):
            if (st in b["states"]) != (st in a["states"]):
                return st if st in b["states"] else "static"
            if b["states"].get(st) != a["states"].get(st):
                d = diff_from(b["states"][st]["base"], a["states"][st]["base"])
                return f"{st}-{self.variant(d, full=True)}" if d else "alt-" + st
        for f in sorted(set(b["fam"]) | set(a["fam"])):
            if b["fam"].get(f) != a["fam"].get(f):
                return {"is-hidden": "toggle", "is-open": "menu", "is-visible": "reveal"}.get(f.split(":")[0], f.split(":")[0])
        for bk in BUCKETS:
            miss = [q for q in a["base"].get(bk, {}) if q not in b["base"].get(bk, {})]
            if miss:
                q = miss[0]
                return "no-" + {"align-self": "align", "position": "pos", "flex-grow": "grow", "margin-top": "mt",
                                "margin-right": "mr", "opacity": "fade", "display": "display"}.get(q, q.split("-")[0])
        return None

    @staticmethod
    def deltas(sig):
        out = {}
        for st, maps in sig["states"].items():
            out[st] = {b: diff_from(maps[b], sig["base"][b]) for b in BUCKETS}
        for f, maps in sig["fam"].items():
            if f.endswith(":states"):
                out[f] = {st: {b: diff_from(m[b], sig["base"][b]) for b in BUCKETS} for st, m in maps.items()}
            else:
                out[f] = {b: diff_from(maps[b], sig["base"][b]) for b in BUCKETS}
        return out

    def modifiers(self):
        self.mod = {}      # key -> (base key, modifier name, [(suffix, decls)])
        groups = collections.defaultdict(list)
        for k in self.sigs:
            groups[self.pref[k]].append(k)
        names = set(self.name.values())
        for pref, ks in groups.items():
            if len(ks) < 2:
                continue
            ks.sort(key=lambda k: -len(self.uses[k]))
            A = ks[0]
            a = self.sigs[A]
            da = self.deltas(a)
            media = set()
            for b in BUCKETS[1:]:
                media |= set(diff_from(a["base"][b], a["base"]["base"]))
            for B in ks[1:]:
                s = self.sigs[B]
                d0 = diff_from(s["base"]["base"], a["base"]["base"])
                if not d0 or len(d0) > 4 or set(a["base"]["base"]) - set(s["base"]["base"]) or set(d0) & media:
                    continue
                if any(diff_from(s["base"][b], a["base"][b]) != d0 or set(a["base"][b]) - set(s["base"][b]) for b in BUCKETS):
                    continue
                db = self.deltas(s)
                if set(db) != set(da) or s.get("xr") != a.get("xr"):
                    continue
                extra, ok = [("", d0)], True
                for st in da:
                    if st.endswith(":states"):
                        ok = ok and da[st] == db[st]
                        continue
                    for bk in BUCKETS:
                        x, y = da[st][bk], db[st][bk]
                        if set(x) != set(y):
                            ok = False
                        diffv = {p: y[p] for p in y if x.get(p) != y[p]}
                        clash = {p: (s["states"][st][bk] if st in s["states"] else s["fam"][st][bk])[p] for p in d0 if p in y}
                        if bk == "base" and (diffv or clash):
                            sep = ":" if st in s["states"] else "."
                            extra.append((sep + st, {**clash, **diffv}))
                        elif bk != "base" and diffv:
                            ok = False
                if not ok:
                    continue
                v = self.variant(d0)
                root = pref if self.name[A].startswith(pref) else self.name[A]
                names.discard(self.name[B])
                n = f"{root}-{v}"
                if n in names:
                    # same family of value (two shades of green): use the full token name, then the next property
                    n = f"{root}-{self.variant(d0, full=True)}"
                    if n in names and len(d0) > 1:
                        n = f"{root}-{v}-{self.variant(dict(list(d0.items())[1:]), full=True)}"
                i = 2
                base_n = n
                while n in names:
                    n = f"{base_n}-{i}"
                    i += 1
                names.add(n)
                self.mod[B] = (A, n, extra)
        # a base that carries a variant suffix ("artist-photo-pos-50-15") takes the plain name when it is free
        for A in {m[0] for m in self.mod.values()}:
            pref = self.pref[A]
            if self.name[A] != pref and self.name[A].startswith(pref + "-") and pref not in names:
                names.discard(self.name[A])
                names.add(pref)
                self.name[A] = pref

    def variant(self, d, full=False):
        inv = {}
        for t, v in self.tok.items():
            inv.setdefault(norm_color(v), t[2:])
        for p, v in d.items():
            m = re.search(r'url\("?[^")]*/([\w.-]+?)\.\w+"?\)', v)
            if m:
                return slugify(m.group(1))
        for p, v in d.items():
            c = norm_color(v)
            if c in inv and ("color" in p or "background" in p):
                t = inv[c].replace("surface-", "")
                return t if full else re.sub(r"-\d+$", "", t)
        p, v = next(iter(d.items()))
        num = re.match(r"^(-?[\d.]+)(%|px)?$", v)
        short = {"width": "w", "height": "h", "max-width": "max-w", "min-width": "min-w", "margin-top": "mt",
                 "margin-bottom": "mb", "padding-top": "pt", "padding-bottom": "pb", "font-size": "fs", "gap": "gap",
                 "flex-basis": "basis", "left": "left", "top": "top", "flex-grow": "grow"}
        if num and p in short:
            return f"{short[p]}-{num.group(1).replace('.', '-')}"
        return {"align-self": "start" if "start" in v else "self", "text-align": v, "display": v,
                "flex": "flex", "justify-content": v.replace("flex-", ""), "align-items": "items-" + v.replace("flex-", ""),
                "flex-direction": v, "white-space": v}.get(p) or self.short_value(p, v)

    @staticmethod
    def short_value(p, v):
        pre = {"object-position": "pos", "background-position": "bg-pos", "background-position-x": "bg-x",
               "background-position-y": "bg-y", "transform": "tf", "color": "color", "background-color": "bg",
               "box-shadow": "shadow", "border-radius": "round", "transition": "anim"}.get(p, p.split("-")[-1])
        val = slugify(re.sub(r"rgb\(|\)|px|%", " ", v))[:12].strip("-")
        return f"{pre}-{val}" if val else pre

    def classes_for(self, k):
        if k in self.mod:
            A, n, _ = self.mod[k]
            return [self.name[A], n]
        return [self.name[k]]

    # ---- rewrite HTML
    def rewrite(self, p):
        soup, idx, recs = self.soups[p]
        for i, e in idx.items():
            r = recs.get(i)
            old = e.get("class") or []
            new = []
            if r:
                s = sig_of(r)
                if s:
                    new = list(self.classes_for(key(s)))
                    for c in old:
                        self.oldmap[c][" ".join(new)] += 1
                if r.get("hidden"):
                    new.append("is-hidden")
                if r.get("pressed"):
                    new.append("is-pressed")
            for c in old:
                if c in JS_HOOKS:
                    e[JS_HOOKS[c]] = ""
            if new:
                e["class"] = new
            elif "class" in e.attrs:
                for c in old:
                    self.oldmap[c]["(sem classe)"] += 1
                del e["class"]
            if e.get("aria-current") and r and "is-current" in (r.get("fam") or {}):
                e["class"] = (e.get("class") or []) + ["is-current"]
        for t in soup.find_all(attrs={"data-wf-tip": True}):
            t.decompose()
        for c in soup.find_all(string=lambda x: isinstance(x, Comment)):
            c.extract()
        return soup

    # ---- CSS text per class
    def css_blocks(self):
        items = []      # (class selector base, bucket, suffix, decls)
        for k, s in self.sigs.items():
            if k in self.mod:
                A, n, extra = self.mod[k]
                for suf, d in extra:
                    items.append((n, f".{self.name[A]}.{n}", "base", suf, d))
                continue
            for b, suf, d in emit(s):
                items.append((self.name[k], "." + self.name[k], b, suf, d))
        uniq = sorted({json.dumps(x[4], sort_keys=True) for x in items})
        texts = dict(zip(uniq, compose([json.loads(u) for u in uniq])))
        self.rules = collections.defaultdict(list)     # class -> [(bucket, selector, text)]
        for cls, sel, b, suf, d in items:
            t = texts[json.dumps(d, sort_keys=True)]
            t = re.sub(r"\s*!important", "", t)
            self.rules[cls].append((b, sel + suf, t))

    def css_for(self, classes):
        by = collections.defaultdict(list)
        for c in sorted(classes, key=self.class_order):
            for b, sel, t in self.rules.get(c, []):
                by[b].append(f"{sel} {{ {t} }}")
        out = []
        for b in BUCKETS:
            if not by[b]:
                continue
            if b == "base":
                out += by[b]
            else:
                out.append(MEDIA[b] + " {\n  " + "\n  ".join(by[b]) + "\n}")
        return "\n".join(out) + "\n" if out else ""

    def class_order(self, c):
        return (1 if c in self.modnames else 0, c)

    # ---- custom code (not convertible)
    def custom(self):
        lines, nao = ["* { box-sizing: border-box; }"], []
        nao.append(("*", "box-sizing: border-box", "seletor universal (vinha de `.as-root *`): o Designer não estiliza `*`"))
        seen = set()

        def new_of(p, i):
            r = self.soups[p][2].get(i)
            s = sig_of(r) if r else None
            return self.classes_for(key(s))[0] if s else None

        for p, d in self.data.items():
            for h in d["anc"]:
                a, e = new_of(p, h["anc"]), new_of(p, h["i"])
                if not a or not e:
                    continue
                comb = " > " if h["comb"] == ">" else " "
                sel = f".{a}:{h['states'][0]}{comb}.{e}"
                body = "; ".join(f"{k}: {v}" for k, v, _ in h["decls"] if not k.startswith("--"))
                rule = (MEDIA[str(h["mw"])] + " { " if h["mw"] else "") + f"{sel} {{ {body} }}" + (" }" if h["mw"] else "")
                if rule not in seen:
                    seen.add(rule)
                    lines.append(rule)
                    nao.append((h["sel"], sel, "estado (hover/foco) no elemento pai muda o filho"))
            for h in d["pseudo"]:
                e = new_of(p, h["i"])
                if not e:
                    continue
                st = "".join(":" + s for s in h["states"])
                sel = f".{e}{'.' + h['fam'] if h['fam'] else ''}{st}{h['pe']}"
                body = "; ".join(f"{k}: {v}" for k, v, _ in h["decls"])
                rule = (MEDIA[str(h["mw"])] + " { " if h["mw"] else "") + f"{sel} {{ {body} }}" + (" }" if h["mw"] else "")
                if rule not in seen:
                    seen.add(rule)
                    lines.append(rule)
                    nao.append((h["sel"], sel, f"pseudo-elemento {h['pe']} (o Designer não cria)"))
            for h in d["zHits"]:
                a, e = new_of(p, h["anc"]), new_of(p, h["i"])
                if not a or not e:
                    continue
                body = "; ".join(f"{k}: {re.sub(r'var[(](--[a-z]+)[)]', lambda m: h['vals'].get(m.group(1), '1'), v)}" for k, v in h["raw"].items())
                sel = f".{a}:{h['states'][0]} .{e}"
                rule = f"{sel} {{ {body} }}"
                if rule not in seen:
                    seen.add(rule)
                    lines.append(rule)
                    nao.append((h["sel"] + " (--z)", sel, "zoom da foto ao passar o mouse no card: o estado do pai muda o filho"))
        d = self.data["faq.html"]
        for o in d["other"]:
            if "fontface" in o:
                lines.insert(0, o["fontface"])
            elif "media" in o:
                lines.append(f"@media {o['media']} {{ " + " ".join(o["css"]) + " }")
                nao.append((f"@media {o['media']}", "(mantido como está)", "media query que não é de largura: o Webflow só tem os breakpoints"))
        lines = [re.sub(r"\s*!important", "", resolve(l, self.tok)) for l in lines]
        lines = [l.replace('url("../', 'url("/assets/') for l in lines]
        return lines, nao

    def tags_css(self):
        d = self.data["faq.html"]
        by = {}
        for t in d["tags"]:
            sel = {"\u002eas-root": "body"}.get(t["sel"], t["sel"])
            if sel in (":root", ".as-root *", "*"):
                continue
            body = "; ".join(f"{k}: {v}" for k, v, _ in t["decls"] if not k.startswith("--"))
            by.setdefault(sel, []).append(body)
        return "\n".join(f"{s} {{ {'; '.join(b)} }}" for s, b in by.items()) + "\n"

    # ---- tokens
    def tokens(self):
        uses = collections.defaultdict(set)
        for m, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", self.orig_css, flags=re.S)):
            for v in re.findall(r"var\((--[\w-]+)", body):
                for c in re.findall(r"\.([A-Za-z][\w-]*)", m):
                    for nc in self.oldmap.get(c, {}):
                        for x in nc.split():
                            if x != "(sem":
                                uses[v].add(x)
        out = []
        for k, v in self.tok.items():
            if k == "--z":
                continue
            out.append({"nome": k[2:], "valor": v, "grupo": token_group(k, v), "usado_em": sorted(uses.get(k, []))})
        return out


def norm_color(v):
    v = v.strip().lower()
    m = re.fullmatch(r"#([0-9a-f]{3})", v)
    if m:
        return "#" + "".join(c * 2 for c in m.group(1))
    m = re.fullmatch(r"rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*1)?\)", v)
    if m:
        return "#%02x%02x%02x" % tuple(int(x) for x in m.groups())
    return v


def token_group(k, v):
    if k.startswith("--space"):
        return "espaçamento"
    if k.startswith("--radius"):
        return "raio"
    if k.startswith("--font") or k.startswith("--fs") or k.startswith("--lh"):
        return "tipografia"
    if re.match(r"#|rgb", v):
        return "cor"
    if "shadow" in k:
        return "sombra"
    return "outro"


# ---------------------------------------------------------------- page structure / blocks
def esize(e):
    return len(str(e).encode())


def block_name(e, fallback):
    n = e.get("data-screen-label") or e.get("id")
    if n:
        return slugify(n) or fallback
    c = (e.get("class") or [""])[0]
    return (c or fallback)[:28]


def split_blocks(e, prefix, parent, out):
    """Append (id, element-or-shell, parent id, position) to out; splits elements over MAX_BLOCK."""
    kids = [c for c in e.children if getattr(c, "name", None)]
    has_text = any(isinstance(c, NavigableString) and c.strip() for c in e.children)
    if esize(e) <= MAX_BLOCK or not kids or has_text or e.name in ("svg", "p", "h1", "h2", "h3", "ul", "ol", "table"):
        out.append((prefix, e, parent))
        return
    shell = BeautifulSoup(str(e), "html.parser").find()
    for c in list(shell.children):
        c.extract()
    out.append((prefix, shell, parent))
    for j, c in enumerate(kids, 1):
        split_blocks(c, f"{prefix}-{j:02d}", prefix, out)


def main(pages=None):
    sys.path.insert(0, HERE)
    if pages is None:
        pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SITE, "*.html")) if not os.path.basename(p).startswith("_"))
    X = Export(pages)
    X.load()
    X.name_all()
    X.modifiers()
    X.modnames = {m[1] for m in X.mod.values()}
    soups = {p: X.rewrite(p) for p in X.data}
    X.css_blocks()
    custom, nao = X.custom()

    for d in ("paginas", "css", "components"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
        os.makedirs(os.path.join(OUT, d))
    for f in ("assim.css", "classes.json"):
        if os.path.exists(os.path.join(OUT, f)):
            os.remove(os.path.join(OUT, f))

    blocks = []        # (file html, file css, classes, page, meta)
    # components from faq.html
    fsoup = soups["faq.html"]
    comp_el = {
        "header": fsoup.find("header", attrs={"data-hdr": True}),
        "footer": fsoup.find(class_=lambda c: c is not None) and fsoup.find(attrs={"data-footer": True}).parent,
        "whatsapp": fsoup.find(attrs={"data-fab": True}).parent,
        "filiacao": fsoup.find(id="filiacao"),
        "skip-link": fsoup.find("a", href="#conteudo"),
    }
    comp_files = {}
    for n, e in comp_el.items():
        blocks.append({"html": f"components/{n}.html", "css": f"components/{n}.css", "el": e, "page": "_components"})
        comp_files[n] = e
    meta = []
    for p in pages:
        soup = soups[p]
        main = soup.find("main")
        slug = "home" if p == "index.html" else p[:-5]
        chain = []
        frame_el = main.parent
        chain.append({"elemento": frame_el.name, "classes": frame_el.get("class") or [], "atributos": {}})
        mattrs = {k: v for k, v in main.attrs.items() if k not in ("class", "data-wf-i")}
        chain.append({"elemento": "main", "classes": main.get("class") or [], "atributos": mattrs})
        root = main
        kids = [c for c in root.children if getattr(c, "name", None)]
        if len(kids) == 1 and len([c for c in kids[0].children if getattr(c, "name", None)]) > 1:
            w = kids[0]
            chain.append({"elemento": w.name, "classes": w.get("class") or [],
                          "atributos": {k: v for k, v in w.attrs.items() if k not in ("class", "data-wf-i")}})
            root = w
        secs = []
        for j, c in enumerate([c for c in root.children if getattr(c, "name", None)], 1):
            out = []
            split_blocks(c, f"{j:02d}", None, out)
            for bid, el, parent in out:
                name = block_name(el, el.name)
                fn = f"{bid}-{name}"
                blocks.append({"html": f"paginas/{slug}/{fn}.html", "css": f"css/{slug}/{fn}.css", "el": el, "page": p})
                secs.append({"id": bid, "arquivo": f"paginas/{slug}/{fn}.html", "css": f"css/{slug}/{fn}.css", "pai": parent})
        t = open(os.path.join(SITE, p), encoding="utf-8").read()
        title = re.search(r"<title>(.*?)</title>", t).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)"', t)
        meta.append({"pagina_original": p, "slug": "/" + ("" if p == "index.html" else p[:-5]),
                     "titulo": H.unescape(title), "descricao": H.unescape(desc.group(1)) if desc else "",
                     "tipo": TYPES.get(p, "estática"), "estrutura": chain,
                     "componentes": {"inicio_do_body": ["components/skip-link.html"],
                                     "antes_do_main": ["components/header.html"],
                                     "depois_do_main": ["components/footer.html"],
                                     "fora_do_invólucro": ["components/whatsapp.html", "components/filiacao.html"]},
                     "secoes": secs})

    # strip helper attrs, collect classes per block
    use = collections.Counter()
    wrappers = set()
    for m in meta:
        for w in m["estrutura"]:
            wrappers.update(w["classes"])
    for b in blocks:
        el = BeautifulSoup(str(b["el"]), "html.parser")
        for t in el.find_all(attrs={"data-wf-i": True}):
            del t["data-wf-i"]
        b["text"] = wf_links(str(el)).replace(" viewbox=", " viewBox=").strip() + "\n"
        cls = set()
        for c in re.findall(r'class="([^"]*)"', b["text"]):
            cls.update(c.split())
        b["classes"] = {c for c in cls if c not in FAMS}
        use.update(b["classes"])
    shared = {c for c, n in use.items() if n > 1} | wrappers
    # classes used only through state rules (tip) or JS
    for b in blocks:
        own = b["classes"] - shared
        write(os.path.join(OUT, b["html"]), b["text"])
        write(os.path.join(OUT, b["css"]), X.css_for(own | {m for m in X.modnames if m in own}))
    write(os.path.join(OUT, "css", "_shared.css"), X.css_for(shared | ({"tip"} & set(X.rules))))
    write(os.path.join(OUT, "css", "_tags.css"), X.tags_css())
    write(os.path.join(OUT, "css", "custom-code.css"),
          "/* Regras que não viram classe simples no Webflow: colar em Site settings > Custom code (ver NAO-CONVERTIDOS.md). */\n"
          + "\n".join(custom) + "\n")
    json.dump(meta, open(os.path.join(OUT, "pages.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cmap = {}
    for c, cnt in sorted(X.oldmap.items()):
        vals = [v for v, _ in cnt.most_common()]
        cmap[c] = vals[0] if len(vals) == 1 else vals
    json.dump(cmap, open(os.path.join(OUT, "classes-map.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(X.tokens(), open(os.path.join(OUT, "tokens.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "NAO-CONVERTIDOS.md"), "w", encoding="utf-8") as f:
        f.write("# Regras que não viraram classe simples\n\nFicam em `css/custom-code.css`, para colar no Custom code do site "
                "(ou refazer como Interaction no Designer). `verificar.py` não cobra este arquivo.\n\n"
                "| Seletor original | Regra no Webflow | Motivo |\n|---|---|---|\n")
        seen = set()
        for a, b, c in nao:
            if (a, b) in seen:
                continue
            seen.add((a, b))
            f.write(f"| `{a}` | `{b}` | {c} |\n")
        f.write("\nTambém ficam fora do Designer, como estilos de tag (`css/_tags.css`): `body` (fonte, cor, margem, fundo), "
                "`a` (cor herdada), `img` (largura máxima) e `html` (rolagem suave). O `box-sizing: border-box` "
                "de todos os elementos já é o padrão do Webflow.\n")
    shutil.copy(os.path.join(SITE, "assets", "js", "site.js"), os.path.join(OUT, "site.js"))
    shutil.copy(os.path.join(HERE, "docs", "webflow-README.md"), os.path.join(OUT, "README.md"))
    shutil.copy(os.path.join(HERE, "docs", "webflow-verificar.py"), os.path.join(OUT, "verificar.py"))
    n_old = len({c for c in X.oldmap})
    print(f"webflow/: {len(meta)} páginas, {len(blocks)} blocos, {len(set(X.name.values()) - {X.name[k] for k in X.mod}) + len(X.modnames)} classes "
          f"(antes: {n_old}), {len(nao)} regras em NAO-CONVERTIDOS")
    return X


def wf_links(t):
    def href(m):
        q, val = m.group(1), m.group(2)
        if re.match(r"^[a-z]+:|^#|^//|^/", val):
            return m.group(0)
        mm = re.match(r"^(?:\./)?([\w-]+)\.html(#.*)?$", val)
        if mm:
            slug = "" if mm.group(1) == "index" else mm.group(1)
            return f'{q}="/{slug}{mm.group(2) or ""}"'
        if val.startswith("assets/"):
            return f'{q}="/{val}"'
        return m.group(0)
    return re.sub(r'\b(href|src|poster)="([^"]*)"', href, t)


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    main()
