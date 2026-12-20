#!/usr/bin/env python3
"""Compliance 2020 e 2021 (do site anterior, assimbackup.wixsite.com) e atas.

- Gera compliance-2020.html e compliance-2021.html: o texto das páginas antigas,
  com os itens apontando para os PDFs originais (não extraímos o conteúdo dos PDFs).
  Subpáginas curtas do site antigo (reciprocidade, contratos internacionais,
  voto pessoal dos dirigentes) entram no próprio texto da página.
  O item "Relação de Titulares Falecidos" fica de fora (pedido do cliente).
- Refaz a seção #atas de transparencia.html a partir de ATAS (inclui as atas
  2013-2020 da página antiga de atas e corrige os PDFs de 19/03 e 30/03/2021).
- Aponta as linhas "2021" e "2020" de "Compliance por ano" para as páginas novas.

Fontes salvas em originais/compliance/. Idempotente.
"""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE, page, EXT, ROW_ARROW
from docs_v2 import shell_body
import minc

E = html.escape
SRC = os.path.join(HERE, "originais", "compliance")
FS = "https://bc4f5ff7-de1a-4e2e-b94b-a696c9e5cec7.filesusr.com/ugd/c5ec8a_{}.pdf"
WWW = "https://www.assim.org.br/_files/ugd/c5ec8a_{}.pdf"
WIX = "https://assimbackup.wixsite.com/assim-2016/"


def read(name):
    t = open(os.path.join(SRC, name), encoding="utf-8").read()
    t = t.replace("\u200b", "").replace("\xa0", " ")
    return "\n".join(re.sub(r"[ \t]+", " ", l).strip() for l in t.splitlines())


def links(year):
    out = []
    for l in read(f"{year}.links").splitlines():
        if " -> " in l:
            a, b = l.split(" -> ", 1)
            out.append((a.strip(), b.strip()))
    return out


def href_for(label, year):
    for a, b in links(year):
        if a and label.startswith(a[:60]) and b:
            return b
    return None


def row(label, href, note):
    if href is None:
        return (f'<div class="as-row" aria-disabled="true"><span class="as-row__text"><span class="as-row__label">{E(label)}</span>'
                f'<span class="as-row__note">{E(note)}</span></span></div>')
    ext = href.startswith("http")
    attrs = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<a class="as-row" href="{E(href)}"{attrs}><span class="as-row__text"><span class="as-row__label">{E(label)}</span>'
            f'<span class="as-row__note">{E(note)}</span></span>{EXT if ext else ROW_ARROW}</a>')


def item(label, year):
    """Map an old-site link to where it lives now."""
    h = href_for(label, year)
    if h is None and "Ver Inciso XII" in label:
        h = href_for("Artigo 2o Inciso XII Demonstrações Contábeis", year)
        return row(label, h, "PDF · Demonstrações contábeis")
    if h is None and "§ 1o." in label:
        return row(label, None, "Acesso dado diretamente ao Ministério da Cultura (ver notas)")
    if h is None:
        raise KeyError(label)
    if "filesusr.com" in h:
        return row(label, h, "PDF")
    if h.startswith("https://we.tl/"):
        return row(label, h, "WeTransfer · link temporário do site anterior")
    if h.startswith(WIX):
        p = h[len(WIX):]
        m = {
            "atasassim": ("atas.html", "Atas das assembleias"),
            "estatuto-social-1": ("estatuto-social.html#capitulo-vi", "Capítulo VI do Estatuto social"),
            "diretoria2022a2025publico": ("quem-somos.html#diretoria", "Quem somos · Diretoria"),
            "votodirigente": ("#voto", "Nesta página"),
            "reciprocidade": ("#reciprocidade", "Nesta página"),
            "contratos-internacionais": ("#contratos", "Nesta página"),
            "regulamento-de-arrecadacao": (h, "Site anterior"),
        }
        if p == "direitospoliticos":
            if "Mandato" in label:
                return row(label, "estatuto-social.html#capitulo-vi", "Estatuto social, art. 72")
            return row(label, "estatuto-social.html#capitulo-iii", "Capítulo III do Estatuto social")
        to, note = m[p]
        return row(label, to, note)
    if "satweb" in h:
        return row(label, h, "SATWEB")
    if "ecad.org.br" in h:
        return row(label, h, "ECAD")
    return row(label, h, "Link externo")


def rows(labels, year):
    return '<div class="as-service__list">' + "".join(item(l, year) for l in labels) + "</div>"


