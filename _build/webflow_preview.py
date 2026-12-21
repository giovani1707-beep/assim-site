"""Monta, a partir de webflow/, uma página de teste por página do site (em _wfprev/), com o CSS e o
HTML exatamente como vão para o Webflow, para comparar com o site atual. Uso: python3 _build/webflow_preview.py"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, ".."))
WF = os.path.join(SITE, "webflow")
OUT = os.path.join(SITE, "_wfprev")


def rd(p):
    return open(os.path.join(WF, p), encoding="utf-8").read()


def build(pg):
    secs = pg["secoes"]
    kids = {}
    for s in secs:
        kids.setdefault(s["pai"], []).append(s)

    def html_of(s):
        h = rd(s["arquivo"]).strip()
        inner = "".join(html_of(c) for c in kids.get(s["id"], []))
        if inner:
            i = h.rfind("</")
            h = h[:i] + inner + h[i:]
        return h
    body = "".join(html_of(s) for s in kids.get(None, []))
    chain = pg["estrutura"]
    def open_tag(w):
        attrs = "".join(f' {k}="{v}"' if v != "" else f" {k}" for k, v in w["atributos"].items())
        cls = f' class="{" ".join(w["classes"])}"' if w["classes"] else ""
        return f"<{w['elemento']}{cls}{attrs}>"
    inner = body
    for w in reversed(chain[2:]):
        inner = open_tag(w) + inner + f"</{w['elemento']}>"
    main = open_tag(chain[1]) + inner + "</main>"
    frame = open_tag(chain[0]) + rd("components/header.html") + main + rd("components/footer.html") + f"</{chain[0]['elemento']}>"
    css = ["css/custom-code.css", "css/_tags.css", "css/_shared.css"] + [f"components/{c}.css" for c in ("header", "footer", "whatsapp", "filiacao", "skip-link")] + [s["css"] for s in secs]
    links = "".join(f'<link rel="stylesheet" href="/webflow/{c}">' for c in css if os.path.exists(os.path.join(WF, c)))
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{pg['titulo']}</title>{links}</head><body>" + rd("components/skip-link.html") + frame
            + rd("components/whatsapp.html") + rd("components/filiacao.html") + '<script src="/webflow/site.js" defer></script></body></html>')


os.makedirs(OUT, exist_ok=True)
for pg in json.load(open(os.path.join(WF, "pages.json"), encoding="utf-8")):
    name = pg["pagina_original"]
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(build(pg))
print("ok")
