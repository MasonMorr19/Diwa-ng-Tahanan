// Overlap test: no two pieces of text may sit on top of each other in any room or any of
// the six modules, on a desktop (1366px) or a phone (390px), at the default text size and A+.
// It looks at every visible line of text (map name labels and SVG labels included), skips
// text that is folded away or scrolled out of its box, and fails if two lines cross.
//   node app/tests/overlap.js        (after: python app/build_data.py)
const path = require('path');
const { chromium } = require('playwright');

const WEB = path.resolve(__dirname, '..', 'web');
const INDEX = 'file://' + path.join(WEB, 'index.html');
const SIX = 'file://' + path.join(WEB, 'tahanan-app.html');
const ROUTES = ['', 'drill', 'forge', 'voice', 'study', 'study/S01%20Rose%20and%20the%20markers', 'exercises', 'nest',
  'nest?p=Pilipinas', 'nest?p=USA', 'map', 'pegs', 'baybayin', 'phrases', 'rehiyon', 'kultura', 'grammar', 'words',
  'rose', 'search?q=kain', 'balagtasan', 'rasad', 'butas', 'saksi', 'puno', 'larawan'];
const MODULES = ['mod-palace', 'mod-genii', 'mod-walk', 'mod-chain', 'mod-wheels', 'mod-pegs', 'mod-gulong', 'mod-gulong:pihit', 'mod-gulong:hagdan', 'mod-gulong:pintuan'];
const WIDTHS = [1366, 390];
const SIZES = ['1.15', '1.75'];

function crossings() {
  const shown = (el) => { const cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; };
  const folded = (el) => { const d = el.closest('details:not([open])'); return d && !(el.closest('summary') && el.closest('summary').parentElement === d); };
  const boxes = [];
  document.querySelectorAll('body *').forEach((el) => {
    if (el.closest('.leaflet-container') && !el.closest('.leaflet-tooltip')) return;
    if (!shown(el) || folded(el)) return;
    // the visible window of this element: its scrolling or clipping parents cut it
    let cl = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 };
    for (let q = el; q && q !== document.body; q = q.parentElement) {
      const cs = getComputedStyle(q);
      if (cs.overflowX !== 'visible' || cs.overflowY !== 'visible') { const k = q.getBoundingClientRect(); cl = { l: Math.max(cl.l, k.left), t: Math.max(cl.t, k.top), r: Math.min(cl.r, k.right), b: Math.min(cl.b, k.bottom) }; }
    }
    el.childNodes.forEach((n) => {
      if (n.nodeType !== 3 || !n.textContent.trim()) return;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const r0 of rg.getClientRects()) {
        const r = { l: Math.max(r0.left, cl.l), t: Math.max(r0.top, cl.t), r: Math.min(r0.right, cl.r), b: Math.min(r0.bottom, cl.b) };
        if (r.r - r.l >= 2 && r.b - r.t >= 2) boxes.push({ el, r, txt: n.textContent.trim().slice(0, 30) });
      }
    });
  });
  const out = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    if (a.el === b.el) continue;
    const w = Math.min(a.r.r, b.r.r) - Math.max(a.r.l, b.r.l), h = Math.min(a.r.b, b.r.b) - Math.max(a.r.t, b.r.t);
    if (w > 3 && h > 4) out.push(`"${a.txt}" on "${b.txt}"`);
  }
  return out;
}

(async () => {
  const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const errors = [];
  for (const fz of SIZES) for (const width of WIDTHS) {
    const ctx = await browser.newContext({ viewport: { width, height: 900 } });
    await ctx.addInitScript((f) => localStorage.setItem('diwa-text-size', f), fz);
    const page = await ctx.newPage();
    await page.route(/^https?:/, (r) => r.abort());
    for (const r of ROUTES) {
      await page.goto(INDEX + '#/' + r);
      await page.waitForTimeout(r === 'map' ? 1500 : 400);
      const o = await page.evaluate(crossings);
      if (o.length) errors.push(`#/${r} at ${width}px, text ${fz}: ${o.length} (${o.slice(0, 3).join('; ')})`);
    }
    await page.goto(SIX); await page.waitForTimeout(500);
    for (const mod of MODULES) {
      await page.evaluate((t) => { const [m, pane] = t.split(':'); const b = document.querySelector(`[data-target="${m}"]`); if (b) b.click(); if (pane) { const q = document.querySelector(`[data-gpane="${pane}"]`); if (q) q.click(); } }, mod);
      await page.waitForTimeout(400);
      const o = await page.evaluate(crossings);
      if (o.length) errors.push(`six modules ${mod} at ${width}px, text ${fz}: ${o.length} (${o.slice(0, 3).join('; ')})`);
    }
    await ctx.close();
  }
  await browser.close();
  if (errors.length) { console.error('Text that overlaps other text:\n' + errors.join('\n')); process.exit(1); }
  console.log(`No overlapping text in ${ROUTES.length} rooms and ${MODULES.length} modules at ${WIDTHS.join(' and ')}px, text sizes ${SIZES.join(' and ')}.`);
})();
