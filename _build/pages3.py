"""Painel do Associado service pages + institutional/legal pages — ASSIM Design System."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell import page, row, ARROW, EXT, E, SITE
import normas_parse

U = "https://www.assim.org.br/_files/ugd/"
OLD_SRC = normas_parse.SRC

SUBNAV = [
    ("painel.html", "Visão geral"),
    ("cadastro-de-obras.html", "Cadastro de obras"),
    ("cadastro-de-fonogramas.html", "Fonogramas e ISRC"),
    ("isrc-de-agregadora.html", "ISRC de agregadora"),
    ("cadastro-audiovisual.html", "Audiovisual"),
    ("normas-gerais-de-cadastro.html", "Normas de cadastro"),
    ("liberacao-de-shows.html", "Shows e eventos"),
    ("cronograma-de-repasses.html", "Repasses"),
]
EMAILS = {
    "cadastro": ("Cadastro e ISRC", "cadastro@assim.org.br"),
    "audiovisual": ("Audiovisual", "audiovisual@assim.org.br"),
    "especialista": ("Especialista em audiovisual", "jenifer@assim.org.br"),
    "show": ("Shows e eventos", "show@assim.org.br"),
    "financeiro": ("Financeiro", "financeiro@assim.org.br"),
    "geral": ("Dúvidas gerais", "assim@assim.org.br"),
}


def svc_page(slug, title, lead, cta, side, body, contacts, desc):
    sub = "".join(f'<a class="as-chip" href="{h}"{" aria-current=\"page\"" if h == slug else ""}>{l}</a>' for h, l in SUBNAV)
    ch = "".join(f'<a class="channel" href="mailto:{EMAILS[k][1]}"><b>{EMAILS[k][0]}</b><span>{EMAILS[k][1]}</span></a>' for k in contacts)
    cta_html = ""
    if cta:
        label, href = cta
        ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        cta_html = f'<a class="as-btn as-btn--white as-btn--icon-end" href="{href}"{ext} style="align-self:flex-start">{label}{EXT if ext else ARROW}</a>'
    html_body = f"""
<nav class="wrap crumbs" aria-label="Você está em"><a href="painel.html">Painel do Associado</a><span aria-hidden="true">›</span><span aria-current="page">{title}</span></nav>
<section class="wrap hero" style="padding-top:var(--space-2)">
  <div class="hero__card hero--painel">
    <span class="as-chip as-chip--eyebrow">Painel do Associado</span>
    <div class="stack"><h1 class="h1">{title}</h1><p class="body" style="font-size:18px;line-height:26px;max-width:640px">{lead}</p></div>
    {cta_html}
  </div>
  <div class="hero__side on-sunken">{side}</div>
</section>
<nav class="toc subnav" aria-label="Páginas do Painel do Associado"><div class="wrap"><div class="chips">{sub}</div></div></nav>
{body}
<section class="section">
  <div class="wrap"><div class="hero__card on-sunken" data-reveal style="flex-direction:row;flex-wrap:wrap;align-items:flex-start">
    <div class="stack" style="flex:1 1 300px;align-self:auto"><h2 class="h2">Fale com a equipe certa</h2><p class="body">Cada assunto tem um time dedicado. Escreva direto para quem resolve.</p></div>
    <div class="channels" style="flex:1 1 560px">{ch}</div>
  </div></div>
</section>
"""
    return page(title, desc, slug, html_body)


def side_box(eyebrow, inner):
    return f'<span class="as-chip as-chip--eyebrow" style="align-self:flex-start">{eyebrow}</span>{inner}'


def group(title, desc, rows, extra=""):
    return (f'<div class="as-service" data-reveal{extra}><div class="as-service__head"><h2 class="as-service__title" style="margin:0">{title}</h2>'
            f'<p class="as-service__desc" style="margin:0">{desc}</p></div><div class="as-service__list">{"".join(rows)}</div></div>')


def R(label, href, note=None):
    return row(label, href, note, tags=None)


def notice(title, text, tone="orange"):
    cls = {"orange": "on-orange-soft", "green": "on-green-soft", "blue": "on-blue-soft"}[tone]
    return f'<div class="notice {cls}" data-reveal><h3 class="notice__t">{title}</h3><p class="body">{text}</p></div>'


TERMS_CARDS = """<div class="cards3">
  <div class="as-card as-card--green-soft" data-reveal><span class="as-card__title">Registro</span><span class="as-card__text">Feito em órgão público, como a Biblioteca Nacional. Serve como prova de autoria. A ASSIM não faz registro de obras.</span></div>
  <div class="as-card as-card--blue" data-reveal><span class="as-card__title">Cadastro</span><span class="as-card__text">Feito na associação de gestão coletiva, como a ASSIM, que envia ao ECAD. É o que permite arrecadar e distribuir seus direitos.</span></div>
  <div class="as-card as-card--orange" data-reveal><span class="as-card__title">Edição</span><span class="as-card__text">Contrato com uma editora musical, que passa a administrar parte da obra. A ASSIM não edita obras.</span></div>
