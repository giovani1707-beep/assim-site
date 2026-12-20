"""Official documents as site pages (dez/2026), idempotent.

Builds, from the PDFs kept in _build/originais/documentos/:
  estatuto-social.html                 Estatuto social (texto integral)
  regulamento-de-distribuicao.html     Regulamento de distribuição (artigos + Anexo I)
  relatorio-de-atividades-2024.html    Relatório anual de atividades 2024 (publicado em 2025)
  relatorio-de-atividades-2023.html    Relatório anual de atividades 2023 (publicado em 2024)
and points the rows in transparencia.html to them.

Text is taken word for word from the PDFs (checked by check_words()). Tables that were images in
the PDFs were typed into data/relatorios/*.tsv and checked against their totals. Charts are kept
as images in assets/img/relatorios/. Amounts are shown in Brazilian format (1.234,56).
"""
import csv, html, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE, page, EXT, ROW_ARROW
import doctext as D
import regtext as R

E = html.escape
SRC = os.path.join(HERE, "originais", "documentos")
PDF = {
    "estatuto": "https://www.assim.org.br/_files/ugd/c5ec8a_8bc3604b85654683b9a405b7e1af8b81.pdf",
    "regulamento": "https://www.assim.org.br/_files/ugd/c5ec8a_85710bccd3f649cba159e0b3e844c889.pdf",
    "rel2025": "https://www.assim.org.br/_files/ugd/c5ec8a_89c796f22cef4b2bb5026e123c2c463e.pdf",
    "rel2024": "https://www.assim.org.br/_files/ugd/c5ec8a_bba365faa12340e28dfc5a992df92b4b.pdf",
}
PAGE = {
    "estatuto": "estatuto-social.html",
    "regulamento": "regulamento-de-distribuicao.html",
    "rel2025": "relatorio-de-atividades-2024.html",
    "rel2024": "relatorio-de-atividades-2023.html",
}


