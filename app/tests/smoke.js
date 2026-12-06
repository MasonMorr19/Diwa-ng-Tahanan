// Browser smoke test: open every room of the app from disk with the internet blocked
// (as behind the user's VPN) and fail on any JavaScript error.
//   node app/tests/smoke.js        (after: python app/build_data.py)
const path = require('path');
const { chromium } = require('playwright');

const INDEX = 'file://' + path.resolve(__dirname, '..', 'web', 'index.html');
const ROUTES = ['', 'drill', 'forge', 'voice', 'study', 'exercises', 'nest', 'map', 'pegs', 'baybayin',
  'phrases', 'rehiyon', 'kultura', 'grammar', 'words', 'rose', 'search?q=kain', 'search?q=rose', 'drill?src=phrases', 'drill?src=words', 'drill?src=all&mode=build', 'phrases?quiz=1', 'rehiyon?quiz=1', 'forge?quiz=1'];

(async () => {
  const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(`${page.url().split('#')[1] || '/'}: ${e.message}`));
  await page.route(/^https?:/, (r) => r.abort());
  for (const r of ROUTES) {
    await page.goto(INDEX + '#/' + r);
    await page.waitForTimeout(r === 'map' ? 1500 : 400);
    const text = (await page.locator('#view').innerText()).trim();
    if (!text) errors.push(`#/${r}: the room is empty`);
    console.log(`ok  #/${r.padEnd(16)} ${text.split('\n')[0].slice(0, 60)}`);
  }
  // the map must draw offline from the bundled shapes
  await page.goto(INDEX + '#/map'); await page.waitForTimeout(1500);
  const shapes = await page.locator('#mapBox path.leaflet-interactive').count();
  if (shapes < 50) errors.push(`#/map: only ${shapes} shapes drawn offline`);
  // progress survives a reload
  await page.goto(INDEX + '#/study'); await page.waitForTimeout(400);
  const box = page.locator('[data-t]').first();
  if (await box.count()) {
    await box.check(); await page.reload(); await page.waitForTimeout(400);
    if (!(await page.locator('[data-t]').first().isChecked())) errors.push('#/study: tick was not saved');
  }
  await browser.close();
  if (errors.length) { console.error('\nFAILED\n' + errors.join('\n')); process.exit(1); }
  console.log(`\nAll ${ROUTES.length} rooms opened offline without errors; map drew ${shapes} shapes.`);
})();