</div>"""


# ── 1. Cadastro de obras
def cadastro_obras():
    side = side_box("Prazo de análise", f"""<span class="display-n">22</span><span class="h3" style="margin-top:-8px">dias úteis</span>
      <p class="small">A gente ouve cada música para identificar versões, remixes ou MTG não autorizados e uso de inteligência artificial. Por isso o prazo é de até 22 dias úteis.</p>""")
    body = f"""
<section class="section"><div class="wrap stack-6">
  {notice("Atenção: agora o formulário é único", "Use apenas o <b>Novo cadastro de obras</b>. Os formulários antigos não são mais aceitos, porque não têm todas as informações necessárias para o cadastro. Leia as regras cadastrais antes de enviar: pedidos fora do formato são devolvidos.")}
  <div class="services">
    {group("Formulários", "Baixe, preencha no computador e envie pelo seu e-mail homologado.", [
        R("Novo cadastro de obras", U + "c5ec8a_971a2dc387ac4c9895218763e794c95e.docx", "Formulário único · .docx"),
        R("Obra editada (ficha para editoras)", U + "c5ec8a_33b607ab57a44a1e9b975f30f710dba6.pdf", "Ficha 158 · PDF"),
    ])}
    {group("Alterações em obra cadastrada", "Mudou o título, a parceria ou a divisão? Use o modelo certo.", [
        R("Alteração de título", U + "c5ec8a_e1672069ab5844bb9e0b4a87f985e312.docx", ".docx"),
        R("Alteração de titularidade (parceria)", U + "c5ec8a_e7a562c3a663465697b95a23d5a74218.docx", ".docx"),
        R("Alteração de percentual", U + "c5ec8a_854e1b81de61446fb00100ecbe92d997.docx", ".docx"),
    ])}
    {group("Regras", "O que precisa constar em cada pedido.", [
        R("Regras cadastrais", U + "c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf", "PDF"),
        R("Normas gerais de cadastro", "normas-gerais-de-cadastro.html", "Obras originais, derivadas, com parceria e editadas"),
        R("Perguntas frequentes", "faq.html", "Cadastro de obras e uso de músicas"),
    ])}
  </div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap stack-6">
  <h2 class="h2" data-reveal>Registro, cadastro ou edição?</h2>{TERMS_CARDS}
</div></section>"""
    return svc_page("cadastro-de-obras.html", "Cadastro de obras",
                    "Cadastre suas composições na ASSIM para que a execução pública delas seja identificada e paga, no Brasil e no exterior.",
                    ("Baixar o formulário de cadastro", U + "c5ec8a_971a2dc387ac4c9895218763e794c95e.docx"),
                    side, body, ["cadastro", "geral"], "Formulários, regras e prazos para cadastrar obras musicais na ASSIM.")


# ── 2. Cadastro de fonogramas e ISRC
def cadastro_fonogramas():
    side = side_box("Atalho", """<h2 class="h3">Pode usar ISRC de agregadora</h2>
      <p class="small">Gere o ISRC direto na agregadora que você usa para lançar suas músicas e cadastre os fonogramas no ECAD pela ASSIM.</p>
      <a class="as-btn as-btn--dark as-btn--icon-end" href="isrc-de-agregadora.html" style="align-self:flex-start">Saiba mais""" + ARROW + "</a>")
    body = f"""
