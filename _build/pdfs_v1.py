"""Turn the orientation PDFs into site content (idempotent).

- Regras cadastrais (PDF)  -> links go to normas-gerais-de-cadastro.html (#obras / #fonogramas),
  whose text already holds everything in that PDF. The download button is removed.
- Manual do SISRC (PDF)    -> new page manual-do-sisrc.html, text of the manual plus the
  screens cropped from it (assets/img/sisrc/tela-NN.jpg, cut with PyMuPDF from the PDF).
- Envio de roteiro de show -> new section #roteiro in liberacao-de-shows.html, with the
  steps of the ECAD tutorial (13 slides, 2020).
- Painel (bundle) entries point to the pages above.

Forms (.pdf with fields, .docx, .zip) stay as downloads.
"""
import os, re, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell import SITE, page, ROW_ARROW, ARROW, EXT
from bundle_io import unpack, pack

REGRAS = "https://www.assim.org.br/_files/ugd/c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf"
MANUAL = "https://www.assim.org.br/_files/ugd/c5ec8a_f646754221db4acea3b375b1d65fd19c.pdf"
ROTEIRO = "https://bc4f5ff7-de1a-4e2e-b94b-a696c9e5cec7.filesusr.com/ugd/6ef47d_f1e193fe7efa4903b593718fce2aaf35.pdf"
SISRC_ZIP = "https://www.assim.org.br/_files/archives/c5ec8a_c45f894ace364357a5f608256b2a2c90.zip?dn=SISRC_Update_2006.zip"


def P(name):
    return os.path.join(SITE, name)


def rd(name):
    return open(P(name), encoding="utf-8").read()


def wr(name, s):
    open(P(name), "w", encoding="utf-8").write(s)


def ext_row(href):
    """Regex for an external as-row pointing at href."""
    return re.compile(r'<a class="as-row" href="' + re.escape(href) + r'" target="_blank" rel="noopener">(.*?)</a>', re.S)


def int_row(label, href, note):
    return (f'<a class="as-row" href="{href}"><span class="as-row__text"><span class="as-row__label">{label}</span>'
            f'<span class="as-row__note">{note}</span></span>{ROW_ARROW}</a>')


# ---------------------------------------------------------------- Regras cadastrais
s = rd("cadastro-de-obras.html")
s = ext_row(REGRAS).sub(int_row("Regras cadastrais", "normas-gerais-de-cadastro.html#obras", "Como pedir o cadastro de obras"), s)
wr("cadastro-de-obras.html", s)

s = rd("cadastro-de-fonogramas.html")
s = s.replace(f'Confira as <a href="{REGRAS}" target="_blank" rel="noopener">regras cadastrais</a> e as <a href="normas-gerais-de-cadastro.html#fonogramas">normas de fonogramas</a>.',
              'Confira as <a href="normas-gerais-de-cadastro.html#fonogramas">regras de cadastro de fonogramas</a> antes de enviar.')
s = ext_row(REGRAS).sub(int_row("Regras cadastrais", "normas-gerais-de-cadastro.html#fonogramas", "Como pedir o cadastro de fonogramas"), s)
s = ext_row(MANUAL).sub(int_row("Manual do SISRC", "manual-do-sisrc.html", "Passo a passo, com as telas"), s)
s = s.replace("Programa, manual e modelos.", "Programa, manual, modelos e regras.")
wr("cadastro-de-fonogramas.html", s)

s = rd("normas-gerais-de-cadastro.html")
s = re.sub(r'\s*<a class="as-btn as-btn--white as-btn--icon-end" href="' + re.escape(REGRAS) + r'".*?</a>', "", s, flags=re.S)
wr("normas-gerais-de-cadastro.html", s)

# ---------------------------------------------------------------- Roteiro de show
ECAD = '<a href="https://www.ecad.org.br/" target="_blank" rel="noopener">www.ecad.org.br</a>'
STEPS = [
    f"No site do ECAD ({ECAD}), clique em <b>Eu uso música</b>.",
    "Clique em <b>Serviços ao cliente</b>.",
    "Clique em <b>Show/Eventos</b>.",
    "Se ainda não tem o formulário padrão, faça o download, preencha todos os campos com as informações pedidas e clique em <b>Envie sua programação musical</b>.",
    "Entre com o CPF ou CNPJ do responsável pelo licenciamento cadastrado no ECAD. Por segurança, o acesso é autenticado.",
    "Digite a senha de acesso e clique em <b>OK</b>. Se não tem senha ou esqueceu, clique em <b>Solicitar senha / Esqueci senha</b>: as orientações chegam no e-mail cadastrado no ECAD.",
    "Clique em <b>Envio de programação musical</b>.",
    "Selecione a opção <b>Show</b>.",
    "Preencha todos os campos, faça o upload do roteiro musical em <b>Procurar</b> e clique em <b>Enviar</b>.",
    "Pronto. O comprovante de envio da programação musical chega por e-mail.",
]
ROT_SECTION = ('<!-- roteiro-v1 -->\n<section class="section" id="roteiro" style="padding-top:0;scroll-margin-top:140px"><div class="wrap"><div class="faq-box" data-reveal>\n'
               '  <h2 class="h2">Como enviar o roteiro do show</h2>\n'
               '  <p class="body">O roteiro musical (a lista das músicas tocadas) é enviado direto no site do ECAD. Veja o passo a passo.</p>\n'
               '  <ol class="checklist checklist--big">' + "".join(f"<li>{x}</li>" for x in STEPS) + '</ol>\n'
               '  <p class="small muted">Passo a passo baseado no tutorial do ECAD de 2020. Se alguma tela do site do ECAD estiver diferente, fale com a gente em <a href="mailto:show@assim.org.br">show@assim.org.br</a>.</p>\n'
               '</div></div></section>\n<!-- /roteiro-v1 -->\n')

