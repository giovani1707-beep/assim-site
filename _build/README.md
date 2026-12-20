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
