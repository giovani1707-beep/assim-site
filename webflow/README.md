# ASSIM: material para montar o site no Webflow (só português)

Esta pasta é gerada por `_build/webflow_prep.py` a cada build. Não edite aqui: edite as páginas
do site (ou os scripts de `_build/`) e rode o build de novo.

## O que tem aqui

| Arquivo | O que é |
|---|---|
| `pages.json` | Uma entrada por página: `arquivo` (fragmento), `slug`, `titulo`, `descricao`, `tipo` (`home`, `estática`, `listagem do blog`, `template do blog`) e `fundo_cinza` (as páginas que vieram do Claude Design têm o fundo da página cinza `rgb(245,245,245)`: classe `frame--grey` no invólucro da página). |
| `paginas/*.html` | O conteúdo de cada página: só o `<main id="conteudo">`, com uma única raiz. Sem cabeçalho, rodapé, botão do WhatsApp nem modal. Links internos sem `.html` (`/faq`, `/` para a home). |
| `components/header.html` | Cabeçalho: menu principal, submenu de Legislação, botões "Já sou associado" e "Quero me filiar", troca BR/EN e botão do menu no celular. Raiz `<header>`. |
| `components/footer.html` | Linha separadora + rodapé. Raiz `<div class="site-footer-wrap">`. |
| `components/whatsapp.html` | Botão flutuante "Fale com a gente". Raiz `<div class="fab-wrap">`. |
| `components/filiacao.html` | Modal "Como você vai se filiar?". Raiz `<div class="as-scrim" id="filiacao" hidden>`. |
| `assim.css` | O CSS global único (design system + classes geradas). Os caminhos de fontes e imagens estão como `/assets/...`: troque pelos endereços dos arquivos depois de subir no Webflow. |
| `classes.json` | Todas as classes usadas nos fragmentos e componentes, com `no_css` (se há regra no `assim.css`) e onde aparecem. |
| `site.js` | O comportamento (documentado abaixo). |

Os componentes não têm nada específico de página: nenhum `aria-current`, nenhum texto ou classe
que mude de uma página para outra. No site atual o `site.js` marca o link da página atual; no
Webflow isso pode ficar com a classe `w--current`, que ele aplica sozinho.

### Classes `x-…` e `h-…`

Os estilos que estavam escritos direto no HTML (`style="..."`) viraram classes com nome curto
gerado a partir do conteúdo: `x-1f813a` (o estilo do elemento) e `h-491928` (o estado de hover,
que antes era `style-hover`). Elas usam `!important` para manter a mesma prioridade que o estilo
inline tinha. Por isso existe a regra `[hidden] { display: none !important; }`: sem ela, um
elemento com `hidden` e uma classe `x-…` com `display` continuaria visível.

### Breakpoints

Só os do Webflow, desktop-first: `max-width: 991px`, `767px` e `479px`. Não há `min-width`,
`@keyframes` nem `<style>` dentro das páginas.

## Comportamento (`site.js`)

Um único arquivo, sem dependências, carregado no fim da página com `defer`. Cada bloco só age se
encontrar os seus seletores na página, então o mesmo arquivo serve para todas.

| Função | Seletores e atributos que usa | O que faz | Sugestão para o Webflow |
|---|---|---|---|
| Menu do celular | `header[data-hdr]` (atributo `data-menu="open"/"closed"`), `[data-hdr-burger]` (`aria-expanded`, `aria-label`) | Abre e fecha o menu abaixo de 992px; fecha com Esc e ao alargar a janela. O CSS mostra o menu por `header[data-menu="open"]`. | Pode virar o Navbar nativo, mas o visual depende de `data-menu`; manter como código é o caminho mais curto. |
| Página atual | `header[data-hdr] a[href]`, `footer.as-footer a[href]` | Põe `aria-current="page"` no link que aponta para a página aberta (o CSS destaca `[data-hdr-nav] a[aria-current="page"]` e `.as-nav__panel a[aria-current="page"]`). | Nativo: o Webflow põe `w--current`; basta repetir o estilo nessa classe e retirar este bloco. |
| Submenu de Legislação | `[data-nav-sub]`, `.as-nav__sub`, `.as-nav__panel` | Não usa JavaScript: abre com `:hover` e `:focus-within` no CSS; no celular aparece recuado dentro do menu aberto. | Pode virar Dropdown nativo, ou ficar como está (só CSS). |
| Troca de idioma | `.as-toggle`, `button[data-lang="pt"/"en"]` (`aria-pressed`) | Leva da página em português para a mesma em `/en/` e de volta. | Com o Webflow Localization, use o seletor de idioma nativo e retire este bloco. |
| Modal de filiação | `#filiacao` (atributo `hidden`), `[data-open-filiacao]` (botões que abrem), `[data-close]` (fechar), `.as-option` (primeiro foco) | Abre e fecha o modal, trava a rolagem da página, fecha com Esc ou clique fora, mantém o foco dentro do modal. | Interação nativa (abrir/fechar) é possível; o foco preso e o Esc ficam melhores como código. |
| Aparecer ao rolar | `[data-reveal]` (recebe a classe `.in`) | Efeito de entrada com transição (sem `@keyframes`). | Interação nativa "scroll into view". |
| Filtros, busca e "carregar mais" | Raiz `[data-filterable]` (opcionais `data-page`, `data-step`); `[data-filter]` (chips, `aria-pressed`), `[data-search]` (campo), `[data-item]` com `data-tags` e `data-text`, `[data-not-all]` (item que não aparece em "Todas"), `[data-group]`, `[data-empty]` com `[data-term]`, `[data-more]` | Filtra por categoria e por texto; esconde grupos vazios e mostra a mensagem de "nada encontrado"; no blog mostra 6 posts e mais 3 a cada clique. Usado em Legislação, Painel, Blog, FAQ e outras listas. | No blog, com CMS: Collection List + filtros (Finsweet Attributes ou código). Nas outras páginas, manter como código. |
| FAQ (acordeão) | `.as-faq` ou `[data-faq]`; botões `.as-faq__q` com `aria-expanded` e `aria-controls`; ícones `[data-ico="plus"/"remove"]` | Abre uma pergunta por vez. | Dropdown/Accordion nativo ou interação; o código atual é curto. |
| Faixa horizontal da home | `[data-hscroll]` > `[data-hscroll-sticky]` > `[data-hscroll-row]` | A fila de associados anda para o lado conforme a página rola. | Interação nativa "while scrolling in view" (mover X). |
| Vídeo do topo da home | `video[data-hero-video]` | O vídeo (versão celular abaixo de 768px por `<source media>`) fica parado para quem pede menos movimento no sistema. | Background Video nativo. |
| Próximo repasse (Painel) | `[data-repasse-mes]`, `[data-repasse-faltam]` | Calcula o próximo dia 25 e quantos dias faltam. | Código customizado. |
| Dica dos gráficos | `[data-tip]` (cria um `.tip`) | Balão com o valor ao passar o mouse ou focar uma barra. | Código customizado. |
| Índice do relatório | `.toc a` + seções com `id` | Destaca no índice a seção que está na tela. | Código customizado. |

## Pendências conhecidas

- O link do Spotify foi retirado do rodapé: não há um perfil oficial da ASSIM confirmado.
- Imagens de fundo (associados, blog, ícones) estão no `assim.css` como `url("/assets/...")`;
  no Webflow, ou se troca o endereço, ou viram imagens nativas.
