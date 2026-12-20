"""Home, "Quem está com a ASSIM": the artists the client chose, in the order below (HOME).

Reads data/associados.tsv and shows the rows named in HOME, in that order, with the same photo, crop and links as the Associados page.
Photos are not embedded in the bundle: they load from assets/img/associados/ (../ on /en pages).
The old embedded photos (r24 to r29) are removed from the bundle. Idempotent.
Run associados_v2.py first (it writes the photos), then this, then i18n_build.py.
"""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE
from bundle_io import unpack, pack
from associados_v2 import slug

OLD_IDS = ["r24", "r25", "r26", "r27", "r28", "r29"]
# Chosen by the client on 2026-12-20, in this order.
HOME = ["Joelma", "Claudio Infante", "Juno Moraes", "Kelpo Gils", "Samyra Show", "Thalma de Freitas", "Marcus Viana"]


def main():
    by_name = {r["nome"]: r for r in csv.DictReader(open(os.path.join(HERE, "data", "associados.tsv"), encoding="utf-8"), delimiter="\t")}
    rows = [by_name[n] for n in HOME]
    items = ",\n".join(
        "        [%s, %s, %s, %s, %s]" % tuple(json.dumps(x, ensure_ascii=False) for x in
                                         (r["nome"], slug(r["nome"]), r["posicao"], r["spotify"].strip(), r["instagram"].strip()))
        for r in rows)
    new = ("artistas: [\n" + items + ",\n      ].map(([n, s, pos, sp, ig]) => { const img = (/\\/en\\//.test(location.pathname) ? '../' : '') + 'assets/img/associados/' + s + '.jpg'; "
           "return { n, r: '', img, sp: sp || 'https://open.spotify.com/search/' + encodeURIComponent(n), ig: ig || 'https://www.instagram.com/explore/search/keyword/?q=' + encodeURIComponent(n), "
           "bg: { position: 'absolute', inset: 0, background: `url('${img}') ${pos} / cover no-repeat`, transform: 'scale(var(--z))', transformOrigin: 'center', transition: 'transform 0.5s cubic-bezier(0.22, 1, 0.36, 1)' } }; }),\n      faqs:")

    p = os.path.join(SITE, "index.html")
    s, d = unpack(p)
    t = d["template"]
    a = t.index("artistas: [")
    b = t.index("faqs:", a) + len("faqs:")
    t = t[:a] + new + t[b:]
    d["template"] = t

    gone = {e["uuid"] for e in d["ext_resources"] if e["id"] in OLD_IDS}
    d["ext_resources"] = [e for e in d["ext_resources"] if e["id"] not in OLD_IDS]
    for u in gone:
        if u not in t:
            d["manifest"].pop(u, None)
    print(len(rows), "artistas na Home:", ", ".join(r["nome"] for r in rows), "| index.html", pack(s, d, p), "bytes")


if __name__ == "__main__":
    main()
