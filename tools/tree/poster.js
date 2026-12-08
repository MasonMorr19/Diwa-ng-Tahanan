#!/usr/bin/env node
/* Puno poster for Obsidian: draws the Tagalog Tree with the app's own drawing code
 * (app/web/rooms.js, window.DIWA_PUNO.svg) and writes TAHANAN Vault/puno/Puno.svg.
 * The note puno/Tagalog Tree.md embeds it with ![[Puno.svg]].
 * Needs app/data/app_data.json (run app/build_data.py first) for the loci (the roots).
 * No season, no selection, Balete vines on: the same file every run.
 *   node tools/tree/poster.js           write the SVG
 *   node tools/tree/poster.js --check   fail if the SVG is out of date
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.resolve(__dirname, '..', '..');
const OUT = path.join(ROOT, 'TAHANAN Vault', 'puno', 'Puno.svg');
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'app', 'data', 'app_data.json'), 'utf8'));
const T = data.tree;
if (!T || !T.branches) throw new Error('no tree in app_data.json: run tools/tree/grow.py and app/build_data.py');
const noop = () => {};
const ctx = { console, window: {}, document: { addEventListener: noop, querySelector: () => null, createElement: () => ({}), head: { appendChild: noop } } };
ctx.window.document = ctx.document;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(ROOT, 'app', 'web', 'rooms.js'), 'utf8'), ctx);
const P = ctx.window.DIWA_PUNO;
if (!P) throw new Error('rooms.js did not expose window.DIWA_PUNO');
const loci = (data.loci || []).map((l) => ({ name: l.name, theme: l.theme || '' }));
let svg = P.svg(T, loci, '', P.net(T), true, {});
const STYLE = `<style>
.p-badge circle{fill:#172038;stroke:#c6a15b;stroke-width:1.5}
.p-badge text{fill:#f1ead9;font:600 12px ui-monospace,Consolas,monospace}
.p-rose{fill:#d98a9a;font:italic 20px Georgia,serif}
.p-crown{fill:#e6c374;font:italic 22px Georgia,serif;letter-spacing:.08em}
.p-vine{opacity:.32}
.p-title{fill:#f1ead9;font:600 26px Georgia,serif}
.p-sub{fill:#a9a798;font:15px system-ui,sans-serif}
</style>`;
const pct = Math.round(100 * T.have / T.target);
const words = T.branches.reduce((s, b) => s + b.twigs.reduce((a, t) => a + t.words.length, 0), 0);
svg = svg
  .replace(/^<svg id="punoSvg" viewBox="0 0 1000 1000"/, '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1080" viewBox="0 -80 1000 1080"')
  .replace(/^(<svg[^>]*>)/, `$1${STYLE}<rect x="0" y="-80" width="1000" height="1080" fill="#0b111c"/>`
    + `<text x="40" y="-40" class="p-title">Puno ng Tagalog · the Tagalog Tree</text>`
    + `<text x="40" y="-14" class="p-sub">${words} words on 97 twigs · ${pct}% of the estimated tree · made by tools/tree/poster.js</text>`);
svg = svg.replace(/ (data-[a-z]+)="[^"]*"/g, '').replace(/ class="p-(bough|twig|root|trunk)( on)?"/g, '') + '\n';
if (process.argv.includes('--check')) {
  const old = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8') : '';
  if (old !== svg) { console.error('Puno.svg is out of date: run node tools/tree/poster.js'); process.exit(1); }
  console.log('Puno.svg is up to date');
} else {
  fs.writeFileSync(OUT, svg);
  console.log(`wrote ${path.relative(ROOT, OUT)} (${svg.length} bytes)`);
}
