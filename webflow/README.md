# ASSIM: material para montar o site no Webflow (só português)

Esta pasta é gerada a cada build por `_build/webflow_prep.py`, que chama `_build/webflow_export.py`
e, no fim, roda `verificar.py`. Não edite aqui: edite as páginas do site (ou os scripts de
`_build/`) e rode o build de novo.

## O que tem aqui

| Arquivo | O que é |
|---|---|
| `pages.json` | Uma entrada por página, na ordem: `pagina_original`, `slug`, `titulo`, `descricao`, `tipo` (`home`, `estática`, `listagem do blog`, `template do blog`), `estrutura` (os invólucros da página, de fora para dentro: elemento, classes e atributos), `componentes` (o que entra no início do body, antes do main, depois do main e fora do invólucro) e `secoes` (os blocos, na ordem: `id`, `arquivo` HTML, `css` e, quando o bloco fica dentro de outro, `pai`). |
| `paginas/<slug>/NN-nome.html` | Um bloco por arquivo, com uma raiz só e até cerca de 8 KB. Uma seção maior é dividida em "casca" (o elemento de fora, vazio) e filhos `NN-01-…`, `NN-02-…`, com `pai` no `pages.json`. Links internos sem `.html` (`/faq`, `/` para a home). |
| `css/<slug>/NN-nome.css` | Só as classes que aparecem apenas naquele bloco, com os seus estados e as `@media` 991/767/479. |
| `css/_shared.css` | As classes usadas em mais de um bloco (em qualquer página), as dos invólucros de `estrutura` e a `.tip` dos gráficos. Importe primeiro. |
| `css/_tags.css` | Estilos de tag: `html`, `body`, `a`, `img`. No Webflow vão no seletor de tag (All Body, All Links, All Images…). |
| `css/custom-code.css` | O que não vira classe simples (ver `NAO-CONVERTIDOS.md`): `@font-face`, o `box-sizing` global, pseudo-elementos, estado do pai que muda o filho, `prefers-reduced-motion`. Vai no Custom code do site. |
| `components/*.html` + `*.css` | `header`, `footer`, `whatsapp`, `filiacao` (modal) e `skip-link`. Mesma regra dos blocos: uma raiz, CSS só das classes deles. Nada específico de página. |
| `tokens.json` | As variáveis do design system (`nome`, `valor`, `grupo`: cor, espaçamento, raio, sombra, tipografia ou outro, `usado_em`: as classes novas que usavam o token) para criar as Variables do Webflow. No CSS os valores já estão escritos por extenso. |
| `classes-map.json` | De-para `{ "classe_antiga": "classe_nova" }`. Quando a mesma classe antiga virou mais de uma nova (o estilo dependia do lugar), o valor é uma lista. |
| `NAO-CONVERTIDOS.md` | As regras que ficaram fora do Designer, com o seletor original e o motivo. |
| `verificar.py` | A checagem automática (abaixo). |
| `site.js` | O comportamento (abaixo). |

## Classes

- **Nomes legíveis**, em kebab-case. Saem, nesta ordem: da classe do design system (`as-btn--dark` → `btn-dark`); do gancho `data-*` (`data-hdr` → `header`); ou da seção onde o elemento está (`data-screen-label`) mais o papel dele (`hero-title`, `hero-text`, `numeros-section`, `blog-row`).
- **Uma classe por estilo, no site inteiro.** Dois elementos com o mesmo estilo final (base, breakpoints e estados) recebem a mesma classe, em qualquer página.
- **Base + modificador.** Quando um elemento difere de outro em até 4 propriedades, ele recebe as duas classes, como combo do Webflow: `card` + `card-orange`, `artist-photo` + `artist-photo-pos-35-20`. O nome do modificador diz o que muda: a cor (pelo nome do token), a imagem (pelo nome do arquivo), a medida (`w-25-17`, `pt-10`) ou a posição (`pos-50-15`).
- **Variações sem combo.** Quando duas classes têm o mesmo nome de partida mas não dá para fazer combo, o sufixo diz a diferença: `-hover` / `-static` (tem ou não hover), `-hover-blue-500` (a cor do hover), `-toggle` (pode ser escondido pelo JS), `-no-align` (não tem a propriedade), `-tablet-…` / `-mobile-…` (só muda no breakpoint), `-dropdown` (o link que abre o submenu). Sobrou uma sequência numérica (`-2`) só onde nada disso explicava a diferença.
- **Sem `!important`, sem `var(--…)`, sem seletor descendente ou de atributo** fora do `custom-code.css`. Os estados de hover/foco são pseudo-estados da própria classe (`.btn-dark:hover`). As antigas `h-…` sumiram: o hover delas está nesses pseudo-estados.

