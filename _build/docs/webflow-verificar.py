#!/usr/bin/env python3
"""Confere a pasta webflow/ antes da importação. Sai com erro se encontrar:
- classe de hash (x-xxxxxx / h-xxxxxx) no HTML ou no CSS;
- !important ou var(-- no CSS;
- seletor que não seja classe simples, combo de classes ou classe com pseudo-estado
  (descendente, filho, atributo, tag, pseudo-elemento) fora de css/_tags.css e css/custom-code.css;
- @media que não seja max-width 991/767/479;
- classe usada no HTML sem regra no CSS, ou regra de classe que nenhum HTML usa;
- arquivo HTML de seção ou componente com mais de um elemento raiz.
Uso: python3 webflow/verificar.py
"""
import glob, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
HASH = re.compile(r"(?<![\w-])[xh]-[0-9a-f]{6}(?![\w-])")
SIMPLE = re.compile(r"^(\.[a-z0-9][a-z0-9-]*)+(:(hover|focus|focus-visible|focus-within|active))?$")
TAGS = {"html", "body", "a", "img"}
JS_CLASSES = {"tip", "is-on", "is-open", "is-en", "is-visible", "is-hidden", "is-pressed", "is-current"}  # created or toggled by site.js
SIZE = 8 * 1024
errors, warnings = [], []


def rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i = [], 0
    while True:
        j = css.find("{", i)
        if j < 0:
            break
        pre = css[i:j].strip()
        depth, k = 1, j + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        if pre.startswith("@media"):
            out += [(pre, s, b) for _, s, b in rules(body)]
        else:
            out.append(("", pre, body))
        i = k
    return out


class Roots(HTMLParser):
    VOID = {"img", "br", "hr", "input", "source", "meta", "link", "path", "circle", "rect", "line", "polyline", "polygon", "use"}

    def __init__(self):
        super().__init__()
        self.depth, self.roots, self.classes = 0, 0, set()

    def handle_starttag(self, tag, attrs):
        if self.depth == 0:
            self.roots += 1
        for k, v in attrs:
            if k == "class" and v:
                self.classes.update(v.split())
        if tag not in self.VOID:
            self.depth += 1

    def handle_startendtag(self, tag, attrs):
        if self.depth == 0:
            self.roots += 1
        for k, v in attrs:
            if k == "class" and v:
                self.classes.update(v.split())

    def handle_endtag(self, tag):
        if tag not in self.VOID:
            self.depth -= 1


html_classes = set()
for f in sorted(glob.glob(os.path.join(HERE, "paginas", "**", "*.html"), recursive=True) + glob.glob(os.path.join(HERE, "components", "*.html"))):
    t = open(f, encoding="utf-8").read()
    rel = os.path.relpath(f, HERE)
    p = Roots()
    p.feed(t)
    if p.roots != 1:
        errors.append(f"{rel}: {p.roots} elementos raiz")
    if HASH.search(" ".join(p.classes)):
        errors.append(f"{rel}: classe de hash {sorted(c for c in p.classes if HASH.fullmatch(c))[:5]}")
    if len(t.encode()) > SIZE:
        warnings.append(f"{rel}: {len(t.encode()) // 1024} KB (bloco que não dá para dividir mais)")
    html_classes |= p.classes

css_classes = set()
for f in sorted(glob.glob(os.path.join(HERE, "css", "**", "*.css"), recursive=True) + glob.glob(os.path.join(HERE, "components", "*.css"))):
    rel = os.path.relpath(f, HERE)
    t = open(f, encoding="utf-8").read()
    custom = rel.endswith("custom-code.css")
    tags = rel.endswith("_tags.css")
    if "!important" in t and not custom:
        errors.append(f"{rel}: !important")
    if "var(--" in t:
        errors.append(f"{rel}: var(--")
    if HASH.search(t):
        errors.append(f"{rel}: classe de hash")
    for media, sel, body in rules(t):
        if sel.startswith("@font-face"):
            continue
        if media and not re.fullmatch(r"@media \(max-width: (991|767|479)px\)", media) and not custom:
            errors.append(f"{rel}: {media}")
        for s in (x.strip() for x in sel.split(",")):
            if custom:
                # classes that exist only for a custom-code rule (::marker, ::after) count as styled
                css_classes.update(re.findall(r"\.([a-z0-9][a-z0-9-]*)", s))
                continue
            if tags:
                if s not in TAGS:
                    errors.append(f"{rel}: seletor de tag não previsto {s}")
                continue
            if not SIMPLE.match(s):
                errors.append(f"{rel}: seletor não simples {s}")
            css_classes.update(re.findall(r"\.([a-z0-9][a-z0-9-]*)", s))

import json
for pg in json.load(open(os.path.join(HERE, "pages.json"), encoding="utf-8")):
    for w in pg["estrutura"]:
        html_classes.update(w["classes"])
for c in sorted(html_classes - css_classes):
    errors.append(f"classe usada no HTML sem regra no CSS: {c}")
for c in sorted(css_classes - html_classes - JS_CLASSES):
    errors.append(f"regra sem uso no HTML: .{c}")

for w in warnings:
    print("aviso:", w)
for e in errors:
    print("ERRO:", e)
print(f"{len(html_classes)} classes no HTML, {len(css_classes)} no CSS, {len(errors)} erros, {len(warnings)} avisos")
sys.exit(1 if errors else 0)