<section class="section"><div class="wrap stack-6">
  {notice("Leia as regras antes de enviar", 'Solicitações fora do formato são devolvidas. Confira as <a href="' + U + 'c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf" target="_blank" rel="noopener">regras cadastrais</a> e as <a href="normas-gerais-de-cadastro.html#fonogramas">normas de fonogramas</a>.')}
  <h2 class="h2" data-reveal>Escolha como cadastrar</h2>
  <div class="cards3">
    <div class="as-card as-card--blue" data-reveal><span class="as-card__title">Com ISRC do SISRC</span><span class="as-card__text">Gere o PDF do ISRC no próprio SISRC e envie como anexo para <a href="mailto:cadastro@assim.org.br?subject=Cadastro%20de%20Fonograma">cadastro@assim.org.br</a>, com o assunto “Cadastro de Fonograma”. Não aceitamos fotos do ISRC nem o arquivo IMP.</span></div>
    <div class="as-card as-card--orange" data-reveal><span class="as-card__title">ISRC de agregadora</span><span class="as-card__text">Use o ISRC gerado pela agregadora e preencha o modelo de pedido com todas as informações do fonograma. <a href="isrc-de-agregadora.html">Ver como fazer</a>.</span></div>
    <div class="as-card as-card--green-soft" data-reveal><span class="as-card__title">Cadastro rótulo</span><span class="as-card__text">Para intérpretes com créditos retidos porque o produtor fonográfico não cadastrou o produto. <a href="mailto:assim@assim.org.br?subject=Solicita%C3%A7%C3%A3o%20de%20Cadastro%20por%20R%C3%B3tulo">Peça o formulário por e-mail</a> com os dados do produto.</span></div>
  </div>
  <div class="services">
    {group("Downloads", "Programa, manual e modelos.", [
        R("Atualização do SISRC (2.0.06)", "https://www.assim.org.br/_files/archives/c5ec8a_c45f894ace364357a5f608256b2a2c90.zip?dn=SISRC_Update_2006.zip", "Arquivo .zip"),
        R("Manual do SISRC", U + "c5ec8a_f646754221db4acea3b375b1d65fd19c.pdf", "PDF"),
        R("Modelo de pedido · ISRC de agregadora", U + "c5ec8a_374356e2c3b24448a956279a0a428e5b.docx", "Vários fonogramas · .docx"),
        R("Regras cadastrais", U + "c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf", "PDF"),
    ])}
    {group("Dúvidas comuns", "Antes de gravar ou samplear.", [
        R("Quero gravar música de outro autor", "faq.html", "Precisa de autorização: veja como pedir"),
        R("Quero fazer um sample", "faq.html", "Também exige licença do titular"),
        R("Preciso me filiar para gerar ISRC?", "faq.html", "Não"),
    ])}
  </div>
</div></section>"""
    return svc_page("cadastro-de-fonogramas.html", "Cadastro de fonogramas e ISRC",
                    "Cadastre suas gravações para que intérpretes, músicos e produtores recebam pela execução pública de cada faixa.",
                    ("Enviar cadastro por e-mail", "mailto:cadastro@assim.org.br?subject=Cadastro%20de%20Fonograma"),
                    side, body, ["cadastro", "geral"], "Como cadastrar fonogramas com ISRC do SISRC, de agregadora ou por rótulo.")


# ── 3. ISRC de agregadora
def isrc_agregadora():
    req = ["Identificação correta da obra musical, com a autorização de gravação anexada ao pedido",
           "Identificação correta dos titulares da obra",
           "Identificação dos titulares do fonograma: produtor fonográfico solicitante, intérpretes e músicos",
           "Tempo de duração da faixa",
           "Datas da gravação, do lançamento e da emissão do ISRC (pode ser a data em que o documento foi gerado)",
           "Gênero da música",
           "Se a gravação é de estúdio ou ao vivo",
           "Tipo de mídia: CD, DVD ou digital"]
    lis = "".join(f"<li>{x}</li>" for x in req)
    side = side_box("Em resumo", """<p class="body">Todo fonograma precisa de um ISRC. Hoje, o ISRC gerado pela agregadora é aceito no ECAD, desde que a agregadora seja homologada e o pedido esteja completo.</p>""")
    body = f"""
<section class="section"><div class="wrap split">
  <div class="prose" data-reveal>
    <h2 class="h2">O que mudou</h2>
    <p>Por muito tempo, a gestão coletiva tinha restrições aos ISRCs de agregadora, chamados de “ISRC fake”. Por isso, produtores fonográficos independentes precisavam se filiar a uma associação, instalar o SISRC e só então enviar o ISRC para cadastro.</p>
    <p>Hoje, os ISRCs gerados por agregadora são aceitos para cadastro no ECAD, desde que as informações estejam completas e a agregadora seja homologada pelo ECAD.</p>
    <p>Na prática: ao subir o fonograma na plataforma, ela gera o ISRC. Você anota esse código e envia à ASSIM junto com todas as informações abaixo.</p>
  </div>
  <div class="panel" data-reveal>
    <h3 class="panel__title">O pedido precisa ter</h3>
    <ol class="checklist">{lis}</ol>
    <p class="small muted">Sem essas informações, o pedido não é considerado elegível.</p>
  </div>
</div></section>
<section class="section" style="padding-top:0"><div class="wrap split">
  {group("Modelo de pedido", "Preencha e envie para cadastro@assim.org.br.", [R("Pedido de cadastro de múltiplos fonogramas", U + "c5ec8a_374356e2c3b24448a956279a0a428e5b.docx", ".docx")])}
  <div class="pending" data-reveal><span class="as-chip as-chip--tag" style="color:var(--orange-900)">Conteúdo pendente</span><h3 class="notice__t">Vídeo: como preencher o formulário</h3><p class="body">Falta inserir o vídeo explicativo. No site atual, o link “assista aqui” está vazio.</p></div>