def section_lines(year, start, end):
    t = read(f"{year}.txt")
    a = t.index(start) + len(start)
    b = t.index(end, a) if end else len(t)
    return [l.strip() for l in t[a:b].splitlines() if l.strip() and l.strip() != "\u200b"]


def intro(year):
    t = read(f"{year}.txt")
    m = re.search(r"Prezado Associado,\s*\u200b?\s*(.+?)\n", t)
    return m.group(1).strip()


def leis(year):
    L = [row("Lei 9.610/1998", "http://www.planalto.gov.br/ccivil_03/leis/l9610.htm", "Planalto"),
         row("Lei 12.853/2013", "http://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12853.htm", "Planalto"),
         row("Decreto 9.574/2018", "legislacao.html", "Legislação")]
    if year == 2020:
        L.append(row("IN 03, de 07/07/2015", WIX + "instru%C3%A7%C3%A3o-normativa-n%C2%BA-3-de-7-de-julho", "Site anterior"))
    else:
        L.append(row("IN 05/2021", href_for("IN 05/2021", 2021), "PDF"))
    return '<div class="as-service__list">' + "".join(L) + "</div>"


def reciprocidade():
    t = read("reciprocidade.txt").split("---")[0]
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    quote, decl, lead = lines[1], lines[2], lines[3]
    countries = lines[4:]
    return (f'<h2 class="doc__h" id="reciprocidade">Da reciprocidade</h2>'
            f'<blockquote class="doc__quote"><p>{E(quote)}</p></blockquote><p>{E(decl)}</p><p>{E(lead)}</p>'
            f'<details class="doc__more"><summary>Ver os {len(countries)} países</summary>'
            f'<ul class="names" style="margin-top:12px">' + "".join(f"<li>{E(c)}</li>" for c in countries) + "</ul></details>")


def voto():
    t = read("voto-dirigente.txt").split("---")[0]
    lines = [l.strip() for l in t.splitlines() if l.strip() and l.strip() != "\u200b"]
    return (f'<h2 class="doc__h" id="voto">Voto pessoal dos dirigentes na AG do ECAD</h2>'
            f'<h3 class="doc__h3">{E(lines[0])}</h3><p><em>{E(lines[1])}</em></p>'
            + "".join(f"<p>{E(l)}</p>" for l in lines[2:]))


def contratos():
    t = read("contratos-internacionais.txt")
    body, lk = t.split("---")
    lines = [l.strip() for l in body.splitlines() if l.strip() and l.strip() != "\u200b"]
    pairs = list(zip(lines[2::2], lines[3::2]))
    pack = re.search(r"https://we\.tl/\S+", lk).group(0)
    tr = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in pairs)
    return (f'<h2 class="doc__h" id="contratos">Contratos internacionais</h2>'
            f'<p>Sociedades estrangeiras com as quais a ASSIM tinha contrato de representação, conforme o site anterior. '
            f'O pacote com os contratos estava num <a href="{pack}" target="_blank" rel="noopener">link temporário (WeTransfer)</a>.</p>'
            f'<div class="table-wrap"><table class="table"><thead><tr><th>Sociedade</th><th>País</th></tr></thead><tbody>{tr}</tbody></table></div>'), len(pairs)


SKIP = {"Relação de Titulares Falecidos"}  # o cliente pediu para não mencionar titulares falecidos


