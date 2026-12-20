"""Status block "sistema aberto/fechado para alterações" in cronograma-de-repasses.html (idempotent).

The section is ready, but the periods are not defined yet. To turn it on, edit the
STATUS_SISTEMA object in the page (or here, and run this script again):

    configurado: true,
    fechado: [ { inicio: '2027-01-10', fim: '2027-01-20' } ]   // dates as AAAA-MM-DD, both days included

While `configurado` is false the block shows a neutral "Em breve" message.
With it on, the block shows "aberto" or "fechado" for today's date, with the period.
All the visible text is HTML (so /en gets translated by i18n_build); the script only picks
which state to show and writes the dates in the page language.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell import SITE

PAGE = os.path.join(SITE, "cronograma-de-repasses.html")
CSS = os.path.join(SITE, "assets", "css", "assim.css")

CONFIG = """var STATUS_SISTEMA = {
  // Mude para true quando os períodos estiverem definidos.
  configurado: false,
  // Períodos em que o sistema fica FECHADO para alterações (AAAA-MM-DD, os dois dias incluídos).
  fechado: [
    // { inicio: '2027-01-10', fim: '2027-01-20' },
  ]
};"""

BLOCK = '''<!-- status-sistema-v1 -->
<section class="section" id="status-do-sistema" style="padding-bottom:0;scroll-margin-top:140px"><div class="wrap">
  <div class="sys-status on-sunken" data-sys-status data-reveal>
    <span class="sys-status__dot" aria-hidden="true"></span>
    <div class="stack" style="gap:6px">
      <span class="as-chip as-chip--eyebrow" style="align-self:flex-start">Status do sistema</span>
      <div data-sys-state="pendente"><h2 class="h3">Em breve</h2><p class="body">Aqui você vai ver se o sistema está aberto ou fechado para alterações em cada período.</p></div>
      <div data-sys-state="aberto" hidden><h2 class="h3">Sistema aberto para alterações</h2><p class="body" data-sys-next hidden>Próximo fechamento: de <span data-sys-ini></span> a <span data-sys-fim></span>.</p></div>
      <div data-sys-state="fechado" hidden><h2 class="h3">Sistema fechado para alterações</h2><p class="body">Fechado de <span data-sys-ini></span> a <span data-sys-fim></span>. Os pedidos de alteração voltam a ser aceitos depois desse período.</p></div>
    </div>
  </div>
</div></section>
<script>
''' + CONFIG + '''
(function () {
  var box = document.querySelector('[data-sys-status]');
  if (!box || !STATUS_SISTEMA.configurado) return;
  var lang = document.documentElement.lang || 'pt-BR';
  function d(s) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function fmt(s) { return d(s).toLocaleDateString(lang, { day: 'numeric', month: 'long' }); }
  var hoje = new Date(); hoje.setHours(0, 0, 0, 0);
  var lista = (STATUS_SISTEMA.fechado || []).slice().sort(function (a, b) { return d(a.inicio) - d(b.inicio); });
  var atual = null, proximo = null;
  lista.forEach(function (p) {
    if (d(p.inicio) <= hoje && hoje <= d(p.fim)) atual = atual || p;
    else if (d(p.inicio) > hoje) proximo = proximo || p;
  });
  var estado = atual ? 'fechado' : 'aberto', periodo = atual || proximo;
  box.querySelectorAll('[data-sys-state]').forEach(function (el) { el.hidden = el.getAttribute('data-sys-state') !== estado; });
  var alvo = box.querySelector('[data-sys-state="' + estado + '"]');
  if (periodo) {
    alvo.querySelector('[data-sys-ini]').textContent = fmt(periodo.inicio);
    alvo.querySelector('[data-sys-fim]').textContent = fmt(periodo.fim);
    var nx = alvo.querySelector('[data-sys-next]'); if (nx) nx.hidden = false;
  }
  box.classList.remove('on-sunken');
  box.classList.add(atual ? 'on-orange-soft' : 'on-green-soft');
  box.setAttribute('data-state', estado);
})();
</script>
<!-- /status-sistema-v1 -->
'''

s = open(PAGE, encoding="utf-8").read()
m = re.search(r"<!-- status-sistema-v1 -->.*?<!-- /status-sistema-v1 -->\n", s, re.S)
if m:
    # keep the periods already filled in the page
    old_cfg = re.search(r"var STATUS_SISTEMA = \{.*?\n\};", m.group(0), re.S).group(0)
    block = BLOCK.replace(CONFIG, old_cfg)
    s = s[:m.start()] + block + s[m.end():]
else:
    anchor = s.index('<nav class="toc subnav"')
    end = s.index("</nav>", anchor) + len("</nav>\n")
    s = s[:end] + "\n" + BLOCK + s[end:]
open(PAGE, "w", encoding="utf-8").write(s)

css = open(CSS, encoding="utf-8").read()
if "/* sys-status (cronograma-de-repasses) */" not in css:
    css = css.rstrip("\n") + "\n\n/* sys-status (cronograma-de-repasses) */\n" + (
        ".sys-status { border-radius: var(--radius-lg); padding: var(--space-6); display: flex; gap: var(--space-4); align-items: flex-start; }\n"
        ".sys-status__dot { flex: none; width: 14px; height: 14px; margin-top: 8px; border-radius: 999px; background: var(--ink-muted); }\n"
        ".sys-status[data-state=\"aberto\"] .sys-status__dot { background: var(--green-600); box-shadow: 0 0 0 4px rgba(255,255,255,.6); }\n"
        ".sys-status[data-state=\"fechado\"] .sys-status__dot { background: var(--orange-600); box-shadow: 0 0 0 4px rgba(255,255,255,.6); }\n"
        ".sys-status .h3, .sys-status .body { margin: 0; }\n")
    open(CSS, "w", encoding="utf-8").write(css + "\n")
print("ok")