</div></section>"""
    return svc_page("isrc-de-agregadora.html", "ISRC de agregadora",
                    "Lançou pela agregadora? Use o ISRC que ela gerou para cadastrar seus fonogramas no ECAD, sem precisar do SISRC.",
                    ("Baixar o modelo de pedido", U + "c5ec8a_374356e2c3b24448a956279a0a428e5b.docx"),
                    side, body, ["cadastro", "geral"], "Como usar o ISRC gerado pela agregadora para cadastrar fonogramas no ECAD.")


# ── 4. Cadastro em audiovisual
def cadastro_audiovisual():
    side = side_box("Não sabe por onde começar?", """<h2 class="h3">Comece falando com a gente</h2>
      <p class="small">Cada cadastro em audiovisual tem suas particularidades. Nossa equipe orienta você.</p>
      <a class="as-btn as-btn--dark as-btn--icon-end" href="mailto:jenifer@assim.org.br" style="align-self:flex-start">Falar com um especialista""" + ARROW + "</a>")
    body = f"""
<section class="section"><div class="wrap stack-6">
  <div class="services">
    {group("Cadastro de obras e fonogramas", "Em audiovisual, os pedidos são feitos por e-mail, por causa das especificidades de cada cadastro.", [
        R("Solicitar cadastro em audiovisual", "mailto:audiovisual@assim.org.br?subject=Solicita%C3%A7%C3%A3o%20de%20Cadastro%20de%20Obra%20e%20Fonograma%20em%20Audiovisual", "audiovisual@assim.org.br"),
    ])}
    {group("Cuesheets", "A lista das músicas usadas na produção, com minutagem e titulares.", [
        R("Cuesheet de filme", U + "c5ec8a_23d0d4abdf2e4228981cf5209bc9114e.docx", "Modelo nacional · .docx"),
        R("Cuesheet de produtos com episódios", U + "c5ec8a_2d81cadf16c4443babec2564db9d6f2f.docx", "Séries e seriados · .docx"),
    ])}
  </div>
</div></section>
<section class="section" id="buyouts" style="padding-top:0"><div class="wrap split">
  <div class="stack" data-reveal><span class="as-chip as-chip--eyebrow" style="align-self:flex-start;color:var(--orange-900)">Ponto de atenção</span><h2 class="h2">Buyouts: o que é isso, afinal?</h2>
    <p class="body">Antes de assinar um contrato de trilha, entenda o que você pode estar cedendo.</p>
    <a class="as-btn as-btn--outline as-btn--icon-end" href="https://international.yourmusicyourfuture.com/pt-pt/" target="_blank" rel="noopener" style="align-self:flex-start">Guia da CISAC sobre buyouts{EXT}</a></div>
  <div class="prose" data-reveal>
    <p><b>Buyout</b> significa “aquisição”: um modelo em que existe transferência de propriedade. Na indústria musical, também aparece como <i>lumpsum deal</i> ou <i>lumpsum agreement</i>: um valor fechado por um trabalho, cuja propriedade passa integral e irrevogavelmente ao contratante.</p>
    <p>No passado, esses acordos ainda reservavam ao criador parte dos proventos pela exploração da obra, geralmente os direitos de execução pública. No modelo de buyout atual, essa reserva não existe mais: quem cria a trilha recebe um valor fechado pelo trabalho e pela cessão total dos direitos sobre qualquer remuneração futura.</p>
    <p>O crescimento das produções para streaming impulsionou esse modelo, com um objetivo claro: desobrigar quem adquire os direitos do pagamento dos direitos autorais. No Brasil, a Netflix tenta reduzir os valores devidos ao ECAD justamente com esse argumento. É uma disputa ainda sem vencedores.</p>
    <p>A prática é condenada pela comunidade de criadores no mundo todo. A CISAC criou um site para orientar autores, e as associações brasileiras levam o tema a eventos e conferências. A ASSIM se une a todas as vozes em defesa dos criadores e do direito de fruir do sucesso das produções de que participam.</p>
  </div>