### Especificidade sem `!important`

O CSS antigo usava `!important` em todas as classes geradas. A exportação não só apagou essa
palavra: o resultado final de cada elemento foi calculado no navegador (`webflow_analyze.js`),
com a cascata inteira (prioridade, especificidade e ordem), em cada largura e em cada estado. Só
esse resultado foi escrito, como regra de uma classe. Por isso não sobra conflito para resolver
por ordem.

Os únicos seletores com mais de uma classe são combos, que no Webflow já têm especificidade
0,2,0 e ganham da classe base:

- `.base.modificador` (102 regras) e `.base.modificador:hover` quando o hover do modificador é outro (por exemplo `hero-link.hero-link-blue-200`);
- `.classe.is-…` para os estados controlados pelo JS (102 regras), mais 8 com pseudo-estado (`.nav-link.is-open:hover`, `.site-header-button.is-pressed:hover`).

O `box-sizing: border-box` global, que vinha de `.as-root *`, foi para o `custom-code.css`.
Sem ele, todas as caixas mudam de tamanho. Talvez o CSS base do Webflow já traga essa regra, mas
não confirmei: mantenha a linha no Custom code até conferir.

### Estados controlados pelo `site.js`

O `site.js` continua mexendo nos atributos de sempre (`hidden`, `aria-pressed`, `aria-current`,
`data-menu`), que ficam como ganchos e para a acessibilidade. Agora ele também alterna uma classe,
e é por ela que o CSS do Webflow estiliza o estado:

| Classe | Quando |
|---|---|
| `is-open` | Menu do celular aberto: vai no `header[data-hdr]` e em todos os elementos dentro dele. |
| `is-hidden` | Elemento escondido (filtros, grupos, "carregar mais", FAQ, modal, ícones +/−). Sempre junto com `hidden`. |
| `is-pressed` | Chip de filtro ou botão de idioma ativo (`aria-pressed="true"`). |
| `is-current` | Link da página atual (menu e rodapé) e item do índice do relatório na tela. |
| `is-visible` | Bloco que já apareceu na rolagem (`data-reveal`). |
| `is-en` | Seletor de idioma na versão em inglês. |
| `is-on` | Balão `.tip` dos gráficos visível. |

Para os botões do idioma, do FAQ, da opção do modal e do índice, o HTML ganhou ganchos `data-*`
(`data-lang-toggle`, `data-faq`, `data-faq-q`, `data-option`, `data-toc`), porque as classes antigas
(`as-toggle`, `as-faq__q`…) não existem mais. O `site.js` aceita os dois.

### Breakpoints

Só os do Webflow, desktop-first: `max-width: 991px`, `767px` e `479px`. Cada arquivo de CSS traz,
para cada classe, a regra base e só o que muda em cada breakpoint.

## Ordem para importar

1. Criar as Variables a partir do `tokens.json` (opcional: o CSS já tem os valores escritos).
2. Colar o `css/custom-code.css` no Custom code do site (head) e o `site.js` antes do `</body>`.
3. Estilos de tag do `css/_tags.css`, depois as classes do `css/_shared.css`.
4. Componentes (`components/*.html` com o `.css` de cada um), como Components do Webflow.
5. Para cada página do `pages.json`: montar a `estrutura` (por exemplo `div.frame` → `main#conteudo`),
   colocar os componentes nos lugares de `componentes`, e importar as `secoes` na ordem, cada uma
   com o seu CSS. As seções com `pai` entram dentro do bloco indicado.

## Verificação (`verificar.py`)

`python3 verificar.py` falha (código de saída 1) se encontrar:

- classe `x-…` ou `h-…`, `!important` ou `var(--` (o `custom-code.css` pode ter `!important`; hoje não tem);
- seletor que não seja classe simples, combo de classes ou classe com `:hover`, `:focus`,
  `:focus-visible`, `:focus-within` ou `:active` (fora do `custom-code.css`; no `_tags.css`, só as tags previstas);
- `@media` que não seja `max-width` 991, 767 ou 479 (fora do `custom-code.css`);
- classe usada no HTML sem regra no CSS, ou regra de classe que nenhum HTML usa (as `is-…` e a
  `tip`, que o `site.js` cria, são aceitas);
- bloco com mais de uma raiz.

Blocos acima de 8 KB geram só um aviso. Hoje há um: a tabela de
`paginas/relatorio-de-atividades-2023/03-01-01-02-34-01-table.html` (10 KB), que é uma tabela só
e não dá para dividir sem quebrá-la.

