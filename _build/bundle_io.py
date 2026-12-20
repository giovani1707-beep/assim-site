"""Unpack / repack the Claude Design bundled HTML pages (index, painel, blog, blog-post).

Each page keeps its component template and assets as JSON inside <script type="__bundler/..."> tags.
unpack() + pack() round-trips byte for byte.
"""
import json, os

# Since the Webflow preparation (unbundle.py) the four pages at the site root are plain static
# HTML. Their bundled sources live in _build/originais/bundles/, and every older script that
# unpacks or packs one of them is redirected there.
_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "originais", "bundles")
BUNDLED = {"index.html", "painel.html", "blog.html", "blog-post.html"}


def _src(path):
    if os.path.basename(path) in BUNDLED and os.path.basename(os.path.dirname(os.path.abspath(path))) != "bundles":
        en = os.path.basename(os.path.dirname(os.path.abspath(path))) == "en"
        return os.path.join(_SRC, "en", os.path.basename(path)) if en else os.path.join(_SRC, os.path.basename(path))
    return path

BLOCKS = ["manifest", "ext_resources", "page_order", "template"]


def _span(s, name):
    tag = '<script type="__bundler/%s">' % name
    a = s.index(tag) + len(tag)
    b = s.index("</script>", a)
    return a, b


def unpack(path):
    s = open(_src(path), encoding="utf-8").read()
    return s, {n: json.loads(s[slice(*_span(s, n))]) for n in BLOCKS}


def _dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\u002F")


def pack(s, data, path):
    for (a, b), n in sorted(((_span(s, n), n) for n in BLOCKS), reverse=True):
        raw = s[a:b]
        lead = raw[: len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):]
        s = s[:a] + lead + _dump(data[n]) + trail + s[b:]
    open(_src(path), "w", encoding="utf-8").write(s)
    return len(s)