</div></section>"""
    return svc_page("cadastro-audiovisual.html", "Cadastro em audiovisual",
                    "Música para cinema, TV, séries e publicidade tem regras próprias. Cadastre suas obras e fonogramas e envie as cuesheets das produções.",
                    ("Solicitar cadastro por e-mail", "mailto:audiovisual@assim.org.br?subject=Solicita%C3%A7%C3%A3o%20de%20Cadastro%20de%20Obra%20e%20Fonograma%20em%20Audiovisual"),
                    side, body, ["audiovisual", "especialista"], "Cadastro de obras e fonogramas em audiovisual, cuesheets e o que saber sobre buyouts.")


# ── 5. Normas gerais de cadastro
def normas_gerais():
    html_, toc = normas_parse.render(normas_parse.normas())
    chips = "".join(f'<a class="as-chip" href="#{i}">{t}</a>' for i, t in toc)
    side = side_box("Prazo de resposta", """<span class="display-n">60</span><span class="h3" style="margin-top:-8px">dias</span>
      <p class="small">É o prazo para a ASSIM responder pedidos sobre inconsistências no cadastro e na prestação de contas, conforme a IN do Ministério da Cultura nº 7/2023.</p>""")
    body = f"""
<section class="section"><div class="wrap stack-6">
  <div class="chips" data-reveal aria-label="Seções das normas">{chips}</div>
  <div class="normas" data-reveal>{html_}</div>
</div></section>"""
    return svc_page("normas-gerais-de-cadastro.html", "Normas gerais de cadastro",
                    "As regras que a ASSIM segue para cadastrar obras e fonogramas e para liberar créditos retidos. Confira antes de enviar seu pedido.",
                    ("Baixar regras cadastrais (PDF)", U + "c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf"),
                    side, body, ["cadastro", "audiovisual"], "Normas da ASSIM para cadastro de obras, fonogramas e liberação de crédito retido.")


# ── 6. Liberação de shows e eventos
def liberacao_shows():
    side = side_box("Prazo", """<span class="display-n">2</span><span class="h3" style="margin-top:-8px">dias úteis</span>
      <p class="small">O pedido de liberação deve chegar à ASSIM até 2 dias úteis antes do evento. É o prazo legal.</p>""")
    steps = ["O pedido de liberação (PDF para preenchimento) deve dar entrada na ASSIM em até <b>2 dias úteis antes da data do evento</b>.",
             "Em obras com parceria ou contrato de edição, todos os coautores e editores precisam fazer um termo de igual teor, liberando a parte que lhes cabe, pela associação em que são filiados.",
             "O PDF deve ser assinado pelo titular solicitante (ou pelos solicitantes).",
             'Envie o PDF para <a href="mailto:show@assim.org.br">show@assim.org.br</a>.']
    body = f"""
<section class="section"><div class="wrap stack-6">
  <div class="services">
    {group("Pedidos e envios", "Formulários para liberar seu repertório e informar seus shows.", [
        R("Liberação de obra musical", U + "c5ec8a_2047e8d8764a4262871995f0719259a2.pdf", "PDF para preenchimento"),
        R("Liberação de fonograma", U + "c5ec8a_93c083298b644cbabe6a6dbf7aa8e94d.pdf", "PDF para preenchimento"),
        R("Envio de roteiro de show", "https://bc4f5ff7-de1a-4e2e-b94b-a696c9e5cec7.filesusr.com/ugd/6ef47d_f1e193fe7efa4903b593718fce2aaf35.pdf", "PDF"),
        R("Envio de agenda de shows", "mailto:show@assim.org.br?subject=Agenda%20de%20Shows", "show@assim.org.br"),
    ])}
    <div class="stack-6">
      {notice("Roteiro de show: precisamos da sua ajuda", "Sem o roteiro, o ECAD não consegue distribuir o que arrecadou. Sempre que se apresentar, confira se o roteiro do show foi enviado ao ECAD: é ele que garante que os valores cheguem aos titulares certos.")}
      {notice("Quem paga é o promotor", "É dever dos promotores de eventos recolher os valores de execução pública. Sempre que seu repertório for usado, faça valer o seu direito e exija o cumprimento da lei.", "blue")}
    </div>
  </div>
</div></section>
<section class="section" id="normas" style="padding-top:0;scroll-margin-top:140px"><div class="wrap"><div class="faq-box" data-reveal>
  <h2 class="h2">Normas para liberação</h2>
  <ol class="checklist checklist--big">{"".join(f"<li>{x}</li>" for x in steps)}</ol>
  <p class="small muted">Solicitações fora do formato e do prazo são devolvidas. Desejamos um excelente show!</p>
