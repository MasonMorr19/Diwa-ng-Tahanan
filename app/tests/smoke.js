// Browser smoke test: open every room of the app from disk with the internet blocked
// (as behind the user's VPN) and fail on any JavaScript error.
//   node app/tests/smoke.js        (after: python app/build_data.py)
const path = require('path');
const { chromium } = require('playwright');

const INDEX = 'file://' + path.resolve(__dirname, '..', 'web', 'index.html');
const ROUTES = ['', 'drill', 'forge', 'voice', 'study', 'exercises', 'nest', 'map', 'pegs', 'baybayin',
  'phrases', 'rehiyon', 'kultura', 'grammar', 'words', 'rose', 'search?q=kain', 'search?q=rose', 'drill?src=phrases', 'drill?src=words', 'drill?src=all&mode=build', 'phrases?quiz=1', 'rehiyon?quiz=1', 'forge?quiz=1', 'puno', 'larawan', 'larawan/Pasig', 'puno/23', 'puno/poster', 'pintuan', 'tingin'];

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
  if (!(await page.evaluate(() => !!(window.DIWA_BRGY && window.DIWA_BRGY.features.length > 1000)))) errors.push('#/map: barangay outlines did not load');
  // pook open from the map and their note opens with learn-more links
  await page.goto(INDEX + '#/map?pook=Kapitolyo'); await page.waitForTimeout(1500);
  const brgy = await page.locator('.leaflet-brgy-pane canvas').count();
  if (!brgy) errors.push('#/map?pook=: barangay outlines not drawn at zoom 12');
  await page.locator('#pook-Kapitolyo [data-note="Kapitolyo"]').click(); await page.waitForTimeout(200);
  const dlg = await page.locator('#noteDlg').innerText();
  if (!/Learn more/i.test(dlg) || /not in the app yet/.test(dlg)) errors.push('pook note: no page or no learn-more links');
  await page.locator('#noteClose').click();
  // Puno: Balete vines light up for the chosen branch and the toggle hides them
  await page.goto(INDEX + '#/puno/05'); await page.waitForTimeout(400);
  const lit = await page.locator('.p-vine.lit').count(), rows = await page.locator('.puno-net [data-pair]').count();
  if (!lit || !rows) errors.push(`#/puno/05: Balete vines lit ${lit}, net rows ${rows}`);
  await page.locator('#punoVines').click(); await page.waitForTimeout(300);
  if (await page.locator('.p-vine').count()) errors.push('#/puno: Balete toggle did not hide the vines');
  await page.locator('#punoVines').click(); await page.waitForTimeout(300);
  await page.goto(INDEX + '#/puno/poster'); await page.waitForTimeout(400);
  if ((await page.locator('.puno-poster-key li').count()) !== 34) errors.push('#/puno/poster: branch key is not 34 lines');
  // progress survives a reload
  await page.goto(INDEX + '#/study'); await page.waitForTimeout(400);
  const box = page.locator('[data-t]').first();
  if (await box.count()) {
    // wait for the tick to reach storage before reloading, then give the room time to draw again (slow CI runners)
    await box.check(); await page.waitForTimeout(200); await page.reload();
    await page.waitForSelector('[data-t]', { timeout: 5000 }).catch(() => {});
    let kept = false;
    for (let i = 0; i < 10 && !kept; i++) { kept = await page.locator('[data-t]').first().isChecked().catch(() => false); if (!kept) await page.waitForTimeout(200); }
    if (!kept) errors.push('#/study: tick was not saved');
  }
  // clicking inside a room keeps your place on the page; a new room starts at the top
  await page.setViewportSize({ width: 1280, height: 700 });
  await page.goto(INDEX + '#/words'); await page.waitForTimeout(400);
  await page.evaluate(() => window.scrollTo(0, 300)); await page.waitForTimeout(100);
  await page.locator('.list button[data-item]').nth(15).click(); await page.waitForTimeout(300);
  const kept = await page.evaluate(() => scrollY);
  if (kept < 100) errors.push(`#/words: clicking a word jumped to the top (scrollY ${kept})`);
  await page.evaluate(() => { location.hash = '#/exercises'; }); await page.waitForTimeout(300);
  if (await page.evaluate(() => scrollY) !== 0) errors.push('#/exercises: a new room did not start at the top');
  // daily cap: a fresh learner gets 10 new cards, then a gentle stop; the weekly tracker counts what was met
  await page.evaluate(() => localStorage.removeItem('diwa-progress-v1'));
  await page.goto(INDEX + '#/drill'); await page.reload(); await page.waitForTimeout(500);
  const first = await page.textContent('#card .eyebrow');
  if (!/^1 \/ 10 /.test(first)) errors.push(`#/drill: a new day should offer 10 new cards, got "${first}"`);
  for (let i = 0; i < 10; i++) { await page.keyboard.press('Space'); await page.keyboard.press('2'); }
  await page.waitForTimeout(200);
  if (!/Tapos na/.test(await page.textContent('#card'))) errors.push('#/drill: the cap did not stop after 10 new cards');
  if (!/10 of 10 new cards/.test(await page.textContent('#todayLine'))) errors.push('#/drill: today line did not count 10 new cards');
  const wk = await page.textContent('#weeks');
  if (!/This week you met [1-9]\d* new Tagalog word/.test(wk)) errors.push('#/drill: weekly tracker did not count this week\'s words');
  // Tinig: short lines first, and heard words line up under the sentence
  await page.goto(INDEX + '#/voice'); await page.waitForTimeout(300);
  const vtl = (await page.textContent('#vTl')).trim();
  const vlv = await page.evaluate((t) => { const s = window.TAHANAN_DATA.sentences.find((x) => x.tl === t); return s ? (s.level || (t.split(/\s+/).length <= 4 ? 1 : 2)) : 0; }, vtl);
  if (vlv !== 1) errors.push(`#/voice: first line should be level 1, got level ${vlv}: ${vtl}`);
  const al = await page.evaluate(() => JSON.stringify(window.DIWA_ALIGN(['kumain', 'na', 'ako'], ['kumain', 'ako', 'po'])));
  if (al !== '[["kumain","kumain"],["na",""],["ako","ako"],["","po"]]') errors.push('#/voice: word alignment wrong: ' + al);
  // Exercises open the first one not done; Aral's Next task finds the first unticked task; Pugad shows lanterns; Mapa has a fly-to list
  await page.goto(INDEX + '#/exercises'); await page.waitForTimeout(400);
  if (!/#\/exercises\/./.test(page.url())) errors.push('#/exercises: did not open the first unfinished exercise');
  await page.goto(INDEX + '#/study'); await page.waitForTimeout(300); await page.click('#stNext'); await page.waitForTimeout(200);
  if (!(await page.$('.task-now'))) errors.push('#/study: Next task did not mark a task');
  if (!/Practise it/.test(await page.textContent('#view'))) errors.push('#/study: no Practise it buttons');
  await page.goto(INDEX + '#/nest?p=Pilipinas'); await page.waitForTimeout(300);
  if (!/🏮 \d+\/\d+ lit/.test(await page.textContent('#view'))) errors.push('#/nest: circles show no lanterns');
  await page.goto(INDEX + '#/map'); await page.waitForTimeout(300);
  if (!(await page.$('#mFly')) || !(await page.$('#tlWalk'))) errors.push('#/map: no fly-to list or timeline walk');
  // Mga Peg lists 0-99 with stations; Baybayin traces and quizzes both ways; Parirala opens one set; Rehiyon quizzes backwards
  await page.goto(INDEX + '#/pegs'); await page.waitForTimeout(300);
  if ((await page.$$('.peg-list tbody tr')).length < 90) errors.push('#/pegs: the 0-99 peg list is missing rows');
  await page.goto(INDEX + '#/baybayin'); await page.waitForTimeout(300);
  if (!/Letter 1 of/.test(await page.textContent('#trInfo'))) errors.push('#/baybayin: tracing has no letters');
  await page.selectOption('#qDir', 'write'); await page.waitForTimeout(100);
  if (!/Baybayin\?/.test(await page.textContent('#qAsk'))) errors.push('#/baybayin: reverse quiz did not switch');
  await page.goto(INDEX + '#/phrases'); await page.waitForTimeout(400);
  if (!/#\/phrases\/./.test(page.url())) errors.push('#/phrases: did not open one set');
  await page.goto(INDEX + '#/phrases/Casual%20and%20polite'); await page.waitForTimeout(300);
  if (!/With po/.test(await page.textContent('#view'))) errors.push('#/phrases: Casual and polite has no po column');
  await page.goto(INDEX + '#/rehiyon?quiz=1&dir=back'); await page.waitForTimeout(300);
  if (!/Which .+ word means this\?/.test(await page.textContent('#view'))) errors.push('#/rehiyon: reverse quiz missing');
  // Kultura shelves; Balagtasan play button and own Panig; Balarila path; Salita drill status; Rose check health card
  await page.goto(INDEX + '#/kultura'); await page.waitForTimeout(300);
  if (!/Kuwento · stories/.test(await page.textContent('#view')) || /sentence-bank|drills \(/.test(await page.textContent('#view'))) errors.push('#/kultura: shelves missing or working folders shown');
  await page.goto(INDEX + '#/butas'); await page.waitForTimeout(300);
  { const c = page.locator('#bzC [data-c]'); if ((await c.count()) < 2) errors.push('#/butas: no choices');
    else { await c.first().click(); await page.waitForTimeout(150); if (!(await page.$('#bzN'))) errors.push('#/butas: no Next after answering'); } }
  await page.goto(INDEX + '#/saksi'); await page.waitForTimeout(400);
  { const cards = await page.locator('#skOut .panel').count(); if (cards !== 3) errors.push('#/saksi: expected 3 witness cards, got ' + cards);
    await page.fill('#skT', 'Kakain ako ng mangga kahapon.'); await page.click('#skGo'); await page.waitForTimeout(150);
    if (!/🔴/.test(await page.locator('#skOut').innerText())) errors.push('#/saksi: kakain + kahapon not flagged red');
    if ((await page.locator('#skAsk li').count()) < 1) errors.push('#/saksi: empty ask-a-speaker list'); }
  await page.goto(INDEX + '#/rasad'); await page.waitForTimeout(300);
  if (!(await page.$('#rRule')) || !(await page.$('#rCheck'))) errors.push('#/rasad: no rule box or check button');
  await page.goto(INDEX + '#/balagtasan'); await page.waitForTimeout(300);
  if (!(await page.$('#bPlay')) || !(await page.$('#bPanig'))) errors.push('#/balagtasan: no play button or own Panig box');
  await page.goto(INDEX + '#/grammar'); await page.waitForTimeout(300);
  if (!/step 1 of \d+ on the path/.test(await page.textContent('#view'))) errors.push('#/grammar: no learning path');
  await page.goto(INDEX + '#/words/kain'); await page.waitForTimeout(300);
  if (!/In your drill:/.test(await page.textContent('#view'))) errors.push('#/words: no drill status');
  await page.goto(INDEX + '#/rose'); await page.waitForTimeout(300);
  if (!/tied to Rose/.test(await page.textContent('.health-card'))) errors.push('#/rose: no health card');
  // rooms point to each other: a word lists its sentences, a rule its drill and exercises, a verb its drill
  await page.goto(INDEX + '#/words/kain'); await page.waitForTimeout(300);
  if (!/Used in \d+ sentences/.test(await page.textContent('.links-box'))) errors.push('#/words/kain: no "used in N sentences"');
  if (!(await page.locator('.links-box a[href^="#/forge/kain"]').count())) errors.push('#/words/kain: no link to Hurno');
  await page.goto(INDEX + '#/grammar/actor-focus'); await page.waitForTimeout(300);
  if (!(await page.locator('.links-box a[href^="#/exercises/"]').count())) errors.push('#/grammar/actor-focus: no exercise link');
  await page.goto(INDEX + '#/drill?word=kain&all=1'); await page.waitForTimeout(300);
  if (!/with kain/.test(await page.textContent('#view'))) errors.push('#/drill?word=kain: word filter not shown');
  // the lanterns tile lights the next seal sentences, starting at Rose's home
  await page.goto(INDEX + '#/'); await page.waitForTimeout(300); await page.click('a.stat-link'); await page.waitForTimeout(300);
  if (!/lighting lanterns/.test(await page.textContent('#view'))) errors.push('#/: lanterns tile did not open the lantern drill');
  // exercises mark fill-the-blank answers
  await page.goto(INDEX + '#/exercises/' + encodeURIComponent('ex-01 Markers and Rose')); await page.waitForTimeout(300);
  const blanks = page.locator('input.blank');
  if ((await blanks.count()) < 20) errors.push('#/exercises ex-01: fill-the-blank boxes missing');
  else { await blanks.nth(0).fill('si'); await blanks.nth(1).fill('sa'); await page.click('[data-check="0"]');
    if (!/^1 of \d+ right/.test(await page.textContent('[data-score="0"]'))) errors.push('#/exercises ex-01: checking did not mark 1 right'); }
  // English body is 2pt smaller than Tagalog's base; Tagalog word headings keep their size
  const fz = await page.evaluate(() => { const r = parseFloat(getComputedStyle(document.documentElement).fontSize); return { root: r, body: parseFloat(getComputedStyle(document.body).fontSize) }; });
  if (Math.abs(fz.root - fz.body - 8 / 3) > 0.05) errors.push(`English body is not 2pt smaller (root ${fz.root}px, body ${fz.body}px)`);
  await browser.close();
  if (errors.length) { console.error('\nFAILED\n' + errors.join('\n')); process.exit(1); }
  console.log(`\nAll ${ROUTES.length} rooms opened offline without errors; map drew ${shapes} shapes.`);
})();