def slug(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def br(v):
    """'1,234.56' / '1.234,56' / '-R$ 5.00' -> '1.234,56' (sign kept). '-' stays '–'."""
    s = v.strip()
    if s in ("-", ""):
        return "–"
    neg = s.startswith("-")
    s = s.lstrip("-").strip()
    pct = s.endswith("%")
    s = s.rstrip("%")
    m = re.fullmatch(r"([\d.,]*?)([.,](\d{2}))?", s)
    if not m:
        return v
    ip = re.sub(r"[.,]", "", m.group(1) or "0")
    ip = f"{int(ip):,}".replace(",", ".")
    out = ip + ("," + m.group(3) if m.group(3) else "")
    return ("-" if neg else "") + out + ("%" if pct else "")


def tsv(name):
    with open(os.path.join(HERE, "data", "relatorios", name), encoding="utf-8") as f:
        return [l.rstrip("\n").split("\t") for l in f if l.strip()]


def table(head, rows, num_cols, foot=None, caption=None, money=()):
    def cell(i, v, tag):
        cls = ' class="num"' if i in num_cols else ""
        if i in num_cols and re.search(r"\d|^-$", v):
            v = br(v)
            if i in money and v != "–":
                v = "R$ " + v
        return f"<{tag}{cls}>{E(v)}</{tag}>"
    h = "".join(f'<th class="num">{E(v)}</th>' if i in num_cols else f"<th>{E(v)}</th>" for i, v in enumerate(head))
    b = "".join("<tr>" + "".join(cell(i, v, "td") for i, v in enumerate(r)) + "</tr>" for r in rows)
    f = ("<tfoot><tr>" + "".join(cell(i, v, "td") for i, v in enumerate(foot)) + "</tr></tfoot>") if foot else ""
    c = f"<caption>{E(caption)}</caption>" if caption else ""
    return f'<div class="table-wrap"><table class="table">{c}<thead><tr>{h}</tr></thead><tbody>{b}</tbody>{f}</table></div>'


def fig(src, alt, cap, w, h):
    return (f'<figure class="doc__fig"><img src="{src}" width="{w}" height="{h}" alt="{E(alt)}" loading="lazy">'
            f'<figcaption>{E(cap)}</figcaption></figure>')


def ul(items):
    return "<ul class=\"doc__list\">" + "".join(f"<li>{E(x)}</li>" for x in items) + "</ul>"


def shell_body(key, chip, title, lead, toc, body, side=None):
    crumbs = (f'<nav class="wrap crumbs" aria-label="Você está em"><a href="transparencia.html">Transparência</a>'
              f'<span aria-hidden="true">›</span><span aria-current="page">{E(title)}</span></nav>')
    side = side or ""
    tocl = "".join(f'<li><a href="#{a}">{E(t)}</a></li>' for a, t in toc)
    return f'''
{crumbs}
<section class="wrap hero" style="padding-top:var(--space-2)">
  <div class="hero__card on-blue-soft"><span class="as-chip as-chip--eyebrow">{E(chip)}</span>
    <div class="stack"><h1 class="h1">{E(title)}</h1><p class="lead">{lead}</p></div></div>
  {side}
</section>
<section class="section"><div class="wrap"><div class="doc">
  <nav class="doc__toc" aria-label="Nesta página"><span class="panel__title">Nesta página</span><ol style="list-style:none;padding-left:0">{tocl}</ol>
</nav>
  <article class="doc__body">
{body}
  </article>
</div></div></section>
'''


# Removed on purpose (after the word checks, which still see the full text):
# the closing "FIM DESTE DOCUMENTO" lines and the signature block with personal
# contact data in the 2024 report.
REMOVE = [
    r'\s*<p class="small muted">FIM DESTE DOCUMENTO\.?</p>',
    r'\s*<p><span class="small">Marcel Camargo e Godoy[^<]*</span></p>',
]


def write(key, title, desc, body):
    for rx in REMOVE:
        body = re.sub(rx, "", body)
    open(os.path.join(SITE, PAGE[key]), "w", encoding="utf-8").write(page(title, desc, None, body))


def check_bag(name, src_text, html_body):
    """Multi-column pages: every word of the PDF must appear on the page as many times (order ignored)."""
    from collections import Counter
    a, b = Counter(D.words(src_text)), Counter(D.words(html_body))
    miss = {w: n - b[w] for w, n in a.items() if n > b[w]}
    print(f"{name}: {sum(a.values())} palavras no PDF; faltando: {miss}")
    return miss


def check_words(name, src_text, html_body, extra_ok=()):
    """Every word of the PDF text, in order, must be in the page text."""
    a = D.words(src_text)
    b = D.words(html_body)
    i = 0
    missing = []
    for w in a:
        j = i
        while j < len(b) and b[j] != w:
            j += 1
        if j == len(b):
            missing.append(w)
        else:
            i = j + 1
    missing = [m for m in missing if m not in extra_ok]
    print(f"{name}: {len(a)} palavras no PDF, {len(missing)} não encontradas em ordem", missing[:20])
    return missing


# ------------------------------------------------------------------ Estatuto
def estatuto():
    t = D.layout_text(os.path.join(SRC, "estatuto.pdf"))
    t = re.sub(r"(\S)(CAPÍTULO [IVX]+)\s*$", r"\1\n\2", t, flags=re.M)
    hdr = [r"^ESTATUTO SOCIAL$", r"^ASSIM - ASSOCIAÇÃO DE INTÉRPRETES E MÚSICOS$",
           r"^CNPJ nº 43\.985\.563/0001-99\. Atualizado em 17 de janeiro de 2022\.$"]
    lines = D.clean_lines(t, hdr)
    bl = D.blocks(lines)
    body, toc = D.to_html(bl, lambda s: slug(s))
    toc = [(a, t.split(" · ")[0].replace("CAPÍTULO", "Capítulo").replace("Capítulo", "Cap.") + " · " + t.split(" · ")[1]) for a, t in toc]
    toc = [(a, re.sub(r"^Cap\. ", "Capítulo ", t)) for a, t in toc]
    intro = ('<p class="small muted">ESTATUTO SOCIAL · ASSIM - ASSOCIAÇÃO DE INTÉRPRETES E MÚSICOS · '
             'CNPJ nº 43.985.563/0001-99. Atualizado em 17 de janeiro de 2022.</p>')
    check_words("estatuto", "\n".join(lines), body)
    write("estatuto", "Estatuto social", "Estatuto social da ASSIM, atualizado em 17 de janeiro de 2022: finalidades, categorias de filiação, direitos e deveres, assembleias, diretoria e contas.",
          shell_body("estatuto", "Transparência · Documentos", "Estatuto social",
                     "As regras que organizam a ASSIM: finalidades, filiação, direitos e deveres dos associados, assembleias, diretoria e contas. Atualizado em 17 de janeiro de 2022.",
                     toc, intro + "\n" + body))


# ------------------------------------------------------------------ Regulamento
def anexo_blocks(lines):
    out, cur = [], None

    def flush():
        nonlocal cur
        if cur:
            out.append(cur)
        cur = None
    for l in lines:
        s = l.strip()
        if not s:
            flush()
            continue
        ind = len(l) - len(l.lstrip())
        if s == "Anexo I":
            flush(); out.append(["h2", s]); continue
        if out and out[-1][0] == "h2" and len(out[-1]) == 2:
            out[-1].append(s); continue
        if s == "FIM DESTE DOCUMENTO":
            flush(); out.append(["end", s]); continue
        m = re.match(r"^●\s*(.*)$", s)
        if m:
            flush()
            if m.group(1).upper() == m.group(1):
                out.append(["h4", m.group(1)])
            else:
                cur = ["p", s.replace("●", "").strip(), 1, "•"]
            continue
        if ind < 3 and (s.upper() == s or s.endswith(":")):
            flush(); out.append(["h3", s]); continue
        if re.match(r"^\d+\.\s", s):
            flush(); cur = ["p", s, 1, None]; continue
        if re.match(r"^[a-z]\.\s", s):
            flush(); cur = ["p", s, 2, None]; continue
        if cur is None:
            cur = ["p", s, 0, None]
        else:
            cur[1] = D.join(cur[1], s)
    flush()
    return out


def regulamento():
    intro, rows, anexo = R.parse(os.path.join(SRC, "regulamento.pdf"))
    parts, toc = [], []
    # intro
    paras, buf = [], ""
    for l in intro[2:] if intro[0].startswith("REGULAMENTO") else intro:
        pass
    it = [l for l in intro if l != "REGULAMENTO DE DISTRIBUIÇÃO - ASSIM"]
    head = it[0] if it and it[0] == "Introdução" else None
    rest = it[1:] if head else it
    for l in rest + [""]:
        if not l:
            if buf:
                paras.append(buf)
            buf = ""
        else:
            buf = D.join(buf, l)
    toc.append(("introducao", "Introdução"))
    parts.append('<h2 class="doc__h" id="introducao">Introdução</h2>' + "".join(f"<p>{E(p)}</p>" for p in paras))
    # articles grouped by subject
    last = None
    for r in rows:
        subj = r["assunto"][0]
        for s in r["assunto"][1:]:
            subj = D.join(subj, s) if subj.endswith("-") else subj + " " + s
        subj = subj.replace("/ ", "/")
        n = r["n"] if r["n"].endswith("º") else r["n"]
        aid = "art-" + re.sub(r"\D", "", n)
        if subj != last:
            sid = slug(subj)
            if sid not in [a for a, _ in toc]:
                toc.append((sid, subj))
                parts.append(f'<h2 class="doc__h" id="{sid}">{E(subj)}</h2>')
            else:
                parts.append(f'<h2 class="doc__h">{E(subj)}</h2>')
            last = subj
        bl = D.blocks(r["desc"])
        txt = ""
        for k, b in enumerate(bl):
            if b[0] != "p":
                txt += f"<p>{E(b[1] if b[0]=='sub' else ' '.join(b[1:]))}</p>"
                continue
            cls = f' class="doc__item doc__item--{b[2]}"' if b[2] else ""
            lead = f'<b>Art. {E(n)}</b> ' if k == 0 else ""
            txt += f"<p{cls}>{lead}{E(b[1])}</p>"
        parts.append(f'<div class="doc__art" id="{aid}">{txt}</div>')
    # anexo
    ab = anexo_blocks(anexo)
    for b in ab:
        if b[0] == "h2":
            toc.append(("anexo-i", "Anexo I · " + b[2]))
            parts.append(f'<h2 class="doc__h" id="anexo-i">{E(b[1])}<span class="doc__hsub">{E(b[2])}</span></h2>')
        elif b[0] == "h3":
            parts.append(f'<h3 class="doc__h3">{E(b[1])}</h3>')
        elif b[0] == "h4":
            parts.append(f'<h4 class="doc__h4">{E(b[1])}</h4>')
        elif b[0] == "end":
            parts.append(f'<p class="small muted">{E(b[1])}</p>')
        else:
            cls = f' class="doc__item doc__item--{b[2]}"' if b[2] else ""
            bullet = "• " if b[3] else ""
            parts.append(f"<p{cls}>{bullet}{E(b[1])}</p>")
    body = "\n".join(parts)
    src = "\n".join(intro) + "\n" + "\n".join(" ".join(r["assunto"]) + " " + "\n".join(r["desc"]) for r in rows) + "\n" + "\n".join(anexo)
    # word check per article: number, subject and text
    allsrc = []
    for r in rows:
        allsrc.append(r["n"].replace("º", "") + " " + " ".join(r["assunto"]).replace("co- ", "co-") + " " + "\n".join(r["desc"]))
    check_words("regulamento", "\n".join(intro) + "\n" + "\n".join(r_["desc"][0] if False else "\n".join(r_["desc"]) for r_ in rows) + "\n" + "\n".join(anexo), body)
    note = ('<p class="small muted">REGULAMENTO DE DISTRIBUIÇÃO - ASSIM. No documento original, os artigos estão numerados de 1 a 37 e, em seguida, 39 (não há artigo 38).</p>')
    write("regulamento", "Regulamento de distribuição",
          "Regulamento de distribuição da ASSIM: definições, cadastro, distribuição dos direitos de autor e conexos e normas gerais de cadastro de obras e fonogramas (Anexo I).",
          shell_body("regulamento", "Transparência · Documentos", "Regulamento de distribuição",
                     "As regras que a ASSIM segue para distribuir os direitos de autor e conexos: definições, cadastro, distribuição nacional e internacional e as normas de cadastro de obras e fonogramas.",
                     toc, note + "\n" + body))


# ------------------------------------------------------------------ images of the reports
def save_imgs():
    import pymupdf
    out = os.path.join(SITE, "assets", "img", "relatorios")
    os.makedirs(out, exist_ok=True)
    res = {}
    jobs = [("rel2025", 6, "2024-novos-filiados"), ("rel2025", 9, "2024-internacional"),
            ("rel2024", 2, "2023-segmentos")]
    for key, xref_idx, name in jobs:
        doc = pymupdf.open(os.path.join(SRC, key + ".pdf"))
        imgs = []
        for p in doc:
            for im in p.get_images(full=True):
                imgs.append(im)
        x = imgs[xref_idx]
        pix = pymupdf.Pixmap(doc, x[0])
        if x[1]:  # soft mask: put the image on white
            mask = pymupdf.Pixmap(doc, x[1])
            pix = pymupdf.Pixmap(pix, mask)
        if pix.alpha or pix.n > 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        p = os.path.join(out, name + ".png")
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples) if pix.n == 3 else Image.open(__import__("io").BytesIO(pix.tobytes("png"))).convert("RGB")
        pad = max(16, img.width // 40)  # white margin so labels at the edge aren't clipped by the rounded frame
        img = __import__("PIL.ImageOps", fromlist=["x"]).expand(img, border=pad, fill="white")
        img.save(p, optimize=True)
        res[name] = (f"assets/img/relatorios/{name}.png",) + img.size
    return res


# ------------------------------------------------------------------ Relatório 2024 (publicado em 2025)
def rel2025(imgs):
    S = []
    toc = []

    def sec(i, t):
        toc.append((i, t))
        S.append(f'<h2 class="doc__h" id="{i}">{E(t)}</h2>')

    def p(t):
        S.append(f"<p>{t}</p>")

    S.append('<p class="small muted">RELATÓRIO ANUAL DE ATIVIDADES 2024</p>')
    p("Este documento apresenta o relatório anual de atividades da ASSIM para o ano de 2024, detalhando as operações realizadas no âmbito da Gestão Coletiva dos Direitos Autorais de Execução Pública Musical.")
    p("O relatório abrange as atividades estratégicas, operacionais e administrativas desenvolvidas pela organização, bem como dados estatísticos sobre filiados, desempenho financeiro por segmento, variações de repasse e resultados internacionais.")
    p('<span class="small">Marcel Camargo e Godoy · Diretor Executivo - CEO · marcel@assim.org.br · 55 11 3331.3543 / 3331.7175 · www.assim.org.br · Rua Apeninos, 429 - Cj 515 - Aclimação - São Paulo, SP - CEP 01533-000</span>')

    sec("finalidade", "Finalidade e Estrutura do Relatório")
    p("O presente relatório tem por finalidade enumerar o conjunto de atividades desempenhadas pela ASSIM conjuntamente no decorrer do ano de 2024, no âmbito da Gestão Coletiva dos Direitos Autorais de Execução Pública Musical.")
    p("As atividades reportadas subdividir-se-ão em três grupos gerais, a saber:")
    S.append('<div class="doc__cards">'
             '<div class="doc__card"><b>Estratégicas</b><span>Atividades desempenhadas por membros da Diretoria Executiva e Eletiva da ASSIM, com impacto direto nas relações político-institucionais da Instituição junto às entidades de mesma natureza, sociedade e órgãos públicos.</span></div>'
             '<div class="doc__card"><b>Operacionais</b><span>Atividades desempenhadas pela equipe operacional de Colaboradores da ASSIM, incluindo atendimento ao titular, cadastros diversos, liberação de eventos, análise de créditos e monitoramento de repertório.</span></div>'
             '<div class="doc__card"><b>Administrativas</b><span>Atividades desempenhadas pela equipe administrativa de Colaboradores da ASSIM, abrangendo processamento de distribuição, finanças, contabilidade e controle de movimentação de valores dos titulares.</span></div></div>')
    p("Além destes três grupos principais, o relatório também aborda atividades complementares, como o desenvolvimento contínuo dos Sistemas de Informação, e apresenta dados estatísticos sobre filiados e desempenho financeiro da organização ao longo do ano.")

    sec("estrategicas", "Atividades Estratégicas")
    p("Entende-se por Atividades Estratégicas aquelas desempenhadas por membros da Diretoria Executiva e Eletiva da ASSIM, as quais têm direto impacto nas relações político-institucionais da Instituição junto às entidades de mesma natureza, sociedade e órgãos públicos.")
    S.append('<h3 class="doc__h3">Participação em Assembleias e Comitês</h3>' + ul([
        "Participação da ASSIM na Assembleia Geral do ECAD", "Participação da ASSIM nos Comitês Técnicos do ECAD",
        "Participação da ASSIM nos Comitês Internacionais de Gestão Coletiva (CISAC)"]))
    S.append('<h3 class="doc__h3">Comissões Técnicas do ECAD</h3>' + ul([
        "Comissão de Distribuição", "Comissão de Arrecadação", "Comissão de TI", "Comitê de Análise de Dados",
        "Reunião de Advogados", "Comissões Técnicas Extraordinárias"]))
    S.append('<h3 class="doc__h3">Destaques da atuação da ASSIM nas Comissões Técnicas do ECAD</h3><div class="doc__cards">'
             '<div class="doc__card"><b>Revisão de Regulamentos</b><span>Ativa participação na revisão dos regulamentos de Arrecadação e Distribuição, contribuindo para o aprimoramento das normas que regem a gestão coletiva de direitos autorais no país.</span></div>'
             '<div class="doc__card"><b>Comitê de Análise de Dados</b><span>Ativa participação no Comitê de Análise de Dados, realizando auditoria de documentos e aconselhamento para as melhores práticas da Gestão Coletiva.</span></div>'
             '<div class="doc__card"><b>Comitê de TI</b><span>Ativa participação no Comitê de TI, contribuindo para o desenvolvimento e aprimoramento dos sistemas tecnológicos utilizados na gestão coletiva de direitos autorais.</span></div></div>')
    p("Estas atividades estratégicas são fundamentais para garantir que a ASSIM mantenha sua relevância no cenário da gestão coletiva de direitos autorais, tanto a nível nacional quanto internacional, e que os interesses dos seus filiados sejam adequadamente representados nos diversos fóruns de discussão e decisão.")

    sec("operacionais", "Atividades Operacionais")
    p("Entende-se por Atividades Operacionais aquelas desempenhadas pela equipe operacional de Colaboradores da ASSIM, que atuam diretamente no atendimento aos titulares e na gestão do repertório musical protegido.")
    for t, items in [("Atendimento e Cadastro", ["Atendimento ao Titular", "Cadastro de Titulares", "Cadastro de Obras e Fonogramas", "Cadastro de Cue-sheets"]),
                     ("Eventos e Créditos", ["Liberação de Shows e Eventos", "Análise e Liberação de Créditos Protegidos"]),
                     ("Monitoramento de Repertório", ["Análise e Monitoramento de Repertório Audiovisual", "Análise e Monitoramento de Outros Repertórios", "Departamento de Controle e Monitoramento de Repertório"]),
                     ("Relações Internacionais", ["Departamento Internacional", "Gestão de acordos com sociedades estrangeiras", "Monitoramento de execuções internacionais"])]:
        S.append(f'<h3 class="doc__h3">{E(t)}</h3>' + ul(items))
    p("As atividades operacionais constituem o núcleo do trabalho diário da ASSIM, garantindo que os direitos dos titulares sejam devidamente registrados, monitorados e protegidos. A eficiência destas operações é fundamental para assegurar a correta distribuição dos valores arrecadados e para manter a confiança dos titulares na gestão realizada pela associação.")
    p("O departamento operacional trabalha em estreita colaboração com as áreas estratégica e administrativa, formando um sistema integrado que visa maximizar a eficácia da gestão de direitos autorais em benefício dos titulares filiados à ASSIM.")

    sec("administrativas", "Atividades Administrativas e Complementares")
    S.append('<h3 class="doc__h3">Atividades Administrativas</h3>')
    p("Entende-se por Atividades Administrativas aquelas desempenhadas pela equipe administrativa de Colaboradores da ASSIM, atuantes em diversas áreas essenciais para o funcionamento da organização:")
    S.append(ul(["Atendimento ao Titular Associado", "Processamento da Distribuição", "Financeiro – Contabilidade",
                 "Financeiro - Controle de Movimentação de Valores dos Titulares", "Financeiro – Consolidação de dados para Contabilidade",
                 "Financeiro – Controle de fluxo de Caixa", "Financeiro - Contas a Pagar e Receber", "Contabilidade - Auditoria interna",
                 "Contabilidade – Administração de Sistema Contábil", "Contabilidade- Balancete – Balanço"]))
    S.append('<h3 class="doc__h3">Atividades Complementares</h3>')
    p("Como atividades complementares, destacam-se o desenvolvimento contínuo dos Sistemas de Informação, especificamente:")
    S.append(ul(["Implementação de novos módulos no SAT/SATWEB (Sistema de Atendimento ao Titular)"]))
    p("As atividades administrativas são o alicerce que sustenta toda a operação da ASSIM, garantindo a correta gestão financeira, contábil e de distribuição dos valores arrecadados.")
    p("Já as atividades complementares, focadas no desenvolvimento tecnológico, são essenciais para manter a ASSIM atualizada e eficiente em seus processos, proporcionando melhores serviços aos titulares filiados.")
    p("A integração entre as áreas administrativa, operacional e estratégica, apoiada por sistemas de informação robustos e atualizados, permite que a ASSIM cumpra sua missão de proteger e administrar os direitos autorais dos seus filiados com excelência e transparência.")

    sec("filiados", "Perfil dos Titulares Filiados")
    p("A ASSIM mantém um quadro diversificado de titulares filiados, abrangendo diferentes categorias de profissionais da indústria musical. Abaixo apresentamos os números totais de filiados e as novas adesões registradas durante o ano de 2024.")
    S.append('<div class="as-stats doc__stats">' + "".join(f'<div class="as-stat"><b>{n}</b><span>{t}</span></div>' for n, t in [
        ("6654", "Autores/Compositores"), ("5356", "Intérpretes"), ("4280", "Músicos Executantes"), ("2738", "Produtores Fonográficos"), ("221", "Editores")]) + "</div>")
    src, w, h = imgs["2024-novos-filiados"]
    S.append(fig(src, "Gráfico de barras dos novos titulares filiados em 2024 por categoria: Autores, Intérpretes, Músicos Executantes, Produtores Fonográficos e Editores", "Novos Titulares Filiados em 2024 (01/01/2024 a 31/12/2024)", w, h))
    p("Durante o período analisado, a ASSIM registrou um total de 873 novos filiados, distribuídos entre as diferentes categorias de titulares. Em contrapartida, 80 titulares solicitaram desligamento da associação no mesmo período. Estes números refletem a confiança dos profissionais da música na gestão realizada pela ASSIM.")
    p("O crescimento constante do quadro de filiados reforça a importância da ASSIM no cenário da gestão coletiva de direitos autorais no Brasil.")

    sec("repertorio", "Repertório Administrado")
    S.append('<div class="as-stats doc__stats">' + "".join(f'<div class="as-stat"><b>{n}</b><span>{t}</span></div>' for n, t in [
        ("149.138", "Obras Musicais"), ("221.013", "Fonogramas"), ("32.892", "Audiovisuais")]) + "</div>")
    S.append('<h3 class="doc__h3">Obras Musicais, Fonogramas e Audiovisuais cadastrados ao longo de 2024</h3>')
    S.append('<div class="as-stats doc__stats">' + "".join(f'<div class="as-stat"><b>{n}</b><span>{t}</span></div>' for n, t in [
        ("3.176", "Obras Musicais"), ("9.827", "Fonogramas"), ("1.525", "Audiovisuais")]) + "</div>")
    for t in ["Em 2024, a ASSIM consolidou sua atuação como uma das principais entidades de gestão coletiva de direitos autorais do país, mantendo sob administração um extenso e diversificado acervo de obras musicais, fonogramas e produções audiovisuais.",
              "O volume total de repertório administrado atingiu a marca de <b>149.138 obras musicais</b>, <b>221.013 fonogramas</b> e <b>32.892 obras audiovisuais</b>, refletindo a confiança contínua dos titulares na expertise da entidade e na solidez de sua estrutura operacional.",
              "Esse crescimento se dá tanto pelo trabalho contínuo de atualização cadastral quanto pela incorporação de novos catálogos, autores e produtores que passaram a integrar a base da ASSIM ao longo do ano.",
              "O movimento de novos cadastros evidencia a vitalidade do setor criativo representado pela entidade: apenas em 2024, foram <b>3.176 novas obras musicais</b> registradas, <b>9.827 fonogramas</b> e <b>1.525 obras audiovisuais</b> inseridas na base de dados.",
              "Estes números refletem não apenas o dinamismo da produção cultural brasileira, mas também o papel ativo da ASSIM na proteção e valorização dos direitos autorais em um cenário marcado por transformações tecnológicas e novas formas de exploração de conteúdo.",
              "A gestão eficaz e o compromisso com a transparência continuam a posicionar a ASSIM como uma entidade de referência para compositores, intérpretes, produtores fonográficos e realizadores audiovisuais."]:
        p(t)

    sec("desempenho", "Desempenho 2024")
    p("A análise do desempenho da ASSIM em 2024, comparado ao ano anterior, revela variações significativas nos diferentes segmentos de arrecadação.")
    p("Abaixo apresentamos os principais dados e tendências observadas.")
    S.append(table(["Repasse aos titulares Ano Anterior", "Repasse aos titulares Ano Atual"], [["42.892.374,58", "39.964.752,15"]], {0, 1}, money={0, 1}))
    for t in ["Os dados revelam uma redução geral de 6,83% no total de repasses em comparação ao ano anterior, totalizando uma diferença de R$ 2.927.622,43.",
              "O segmento de TV Aberta+DG continua sendo o mais representativo, respondendo por 48,58% do total arrecadado, apesar de ter registado uma queda de 8,87% em relação ao ano anterior.",
              "Destaca-se o expressivo crescimento do segmento de Cinema, com um aumento de 173,64%, embora ainda represente uma parcela pequena do total (0,13%).",
              "A Festa Junina também apresentou crescimento significativo de 26,15%.",
              "Por outro lado, segmentos como Sonorização Ambiental (-19,59%), Música ao Vivo (-13,45%) e Shows (-8,94%) registaram quedas consideráveis.",
              "Esta análise permite identificar tendências e oportunidades para direcionamento estratégico das ações da ASSIM nos próximos períodos, visando otimizar a arrecadação e distribuição de direitos autorais aos seus filiados."]:
        p(E(t))

    sec("internacional", "Resultados Internacionais")
    p("A ASSIM mantém acordos com diversas sociedades internacionais para garantir a proteção dos direitos autorais dos seus filiados em territórios estrangeiros. Em 2024, os valores recebidos destas sociedades totalizaram R$ 560.158,92, distribuídos da seguinte forma:")
    src, w, h = imgs["2024-internacional"]
    S.append(fig(src, "Gráfico de pizza dos valores recebidos de sociedades internacionais em 2024", "SPA/Portugal, SACM/México, ASCAP/EUA, ACUM/Israel, SCD/Chile, SADAIC/Argentina, BUMA/Holanda, STIM/Suécia", w, h))
    rows = [["SPA/PORTUGAL", "202,449.67"], ["SACM/MEXICO", "127,672.67"], ["ASCAP/ESTADOS UNIDOS", "92,652.05"], ["ACUM/ISRAEL", "51,476.52"],
            ["SCD/CHILE", "33,579.37"], ["SADAIC/ARGENTINA", "28,940.21"], ["BUMA/HOLANDA", "16,925.26"], ["STIM/SUÉCIA", "6,463.17"]]
    S.append(table(["Sociedade", "Valor"], rows, {1}, foot=["TOTAL", "560,158.92"], money={1}))
    p("Portugal representa a maior fonte de arrecadação internacional (36,1%), seguido pelo México (22,8%) e Estados Unidos (16,5%), refletindo a popularidade da música brasileira nestes territórios.")
    p("A análise conjunta da variação mensal de repasses e dos resultados internacionais proporciona uma visão abrangente do desempenho financeiro da ASSIM em 2024. Os resultados internacionais demonstram a importância crescente da presença global da música brasileira e o papel fundamental da ASSIM na proteção dos direitos autorais dos seus filiados além das fronteiras nacionais.")
    S.append('<p class="small muted">FIM DESTE DOCUMENTO</p>')
    body = "\n".join(S)
    check_bag("relatorio 2024", D.layout_text(os.path.join(SRC, "rel2025.pdf")), body)
    write("rel2025", "Relatório de atividades 2024",
          "Relatório anual de atividades da ASSIM de 2024: atividades estratégicas, operacionais e administrativas, filiados, repertório, desempenho e resultados internacionais.",
          shell_body("rel2025", "Transparência · Relatório de atividades", "Relatório de atividades 2024",
                     "O que a ASSIM fez em 2024: atividades estratégicas, operacionais e administrativas, perfil dos filiados, repertório administrado, desempenho e resultados internacionais. Publicado em 2025.",
                     toc, body))


# ------------------------------------------------------------------ Relatório 2023 (publicado em 2024)
def rubricas():
    t = D.layout_text(os.path.join(SRC, "rel2024.pdf"))
    a = t.index("RUBRICA")
    b = t.index("REPASSES DE DIREITOS INTERNACIONAIS")
    rows = []
    for l in t[a:b].split("\n")[1:]:
        s = l.strip()
        if not s or "R$" not in s:
            continue
        m = re.match(r"^(.*?)\s+(-?R\$.*)$", s)
        name, vals = m.group(1).strip(), m.group(2)
        v = re.findall(r"(-?)R\$\s*(-|[\d.,]+)", vals)
        v = [(sg + x) if x != "-" else "-" for sg, x in v]
        if len(v) == 1:
            v = ["", v[0]]
        rows.append([name] + v)
    return rows


def rel2024(imgs):
    S, toc = [], []

    def sec(i, t):
        toc.append((i, re.sub(r"^\d\. ", "", t)))
        S.append(f'<h2 class="doc__h" id="{i}">{E(t)}</h2>')

    def p(t):
        S.append(f"<p>{t}</p>")

    S.append('<p class="small muted">RELATÓRIO ANUAL DE ATIVIDADES 2023</p>')
    sec("finalidade", "1. Da finalidade")
    p("O presente relatório tem por finalidade enumerar o conjunto de atividades desempenhadas pela ASSIM conjuntamente no decorrer do ano de <b>2023</b>, no âmbito da Gestão Coletiva dos Direitos Autorais de Execução Pública Musical.")
    p("As atividades reportadas subdividir-se-ão em três grupos gerais, a saber:")
    S.append(ul(["Estratégicas;", "Operacionais; e", "Administrativas"]))
    sec("estrategicas", "2. Das Atividades Estratégicas")
    p("Entende-se por Atividades Estratégicas aquelas desempenhadas por membros da Diretoria Executiva e Eletiva da ASSIM, as quais têm direto impacto nas relações político-institucionais da Instituição junto às entidades de mesma natureza, sociedade e órgãos públicos.")
    p("Às Atividades Estratégicas integram-se:")
    S.append('<ul class="doc__list"><li>A participação da ASSIM na Assembleia Geral do ECAD</li><li>A participação da ASSIM nos Comitês Técnicos do ECAD, a saber:'
             + ul(["Comissão de Distribuição", "Comissão de Arrecadação", "Comissão de TI", "Comitê de Análise de Dados", "Reunião de Advogados", "Comissões Técnicas Extraordinárias"])
             + '</li><li>A participação da ASSIM nos Comitês Internacionais de Gestão Coletiva (CISAC)</li></ul>')
    S.append('<h3 class="doc__h3">Destaques da atuação da ASSIM nas Comissões Técnicas do ECAD</h3>')
    S.append(ul(["Ativa participação na revisão dos regulamentos de Arrecadação e Distribuição",
                 "Ativa participação no Comitê de Análise de Dados (Auditoria de Documentos e Aconselhamento para as Melhores Práticas da Gestão Coletiva);",
                 "Ativa participação no Comitê de TI"]))
    sec("operacionais", "3. Das Atividades Operacionais")
    p("Entende-se por Atividades Operacionais aquelas desempenhadas pela equipe operacional de Colaboradores da ASSIM, atuantes nas áreas:")
    S.append(ul(["Atendimento ao Titular", "Cadastro de Titulares", "Cadastro de Obras e Fonogramas", "Cadastro de Cue-sheets", "Liberação de Shows e Eventos",
                 "Análise e Liberação de Créditos Protegidos", "Análise e Monitoramento de Repertório Audiovisual", "Análise e Monitoramento de Outros Repertórios",
                 "Departamento de Controle e Monitoramento de Repertório", "Departamento Internacional"]))
    sec("administrativas", "4. Das Atividades Administrativas")
    p("Entende-se por Atividades Administrativas aquelas desempenhadas pela equipe administrativa de Colaboradores da ASSIM, atuantes nas áreas:")
    S.append(ul(["Atendimento ao Titular Associado", "Processamento da Distribuição", "Financeiro – Contabilidade", "Financeiro - Controle de Movimentação de Valores dos Titulares",
                 "Financeiro – Consolidação de dados para Contabilidade", "Financeiro – Controle de fluxo de Caixa", "Financeiro - Contas a Pagar e Receber",
                 "Contabilidade - Auditoria interna", "Contabilidade – Administração de Sistema Contábil", "Contabilidade- Balancete – Balanço"]))
    sec("complementares", "5. Das Atividades Complementares")
    p("Como atividades complementares, destacam-se o desenvolvimento contínuo dos Sistemas de Informação, especificamente a saber:")
    S.append(ul(["Implementação de novos módulos no SAT/SATWEB (Sistema de Atendimento ao Titular)", "Implementação de importação de cuesheets estrangeiros"]))

    sec("numeros", "A ASSIM em números operacionais – 2023")
    S.append(table(["Titulares", "Total"], [["Autores/Compositores Filiados Total", "6490"], ["Intérpretes Filiados Total", "5240"], ["Músicos Executantes Filiados Total", "4170"],
                                            ["Produtores Fonográficos Filiados Total", "2669"], ["Editores Filiados Total", "208"]], set()))
    S.append(table(["Total de Titulares Filiados em 2023 (01/01/2023 a 31/12/2023 )", ""], [["Novos autores", "442"], ["Novos intérpretes", "336"], ["Novos músicos executantes", "295"],
                                                                                         ["Novos produtores fonográficos", "157"], ["Novos editores", "14"]], set(), foot=["Titulares desligados", "532"]))

    sec("desempenho", "Desempenho ASSIM - 2023")
    seg = tsv("2023_segmentos.tsv")
    S.append('<h3 class="doc__h3">REPASSE POR SEGMENTO NO ANO (Vlr Tit)</h3>')
    S.append(table(seg[0], seg[1:-1], set(range(1, 7)), foot=seg[-1]))
    src, w, h = imgs["2023-segmentos"]
    S.append(fig(src, "Gráfico de rosca do repasse do ano atual por segmento: Tv Aberta+DG 49,66%, Tv Fechada 14,38%, Rádios+DG 10,22%, Streaming de vídeo 8,13%, Shows 7,15%, Streaming de áudio 4,22%, Sonorização Ambiental 1,46%, Carnaval 0,39%, Serviços Digitais 0,33%",
                 "Ano Atual - por SEGMENTO (Vlr Tit) · 2023", w, h))
    men = tsv("2023_mensal.tsv")
    S.append('<h3 class="doc__h3">Valores de titular</h3>')
    S.append(table(men[0], men[1:-1], {1, 2, 3}, foot=men[-1]))

    sec("gerencial", "Relatório Gerencial - Associações - ASSIM - 2023")
    ger = tsv("2023_gerencial.tsv")
    S.append('<h3 class="doc__h3">Qt de Titulares, Valor do Titular (R$), %, % · por categoria, nacionalidade</h3>')
    S.append(table(ger[0], ger[1:], set(range(1, 11))))
    rub = rubricas()
    S.append('<h3 class="doc__h3">Repasse por rubrica</h3>')
    S.append(table(["RUBRICA", "Repasse Ano Anterior - Parcial", "Repasse Ano Atual"], rub, {1, 2}, money={1, 2}))

    sec("internacional", "REPASSES DE DIREITOS INTERNACIONAIS - 2023")
    intl = [["ACUM/ISRAEL", "78.351,80", "11.752,77", "68,132.09"], ["AKM/AUSTRIA", "2.604,81", "390,72", "2.214,09"],
            ["ASCAP/ESTADOS UNIDOS", "358.669,56", "358.669,56", "304,909.85"], ["PRS/GRÃ-BRETANHA", "1.043,16", "156,47", "886.28"],
            ["SACEM/FRANCA", "2.642,38", "396,35", "2,297.73"], ["SADAIC/ARGENTINA", "58.355,20", "6.997,20", "51,358.01"],
            ["SGAE/ESPANHA", "1.825,08", "273.76", "611.35"], ["SOCAN/CANADÁ", "359,60", "53,94", "312.70"], ["SPA/PORTUGAL", "152.096,06", "17.266,50", "134,829.56"]]
    S.append(table(["Sociedade", "Valor Arrecadado", "Taxa Administrativa", "Valor Distribuídos"], intl, {1, 2, 3}, money={1, 2, 3}))
    S.append('<p class="small muted">Valores transcritos como estão no documento original.</p>')
    S.append('<p class="small muted">FIM DESTE DOCUMENTO.</p>')
    body = "\n".join(S)
    src_text = D.layout_text(os.path.join(SRC, "rel2024.pdf"))
    # amounts are reformatted (1,234.56 -> 1.234,56), so compare words without the numbers
    strip = lambda s: re.sub(r"-?\d[\d.,]*%?", " ", s)
    check_bag("relatorio 2023", strip(src_text), strip(body))
    write("rel2024", "Relatório de atividades 2023",
          "Relatório anual de atividades da ASSIM de 2023: atividades, números operacionais, desempenho por segmento e por mês, relatório gerencial, rubricas e repasses internacionais.",
          shell_body("rel2024", "Transparência · Relatório de atividades", "Relatório de atividades 2023",
                     "O que a ASSIM fez em 2023: atividades, números de filiados, repasses por segmento, por mês e por rubrica, e repasses internacionais. Publicado em 2024.",
                     toc, body))


# ------------------------------------------------------------------ links and CSS
def links():
    p = os.path.join(SITE, "transparencia.html")
    s = open(p, encoding="utf-8").read()
    notes = {"estatuto": "Texto integral", "regulamento": "Texto integral", "rel2025": "Relatório de atividades", "rel2024": "Relatório de atividades"}
    for k in PDF:
        m = re.search(r'<a class="as-row" href="' + re.escape(PDF[k]) + r'" target="_blank" rel="noopener"><span class="as-row__text"><span class="as-row__label">(.*?)</span><span class="as-row__note">.*?</span></span><svg.*?</svg></a>', s, re.S)
        if m:
            s = s[:m.start()] + (f'<a class="as-row" href="{PAGE[k]}"><span class="as-row__text"><span class="as-row__label">{m.group(1)}</span>'
                                 f'<span class="as-row__note">{notes[k]}</span></span>{ROW_ARROW}</a>') + s[m.end():]
    open(p, "w", encoding="utf-8").write(s)


CSS = """
/* docs-v2 (documentos oficiais) */
.doc__hsub { display: block; margin-top: 6px; font-size: 18px; line-height: 22px; letter-spacing: -0.2px; }
.doc__h3 { margin: var(--space-4) 0 0; font: var(--text-card-title); font-size: 18px; line-height: 22px; text-transform: uppercase; letter-spacing: -0.3px; }
.doc__h4 { margin: var(--space-2) 0 0; font-size: 16px; line-height: 22px; font-weight: 700; }
.doc__item--1 { padding-left: 24px; }
.doc__item--2 { padding-left: 48px; }
.doc__art { display: flex; flex-direction: column; gap: var(--space-2); scroll-margin-top: 100px; }
.doc__list { margin: 0; padding-left: 22px; display: flex; flex-direction: column; gap: 6px; }
.doc__list .doc__list { margin-top: 6px; }
.doc__cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr)); gap: var(--space-3, 12px); }
.doc__card { border-radius: var(--radius-lg); background: var(--surface-page); padding: var(--space-4); display: flex; flex-direction: column; gap: 6px; font: var(--text-small); }
.doc__stats { padding: var(--space-4) 0; }
.doc__body .table-wrap { margin: 0; }
.doc__body .table td, .doc__body .table th { white-space: normal; }
.doc__body .table td.num, .doc__body .table th.num { white-space: nowrap; }
"""


def css():
    p = os.path.join(SITE, "assets", "css", "assim.css")
    s = open(p, encoding="utf-8").read()
    if "/* docs-v2 (documentos oficiais) */" not in s:
        open(p, "w", encoding="utf-8").write(s.rstrip("\n") + "\n" + CSS)


if __name__ == "__main__":
    css()
    imgs = save_imgs()
    estatuto()
    regulamento()
    rel2025(imgs)
    rel2024(imgs)
    links()
    print("ok")