</div></div></section>"""
    return svc_page("liberacao-de-shows.html", "Liberação de shows e eventos",
                    "Libere suas obras e fonogramas para shows e eventos, envie roteiros e agenda, e garanta que a execução pública seja paga a quem é de direito.",
                    ("Ver normas para liberação", "#normas"),
                    side, body, ["show", "geral"], "Formulários de liberação de obra e fonograma, roteiro e agenda de shows, e normas da ASSIM.")


# ── 7. Cronograma de repasses
MONTHS = [
    ("Janeiro", "Rádio, TV aberta, música ao vivo, casas de diversão, casas de festa, sonorização ambiental, show e serviços digitais", "Julho, agosto e setembro do ano anterior"),
    ("Fevereiro", "TV por assinatura e show", "TV fechada: julho, agosto e setembro do ano anterior"),
    ("Março", "Show, cinema e serviços digitais", None),
    ("Abril", "Rádio, TV aberta, música ao vivo, casas de diversão, casas de festa, sonorização ambiental, show e serviços digitais", "Outubro, novembro e dezembro do ano anterior"),
    ("Maio", "TV por assinatura, carnaval e show", "Outubro, novembro e dezembro do ano anterior"),
    ("Junho", "Show, serviços digitais (internet demais) e serviços digitais (streaming)", "Julho a dezembro do ano anterior"),
    ("Julho", "Rádio, TV aberta, música ao vivo, casas de diversão, casas de festa, sonorização ambiental, show e serviços digitais", "Janeiro, fevereiro e março do ano corrente"),
    ("Agosto", "TV por assinatura e show", "Janeiro, fevereiro e março do ano corrente"),
    ("Setembro", "Show, cinema, serviços digitais e festa junina", None),
    ("Outubro", "Rádio, TV aberta, música ao vivo, casas de diversão, casas de festa, sonorização ambiental, show e serviços digitais", "Abril, maio e junho do ano corrente"),
    ("Novembro", "TV por assinatura e MTG (Movimento Tradicionalista Gaúcho)", "Abril, maio e junho do ano corrente"),
    ("Dezembro", "Show, serviços digitais (internet demais), serviços digitais (streaming) e extra de rádio", "Janeiro a junho do ano corrente"),
]


def cronograma():
    cards = []
    for i, (m, rub, cap) in enumerate(MONTHS):
        c = f'<p class="small"><b>Captação:</b> {cap}</p>' if cap else ""
        cards.append(f'<article class="month" data-month="{i}" data-reveal><span class="as-chip as-chip--tag month__now" style="color:var(--green-900)">Este mês</span>'
                     f'<h3 class="month__m">{m}</h3><p class="small"><b>Rubricas:</b> {rub}</p>{c}</article>')
    side = side_box("Repasse ASSIM", f"""<span class="display-n">25</span><span class="h3" style="margin-top:-8px">todo mês</span>
      <p class="small">A ASSIM paga seus titulares mensalmente, sempre no dia 25. Os demonstrativos ficam disponíveis exclusivamente no SATWEB.</p>
      <a class="as-btn as-btn--dark as-btn--icon-end" href="https://satweb.assim.org.br/login.aspx" target="_blank" rel="noopener" style="align-self:flex-start">Acessar o SATWEB{EXT}</a>""")
    body = f"""
<section class="section"><div class="wrap stack-6">
  <div class="row-between" data-reveal><div class="stack" style="gap:8px"><h2 class="h2">Cronograma de rubricas do ECAD</h2><p class="body">Cada segmento é repassado pelo ECAD em um mês, com valores captados em períodos anteriores.</p></div></div>
  <div class="months">{''.join(cards)}</div>
  {notice("Crédito retido", 'As liberações de crédito retido são distribuídas mensalmente. Acha que tem valores retidos? <a href="https://docs.google.com/forms/d/e/1FAIpQLSctX0qilyr1BdtdxjfH6uMgnmSq3w3uc109NoH8spZWAYQpGg/viewform" target="_blank" rel="noopener">Faça a pesquisa de crédito retido</a>.', "green")}
</div></section>
<script>document.addEventListener('DOMContentLoaded',function(){{var m=new Date().getMonth();var el=document.querySelector('.month[data-month="'+m+'"]');if(el)el.classList.add('is-now');}});</script>"""
    return svc_page("cronograma-de-repasses.html", "Cronograma de repasses",
                    "Saiba quando cada tipo de execução pública é repassado pelo ECAD e quando o dinheiro chega até você.",
                    ("Pesquisa de crédito retido", "https://docs.google.com/forms/d/e/1FAIpQLSctX0qilyr1BdtdxjfH6uMgnmSq3w3uc109NoH8spZWAYQpGg/viewform"),
                    side, body, ["financeiro", "geral"], "Repasse mensal da ASSIM no dia 25 e o cronograma de rubricas do ECAD mês a mês.")


# ─────────────────────────── Institucionais e legais ───────────────────────────
def doc_page(slug, eyebrow, title, lead, inner, desc, tone="on-sunken"):
    body = f"""
<section class="wrap hero">
  <div class="hero__card {tone}"><span class="as-chip as-chip--eyebrow">{eyebrow}</span>
    <div class="stack"><h1 class="h1">{title}</h1><p class="lead">{lead}</p></div></div>
