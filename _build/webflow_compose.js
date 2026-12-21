// Longhand declarations -> cssText with shorthands recomposed by Chromium (webflow_export.py).
// Usage: node webflow_compose.js in.json out.json
const fs = require('fs');
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  const d = JSON.parse(fs.readFileSync(process.argv[2]));
  const r = await p.evaluate(d => d.map(m => {
    const e = document.createElement('div');
    for (const k in m) e.style.setProperty(k, m[k]);
    return e.style.cssText;
  }), d);
  fs.writeFileSync(process.argv[3], JSON.stringify(r));
  await b.close();
})();
