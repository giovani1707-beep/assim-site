"""Inline styles -> classes, shared by unbundle.py and webflow_prep.py.

Each distinct set of declarations gets a stable class named after its hash:
  x-<hash>              the element's own style (was style="...")
  h-<hash>              its hover rule (was style-hover="..." in the bundles)
  x-<hash>[aria-pressed="true"]   pressed state of the blog filter chips
The rules are kept in data/estilos.json and written to assets/css/assim.css by webflow_prep.py.
Declarations are emitted with !important so they keep the precedence an inline style had.
"""
import hashlib, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
REG_PATH = os.path.join(HERE, "data", "estilos.json")
REG = json.load(open(REG_PATH, encoding="utf-8")) if os.path.exists(REG_PATH) else {"x": {}, "h": {}, "pressed": {}}


def norm(decl):
    decl = html.unescape(decl)
    decl = re.sub(r"url\((['\"]?)(?:\.\./)+assets/", r"url(\1assets/", decl)
    out, buf, depth = [], "", 0
    for ch in decl:            # split on ; outside parentheses (url(data:...;base64) etc.)
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == ";" and depth == 0:
            out.append(buf)
            buf = ""
        else:
            buf += ch
    out.append(buf)
    parts = []
    for p in out:
        if ":" not in p:
            continue
        k, v = p.split(":", 1)
        k, v = k.strip().lower(), re.sub(r"\s+", " ", v.strip())
        v = re.sub(r"\s*!important$", "", v)
        if k and v:
            parts.append(f"{k}: {v}")
    return "; ".join(parts)


def _h(s):
    return hashlib.md5(s.encode()).hexdigest()[:6]


def style_class(decl):
    n = norm(decl)
    if not n:
        return None
    c = "x-" + _h(n)
    REG["x"][c] = n
    return c


def hover_class(decl):
    n = norm(decl)
    c = "h-" + _h(n)
    REG["h"][c] = n
    return c


def pressed(off_decl, on_decl):
    c = style_class(off_decl)
    REG["pressed"][c] = norm(on_decl)
    return c


def save():
    for k in REG:
        REG[k] = dict(sorted(REG[k].items()))
    json.dump(REG, open(REG_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


TAG = re.compile(r"<([a-zA-Z][\w-]*)((?:\s+[^\s=>/]+(?:=(?:\"[^\"]*\"|'[^']*'|[^\s>]+))?)*)\s*(/?)>")
ATTR = re.compile(r"\s+([^\s=>/]+)(?:=(\"[^\"]*\"|'[^']*'|[^\s>]+))?")


def clean_inline(src):
    """Replace every style="..." attribute in an HTML document by an x-<hash> class."""
    def fix(m):
        name, attrs, close = m.group(1), m.group(2), m.group(3)
        if " style=" not in attrs and "\tstyle=" not in attrs and "\nstyle=" not in attrs:
            return m.group(0)
        items = [(a.group(1), a.group(2)) for a in ATTR.finditer(attrs)]
        style = next((v for k, v in items if k == "style"), None)
        if style is None:
            return m.group(0)
        c = style_class(style[1:-1] if style[:1] in "\"'" else style)
        out = []
        has_class = any(k == "class" for k, _ in items)
        for k, v in items:
            if k == "style":
                if c and not has_class:
                    out.append(f' class="{c}"')
                continue
            if k == "class" and c:
                cur = v[1:-1] if v[:1] in "\"'" else v
                out.append(f' class="{(cur + " " + c).strip()}"')
                continue
            out.append(f" {k}" if v is None else f" {k}={v}")
        return f"<{name}{''.join(out)}{' /' if close else ''}>"
    # leave <script> and <style> contents alone
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", src, flags=re.S)
    return "".join(p if i % 2 else TAG.sub(fix, p) for i, p in enumerate(parts))


def _css_decls(n):
    n = re.sub(r"url\((['\"]?)assets/", r"url(\1../", n)
    return "; ".join(d + " !important" for d in n.split("; "))


def css(used):
    lines = []
    for c, n in REG["x"].items():
        if c in used:
            lines.append(f".{c} {{ {_css_decls(n)}; }}")
    for c, n in REG["pressed"].items():
        if c in used:
            lines.append(f'.{c}[aria-pressed="true"] {{ {_css_decls(n)}; }}')
    for c, n in REG["h"].items():
        if c in used:
            lines.append(f".{c}:hover {{ {_css_decls(n)}; }}")
    return "\n".join(lines)