s = rd("liberacao-de-shows.html")
s = re.sub(r"<!-- roteiro-v1 -->.*?<!-- /roteiro-v1 -->\n", "", s, flags=re.S)
anchor = s.index('<section class="section" id="normas"')
end = s.index("</section>", anchor) + len("</section>\n")
s = s[:end] + ROT_SECTION + s[end:]
s = ext_row(ROTEIRO).sub(int_row("Envio de roteiro de show", "#roteiro", "Passo a passo no site do ECAD"), s)
wr("liberacao-de-shows.html", s)

# ---------------------------------------------------------------- Painel (bundle)
s, d = unpack(P("painel.html"))
t = d["template"]
t = t.replace("        ['Regras cadastrais', 'Download', S + '/_files/ugd/c5ec8a_1e664aa210ca4400a046f832380a2f3b.pdf'],\n", "")
t = t.replace("['Envio de Roteiro de Show', 'Download', '" + ROTEIRO + "']",
              "['Envio de Roteiro de Show', 'Página', 'liberacao-de-shows.html#roteiro', 'Passo a passo no site do ECAD']")
t = t.replace("['Manual do SISRC', 'Download', S + '/_files/ugd/c5ec8a_f646754221db4acea3b375b1d65fd19c.pdf']",
              "['Manual do SISRC', 'Página', 'manual-do-sisrc.html', 'Passo a passo, com as telas']")
d["template"] = t
pack(s, d, P("painel.html"))

# ---------------------------------------------------------------- Manual do SISRC
def fig(n, cap):
    path = f"assets/img/sisrc/tela-{n:02d}.jpg"
    w, h = Image.open(P(path)).size
    return (f'<figure class="doc__fig"><img src="{path}" width="{w}" height="{h}" alt="Tela do SISRC: {cap}" loading="lazy">'
            f'<figcaption>{cap}</figcaption></figure>')


