// Screenshot every .tile in tiles.html as tile-NN.png (1080x1350, Instagram 4:5). Fails loudly if a tile overflows.
// node tools/monthsary/render.js <tiles.html> <outdir>
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [src, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 1400 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(src));
  await page.evaluate(() => document.fonts.ready);
  // A tile overflows if its content runs past the bottom, or the last block before the Rose band hits it.
  const bad = await page.$$eval('.tile', ts => ts.filter(t => {
    if (t.scrollHeight > t.clientHeight + 1) return true;
    const band = t.querySelector('.rose');
    const prev = band && band.previousElementSibling;
    const tr = t.getBoundingClientRect();
    if (prev && !t.classList.contains('cover') && prev.getBoundingClientRect().bottom > band.getBoundingClientRect().top - 10) return true;
    return [...t.querySelectorAll('.t,.e,h1,.sub,.note,.script')].some(c => c.scrollWidth > c.clientWidth + 1 || c.getBoundingClientRect().right > tr.right + 1);
  }).map(t => t.id));
  const tiles = await page.$$('.tile');
  for (const [i, t] of tiles.entries()) {
    await t.screenshot({ path: path.join(out, `tile-${String(i + 1).padStart(2, '0')}.png`) });
  }
  await browser.close();
  if (bad.length) { console.error('Overflowing tiles: ' + bad.join(', ')); process.exit(1); }
  console.log(`${tiles.length} PNG tiles -> ${out}`);
})();
