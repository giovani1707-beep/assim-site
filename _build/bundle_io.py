"""Unpack / repack the Claude Design bundled HTML pages (index, painel, blog, blog-post).

Each page keeps its component template and assets as JSON inside <script type="__bundler/..."> tags.
unpack() + pack() round-trips byte for byte.
"""
import json

BLOCKS = ["manifest", "ext_resources", "page_order", "template"]


def _span(s, name):
    tag = '<script type="__bundler/%s">' % name
    a = s.index(tag) + len(tag)
    b = s.index("</script>", a)
    return a, b


def unpack(path):
    s = open(path, encoding="utf-8").read()
    return s, {n: json.loads(s[slice(*_span(s, n))]) for n in BLOCKS}


def _dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\u002F")


def pack(s, data, path):
    for (a, b), n in sorted(((_span(s, n), n) for n in BLOCKS), reverse=True):
        raw = s[a:b]
        lead = raw[: len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):]
        s = s[:a] + lead + _dump(data[n]) + trail + s[b:]
    open(path, "w", encoding="utf-8").write(s)
    return len(s)
