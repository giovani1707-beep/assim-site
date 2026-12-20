// Renders a prepared Claude Design bundle (see unbundle.py) in Chromium and prints, as JSON,
// the rendered page container and the hover rules the engine generated for style-hover.
// Usage: node unbundle_render.js http://localhost:8765/_render_index.html
const { chromium } = require('playwright');

(async () => {
  const url = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.waitForSelector('section[data-screen-label]', { timeout: 30000 });
  await page.waitForTimeout(800);
  const out = await page.evaluate(() => {
    const hover = {};
    for (const sh of document.styleSheets) {
      let rules = [];
      try { rules = [...sh.cssRules]; } catch (e) { continue; }
      for (const r of rules) {
        const m = r.selectorText && r.selectorText.match(/^\.(scp\w+):hover$/);
        if (m) hover[m[1]] = r.style.cssText;
      }
    }
    const header = document.querySelector('header[data-screen-label]');
    const container = header.parentElement;
    return { hover, container: container.outerHTML, title: document.title };
  });
  out.errors = errors;
  process.stdout.write(JSON.stringify(out));
  await browser.close();
})();