def build(year):
    if year == 2020:
        pub = section_lines(2020, "(...);", "As informações abaixo")
        art2 = section_lines(2020, "Capítulo I da IN 03/2015, relativas ao ano de 2020.", "* O inciso XIX")
        notas = section_lines(2020, "Artigo 2o Inciso XX § 2o. (Reciprocidade)", "bottom of page")
    else:
        pub = section_lines(2021, "relativas ao ano de 2021.\n", "bottom of page")
        art2, notas = [], []
    pub = [l for l in pub if l not in SKIP and not l.startswith("*II")]
    t = read(f"{year}.txt")
    pub_lead = re.search(r"(As informações abaixo publicadas visam cumprir o Art\. 98-B.+?)\n", t).group(1).strip()
    inciso = re.search(r"(\*II - dar publicidade.+?\(\.\.\.\);)(.*?)\n", t)
    extra = inciso.group(2).replace("\u200b", "").strip()
    toc = [("apresentacao", "Apresentação"), ("publicidade", "Art. 98-B, inciso II")]
    B = [f'<p class="small muted">COMPLIANCE · PORTAL DA TRANSPARÊNCIA ({year}) · Conteúdo publicado no site anterior da ASSIM.</p>',
         '<h2 class="doc__h" id="apresentacao">Apresentação</h2>',
         "<p>Prezado Associado,</p>", f"<p>{E(intro(year))}</p>", leis(year),
         '<h2 class="doc__h" id="publicidade">Publicidade</h2>',
         f"<p>{E(pub_lead)}</p>",
         f'<blockquote class="doc__quote"><p>{E(inciso.group(1))}</p></blockquote>',
         (f"<p>{E(extra[:1].upper() + extra[1:])}</p>" if extra else ""),
         rows(pub, year)]
    if art2:
        lead2 = re.search(r"(As informações abaixo publicadas visam cumprir o Inciso XV.+?)\n", t).group(1).strip()
        B += ['<h2 class="doc__h" id="in-03">IN 03/2015, artigo 2º</h2>', f"<p>{E(lead2)}</p>", rows(art2, year)]
        toc.append(("in-03", "IN 03/2015, artigo 2º"))
        c, n = contratos()
        B.append(c)
        toc.append(("contratos", "Contratos internacionais"))
    B.append(reciprocidade()); toc.append(("reciprocidade", "Da reciprocidade"))
    B.append(voto()); toc.append(("voto", "Voto pessoal dos dirigentes"))
    if notas:
        B.append('<h2 class="doc__h" id="notas">Notas</h2>')
        B += [f'<p class="small">{E(l)}</p>' for l in notas]
        toc.append(("notas", "Notas"))
    lead = {2020: "Informações publicadas em 2020 para cumprir a Lei 9.610/1998 (art. 98-B) e a Instrução Normativa 03/2015, com os documentos originais em PDF.",
            2021: "Informações publicadas em 2021 para cumprir a Lei 9.610/1998 (art. 98-B) e a Instrução Normativa 05/2021, com os documentos originais em PDF."}[year]
    body = shell_body(None, "Transparência · Compliance", f"Compliance {year}", lead, toc, "\n".join(B))
    desc = f"Compliance {year} da ASSIM: informações de transparência exigidas pela Lei 9.610/1998 e pela Instrução Normativa, com os documentos originais."
    open(os.path.join(SITE, f"compliance-{year}.html"), "w", encoding="utf-8").write(minc.pt(page(f"Compliance {year}", desc, None, body)))
    # word check: every word of the old page (minus menu and skipped item) is on the new page
    words = lambda s: re.findall(r"[0-9A-Za-zÀ-ÿº°ª]+", s)
    src = t.split("Compliance - Portal da Transparência")[1].replace("bottom of page", "")
    for s in SKIP:
        src = src.replace(s, "")
    out = html.unescape(re.sub(r"<[^>]+>", " ", body))
    from collections import Counter
    a, b = Counter(words(src)), Counter(words(out))
    miss = {w: n - b[w] for w, n in a.items() if n > b[w]}
    print(f"compliance {year}: {sum(a.values())} palavras; faltando: {miss}")