## Comportamento (`site.js`)

Um único arquivo, sem dependências, carregado no fim da página com `defer`. Cada bloco só age se
encontrar os seus seletores na página, então o mesmo arquivo serve para todas.

| Função | Seletores e atributos que usa | O que faz | Sugestão para o Webflow |
|---|---|---|---|
| Menu do celular | `header[data-hdr]` (`data-menu="open"/"closed"` + classe `is-open` no header e dentro dele), `[data-hdr-burger]` (`aria-expanded`, `aria-label`) | Abre e fecha o menu abaixo de 992px; fecha com Esc e ao alargar a janela. | Pode virar o Navbar nativo; manter como código é o caminho mais curto. |
| Página atual | `header[data-hdr] a[href]`, rodapé | Põe `aria-current="page"` e `is-current` no link da página aberta. | Nativo: o Webflow põe `w--current`; basta repetir o estilo nessa classe e retirar este bloco. |
| Submenu de Legislação | `[data-nav-sub]`, `.nav-sub`, `.nav-panel` | Sem JavaScript: abre com `:hover` e `:focus-within` no pai (regra no `custom-code.css`). | Dropdown nativo, ou ficar como está. |
| Troca de idioma | `[data-lang-toggle]`, `button[data-lang="pt"/"en"]` (`aria-pressed` + `is-pressed`; `is-en` no seletor em inglês) | Leva da página em português para a mesma em `/en/` e de volta. | Com o Webflow Localization, use o seletor nativo e retire este bloco. |
| Modal de filiação | `#filiacao` (`hidden` + `is-hidden`), `[data-open-filiacao]`, `[data-close]`, `[data-option]` (primeiro foco) | Abre e fecha, trava a rolagem, fecha com Esc ou clique fora, mantém o foco dentro. | Interação nativa é possível; foco preso e Esc ficam melhores como código. |
| Aparecer ao rolar | `[data-reveal]` (recebe `in` e `is-visible`) | Efeito de entrada com transição. | Interação nativa "scroll into view". |
| Filtros, busca e "carregar mais" | Raiz `[data-filterable]` (opcionais `data-page`, `data-step`); `[data-filter]` (`aria-pressed` + `is-pressed`), `[data-search]`, `[data-item]` com `data-tags` e `data-text`, `[data-not-all]`, `[data-group]`, `[data-empty]` com `[data-term]`, `[data-more]` (todos com `hidden` + `is-hidden`) | Filtra por categoria e por texto; no blog mostra 6 posts e mais 3 a cada clique. | No blog, com CMS: Collection List + filtros (Finsweet Attributes ou código). Nas outras páginas, manter como código. |
| FAQ (acordeão) | `[data-faq]`; botões `[data-faq-q]` com `aria-expanded` e `aria-controls`; ícones `[data-ico="plus"/"remove"]` (`hidden` + `is-hidden`) | Abre uma pergunta por vez. | Dropdown/Accordion nativo ou interação. |
| Faixa horizontal da home | `[data-hscroll]` > `[data-hscroll-sticky]` > `[data-hscroll-row]` | A fila de associados anda para o lado conforme a página rola. | Interação nativa "while scrolling in view". |
| Vídeo do topo da home | `video[data-hero-video]` | Fica parado para quem pede menos movimento no sistema. | Background Video nativo. |
| Próximo repasse (Painel) | `[data-repasse-mes]`, `[data-repasse-faltam]` | Calcula o próximo dia 25 e quantos dias faltam. | Código customizado. |
| Dica dos gráficos | `[data-tip]` (cria um `.tip`, com `on` + `is-on`) | Balão com o valor ao passar o mouse ou focar uma barra. | Código customizado. |
| Índice do relatório | `[data-toc] a` + seções com `id` (`aria-current` + `is-current`) | Destaca no índice a seção que está na tela. | Código customizado. |

## Como foi conferido

`_build/webflow_preview.py` monta cada página só com os arquivos desta pasta (em `_wfprev/`, fora
do git). A home, associados, blog e FAQ foram comparadas pixel a pixel com o site atual em 1440,
768 e 375 px, e também com o menu do celular aberto, o submenu, o FAQ aberto, o filtro do blog,
o modal e o hover e o foco de botões e cards. Nenhuma diferença visível.

## Pendências conhecidas

- O link do Spotify foi retirado do rodapé: não há um perfil oficial da ASSIM confirmado.
- Imagens de fundo (associados, blog, ícones) estão no CSS como `url("/assets/...")`; no Webflow,
  ou se troca o endereço, ou viram imagens nativas.