SECTIONS = [
    ("objetivo", "1. Objetivo", [
        "<p>O SISRC for Windows gera automaticamente o ISRC (International Standard Recording Code, o Código Internacional de Normatização de Gravações) dos fonogramas produzidos pelos produtores fonográficos. O ISRC é um meio internacional de identificar gravações, tanto sonoras quanto audiovisuais.</p>",
        "<p>O programa tem módulos de cadastro para lançar todos os dados necessários para gerar o ISRC, além de ferramentas de manutenção, exportação de dados e relatórios padronizados.</p>",
    ]),
    ("instalacao", "Instalação", [
        "<p>Para instalar, clique duas vezes no arquivo <b>ISRC_WIN</b>. Ele será descompactado em <b>C:\\</b>.</p>",
        "<p>Depois, abra a pasta <b>ISRC_WIN</b> e clique duas vezes no arquivo <b>ISRC.EXE</b> para abrir o programa. Na tela inicial, clique em <b>Cadastros</b> para começar.</p>",
        fig(1, "Tela inicial do SISRC"),
    ]),
    ("sociedades", "2.1 Sociedades", [
        "<p>Para identificar a sociedade, clique em <b>Cadastros › Sociedades Autorais</b>. O programa mostra o cadastro resumido das sociedades nacionais e estrangeiras.</p>",
        fig(2, "Menu Cadastros, opção Sociedades Autorais"),
    ]),
    ("titulares", "2.2 Titulares", [
        "<p>Em <b>Cadastros</b>, clique em <b>Titular</b> para cadastrar autores, intérpretes, músicos, editores, subeditores e produtores fonográficos.</p>",
        fig(3, "Menu Cadastros, opção Titular"),
        "<p>Clique em <b>Novo Registro</b> para incluir um titular. Em seguida, abre a tela para preencher os dados dele.</p>",
        fig(4, "Cadastro de titulares"),
        fig(5, "Dados do titular"),
        "<p>Para incluir o endereço, clique em <b>Alterar Registro</b>. Isso libera os campos Endereço, Telefone e Contato. Clique em <b>Endereço</b>, depois em <b>Novo Registro</b>, preencha os dados e clique em <b>Gravar</b> para salvar.</p>",
        fig(6, "Endereço do titular"),
    ]),
    ("coletivos", "2.3 Coletivos", [
        "<p>Guarda todos os tipos de coletivos e seus integrantes. Coletivos são bandas, grupos, duplas, trios etc.</p>",
        "<p>Em <b>Cadastros</b>, clique em <b>Coletivos</b>.</p>",
        fig(7, "Menu Cadastros, opção Coletivos"),
        "<p>Clique em <b>Novo Registro</b> e preencha os dados.</p>",
        fig(8, "Cadastro de coletivos e integrantes"),
    ]),
    ("obras", "2.4 Obras", [
        "<p>Guarda as obras musicais com todos os seus titulares autorais (autores, compositores, editores etc.).</p>",
        "<p>Em <b>Cadastros</b>, clique em <b>Obras</b>.</p>",
        fig(9, "Menu Cadastros, opção Obras"),
        "<p>Clique em <b>Novo Registro</b> para incluir uma obra. Preencha o título, o subtítulo (se houver), a versão, o gênero e os demais campos, e clique em <b>Gravar</b>.</p>",
        fig(10, "Dados da obra"),
        "<p>Em seguida, abre a tela dos titulares da obra (autores e editores). Clique em <b>Novo Registro</b>, preencha os dados de cada titular e clique em <b>Gravar</b>.</p>",
        fig(11, "Titulares da obra"),
    ]),
    ("pout-pourri", "2.5 Pout-pourri", [
        "<p>Guarda os pout-pourris: obras formadas por duas ou mais obras já existentes.</p>",
        "<p>Em <b>Cadastros</b>, clique em <b>Pout-Pourri</b>.</p>",
        fig(12, "Menu Cadastros, opção Pout-Pourri"),
        "<p>Clique em <b>Novo Registro</b> para incluir os dados.</p>",
        fig(13, "Cadastro de pout-pourri"),
    ]),
    ("fonogramas", "2.6 Fonogramas", [
        "<p>Guarda todas as gravações próprias que vão receber o ISRC e as gravações de terceiros que já têm ISRC. O fonograma é a fixação de uma obra ou de um pout-pourri já cadastrado e traz também os titulares conexos: intérpretes, músicos e produtores fonográficos.</p>",
        "<p>Em <b>Cadastros</b>, clique em <b>Fonogramas</b>.</p>",
        fig(14, "Menu Cadastros, opção Fonogramas"),
        "<p>Clique em <b>Novo Registro</b> para incluir um fonograma. Marque a opção <b>Copiar Titulares Conexos</b> para o programa copiar os titulares do fonograma selecionado.</p>",
        fig(15, "Cadastro de fonogramas"),
        "<p>Na tela seguinte, preencha os dados do fonograma. Depois, clique na lupa para identificar a obra.</p>",
        fig(16, "Dados do fonograma"),
        "<p>Na listagem de obras, clique em <b>Novo Registro</b> e em <b>Buscar</b> para selecionar a obra.</p>",
        fig(17, "Listagem de obras"),
        "<p>Depois de gravar, abre a tela de titulares do fonograma, para incluir o produtor, os intérpretes e os músicos. Clique em <b>Novo Registro</b> e selecione cada titular conexo pelo ícone de busca.</p>",
        fig(18, "Titulares do fonograma"),
        "<p>Clique em <b>Buscar</b> para trazer os dados dos titulares que já foram cadastrados.</p>",
        fig(19, "Listagem de titulares"),
    ]),
    ("relatorios", "3. Relatórios", [
        "<p><b>Impressão do formulário de gravação.</b> Clique em <b>Relatórios</b>.</p>",
        fig(20, "Menu Relatórios"),
        "<p>Preencha o filtro de pesquisa e clique em <b>Pesquisar</b>. Quando encontrar o fonograma, clique duas vezes nele.</p>",
        fig(21, "Pesquisa de fonogramas"),
        "<p>Para imprimir o relatório, clique no ícone de impressão.</p>",
        fig(22, "Visualização do relatório"),
        "<p>Escolha as opções de impressão e clique em <b>OK</b>.</p>",
        fig(23, "Opções de impressão"),
    ]),
    ("migracao", "4. Migração de dados", [
        "<p>Se você usa o antigo SISRC para DOS, precisa migrar os dados para a versão para Windows.</p>",
        "<p>Clique no menu <b>Ferramentas</b> e no submenu <b>Migração Dados SISRC</b>.</p>",
        fig(24, "Migração de dados do SISRC"),
        "<p>Clique em <b>Caminho</b> e selecione de onde os dados serão migrados. O caminho deve ser <b>C:\\SISRC\\DADOS\\</b>.</p>",
        fig(25, "Seleção da pasta C:\\SISRC\\DADOS"),
    ]),
    ("administracao", "5. Administração", [
        "<p>O menu <b>Administração</b> mostra para qual produtor fonográfico o SISRC for Windows está licenciado.</p>",
        fig(26, "Tela de administração"),
    ]),
]