</section>
<section class="section"><div class="wrap">{inner}</div></section>
"""
    return page(title, desc, slug, body)


def pending(what):
    return f"""<div class="pending pending--page" data-reveal>
  <span class="as-chip as-chip--tag" style="color:var(--orange-900)">Conteúdo pendente</span>
  <h2 class="h3">Falta inserir o conteúdo desta página</h2>
  <p class="body">{what}</p>
</div>"""


def privacidade():
    b = json.load(open(f"{OLD_SRC}/politica-de-privacidade.json", encoding="utf-8"))
    i = next(k for k, x in enumerate(b) if x[1] == "POLÍTICA DE PRIVACIDADE")
    parts, toc, n = [], [], 0
    for t, x in b[i + 1:]:
        if x.startswith("Fim deste documento"):
            break
        if x.isupper() and len(x) < 90:
            n += 1
            title = x.replace("POLÍTICA DE PRIVACIDADE COMO", "COMO").capitalize()
            toc.append((f"s{n}", title))
            parts.append(f'<h2 class="doc__h" id="s{n}">{E(title)}</h2>')
        else:
            txt = E(x).replace(" – ", "<br>– ").replace("assim@assim.org.br", '<a href="mailto:assim@assim.org.br">assim@assim.org.br</a>')
            parts.append(f"<p>{txt}</p>")
    toc_html = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc)
    inner = f"""<div class="doc">
  <nav class="doc__toc" aria-label="Nesta página"><span class="panel__title">Nesta página</span><ol>{toc_html}</ol>
    <p class="small muted" style="margin-top:16px">Dúvidas sobre seus dados? Escreva para o encarregado de dados: <a href="mailto:assim@assim.org.br">assim@assim.org.br</a></p></nav>
  <article class="doc__body">{''.join(parts)}</article>
