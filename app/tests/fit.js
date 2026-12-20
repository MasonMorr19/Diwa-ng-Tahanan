// Screen-fit test: every room of the app and every one of the six modules must fit
// the window on phones and tablets, at the default text size and the largest one (A+).
// Nothing may stick out sideways, so the page never needs to be dragged left and right.
//   node app/tests/fit.js        (after: python app/build_data.py)
const path = require('path');
const { chromium } = require('playwright');

const WEB = path.resolve(__dirname, '..', 'web');
const INDEX = 'file://' + path.join(WEB, 'index.html');
const SIX = 'file://' + path.join(WEB, 'tahanan-app.html');
const ROUTES = ['', 'drill', 'forge', 'voice', 'study', 'exercises', 'nest', 'map', 'pegs', 'baybayin',
  'phrases', 'rehiyon', 'kultura', 'grammar', 'words', 'rose', 'search?q=kain', 'balagtasan', 'rasad', 'butas', 'saksi', 'puno', 'larawan', 'larawan/Pasig', 'puno/03', 'puno/poster'];
const MODULES = ['mod-palace', 'mod-genii', 'mod-walk', 'mod-chain', 'mod-wheels', 'mod-pegs', 'mod-gulong', 'mod-gulong:pihit', 'mod-gulong:hagdan', 'mod-gulong:pintuan'];
const WIDTHS = [320, 375, 412, 768];
const SIZES = ['1.15', '1.75'];

// The real width of the page with the safety clip switched off, and what sticks out.
function measure() {
  const st = document.createElement('style');
  st.textContent = 'body{overflow-x:visible!important}';
  document.head.appendChild(st);
  const W = document.documentElement.clientWidth, sw = document.documentElement.scrollWidth;
  const out = [];
  if (sw > W + 1) document.querySelectorAll('body *').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.right <= W + 1 || !r.width) return;
    for (let q = el.parentElement; q; q = q.parentElement) {
      const o = getComputedStyle(q).overflowX;
      if (o === 'auto' || o === 'scroll' || o === 'hidden') return;
    }
    out.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className ? '.' + el.className.split(' ')[0] : ''));
  });
  st.remove();
  return { W, sw, out: out.slice(0, 4) };
}

(async () => {
  const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const errors = [];
  for (const fz of SIZES) for (const width of WIDTHS) {
    const ctx = await browser.newContext({ viewport: { width, height: 800 }, isMobile: true, hasTouch: true });
    await ctx.addInitScript((f) => localStorage.setItem('diwa-text-size', f), fz);
    const page = await ctx.newPage();
    await page.route(/^https?:/, (r) => r.abort());
    for (const r of ROUTES) {
      await page.goto(INDEX + '#/' + r);
      await page.waitForTimeout(r === 'map' ? 1200 : 300);
      const m = await page.evaluate(measure);
      if (m.sw > m.W + 1) errors.push(`#/${r} at ${width}px, text ${fz}: ${m.sw}px wide (${m.out.join(', ')})`);
    }
    await page.goto(SIX); await page.waitForTimeout(500);
    for (const mod of MODULES) {
      await page.evaluate((t) => { const [m, pane] = t.split(':'); const b = document.querySelector(`[data-target="${m}"]`); if (b) b.click(); if (pane) { const q = document.querySelector(`[data-gpane="${pane}"]`); if (q) q.click(); } }, mod);
      await page.waitForTimeout(300);
      const m = await page.evaluate(measure);
      if (m.sw > m.W + 1) errors.push(`six modules ${mod} at ${width}px, text ${fz}: ${m.sw}px wide (${m.out.join(', ')})`);
    }
    await ctx.close();
  }
  // Laptop and desktop headers: the A- / A+ buttons sit on the same line as the second row of rooms,
  // never on a line of their own (a new main room once pushed them down).
  for (const width of [1024, 1280, 1366, 1440, 1920]) for (const fz of SIZES) {
    const ctx = await browser.newContext({ viewport: { width, height: 800 } });
    await ctx.addInitScript((f) => localStorage.setItem('diwa-text-size', f), fz);
    const page = await ctx.newPage();
    await page.route(/^https?:/, (r) => r.abort());
    await page.goto(INDEX + '#/puno'); await page.waitForTimeout(300);
    const h = await page.evaluate(() => {
      const mid = (el) => { const r = el.getBoundingClientRect(); return r.top + r.height / 2; };
      const btn = document.querySelector('.textsize'), links = [...document.querySelectorAll('#tabs2 a')];
      return { b: mid(btn), rows: [...new Set(links.map((a) => Math.round(mid(a))))] };
    });
    if (!h.rows.some((y) => Math.abs(y - h.b) < 12)) errors.push(`header at ${width}px, text ${fz}: A- / A+ on a line of their own (buttons at ${Math.round(h.b)}, room rows at ${h.rows.join(', ')})`);
    await ctx.close();
  }
  await browser.close();
  if (errors.length) { console.error('Rooms wider than the screen:\n' + errors.join('\n')); process.exit(1); }
  console.log(`All ${ROUTES.length} rooms and ${MODULES.length} modules fit at ${WIDTHS.join(', ')}px and text sizes ${SIZES.join(' and ')}.`);
})();