# ---------------------------------------------------------------- atas
ATAS = {
    2024: [("Ata AGE 08/02/2024", None), ("Ata AGO-C 28/03/2024", None)],
    2023: [("Ata AGE 16/02/2023", WWW.format("ce65a8a4efeb4cfe95bf1933cce3ea08")),
           ("Ata AGO-C 09/03/2023", WWW.format("8da9566c71884e18869845372ba0f33e"))],
    2022: [("AGE 13/01/2022", WWW.format("6378e7bec94b4744abaed06e609a0f7e")),
           ("Ata AGE 17/01/2022", WWW.format("8f802df31e4a4f779389b9318d35ab5d")),
           ("AGO 30/03/2022", WWW.format("2b3d54bd573a4556afb21af7c6c3d32b")),
           ("Eleição 2022–2025", WWW.format("86fd4f671447487c9dc69eebccb8395f"))],
    2021: [("AGE 19/03/2021", FS.format("48d23652ff214dfa89b52097d475a1c4")),
           ("AGO-C 30/03/2021", FS.format("ad7b0711499540ecb151f1cba835846b")),
           ("AGE 11/05/2021", FS.format("68810350a67b4344993a4d16e734dec5")),
           ("AGE 23/10/2021", FS.format("e9f295bd32ea468aaafa05bfb15a22ad"))],
}
# 2013-2020: página antiga de atas (originais/compliance/atas.txt)
OLD = [
    (2020, "AGO-C 30/03/2020", "AGO-C de 30 03 2020"),
    (2019, "Orçamento 07/01/2019", "Orçamento 07 de Janeiro de 2019"),
    (2019, "AGO-C 15/03/2019", "AGO-C 15 DE MARÇO DE 2019"),
    (2019, "AGO-E 01/04/2019", "AGO-E 01 de Abril de 2019"),
    (2019, "Estatuto 17/04/2019", "Estatuto 17 de Abril de 2019"),
    (2018, "AGO-C 02/04/2018", "AGO-C 02 de Abril de 2018"),
    (2018, "Estatuto social 02/05/2018", "Estatuto Social 02 de Maio de 2018"),
    (2017, "AGO-C 13/04/2017", "AGO-C 13 de Abril de 2017"),
    (2017, "AGO-E 14/12/2017", "AGO-E 14 de dezembro de 2017"),
    (2016, "AGO-E 01/03/2016", "AGO-E 01 de Março de 2016"),
    (2016, "AGO-C 29/03/2016", "AGO-C 29 de Março de 2016"),
    (2015, "AGO-C 29/03/2015", "AGO-C 29 de Março de 2015"),
    (2015, "Estatuto 04/09/2015", "Estatuto 04 de Setembro de 2015"),
    (2015, "AGO-E 08/12/2015", "AGO-E 08 de Dezembro de 2015"),
    (2014, "AGO-C 10/02/2014", "AGO-C 10 de Fevereiro de 2014"),
    (2014, "AGO-C 31/03/2014", "AGO-C 31 de Março de 2014"),
    (2014, "AGE 20/10/2014", "AGE 20 de Outubro de 2014"),
    (2013, "Estatuto social 18/06/2013", "Estatuto Social 18 de Junho de 2013"),
]


def atas_section():
    lk = dict(l.split(" -> ", 1) for l in read("atas.txt").split("---")[1].strip().splitlines())
    data = {y: list(v) for y, v in ATAS.items()}
    for y, label, old in OLD:
        data.setdefault(y, []).append((label, lk[old].strip()))
    cards = []
    for y in sorted(data, reverse=True):
        items = data[y]
        n = len(items)
        R = "".join(row(l, h, "PDF") if h else row(l, None, "Arquivo em atualização") for l, h in items)
        cards.append(f'<div class="as-service" data-reveal><div class="as-service__head"><h3 class="as-service__title" style="margin:0">{y}</h3>'
                     f'<p class="as-service__desc" style="margin:0">{n} documento{"s" if n > 1 else ""}</p></div>'
                     f'<div class="as-service__list">{R}</div></div>')
    return '<div class="services">' + "".join(cards) + "</div>"


SIDE = ('<div class="hero__side on-sunken"><span class="as-chip as-chip--eyebrow" style="align-self:flex-start">Atalhos</span>'
        '<div class="as-quick">{links}</div>'
        '<p class="small">Base legal: Lei 9.610/1998, Lei 12.853/2013, Decreto 9.574/2018 e Instrução Normativa do Ministério da Cultura nº 7/2023.</p></div>')


def hero(title, lead, links):
    q = "".join(f'<a href="{h}">{E(t)}</a>' for h, t in links)
    return (f'<section class="wrap hero"><div class="hero__card on-orange-soft"><span class="as-chip as-chip--eyebrow">Transparência</span>'
            f'<div class="stack"><h1 class="h1">{E(title)}</h1><p class="lead">{E(lead)}</p></div></div>' + SIDE.format(links=q) + "</section>")


def atas_page():
    body = (hero("Atas das assembleias",
                 "Assembleias gerais ordinárias (AGO) e extraordinárias (AGE) da ASSIM, com estatutos e orçamentos aprovados. Cada item abre o documento original em PDF.",
                 [("compliance.html", "Compliance"), ("transparencia.html", "Transparência"), ("estatuto-social.html", "Estatuto social")])
            + '\n<section class="section"><div class="wrap stack-6">' + atas_section() + "</div></section>")
    desc = "Atas das assembleias gerais da ASSIM (AGO e AGE), ano a ano, com os documentos originais."
    open(os.path.join(SITE, "atas.html"), "w", encoding="utf-8").write(page("Atas das assembleias", desc, "atas.html", body))


