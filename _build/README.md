# _build: scripts de geração do site

Scripts em Python 3 que montaram e ajustaram as páginas do site. Rodar a partir da raiz do repositório.

- `i18n_build.py`: gera as páginas em inglês (`/en`) a partir das páginas em português. Rodar sempre que uma página em português mudar: `python3 _build/i18n_build.py`. As traduções ficam em `data/en_*.tsv`. Os textos ainda sem tradução são listados em `data/untranslated.json`.
- `i18n.py`: extrai os textos em português para `data/strings_pt.json`. Rodar de novo pode mudar a numeração usada nos `.tsv`.
- `shell.py`, `bundle_io.py`: funções de apoio (estrutura das páginas e leitura das páginas do Claude Design).
- `pages3.py`, `normas_parse.py`, `fix_links.py`, `tweaks.py`: criação das páginas e ajustes de menu e links.
- `hero_blue.py`, `hero_v2.py`: banner da Home. Já foram aplicados. Eles leem a pasta `Logo`, que fica no Drive e não está neste repositório.

## Scripts adicionados na nuvem (dez/2026)

Todos podem rodar de novo sem duplicar nada. Depois de qualquer um, rode `python3 _build/i18n_build.py`.

- `hero_video.py`: vídeo no banner da Home (`assets/video/hero-{desktop,mobile}.mp4`).
- `associados_v2.py`: grade de `associados.html` a partir de `data/associados.tsv` e das fotos em `originais/associados/`.
- `home_artistas.py`: carrossel "Quem está com a ASSIM" com os artistas da lista `HOME`, nessa ordem.
- `compliance_v2.py`: blocos de compliance em `transparencia.html`.
- `home_v4.py`: "Últimas notícias" com só 3 posts, numa linha (no celular, rola para o lado).
- `home_v3.py`: 48 anos, Membro CISAC, faixa verde de benefícios sem rolagem, "Últimas notícias" logo após os números.
- `pdfs_v1.py`: troca os PDFs de orientação por conteúdo do site (regras → Normas; Manual do SISRC → `manual-do-sisrc.html`, com telas em `assets/img/sisrc/`; roteiro de show → `liberacao-de-shows.html#roteiro`).
- `status_sistema.py`: bloco "Status do sistema" em `cronograma-de-repasses.html`. Para ativar, edite `STATUS_SISTEMA` na página (`configurado: true` e os períodos fechados em AAAA-MM-DD).
- `docs_v2.py`: transforma em páginas o Estatuto social, o Regulamento de distribuição e os Relatórios de atividades 2024 e 2023 (PDFs em `originais/documentos/`), e troca os links da Transparência. Usa `doctext.py` (Estatuto) e `regtext.py` (Regulamento). As tabelas que eram imagem no relatório de 2023 foram transcritas em `data/relatorios/*.tsv`. O script confere se nenhuma palavra ou número do PDF ficou de fora. Precisa de PyMuPDF (`pip install pymupdf`).
- `compliance_antigo.py`: páginas `compliance-2020.html` e `compliance-2021.html` com o texto do site anterior (assimbackup.wixsite.com), apontando para os PDFs originais (o conteúdo dos PDFs não foi extraído). Também refaz a seção de atas da Transparência (lista `ATAS` e `OLD` no script, com as atas de 2013 a 2020). Fontes em `originais/compliance/`. A "Relação de Titulares Falecidos" fica de fora de propósito.
  Também gera `atas.html` (atas ano a ano; na Transparência fica só um link) e `compliance.html` (copia "Compliance por ano" e "O que a lei pede" da Transparência).
- `nav_v1.py`: submenu de Legislação (Compliance, Transparência, Atas), links do rodapé, ícone do WhatsApp das páginas estáticas, "MinC" → "Ministério da Cultura" (`minc.py`) e card "Compliance e transparência" em Legislação. Ordem: `compliance_antigo.py` → `nav_v1.py` → `i18n_build.py`.
- `docs_v2.py` também remove, ao gravar, o "FIM DESTE DOCUMENTO" e o bloco de assinatura com dados de contato do relatório 2024 (lista `REMOVE`).
- `data/extra_en.tsv`: traduções novas (pt TAB en), lidas pelo `i18n_build.py`.

## Preparação para o Webflow (dez/2026)

As quatro páginas que eram pacotes do Claude Design (`index.html`, `blog.html`, `blog-post.html`,
`painel.html`, e as cópias em `/en`) agora são HTML estático. Os pacotes ficam como fonte em
`originais/bundles/` (e `originais/bundles/en/`); `bundle_io.py` redireciona para lá, então os
scripts antigos que editam esses pacotes continuam funcionando.

Ordem completa do build (rodar da raiz do repositório, com `python3 -m http.server 8765` ligado):

```
python3 _build/compliance_antigo.py
python3 _build/nav_v1.py
python3 _build/i18n_build.py
python3 _build/unbundle.py
python3 _build/webflow_prep.py
```

- `unbundle.py` + `unbundle_render.js`: renderiza cada pacote no Chromium com todos os estados
  (todas as respostas do FAQ, todos os posts, a mensagem de busca vazia), tira os atributos do
  motor, troca `style-hover` por classes `h-…`, grava as imagens em `assets/` e a fonte Inter em
  `assets/fonts/`, e monta a página com o cabeçalho, rodapé, WhatsApp e modal de `faq.html`.
- `estilos.py`: transforma `style="..."` em classes `x-…` (o registro fica em `data/estilos.json`).
- `css/legacy.css`: as regras que só existiam dentro dos pacotes (celular da home, painel etc.).
  `css/legacy-fonts.css` é gerado por `unbundle.py`.
- `webflow_prep.py`: CNPJ e Spotify do rodapé, estilos inline → classes, componentes iguais em
  todas as páginas (copiados de `faq.html` / `en/faq.html`, sem `aria-current`), CSS com só os
  breakpoints 991/767/479, e a pasta `webflow/` (ver `docs/webflow-README.md`).
- `cssparse.py`: divisor simples de CSS usado pelos scripts acima.
