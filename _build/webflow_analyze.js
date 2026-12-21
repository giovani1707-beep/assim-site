// Cascade analyser for the Webflow export (webflow_export.py).
// For every element of a page it computes which declarations win, using the site's CSS with the
// :root variables already replaced by their values:
//   - per Webflow breakpoint (base, 991, 767, 479),
//   - per own pseudo-state (:hover, :focus, :focus-visible, :focus-within, :active),
//   - per JS state ("families": menu open, language EN, pressed chip, current link, revealed,
//     hidden, tooltip on), by switching the DOM to that state and computing again.
// Rules that cannot become a single class (state on an ancestor, pseudo-elements, media other
// than max-width) are reported separately, matched to the elements they hit.
// Usage: node webflow_analyze.js <base-url> <flat-css-file> <out-dir> page.html [page.html ...]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [, , BASE, CSSFILE, OUTDIR, ...PAGES] = process.argv;

function inPage(css) {
  const STATES = ['hover', 'focus-visible', 'focus-within', 'focus', 'active'];
  const BUCKETS = [['base', 1e9], ['991', 991], ['767', 767], ['479', 479]];
  const stRx = /:(hover|focus-visible|focus-within|focus|active)(?![\w-])/g;
  const stTest = /:(hover|focus-visible|focus-within|focus|active)(?![\w-])/;
  const peRx = /::?(before|after|marker|placeholder|selection|-webkit-[\w-]+)(?![\w-])/;

  document.querySelectorAll('link[rel=stylesheet], style').forEach(l => l.remove());
  const st = document.createElement('style');
  st.textContent = css;
  document.head.appendChild(st);
  const tip = document.createElement('div');
  tip.className = 'tip';
  tip.setAttribute('role', 'tooltip');
  tip.setAttribute('data-wf-tip', '');
  document.body.appendChild(tip);

  const split = (s, ch) => {           // split on ch outside () and []
    const out = []; let d = 0, cur = '';
    for (const c of s) {
      if (c === '(' || c === '[') d++;
      if (c === ')' || c === ']') d--;
      if (c === ch && d === 0) { out.push(cur); cur = ''; } else cur += c;
    }
    out.push(cur);
    return out.map(x => x.trim()).filter(Boolean);
  };
  const compounds = sel => {           // [{comb, comp}]
    const out = []; let d = 0, cur = '', comb = '';
    const s = sel.replace(/\s*([>+~])\s*/g, ' $1 ').trim();
    const toks = []; let t = '';
    for (const c of s) {
      if (c === '(' || c === '[') d++;
      if (c === ')' || c === ']') d--;
      if (c === ' ' && d === 0) { toks.push(t); t = ''; } else t += c;
    }
    toks.push(t);
    for (const tk of toks.filter(Boolean)) {
      if ('>+~'.includes(tk)) { comb = tk; continue; }
      out.push({ comb: out.length ? (comb || ' ') : '', comp: tk });
      comb = '';
    }
    return out;
  };
  const join = cs => cs.map((c, i) => (i ? (c.comb === ' ' ? ' ' : ' ' + c.comb + ' ') : '') + c.comp).join('');
  const spec = sel => {
    let a = 0, b = 0, c = 0;
    let s = sel.replace(/:(not|is|has)\(([^()]*(\([^()]*\))?[^()]*)\)/g, (m, f, inner) => {
      const best = split(inner, ',').map(spec).sort((x, y) => (x[0] - y[0]) || (x[1] - y[1]) || (x[2] - y[2])).pop() || [0, 0, 0];
      a += best[0]; b += best[1]; c += best[2]; return '';
    }).replace(/:where\([^)]*\)/g, '');
    s = s.replace(/\[[^\]]*\]/g, () => { b++; return ''; });
    s = s.replace(/::[\w-]+/g, () => { c++; return ''; });
    s = s.replace(/#[\w-]+/g, () => { a++; return ''; });
    s = s.replace(/\.[\w-]+/g, () => { b++; return ''; });
    s = s.replace(/:[\w-]+(\([^)]*\))?/g, () => { b++; return ''; });
    (s.match(/(^|[\s>+~])([a-zA-Z][\w-]*)/g) || []).forEach(() => c++);
    return [a, b, c];
  };
  const cmp = (x, y) => (x.spec[0] - y.spec[0]) || (x.spec[1] - y.spec[1]) || (x.spec[2] - y.spec[2]) || (x.order - y.order);

  const rules = [], anc = [], pseudo = [], other = [], tags = [];
  let order = 0;
  const declsOf = r => {
    const d = [];
    for (let i = 0; i < r.style.length; i++) {
      const p = r.style[i];
      d.push([p, r.style.getPropertyValue(p).trim(), r.style.getPropertyPriority(p) === 'important']);
    }
    return d;
  };
  const walk = (r, mw) => {
    if (r instanceof CSSMediaRule) {
      const m = r.conditionText.match(/^\(max-width:\s*(\d+)px\)$/);
      if (!m) { other.push({ media: r.conditionText, css: [...r.cssRules].map(x => x.cssText) }); return; }
      [...r.cssRules].forEach(x => walk(x, +m[1]));
      return;
    }
    if (r instanceof CSSFontFaceRule) { other.push({ fontface: r.cssText }); return; }
    if (!(r instanceof CSSStyleRule)) { other.push({ css: r.cssText }); return; }
    const decls = declsOf(r);
    const o = order++;
    for (const sel of split(r.selectorText, ',')) {
      if (/^(html|body|a|img|:root|\*|\*::before|\*::after|\.as-root|\.as-root \*)$/.test(sel) || /^\*\s*,/.test(sel)) {
        tags.push({ sel, decls, mw, order: o }); continue;
      }
      if (peRx.test(sel)) {
        const m = sel.match(peRx);
        const base = sel.slice(0, m.index).replace(stRx, '') || '*';
        const states = (sel.slice(0, m.index).match(stRx) || []).map(x => x.slice(1));
        pseudo.push({ sel, base, pe: m[0].replace(/^:(?!:)/, '::'), states, decls, mw, order: o, spec: spec(sel) });
        continue;
      }
      const cs = compounds(sel);
      const k = cs.slice(0, -1).findIndex(c => stTest.test(c.comp));
      if (k >= 0) {
        const states = cs[k].comp.match(stRx).map(x => x.slice(1));
        const clean = cs.map((c, i) => i === k ? { ...c, comp: c.comp.replace(stRx, '') || '*' } : c);
        anc.push({ sel, k, states, base: join(clean), prefix: join(clean.slice(0, k + 1)), comb: cs[k + 1].comb, decls, mw, order: o, spec: spec(sel) });
        continue;
      }
      const last = cs[cs.length - 1].comp;
      const states = (last.match(stRx) || []).map(x => x.slice(1));
      const lastClean = last.replace(stRx, '') || '*';
      const base = join([...cs.slice(0, -1), { comb: cs[cs.length - 1].comb, comp: lastClean }]);
      rules.push({ sel, base, states, decls, mw, order: o, spec: spec(sel) });
    }
  };
  [...st.sheet.cssRules].forEach(r => walk(r, null));

  const els = [...document.body.querySelectorAll('*')].filter(e => !['SCRIPT', 'STYLE', 'TEMPLATE'].includes(e.tagName));
  els.forEach((e, i) => e.setAttribute('data-wf-i', i));

  const cands = new Map();
  const refresh = list => list.forEach(e => cands.set(e, rules.filter(r => { try { return e.matches(r.base); } catch (x) { return false; } })));
  const zOf = e => (getComputedStyle(e).getPropertyValue('--z') || '').trim() || '1';
  const cascade = (e, bw, stset) => {
    const app = cands.get(e).filter(r => (r.mw == null || bw <= r.mw) && r.states.every(s => stset.has(s))).sort(cmp);
    const out = {}, imp = {}, raw = {};
    for (const r of app) for (const [p, v, i] of r.decls) {
      if (p.startsWith('--')) continue;
      if (i) { imp[p] = v; raw[p] = v; } else if (!(p in imp)) { out[p] = v; raw[p] = v; }
    }
    const res = { ...out, ...imp };
    const z = zOf(e);
    for (const p in res) if (res[p].includes('var(--z)')) res[p] = res[p].replace(/var\(--z\)/g, z);
    return [res, raw];
  };
  const full = (e, stset) => Object.fromEntries(BUCKETS.map(([b, w]) => [b, cascade(e, w, stset)[0]]));
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

  // neutral DOM: nothing hidden, nothing pressed / current, menu closed, PT, nothing revealed
  const hiddenOrig = els.filter(e => e.hasAttribute('hidden'));
  const pressedOrig = els.filter(e => e.getAttribute('aria-pressed') === 'true');
  const currentOrig = els.filter(e => e.hasAttribute('aria-current')).map(e => [e, e.getAttribute('aria-current')]);
  hiddenOrig.forEach(e => e.removeAttribute('hidden'));
  els.filter(e => e.hasAttribute('aria-pressed')).forEach(e => e.setAttribute('aria-pressed', 'false'));
  currentOrig.forEach(([e]) => e.removeAttribute('aria-current'));
  refresh(els);

  const rec = new Map();
  for (const e of els) {
    const states = [...new Set(cands.get(e).flatMap(r => r.states))];
    const r = { i: +e.dataset.wfI, base: full(e, new Set()), states: {}, fam: {}, varRaw: {} };
    for (const s of states) r.states[s] = full(e, new Set([s]));
    const [, raw] = cascade(e, 1e9, new Set());
    for (const p in raw) if (raw[p].includes('var(--z)')) r.varRaw[p] = raw[p];
    rec.set(e, r);
  }

  const toc = new Set(document.querySelectorAll('.toc a'));
  const hideable = new Set([...hiddenOrig, ...document.querySelectorAll('[data-item],[data-group],[data-empty],[data-more],[data-ico],[data-scrim],[data-tip-target]')]);
  document.querySelectorAll('[aria-controls]').forEach(b => { const t = document.getElementById(b.getAttribute('aria-controls')); t && hideable.add(t); });
  const hdr = document.querySelector('header[data-hdr]');
  const toggles = [...document.querySelectorAll('.as-toggle')];
  const fams = [
    ['is-open', () => hdr ? [hdr, ...hdr.querySelectorAll('*')] : [], on => hdr && hdr.setAttribute('data-menu', on ? 'open' : 'closed')],
    ['is-en', () => toggles.flatMap(t => [t, ...t.querySelectorAll('*')]), on => toggles.forEach(t => t.setAttribute('data-lang', on ? 'en' : 'pt'))],
    ['is-pressed', () => els.filter(e => e.hasAttribute('aria-pressed')), on => els.filter(e => e.hasAttribute('aria-pressed')).forEach(e => e.setAttribute('aria-pressed', on ? 'true' : 'false'))],
    ['is-current', () => els.filter(e => e.tagName === 'A'), on => els.filter(e => e.tagName === 'A').forEach(e => on ? e.setAttribute('aria-current', toc.has(e) ? 'true' : 'page') : e.removeAttribute('aria-current'))],
    ['is-visible', () => els.filter(e => e.hasAttribute('data-reveal')), on => els.filter(e => e.hasAttribute('data-reveal')).forEach(e => e.classList.toggle('in', on))],
    ['is-hidden', () => [...hideable], on => hideable.forEach(e => on ? e.setAttribute('hidden', '') : e.removeAttribute('hidden'))],
    ['is-on', () => [tip], on => tip.classList.toggle('on', on)],
  ];
  const famPseudo = [];
  const pseudoHits = (fam) => {
    for (const p of pseudo) for (const e of els) {
      let ok = false; try { ok = e.matches(p.base); } catch (x) { }
      if (ok) famPseudo.push({ fam, i: +e.dataset.wfI, pe: p.pe, states: p.states, decls: p.decls, mw: p.mw, order: p.order, sel: p.sel });
    }
  };
  pseudoHits('');
  const neutralHits = new Set(famPseudo.map(x => x.i + '|' + x.order));
  for (const [name, list, set] of fams) {
    const L = list();
    if (!L.length) continue;
    set(true);
    refresh(L);
    for (const e of L) {
      const f = full(e, new Set());
      const r = rec.get(e);
      if (!same(f, r.base)) {
        r.fam[name] = f;
        const hs = {};
        for (const s of Object.keys(r.states)) hs[s] = full(e, new Set([s]));
        if (Object.keys(hs).length) r.fam[name + ':states'] = hs;
      }
    }
    const before = famPseudo.length;
    pseudoHits(name);
    famPseudo.splice(before, famPseudo.length - before, ...famPseudo.slice(before).filter(x => !neutralHits.has(x.i + '|' + x.order)));
    set(false);
    refresh(L);
  }

  // ancestor-state rules: (ancestor, state) -> element
  const ancHits = [];
  for (const a of anc) for (const e of els) {
    let ok = false; try { ok = e.matches(a.base); } catch (x) { }
    if (!ok) continue;
    let p = e.parentElement, hit = null;
    while (p) { let m = false; try { m = p.matches(a.prefix); } catch (x) { } if (m) { hit = p; break; } if (a.comb === '>') break; p = p.parentElement; }
    if (hit) ancHits.push({ anc: +hit.dataset.wfI, i: +e.dataset.wfI, states: a.states, comb: a.comb, decls: a.decls, mw: a.mw, sel: a.sel, order: a.order });
  }
  // hover that changes a custom property used by descendants (--z)
  const zHits = [];
  for (const r of rules) {
    if (!r.states.length || !r.decls.some(([p]) => p.startsWith('--'))) continue;
    for (const e of els) {
      let ok = false; try { ok = e.matches(r.base); } catch (x) { }
      if (!ok) continue;
      const vals = Object.fromEntries(r.decls.filter(([p]) => p.startsWith('--')).map(([p, v]) => [p, v]));
      for (const d of e.querySelectorAll('*')) {
        const raw = rec.get(d) && rec.get(d).varRaw;
        if (raw && Object.keys(raw).length) zHits.push({ anc: +e.dataset.wfI, i: +d.dataset.wfI, states: r.states, raw, vals, sel: r.sel });
      }
    }
  }

  restore: {
    hiddenOrig.forEach(e => e.setAttribute('hidden', ''));
    pressedOrig.forEach(e => e.setAttribute('aria-pressed', 'true'));
    currentOrig.forEach(([e, v]) => e.setAttribute('aria-current', v));
  }
  const records = [...rec.values()].map(r => ({ ...r, hidden: hiddenOrig.includes(els[r.i]), pressed: pressedOrig.includes(els[r.i]),
    current: currentOrig.some(([e]) => e === els[r.i]) }));
  return { html: document.body.innerHTML, records, anc: ancHits, pseudo: famPseudo, zHits, other, tags,
    rules: rules.map(r => ({ sel: r.sel, order: r.order })) };
}

(async () => {
  const css = fs.readFileSync(CSSFILE, 'utf8');
  const browser = await chromium.launch();
  for (const p of PAGES) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await page.route('**/site.js*', r => r.abort());
    await page.goto(BASE + p, { waitUntil: 'load' });
    const out = await page.evaluate(inPage, css);
    fs.writeFileSync(path.join(OUTDIR, p.replace(/\//g, '__') + '.json'), JSON.stringify(out));
    await page.close();
    process.stdout.write('.');
  }
  await browser.close();
  process.stdout.write('\n');
})();
