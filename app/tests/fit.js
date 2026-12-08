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
  'phrases', 'rehiyon', 'kultura', 'grammar', 'words', 'rose', 'search?q=kain', 'balagtasan', 'puno', 'puno/03', 'puno/poster'];
const MODULES = ['mod-palace', 'mod-genii', 'mod-walk', 'mod-chain', 'mod-wheels', 'mod-pegs'];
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
      await page.evaluate((t) => { const b = document.querySelector(`[data-target="${t}"]`); if (b) b.click(); }, mod);
      await page.waitForTimeout(300);
      const m = await page.evaluate(measure);
      if (m.sw > m.W + 1) errors.push(`six modules ${mod} at ${width}px, text ${fz}: ${m.sw}px wide (${m.out.join(', ')})`);
    }
    await ctx.close();
  }
  await browser.close();
  if (errors.length) { console.error('Rooms wider than the screen:\n' + errors.join('\n')); process.exit(1); }
  console.log(`All ${ROUTES.length} rooms and ${MODULES.length} modules fit at ${WIDTHS.join(', ')}px and text sizes ${SIZES.join(' and ')}.`);
})();
