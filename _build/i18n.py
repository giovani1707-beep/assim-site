"""Extract translatable text from every ASSIM page and rebuild English copies under /en.

Units: runs of text + simple inline markup (b, strong, i, em, br, and class-less a/span) between
any other tags. Each unit's raw HTML is the translation key. Attributes alt, aria-label,
placeholder, title, data-text, data-tip and meta description are keys too. For the Claude Design
pages, the component template and the JS string literals of its logic are handled the same way.
Keys missing from the dictionary stay in Portuguese, so nothing breaks.
"""
import json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack

DC = ["index.html", "painel.html", "blog.html", "blog-post.html"]
INLINE = {"b", "strong", "i", "em", "br"}
ATTRS = {"alt", "aria-label", "placeholder", "title", "data-text", "data-tip"}
SKIP = {"script", "style", "svg", "helmet"}
LETTER = re.compile(r"[A-Za-zÀ-ÿ]")


def has_text(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\{\{[^}]*\}\}", "", s)
    return bool(LETTER.search(s))


class Units(HTMLParser):
    """Collect (start, end) char spans of translatable units and attribute values."""

    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer("\n", src):
            self.lines.append(m.end())
        self.units, self.attrs = [], []
        self.run_start = None
        self.run_end = None
        self.inline_depth = []
        self.skip = 0

    def pos(self):
        l, c = self.getpos()
        return self.lines[l - 1] + c

    def _flush(self):
        if self.run_start is not None and self.run_end is not None:
            raw = self.src[self.run_start:self.run_end]
            lead = len(raw) - len(raw.lstrip())
            trail = len(raw) - len(raw.rstrip())
            a, b = self.run_start + lead, self.run_end - trail
            if b > a and has_text(self.src[a:b]):
                self.units.append((a, b))
        self.run_start = self.run_end = None
        self.inline_depth = []

    def _is_inline(self, tag, attrs):
        if tag in INLINE:
            return True
        if tag in ("a", "span") and not any(k == "class" or k == "style" or k.startswith("data-") for k, _ in attrs):
            return True
        return False

    def handle_starttag(self, tag, attrs):
        p = self.pos()
        end = p + len(self.get_starttag_text() or "")
        if tag in SKIP:
            self._flush(); self.skip += 1; return
        if self.skip:
            return
        self._attrs(tag, attrs, p, end)
        if self._is_inline(tag, attrs) and self.run_start is not None:
            if tag != "br":
                self.inline_depth.append(tag)
            self.run_end = end
        else:
            self._flush()

    def handle_startendtag(self, tag, attrs):
        p = self.pos()
        end = p + len(self.get_starttag_text() or "")
        if self.skip:
            return
        self._attrs(tag, attrs, p, end)
        if tag == "br" and self.run_start is not None:
            self.run_end = end
        else:
            self._flush()

    def handle_endtag(self, tag):
        p = self.pos()
        if tag in SKIP:
            self.skip = max(0, self.skip - 1); return
        if self.skip:
            return
        if self.inline_depth and self.inline_depth[-1] == tag:
            self.inline_depth.pop()
            end = self.src.index(">", p) + 1
            self.run_end = end
        else:
            self._flush()

    def handle_data(self, d):
        if self.skip:
            return
        p = self.pos()
        if self.run_start is None:
            if not d.strip():
                return
            self.run_start = p
        self.run_end = p + len(d)

    handle_entityref = lambda self, n: self.handle_data("&" + n + ";")
    handle_charref = lambda self, n: self.handle_data("&#" + n + ";")

    def _attrs(self, tag, attrs, p, end):
        raw = self.src[p:end]
        for k, v in attrs:
            if v is None:
                continue
            if k in ATTRS or (tag == "meta" and k == "content" and ('name="description"' in raw)):
                m = re.search(r'\s' + re.escape(k) + r'="([^"]*)"', raw)
                if m and has_text(m.group(1)) and "{{" not in m.group(1):
                    self.attrs.append((p + m.start(1), p + m.end(1)))

    def close_all(self):
        self.close(); self._flush()


def units(src):
    u = Units(src)
    u.feed(src)
    u.close_all()
    return sorted(set(u.units + u.attrs))


JS_STR = re.compile(r"'((?:[^'\\\n]|\\.)*)'|`((?:[^`\\]|\\.)*)`")


def js_strings(code):
    """Spans of JS string literals that look like human text."""
    out = []
    for m in JS_STR.finditer(code):
        g = 1 if m.group(1) is not None else 2
        s = m.group(g)
        if not s or not LETTER.search(s):
            continue
        if re.match(r"^(https?:|mailto:|assets/|r\d+$|#|rgb|rgba|inset|translate|scale|opacity|transform|cubic|Oswald|'|Inter)", s):
            continue
        if re.search(r"[;{}]|\bpx\b|\$\{(?!dias)|^[a-z]+[A-Z]\w*$|^[a-z-]+$|^[A-Z_]+$", s) and " " not in s:
            continue
        if re.search(r"\b(px|rem|ms|vh|vw)\b", s) and not re.search(r"[À-ÿ]", s):
            continue
        if s.startswith(("[data-", "section[", "header[", "footer[", "#")):
            continue
        if " " not in s and not re.search(r"[À-ÿ]", s) and not s[:1].isupper():
            continue
        out.append((m.start(g), m.end(g)))
    return out


def dc_parts(template):
    """Split a Claude Design template into (html_part, script_part) offsets."""
    a = template.index("<x-dc>")
    b = template.index("</x-dc>")
    sa = template.index('<script type="text/x-dc"')
    sa = template.index(">", sa) + 1
    sb = template.index("</script>", sa)
    return (a, b), (sa, sb)


def page_sources():
    """Yield (name, kind, text) for every page; kind is 'static' or 'dc'."""
    for f in sorted(os.listdir(SITE)):
        if f.endswith(".html"):
            p = os.path.join(SITE, f)
            if f in DC:
                yield f, "dc", unpack(p)[1]["template"]
            else:
                yield f, "static", open(p, encoding="utf-8").read()


def spans_for(kind, text):
    if kind == "static":
        return units(text)
    (a, b), (sa, sb) = dc_parts(text)
    html_spans = [(x + a, y + a) for x, y in units(text[a:b])]
    js = [(x + sa, y + sa) for x, y in js_strings(text[sa:sb])]
    head = units(text[:a])  # <title> and meta inside the document head
    return sorted(set(head + html_spans + js))


def extract():
    seen = {}
    order = []
    for name, kind, text in page_sources():
        for a, b in spans_for(kind, text):
            k = text[a:b]
            if k not in seen:
                seen[k] = []
                order.append(k)
            if name not in seen[k]:
                seen[k].append(name)
    return [(k, seen[k]) for k in order]


if __name__ == "__main__":
    items = extract()
    json.dump([{"pt": k, "pages": p} for k, p in items], open(os.path.join(HERE, "data", "strings_pt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(items), "unique strings,", sum(len(k) for k, _ in items), "chars")
