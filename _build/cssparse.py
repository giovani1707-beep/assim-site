"""Tiny CSS splitter: top-level rules and one level of @media nesting (enough for assim.css)."""
import re


def _strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def blocks(css):
    """Yield (prelude, body) for each top-level block; body is raw text inside the braces."""
    css = _strip_comments(css)
    i, n = 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        pre = css[i:j].strip()
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        yield pre, css[j + 1:k - 1]
        i = k


def norm(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*([{}:;,>])\s*", r"\1", s)
    return s.rstrip(";")


def rules(css):
    """List of (media, selector, body) with whitespace normalised; media is '' at top level."""
    out = []
    for pre, body in blocks(css):
        if pre.startswith("@media"):
            for p2, b2 in blocks(body):
                out.append((norm(pre), norm(p2), norm(b2)))
        else:
            out.append(("", norm(pre), norm(body)))
    return out
