"""Transparência, round 2 (2026-12-20): what the old "Compliance 2026 (relativo a 2025)" page lists
and the new page did not (www.assim.org.br/cópia-compliance-2025, read on 2026-12-20).

1. "O que a lei pede, e onde está": a note on the legal basis, and one card per item the old page
   marks "Enviado ao Ministério da Cultura por meio da plataforma" (IN MinC nº 7/2023, art. 11 IV, VII, VIII, IX, X, XI
   and art. 13 V). Atas and balanço were already there.
2. A new section with the items the old page marks "informação prestada exclusivamente pelo ente
   arrecadador" (ECAD): art. 11 III and VIII b, art. 13 II a-d, and the atas of ECAD's commissions.
Not added: the list of deceased rights holders (art. 13 III), removed from the site at the client's
request. Idempotent. English strings are in data/extra_en.tsv.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell import SITE, ARROW

MARK = "<!-- compliance-v2 -->"
EXT = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 3h7v7h-2V6.4l-9.3 9.3-1.4-1.4L17.6 5H14V3ZM5 5h6v2H5v12h12v-6h2v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z"/></svg>')
CHIP = '<span class="as-chip as-chip--tag">{}</span>'

MINC = [
    ("Relatório de gestão", "Despesas e taxa de administração do exercício anterior, gestão por categoria e quantidade de associados por tipo de titular."),
    ("Titulares não localizados", "Obras, fonogramas e interpretações cujos titulares a ASSIM não localizou nos últimos 5 anos."),
    ("Créditos retidos", "Atualizações sobre valores arrecadados e não distribuídos, com as obras e os titulares identificados no período."),
    ("Repasses internacionais", "Valores enviados e recebidos de entidades estrangeiras: origem, critérios, prazos e taxas de administração."),
    ("Estatuto e acordos", "Estatuto social, documentos do art. 7º e acordos de representação com entidades estrangeiras."),
    ("Contratos com usuários", "Novos contratos e convênios mantidos com usuários do repertório da associação."),
]
ECAD = [
    ("Preços e regulamento de cobrança", "Valores cobrados por tipo de usuário, formas de cálculo e critérios de cobrança."),
    ("Regulamento de distribuição do ECAD", "Critérios e metodologia de distribuição dos valores arrecadados."),
    ("Arrecadação e distribuição", "Montantes arrecadados e distribuídos."),
    ("Fiscais", "Lista de fiscais atuantes e de fiscais inabilitados."),
    ("Atas das comissões", "Atas das comissões internas de arrecadação e de distribuição do ECAD."),
    ("Titularidade não identificada", "Distribuição dos valores cujos titulares não foram identificados em 5 anos."),
]
NOTE = ('<p class="body" data-reveal style="max-width:800px">Itens do art. 98-B da Lei 9.610/1998, incluído pela Lei 12.853/2013, '
        'e dos arts. 11 e 13 da Instrução Normativa do Ministério da Cultura nº 7/2023. Os itens marcados como “Enviado ao Ministério da Cultura” são entregues '
        'pela plataforma oficial do Ministério da Cultura.</p>')


def card(t, d, chip):
    return f'<div class="obr" data-reveal>{CHIP.format(chip)}<h3 class="obr__t">{t}</h3><p class="small">{d}</p></div>'


def main():
    p = os.path.join(SITE, "transparencia.html")
    s = open(p, encoding="utf-8").read()
    if MARK in s:
        print("transparencia.html: already done")
        return
    h2 = '<h2 class="h2" data-reveal>O que a lei pede, e onde está</h2>'
    s = s.replace(h2, MARK + h2 + "\n    " + NOTE, 1)

    resp = ('<a class="obr" href="normas-gerais-de-cadastro.html" data-reveal>' + CHIP.format("Enviado ao Ministério da Cultura") +
            '<h3 class="obr__t">Resposta em 60 dias</h3><p class="small">Pedidos de correção de cadastro e de prestação de contas '
            'são respondidos em até 60 dias.</p><span class="obr__go">' + ARROW + '</span></a>')
    a = s.index('<div class="obrs">', s.index(MARK))
    b = s.index("</div>\n  </div>\n</section>", a)
    s = s[:b] + "".join(card(t, d, "Enviado ao Ministério da Cultura") for t, d in MINC) + resp + s[b:]

    ecad = ('\n\n<section class="section" style="padding-top:0">\n  <div class="wrap stack-6">\n'
            '    <div class="stack"><h2 class="h2" data-reveal>O que é informado pelo ECAD</h2>\n'
            '    <p class="body" data-reveal style="max-width:800px">Pela lei, estas informações são prestadas exclusivamente pelo ECAD, '
            'o ente arrecadador do qual a ASSIM faz parte.</p></div>\n'
            '    <div class="obrs">' + "".join(card(t, d, "ECAD") for t, d in ECAD) +
            '<a class="obr" href="http://www.ecad.org.br/" target="_blank" rel="noopener" data-reveal>' + CHIP.format("Site do ECAD") +
            '<h3 class="obr__t">Consultar no ECAD</h3><p class="small">Regulamentos, valores e relatórios publicados pelo ECAD.</p>'
            '<span class="obr__go">' + EXT + '</span></a></div>\n  </div>\n</section>')
    c = s.index("</section>", b) + len("</section>")
    s = s[:c] + ecad + s[c:]
    open(p, "w", encoding="utf-8").write(s)
    print("transparencia.html: +", len(MINC) + 1, "itens MinC, +", len(ECAD) + 1, "itens ECAD")


if __name__ == "__main__":
    main()