def compliance_page(s):
    """compliance.html: 'Compliance por ano' + 'O que a lei pede', copied from transparencia.html."""
    i = s.index('<div id="compliance"')
    j = s.index("</div></div></div>", i) + len("</div></div></div>")
    card = s[i:j].replace('<div id="compliance" style="scroll-margin-top:96px">', "<div>")
    k = s.index("<!-- compliance-v2 -->")
    k = s.rindex('<section class="section">', 0, k)
    m = s.index("</section>", k) + len("</section>")
    obr = s[k:m].replace("<!-- compliance-v2 -->", "")
    obr = re.sub(r'href="#(?!atas)([\w-]+)"', r'href="transparencia.html#\1"', obr)
    body = (hero("Compliance",
                 "As informações que a Lei 12.853/2013 e as normas do Ministério da Cultura pedem que a ASSIM publique, ano a ano.",
                 [("atas.html", "Atas"), ("transparencia.html", "Transparência"), ("legislacao.html", "Legislação")])
            + '\n<section class="section"><div class="wrap services">' + card + "</div></section>\n" + obr)
    desc = "Compliance da ASSIM: as informações exigidas pela Lei 12.853/2013 e pelo Ministério da Cultura, ano a ano."
    open(os.path.join(SITE, "compliance.html"), "w", encoding="utf-8").write(minc.pt(page("Compliance", desc, "compliance.html", body)))


ATAS_LINK = ('<section class="section" id="atas" style="padding-top:0;scroll-margin-top:96px">\n  <div class="wrap stack-6">\n'
             '    <div class="stack" data-reveal><h2 class="h2">Atas das assembleias</h2><p class="body">Assembleias gerais ordinárias (AGO) e extraordinárias (AGE) da ASSIM, de 2013 a 2024.</p></div>\n'
             '    <div data-reveal><a class="as-btn as-btn--dark as-btn--icon-end" href="atas.html">Ver todas as atas' + ROW_ARROW.replace("<svg ", '<svg class="arrow" ') + "</a></div>\n  ")


def transparencia():
    p = os.path.join(SITE, "transparencia.html")
    s = open(p, encoding="utf-8").read()
    i = re.search(r'<section class="section[^"]*" id="atas"', s).start()
    j = s.index("</section>", i)
    s = s[:i] + ATAS_LINK + s[j:]
    s = s.replace('href="#atas"', 'href="atas.html"')
    # compliance rows
    for old_href, new, label in [
        ("https://assimbackup.wixsite.com/assim-2016/c%C3%B3pia-compliance-2021-publico", "compliance-2021.html", "2021"),
        ("https://assimbackup.wixsite.com/assim-2016/2020compliancepublico", "compliance-2020.html", "2020"),
    ]:
        rx = re.compile(r'<a class="as-row" href="(?:' + re.escape(old_href) + "|" + re.escape(new) + r')"[^>]*>.*?</a>', re.S)
        assert rx.search(s), label
        s = rx.sub(lambda m: f'<a class="as-row" href="{new}"><span class="as-row__text"><span class="as-row__label">{label}</span>'
                   f'<span class="as-row__note">Compliance {label}</span></span>{ROW_ARROW}</a>', s, count=1)
    s = minc.pt(s).replace(">Publicadas nesta página<", ">Página de atas<")
    open(p, "w", encoding="utf-8").write(s)
    atas_page()
    compliance_page(s)


CSS_MARK = "/* compliance-antigo */"
CSS = CSS_MARK + """
.doc__quote { margin: 0; padding: var(--space-4); border-radius: var(--radius-md); background: var(--surface-page); font-style: italic; }
.doc__quote p { margin: 0; }
.doc__more summary { cursor: pointer; font-weight: 700; }
div.as-row[aria-disabled] { color: var(--ink-muted); }
.doc a.as-row { text-decoration: none; font-weight: inherit; }
.doc .as-row__label { font-weight: 700; }
/* /compliance-antigo */
"""


def css():
    p = os.path.join(SITE, "assets", "css", "assim.css")
    s = open(p, encoding="utf-8").read()
    if CSS_MARK in s:
        a = s.index(CSS_MARK)
        b = s.index("/* /compliance-antigo */", a) + len("/* /compliance-antigo */\n")
        s = s[:a] + CSS + s[b:]
    else:
        s = s.rstrip("\n") + "\n\n" + CSS
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    build(2020)
    build(2021)
    transparencia()
    css()
    print("ok")
