# Regras que não viraram classe simples

Ficam em `css/custom-code.css`, para colar no Custom code do site (ou refazer como Interaction no Designer). `verificar.py` não cobra este arquivo.

| Seletor original | Regra no Webflow | Motivo |
|---|---|---|
| `*` | `box-sizing: border-box` | seletor universal (vinha de `.as-root *`): o Designer não estiliza `*` |
| `.as-nav__item:hover > .as-nav__sub` | `.nav-item:hover > .nav-sub` | estado (hover/foco) no elemento pai muda o filho |
| `.as-nav__item:focus-within > .as-nav__sub` | `.nav-item:focus-within > .nav-sub` | estado (hover/foco) no elemento pai muda o filho |
| `.as-search input::placeholder` | `.section-input-grow-1::placeholder` | pseudo-elemento ::placeholder (o Designer não cria) |
| `.as-nav__item > a::after` | `.nav-link-dropdown::after` | pseudo-elemento ::after (o Designer não cria) |
| `header[data-menu="open"] .as-nav__item > a::after` | `.nav-link-dropdown.is-open::after` | pseudo-elemento ::after (o Designer não cria) |
| `.as-artist:hover .as-artist__photo` | `.artist:hover .artist-photo` | estado (hover/foco) no elemento pai muda o filho |
| `.as-artist:focus-within .as-artist__photo` | `.artist:focus-within .artist-photo` | estado (hover/foco) no elemento pai muda o filho |
| `.as-artist::before` | `.artist::before` | pseudo-elemento ::before (o Designer não cria) |
| `.h-89eb25:hover (--z)` | `.instagram-link:hover .instagram-box` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-joelma` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-claudio-infante` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-juno-moraes` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-kelpo-gils` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-samyra-show` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-thalma-de-freitas` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.h-89eb25:hover (--z)` | `.quem-esta-com-a-assim-stack-grow-0:hover .quem-esta-com-a-assim-layer-marcus-viana` | zoom da foto ao passar o mouse no card: o estado do pai muda o filho |
| `.checklist li::marker` | `.item::marker` | pseudo-elemento ::marker (o Designer não cria) |
| `.norma__list li::marker` | `.norma-item::marker` | pseudo-elemento ::marker (o Designer não cria) |
| `.as-legacy input[type="search"]::placeholder` | `.servicos-input::placeholder` | pseudo-elemento ::placeholder (o Designer não cria) |
| `.diverge__axis::before` | `.diverge-axis::before` | pseudo-elemento ::before (o Designer não cria) |
| `@media (prefers-reduced-motion: reduce)` | `(mantido como está)` | media query que não é de largura: o Webflow só tem os breakpoints |

Também ficam fora do Designer, como estilos de tag (`css/_tags.css`): `body` (fonte, cor, margem, fundo), `a` (cor herdada), `img` (largura máxima) e `html` (rolagem suave). O `box-sizing: border-box` de todos os elementos já é o padrão do Webflow.
