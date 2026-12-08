// Reads the live per-gram gold rates from aarvinesjewells.com/gold-rate-today.
// The page is JS-rendered, so plain curl/WebFetch returns nothing; Playwright works.
// Usage: node get_gold_rate.js            -> prints JSON {"24K":..,"22K":..,"18K":..,"14K":..,"updated":"..."}
// Playwright is pre-installed in the cloud sandbox: require('playwright') works from any directory.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  try {
    const p = await b.newPage();
    // 'networkidle' is flaky on this site (analytics keeps connections open), so wait for the ticker text itself
    await p.goto('https://aarvinesjewells.com/gold-rate-today', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await p.waitForFunction(() => /GOLD 18K: ₹[\d,]+/.test(document.body.innerText), null, { timeout: 40000 });
    await p.waitForTimeout(1500);
    const t = await p.innerText('body');
    const out = {};
    for (const k of ['24K', '22K', '18K', '14K', '9K']) {
      const m = t.match(new RegExp('GOLD ' + k + ': ₹([\\d,]+)'));
      if (m) out[k] = parseInt(m[1].replace(/,/g, ''), 10);
    }
    const u = t.split('\n').find(l => /^Updated:/.test(l));
    out.updated = u ? u.replace(/^Updated:\s*/, '') : null;
    console.log(JSON.stringify(out));
    if (!out['18K'] && !out['14K']) process.exit(2);
  } finally { await b.close(); }
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