toc = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t, _ in SECTIONS)
body_doc = "".join(f'<h2 class="doc__h" id="{a}">{t}</h2>' + "".join(parts) for a, t, parts in SECTIONS)

SUBNAV = re.search(r'<nav class="toc subnav".*?</nav>', rd("cadastro-de-fonogramas.html"), re.S).group(0)
SUBNAV = SUBNAV.replace(' aria-current="page"', "")

BODY = f'''
<nav class="wrap crumbs" aria-label="Você está em"><a href="painel.html">Painel do Associado</a><span aria-hidden="true">›</span><a href="cadastro-de-fonogramas.html">Fonogramas e ISRC</a><span aria-hidden="true">›</span><span aria-current="page">Manual do SISRC</span></nav>
<section class="wrap hero" style="padding-top:var(--space-2)">
  <div class="hero__card hero--painel">
    <span class="as-chip as-chip--eyebrow">Painel do Associado</span>
    <div class="stack"><h1 class="h1">Manual do SISRC</h1><p class="body" style="font-size:18px;line-height:26px;max-width:640px">Passo a passo do SISRC for Windows, o programa que gera o ISRC dos seus fonogramas: cadastros, relatórios, migração de dados e administração.</p></div>
    <a class="as-btn as-btn--white as-btn--icon-end" href="{SISRC_ZIP}" target="_blank" rel="noopener" style="align-self:flex-start">Baixar a atualização do SISRC (2.0.06){EXT}</a>
  </div>
  <div class="hero__side on-sunken"><span class="as-chip as-chip--eyebrow" style="align-self:flex-start">Atalho</span><h2 class="h3">Pode usar ISRC de agregadora</h2>
      <p class="small">Lançou pela agregadora? O ISRC gerado por ela também é aceito para cadastro no ECAD.</p>
      <a class="as-btn as-btn--dark as-btn--icon-end" href="isrc-de-agregadora.html" style="align-self:flex-start">Saiba mais{ARROW}</a></div>
</section>
{SUBNAV}

<section class="section"><div class="wrap"><div class="doc">
  <nav class="doc__toc" aria-label="Nesta página"><span class="panel__title">Nesta página</span><ol style="list-style:none;padding-left:0">{toc}</ol>
    <p class="small muted" style="margin-top:16px">Baseado no manual do SISRC for Windows, versão 2.0 (30/04/2004). As telas são do manual original.</p></nav>
  <article class="doc__body">{body_doc}</article>
</div></div></section>
<section class="section">
  <div class="wrap"><div class="hero__card on-sunken" data-reveal style="flex-direction:row;flex-wrap:wrap;align-items:flex-start">
    <div class="stack" style="flex:1 1 300px;align-self:auto"><h2 class="h2">Fale com a equipe certa</h2><p class="body">Cada assunto tem um time dedicado. Escreva direto para quem resolve.</p></div>
    <div class="channels" style="flex:1 1 560px"><a class="channel" href="mailto:cadastro@assim.org.br"><b>Cadastro e ISRC</b><span>cadastro@assim.org.br</span></a><a class="channel" href="mailto:assim@assim.org.br"><b>Dúvidas gerais</b><span>assim@assim.org.br</span></a></div>
  </div></div>
</section>
'''

wr("manual-do-sisrc.html", page("Manual do SISRC",
                                "Passo a passo do SISRC for Windows, o programa que gera o ISRC dos fonogramas: cadastros, relatórios, migração de dados e administração.",
                                None, BODY))

# ---------------------------------------------------------------- CSS for the figures
css = rd("assets/css/assim.css")
FIG_CSS = ("\n/* doc figures (manual-do-sisrc) */\n"
           ".doc__fig { margin: 0; display: flex; flex-direction: column; gap: var(--space-2); }\n"
           ".doc__fig img { width: 100%; height: auto; border-radius: var(--radius-lg); border: 1px solid var(--line); background: var(--surface-page); }\n"
           ".doc__fig figcaption { font: var(--text-small); color: var(--ink-muted); }\n")
if "/* doc figures (manual-do-sisrc) */" not in css:
    wr("assets/css/assim.css", css.rstrip("\n") + "\n" + FIG_CSS)

print("ok")