</div>"""
    return doc_page("politica-de-privacidade.html", "Suporte e privacidade", "Política de privacidade",
                    "Como a ASSIM coleta, usa e protege os seus dados pessoais no site e no aplicativo.", inner,
                    "Política de privacidade e tratamento de dados pessoais da ASSIM.")


def termos():
    return doc_page("termos-de-uso.html", "Legal", "Termos de uso", "As regras para usar o site e os serviços digitais da ASSIM.",
                    pending("O site atual da ASSIM não tem termos de uso. A ASSIM precisa enviar o texto aprovado pelo jurídico."),
                    "Termos de uso do site da ASSIM.")


def denuncias():
    return doc_page("canal-de-denuncias.html", "Compliance", "Canal de denúncias",
                    "Um canal seguro para relatar condutas que violem a lei, o estatuto ou o código de ética da ASSIM.",
                    pending("O site atual da ASSIM não tem canal de denúncias. Faltam o texto de apresentação, as regras de sigilo e anonimato e o meio de envio (formulário, e-mail ou plataforma externa)."),
                    "Canal de denúncias da ASSIM.", tone="on-orange-soft")


def trabalhe():
    return doc_page("trabalhe-conosco.html", "A ASSIM", "Trabalhe com a gente",
                    "Quer fazer parte do time que cuida dos direitos de quem vive de música?",
                    pending("O site atual da ASSIM não tem esta página. Faltam o texto sobre a cultura da equipe, as vagas abertas e a forma de envio de currículo."),
                    "Vagas e oportunidades para trabalhar na ASSIM.", tone="on-green-soft")


EXTRA_CSS = r"""
/* Painel service pages */
.crumbs { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding-top: var(--space-4); font: var(--text-small); color: var(--ink-muted); }
.crumbs a { color: var(--ink); font-weight: 700; text-decoration: none; }
.crumbs a:hover { color: var(--blue-500); }
.hero--painel { background: var(--blue-500); color: var(--white); }
.hero--painel .as-chip--eyebrow { color: var(--white); }
.hero--painel .h1 { color: var(--white); }
.subnav .as-chip { font-weight: 400; text-decoration: none; }
.subnav .as-chip[aria-current="page"] { background: var(--ink); color: var(--white); box-shadow: inset 0 0 0 1px var(--ink); }
.display-n { font: var(--text-display-number); letter-spacing: -3px; color: var(--ink); }
.notice { border-radius: var(--radius-lg); padding: var(--space-6); display: flex; flex-direction: column; gap: var(--space-2); }
.notice__t { margin: 0; font: var(--text-card-title); font-size: 24px; line-height: 28px; text-transform: uppercase; letter-spacing: -0.5px; }
.notice a, .as-card__text a, .doc a, .checklist a { color: inherit; font-weight: 700; text-decoration: underline; text-underline-offset: 2px; }
.checklist { margin: 0; padding-left: 22px; display: flex; flex-direction: column; gap: 10px; font: var(--text-body); letter-spacing: -0.3px; }
.checklist li::marker { font-weight: 700; color: var(--blue-500); }
.checklist--big { font-size: 17px; line-height: 26px; }
.pending { border-radius: var(--radius-lg); background: var(--surface-page); padding: var(--space-6); display: flex; flex-direction: column; gap: var(--space-2); align-items: flex-start; box-shadow: inset 0 0 0 2px var(--line-field); }
.pending--page { min-height: 320px; justify-content: center; align-items: center; text-align: center; border-radius: var(--radius-3xl); padding: var(--space-12) var(--space-6); }
.pending--page .body { max-width: 560px; }
.months { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 260px), 1fr)); gap: var(--space-4); }
.month { position: relative; border-radius: var(--radius-lg); background: var(--surface-page); padding: var(--space-6); display: flex; flex-direction: column; gap: var(--space-2); }
.month__m { margin: 0; font: var(--text-card-title); text-transform: uppercase; letter-spacing: -0.5px; }
.month__now { display: none; align-self: flex-start; }
.month.is-now { background: var(--green-300); color: var(--green-900); }
.month.is-now .month__now { display: inline-flex; }
/* Normas */
.normas { max-width: 880px; display: flex; flex-direction: column; gap: var(--space-10); }
.norma { display: flex; flex-direction: column; gap: var(--space-4); scroll-margin-top: 140px; }
.norma__sub { margin: var(--space-4) 0 0; font: var(--text-card-title); font-size: 22px; line-height: 26px; text-transform: uppercase; letter-spacing: -0.3px; color: var(--blue-900); }
.norma__list { margin: 0; padding-left: 28px; display: flex; flex-direction: column; gap: 8px; font: var(--text-body); letter-spacing: -0.3px; }
.norma__list li::marker { font-weight: 700; }
.norma__sublist { margin: 6px 0 0; padding-left: 22px; display: flex; flex-direction: column; gap: 4px; }
.norma__exc { border-radius: var(--radius-md); background: var(--blue-50); color: var(--blue-900); padding: var(--space-4); display: flex; flex-direction: column; gap: var(--space-2); align-items: flex-start; }
.norma__exc ul { margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; font: var(--text-small); }
/* Legal documents */
.doc { display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: var(--space-10); align-items: start; }
.doc__toc { position: sticky; top: 100px; border-radius: var(--radius-lg); background: var(--surface-page); padding: var(--space-6); }
.doc__toc ol { margin: 12px 0 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font: var(--text-small); }
.doc__toc a { color: var(--ink); text-decoration: none; }
.doc__toc a:hover { color: var(--blue-500); }
.doc__body { max-width: 760px; display: flex; flex-direction: column; gap: var(--space-4); font: var(--text-body); letter-spacing: -0.3px; }
.doc__body p { margin: 0; }
.doc__h { margin: var(--space-6) 0 0; font: var(--text-card-title); font-size: 24px; line-height: 28px; text-transform: uppercase; letter-spacing: -0.5px; scroll-margin-top: 100px; }
.doc__h:first-child { margin-top: 0; }
@media (max-width: 860px) {
  .doc { grid-template-columns: 1fr; }
  .doc__toc { position: static; }
}
@media (max-width: 760px) {
  .display-n { font-size: 88px; line-height: 84px; }
}
"""

PAGES = [("cadastro-de-obras.html", cadastro_obras), ("cadastro-de-fonogramas.html", cadastro_fonogramas),
         ("isrc-de-agregadora.html", isrc_agregadora), ("cadastro-audiovisual.html", cadastro_audiovisual),
         ("normas-gerais-de-cadastro.html", normas_gerais), ("liberacao-de-shows.html", liberacao_shows),
         ("cronograma-de-repasses.html", cronograma), ("politica-de-privacidade.html", privacidade),
         ("termos-de-uso.html", termos), ("canal-de-denuncias.html", denuncias), ("trabalhe-conosco.html", trabalhe)]


def main():
    css = os.path.join(SITE, "assets/css/assim.css")
    cur = open(css, encoding="utf-8").read()
    marker = "/* Painel service pages */"
    if marker in cur:
        cur = cur[:cur.index(marker)].rstrip() + "\n"
    open(css, "w", encoding="utf-8").write(cur + EXTRA_CSS)
    for name, fn in PAGES:
        h = fn()
        a = h.index('<section class="wrap hero"'); b = h.index("</section>", a)
        h = h[:a] + h[a:b].replace(" data-reveal", "") + h[b:]
        open(os.path.join(SITE, name), "w", encoding="utf-8").write(h)
        print("wrote", name, len(h))


if __name__ == "__main__":
    main()
