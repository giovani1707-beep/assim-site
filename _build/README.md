# _build: scripts de geração do site

Scripts em Python 3 que montaram e ajustaram as páginas do site. Rodar a partir da raiz do repositório.

- `i18n_build.py`: gera as páginas em inglês (`/en`) a partir das páginas em português. Rodar sempre que uma página em português mudar: `python3 _build/i18n_build.py`. As traduções ficam em `data/en_*.tsv`. Os textos ainda sem tradução são listados em `data/untranslated.json`.
- `i18n.py`: extrai os textos em português para `data/strings_pt.json`. Rodar de novo pode mudar a numeração usada nos `.tsv`.
- `shell.py`, `bundle_io.py`: funções de apoio (estrutura das páginas e leitura das páginas do Claude Design).
- `pages3.py`, `normas_parse.py`, `fix_links.py`, `tweaks.py`: criação das páginas e ajustes de menu e links.
- `hero_blue.py`, `hero_v2.py`: banner da Home. Já foram aplicados. Eles leem a pasta `Logo`, que fica no Drive e não está neste repositório.
