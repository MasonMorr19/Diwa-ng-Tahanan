/* Diwa ng Tahanan: the extra rooms carried over from the Bashkir and Tatar palaces.
 * Each room is { label, tl, primary, render(ctx, arg, query) }. index.html adds them to the menu.
 * The Major System and Baybayin rules mirror app/tahanan_codes.py and the vault notes
 * pegs/Major System.md and baybayin/Baybayin.md.
 */
(function () {
'use strict';

/* ---------------- voice: text-to-speech with a Filipino voice when the computer has one ---------------- */
const VOICE_KEY = 'diwa-voice';
let voices = [];
function loadVoices() { voices = (window.speechSynthesis && speechSynthesis.getVoices()) || []; }
if (window.speechSynthesis) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
function filVoices() { return voices.filter((v) => /^(fil|tl)/i.test(v.lang) || /filipino|tagalog/i.test(v.name)); }
function pickVoice() {
  const saved = localStorage.getItem(VOICE_KEY);
  return voices.find((v) => v.name === saved) || filVoices()[0] || null;
}
function rate() { return Number(localStorage.getItem('diwa-rate') || 0.9); }
window.DIWA_SPEAK = function (text, onend) {
  if (!window.speechSynthesis || !text) return false;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  const v = pickVoice();
  if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'fil-PH';
  u.rate = rate();
  if (onend) u.onend = onend;
  speechSynthesis.speak(u);
  return true;
};

/* ---------------- Major System + Baybayin (same rules as tahanan_codes.py) ---------------- */
const NAMES = { rose: 'ros', belle: 'bel' };
const TL_DIGIT = { s: '0', z: '0', t: '1', n: '2', m: '3', d: '4', r: '4', l: '5', ng: '6', k: '7', g: '7', c: '7', q: '7', h: '8', p: '9', b: '9', f: '9', v: '9', j: '4' };
const BAY_CONS = { k: 'ᜃ', g: 'ᜄ', ng: 'ᜅ', t: 'ᜆ', d: 'ᜇ', n: 'ᜈ', p: 'ᜉ', b: 'ᜊ', m: 'ᜋ', y: 'ᜌ', r: 'ᜍ', l: 'ᜎ', w: 'ᜏ', s: 'ᜐ', h: 'ᜑ' };
const BAY_VOWEL = { a: 'ᜀ', e: 'ᜁ', i: 'ᜁ', o: 'ᜂ', u: 'ᜂ' };
const KUDLIT = { a: '', e: 'ᜒ', i: 'ᜒ', o: 'ᜓ', u: 'ᜓ' };
const VIRAMA = '᜔';
const isV = (c) => 'aeiou'.includes(c);
function plain(w) { return String(w).toLowerCase().normalize('NFD').replace(/ñ/g, 'ny').replace(/[̀-ͯ]/g, '').replace(/[^a-z]/g, ''); }
function spanish(w) {
  w = NAMES[w] || w;
  w = w.replace(/([b-df-hj-np-tv-z])\1/g, '$1').replace(/c(?=[eiy])/g, 's');
  return w.replace(/ch/g, 'ts').replace(/qu/g, 'k').replace(/c/g, 'k').replace(/q/g, 'k').replace(/f/g, 'p').replace(/v/g, 'b').replace(/z/g, 's').replace(/x/g, 'ks').replace(/j/g, 'h');
}
function tlSounds(word) { const w = spanish(plain(word)); const out = []; for (let i = 0; i < w.length;) { if (w.startsWith('ng', i)) { out.push('ng'); i += 2; } else { out.push(w[i]); i++; } } return out; }
function majorTl(word) { return tlSounds(word).map((s) => TL_DIGIT[s] || '').join(''); }
function majorEn(word) {
  let w = plain(word).replace(/([a-z])\1/g, '$1'); if (w.length > 3) w = w.replace(/e$/, '');
  const out = [];
  for (let i = 0; i < w.length;) {
    const two = w.slice(i, i + 2), ch = w[i], nx = w[i + 1] || '';
    if (two === 'sh' || two === 'ch') { out.push('6'); i += 2; continue; }
    if (two === 'th') { out.push('1'); i += 2; continue; }
    if (two === 'ph') { out.push('8'); i += 2; continue; }
    if (two === 'ck') { out.push('7'); i += 2; continue; }
    if ('sz'.includes(ch)) out.push('0'); else if ('td'.includes(ch)) out.push('1'); else if (ch === 'n') out.push('2');
    else if (ch === 'm') out.push('3'); else if (ch === 'r') out.push('4'); else if (ch === 'l') out.push('5');
    else if (ch === 'j') out.push('6'); else if (ch === 'g') out.push(nx && 'eiy'.includes(nx) ? '6' : '7');
    else if ('kq'.includes(ch)) out.push('7'); else if (ch === 'c') out.push(nx && 'eiy'.includes(nx) ? '0' : '7');
    else if ('fv'.includes(ch)) out.push('8'); else if ('pb'.includes(ch)) out.push('9'); else if (ch === 'x') out.push('70');
    i++;
  }
  return out.join('');
}
function baybayin(word, old) {
  const s = tlSounds(word); const out = [];
  for (let i = 0; i < s.length;) {
    const u = s[i];
    if (isV(u)) { out.push(BAY_VOWEL[u]); i++; continue; }
    const g = BAY_CONS[old && u === 'r' ? 'd' : u];
    if (!g) { i++; continue; }
    if (i + 1 < s.length && isV(s[i + 1])) { out.push(g + KUDLIT[s[i + 1]]); i += 2; } else { if (!old) out.push(g + VIRAMA); i++; }
  }
  return out.join('');
}
const textBay = (t, old) => String(t).split(/(\s+)/).map((x) => (/\s/.test(x) ? x : baybayin(x, old))).join('');
window.DIWA_CODES = { majorTl, majorEn, baybayin, textBay };

/* ---------------- helpers ---------------- */
const shuffle = (a) => a.map((x) => [Math.random(), x]).sort((p, q) => p[0] - q[0]).map((p) => p[1]);
function norm(t) { return plain(String(t).replace(/\s+/g, ' ')).trim(); }
function words(t) { return String(t).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z\s-]/g, ' ').split(/\s+/).filter(Boolean); }
function similarity(a, b) {
  const x = norm(a), y = norm(b); if (!x && !y) return 1;
  const m = x.length, n = y.length; let prev = Array.from({ length: n + 1 }, (_, j) => j);
  for (let i = 1; i <= m; i++) { const cur = [i]; for (let j = 1; j <= n; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x[i - 1] === y[j - 1] ? 0 : 1)); prev = cur; }
  return 1 - prev[n] / Math.max(m, n);
}
const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;

const R = {};

/* ---------------- Hurno ng Pandiwa: the verb forge ---------------- */
R.forge = {
  label: 'Hurno', tl: 'verb forge', primary: true,
  render(ctx, arg, q) {
    const { D, esc, view, spk, $ } = ctx;
    const verbs = D.words.filter((w) => w.forms && Object.keys(w.forms).length);
    const cur = verbs.find((w) => w.name === arg) || verbs.find((w) => w.name === 'kain') || verbs[0];
    const quiz = q.get('quiz') === '1';
    const ASP = ['Completed', 'Incompleted', 'Contemplated'], ASP_TL = ['naganap', 'nagaganap', 'magaganap'];
    if (!cur) { view.innerHTML = '<div class="panel empty">No verb notes with a Forms table yet.</div>'; return; }
    const foci = Object.keys(cur.forms);
    const hidden = new Set(); if (quiz) foci.forEach((f, i) => ASP.forEach((_, j) => { if (Math.random() < 0.55) hidden.add(i + ':' + j); }));
    const cell = (f, i, j) => { const form = cur.forms[f][j]; const id = i + ':' + j;
      return hidden.has(id) ? `<td><input type="text" data-ans="${esc(form)}" placeholder="?" style="width:100%"></td>` : `<td><b>${esc(form)}</b> ${spk(form)}<div class="bay muted small">${esc(baybayin(form))}</div></td>`; };
    const ex = D.sentences.filter((s) => s.words && s.words.some((w) => (w.links || []).includes(cur.name))).slice(0, 6);
    const pat = (cur.relations && cur.relations.pattern) || [];
    view.innerHTML = `<p class="eyebrow">Hurno ng Pandiwa · verb forge</p><h1>Every form of a root, in one grid</h1>
    <p class="sub">The affix chooses the focus (who or what is the topic); the repeated first syllable marks the aspect. Tap 🔈 to hear a form. Quiz mode hides about half the forms for you to forge.</p>
    <div class="grid" style="grid-template-columns:minmax(200px,260px) minmax(0,1fr)">
      <div class="panel"><div class="list">${verbs.map((w) => `<button class="${w.name === cur.name ? 'on' : ''}" data-v="${esc(w.name)}">${esc(w.tl)}<small>${esc(w.en)}</small></button>`).join('')}</div></div>
      <div class="panel"><p class="eyebrow">root · ${esc(cur.en)}</p><h2>${esc(cur.tl)} ${spk(cur.tl)} <span class="bay muted">${esc(cur.baybayin)}</span></h2>
        <div class="row" style="margin:6px 0 12px">${pat.map((p) => `<button class="pill" data-note="${esc(p)}">${esc(p)}</button>`).join('')}
          <a class="btn" href="#/forge/${encodeURIComponent(cur.name)}${quiz ? '' : '?quiz=1'}">${quiz ? 'Show all forms' : 'Quiz me'}</a>${quiz ? '<button class="btn primary" id="chk">Check</button><span id="score" class="small"></span>' : ''}</div>
        <div class="note-body"><table><thead><tr><th>Focus</th>${ASP.map((a, j) => `<th>${a}<div class="muted small">${ASP_TL[j]}</div></th>`).join('')}</tr></thead>
        <tbody>${foci.map((f, i) => `<tr><th>${esc(f)}</th>${ASP.map((_, j) => cell(f, i, j)).join('')}</tr>`).join('')}</tbody></table></div>
        ${ex.length ? `<h3 style="margin-top:16px">In your sentences</h3><ul class="note-body">${ex.map((s) => `<li>${esc(s.tl)} ${spk(s.tl)} <span class="muted small">${esc(s.en)}</span></li>`).join('')}</ul>` : ''}
        <p class="small muted" style="margin-top:12px">Forms come from the word note’s Forms table: <a class="wl" data-note="${esc(cur.name)}">open ${esc(cur.name)}</a>.</p></div></div>`;
    view.querySelectorAll('[data-v]').forEach((b) => { b.onclick = () => { location.hash = '#/forge/' + encodeURIComponent(b.dataset.v) + (quiz ? '?quiz=1' : ''); }; });
    if (quiz) $('#chk').onclick = () => { let ok = 0, n = 0; view.querySelectorAll('input[data-ans]').forEach((inp) => { n++; const good = norm(inp.value) === norm(inp.dataset.ans); if (good) ok++; inp.style.borderColor = good ? 'var(--verdigris)' : 'var(--ember)'; if (!good) inp.title = inp.dataset.ans; }); $('#score').textContent = `${ok} of ${n} right` + (ok < n ? ' · hover a red box for the answer' : ' · Magaling!'); if (ok === n) ctx.logToday('correct'); ctx.saveP(); };
  },
};

/* ---------------- Pakinig at Salita: listen and speak ---------------- */
R.voice = {
  label: 'Tinig', tl: 'listen · speak', primary: true,
  render(ctx, arg, q) {
    const { D, esc, view, $ } = ctx;
    const loci = D.loci.map((l) => l.name);
    const locus = q.get('locus') || '';
    let pool = D.sentences.filter((s) => s.en && (!locus || s.locus === locus));
    pool = shuffle(pool);
    let i = 0;
    const fv = filVoices();
    view.innerHTML = `<p class="eyebrow">Pakinig at Salita · listen and speak</p><h1>Hear it, say it, shadow it</h1>
    <p class="sub">Listen to the sentence, then say it back. In Chrome or Edge the microphone checks how close you were. Shadowing plays the sentence and starts listening as soon as it ends, so you echo it straight away.</p>
    <div class="panel" style="margin-bottom:14px"><div class="row">
      <select id="vLocus"><option value="">All loci</option>${loci.map((l) => `<option ${l === locus ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select>
      <select id="vVoice">${(fv.length ? fv : voices).map((v) => `<option ${pickVoice() && pickVoice().name === v.name ? 'selected' : ''} value="${esc(v.name)}">${esc(v.name)} (${esc(v.lang)})</option>`).join('') || '<option>Default voice</option>'}</select>
      <label class="chk">speed <input type="range" id="vRate" min="0.5" max="1.2" step="0.05" value="${rate()}"></label>
      <span class="muted small" style="margin-left:auto">${fv.length ? fv.length + ' Filipino voice(s) found' : 'No Filipino voice on this computer: Windows Settings › Time & language › Speech › Add voices › Filipino'}</span>
    </div></div>
    <div class="panel card"><p class="eyebrow" id="vCount"></p><div class="prompt" id="vTl"></div><div class="answer" id="vEn"></div>
      <div class="row" style="justify-content:center;margin-top:14px"><button class="btn" id="vPlay">🔈 Listen</button><button class="btn" id="vSlow">🐢 Slowly</button><button class="btn primary" id="vSay">🎙 Say it</button><button class="btn" id="vShadow">Shadow</button><button class="btn" id="vNext">Next ›</button></div>
      <div id="vRes" class="answer" style="min-height:3em"></div></div>`;
    const show = () => { const s = pool[i]; if (!s) { $('#vTl').textContent = 'No sentences here yet.'; return; } $('#vCount').textContent = `${i + 1} / ${pool.length}${s.locus ? ' · ' + s.locus : ''}`; $('#vTl').textContent = s.tl; $('#vEn').textContent = s.en; $('#vRes').innerHTML = ''; };
    const listen = () => new Promise((res) => {
      if (!Rec) { $('#vRes').innerHTML = '<span class="muted small">This browser has no speech recognition. Open the page in Chrome or Edge to use the microphone.</span>'; res(null); return; }
      const r = new Rec(); r.lang = 'fil-PH'; r.interimResults = false; r.maxAlternatives = 3;
      $('#vRes').innerHTML = '<span class="muted">Nakikinig… (listening)</span>';
      r.onresult = (e) => { const alts = Array.from(e.results[0]).map((a) => a.transcript); res(alts); };
      r.onerror = (e) => { $('#vRes').innerHTML = `<span class="bad small">Microphone: ${esc(e.error)}. Allow the microphone for this page and try again.</span>`; res(null); };
      r.onend = () => res(null);
      r.start();
    });
    const score = async () => {
      const s = pool[i]; const alts = await listen(); if (!alts) return;
      const best = alts.map((a) => [a, similarity(a, s.tl)]).sort((x, y) => y[1] - x[1])[0];
      const pct = Math.round(best[1] * 100);
      const target = words(s.tl), heard = new Set(words(best[0]));
      ctx.logToday('reviews'); if (pct >= 80) ctx.logToday('correct'); ctx.saveP();
      $('#vRes').innerHTML = `<div><b class="${pct >= 80 ? 'ok' : pct >= 55 ? '' : 'bad'}">${pct}%</b> ${pct >= 90 ? 'Ang galing!' : pct >= 80 ? 'Magaling!' : pct >= 55 ? 'Malapit na (almost)' : 'Subukan ulit (try again)'}</div>
        <div class="small">${target.map((w) => `<span class="${heard.has(w) ? 'ok' : 'bad'}">${esc(w)}</span>`).join(' ')}</div><div class="muted small">heard: “${esc(best[0])}”</div>`;
    };
    $('#vPlay').onclick = () => window.DIWA_SPEAK(pool[i] && pool[i].tl);
    $('#vSlow').onclick = () => { const r0 = rate(); localStorage.setItem('diwa-rate', 0.6); window.DIWA_SPEAK(pool[i] && pool[i].tl); localStorage.setItem('diwa-rate', r0); };
    $('#vSay').onclick = score;
    $('#vShadow').onclick = () => window.DIWA_SPEAK(pool[i] && pool[i].tl, () => setTimeout(score, 150)) || score();
    $('#vNext').onclick = () => { i = (i + 1) % Math.max(1, pool.length); show(); };
    $('#vLocus').onchange = () => { location.hash = '#/voice' + ($('#vLocus').value ? '?locus=' + encodeURIComponent($('#vLocus').value) : ''); };
    $('#vVoice').onchange = () => localStorage.setItem(VOICE_KEY, $('#vVoice').value);
    $('#vRate').oninput = () => localStorage.setItem('diwa-rate', $('#vRate').value);
    show();
  },
};

/* ---------------- Pugad: the nested hearth ---------------- */
R.nest = {
  label: 'Pugad', tl: 'nested hearth',
  render(ctx, arg, q) {
    const { D, esc, view } = ctx;
    const path = (q.get('p') || '').split('|').filter(Boolean);
    const levels = ['country', 'island', 'region'];
    const home = D.loci.find((l) => l.name === D.rose.home);
    let items = D.loci; path.forEach((p, k) => { items = items.filter((l) => l.geo && l.geo[levels[k]] === p); });
    const depth = path.length;
    const crumbs = [['Mundo', '']].concat(path.map((p, k) => [p, path.slice(0, k + 1).join('|')]));
    let groups;
    if (depth < levels.length) {
      const by = {}; items.forEach((l) => { const key = (l.geo && l.geo[levels[depth]]) || '—'; (by[key] = by[key] || []).push(l); });
      groups = Object.entries(by).sort((a, b) => b[1].length - a[1].length);
    }
    const ringOf = (list) => list.some((l) => l.name === D.rose.home);
    // nested circles: each group a circle sized by its loci, Rose's home circle marked
    let svg = '';
    if (groups) {
      const n = groups.length, W = 760, H = 420, cx = W / 2, cy = H / 2;
      svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%">` + `<circle cx="${cx}" cy="${cy}" r="196" fill="none" stroke="#2a3752"/>`;
      groups.forEach(([name, list], k) => {
        const a = -Math.PI / 2 + (k * 2 * Math.PI) / n, rr = n === 1 ? 0 : 118;
        const x = cx + rr * Math.cos(a), y = cy + rr * Math.sin(a), r = Math.min(150, 34 + 14 * list.length) * (n === 1 ? 1.2 : 1);
        const mine = ringOf(list);
        svg += `<g class="locus-dot" data-p="${esc(path.concat([name]).join('|'))}" style="cursor:pointer"><circle cx="${x}" cy="${y}" r="${r}" fill="${mine ? 'rgba(217,138,154,.14)' : 'rgba(92,140,130,.10)'}" stroke="${mine ? '#d98a9a' : '#5c8c82'}" stroke-width="2"/>`
          + `<text x="${x}" y="${y - 4}" text-anchor="middle" font-family="Cormorant Garamond" font-size="22" font-style="italic" fill="#f1ead9">${esc(name)}</text>`
          + `<text x="${x}" y="${y + 16}" text-anchor="middle" font-size="11.5" fill="#a9a798" font-family="Inter">${list.length} ${list.length === 1 ? 'locus' : 'loci'}${mine ? ' · Rose’s home' : ''}</text></g>`;
      });
      svg += '</svg>';
    }
    view.innerHTML = `<p class="eyebrow">Pugad · the nested hearth</p><h1>Zoom in until you reach her door</h1>
    <p class="sub">Like Bizhbulyak inside Ufa inside Bashkortostan: the world holds the islands, the islands hold the provinces, the provinces hold your loci. Click a circle to go in. ${home ? `Rose’s home, ${esc(home.name)}, sits in ${esc(home.geo.region)}, ${esc(home.geo.island)}.` : ''}</p>
    <div class="row" style="margin-bottom:12px">${crumbs.map(([n, p], k) => `<a class="btn ${k === crumbs.length - 1 ? 'primary' : ''}" href="#/nest${p ? '?p=' + encodeURIComponent(p) : ''}">${esc(n)}</a>`).join('<span class="muted">›</span>')}</div>
    ${groups ? `<div class="panel">${svg}</div>` : `<div class="grid g2"><div class="panel"><div class="list">${items.map((l) => `<button data-l="${esc(l.name)}">${esc(l.name)}<small>${esc(l.theme || 'theme open')} · ${l.stations.length} stairs</small></button>`).join('')}</div></div><div class="panel locus-panel" id="lp">${ctx.locusPanel(items[0] && items[0].name)}</div></div>`}`;
    view.querySelectorAll('[data-p]').forEach((g) => { g.onclick = () => { location.hash = '#/nest?p=' + encodeURIComponent(g.dataset.p); }; });
    view.querySelectorAll('[data-l]').forEach((b) => { b.onclick = () => { document.getElementById('lp').innerHTML = ctx.locusPanel(b.dataset.l); }; });
  },
};

/* ---------------- Mapa ---------------- */
R.map = {
  label: 'Mapa', tl: 'map',
  render(ctx) {
    const { D, esc, view } = ctx;
    const pts = D.loci.filter((l) => l.geo && l.geo.lat != null);
    const ph = pts.filter((l) => l.geo.country !== 'USA');
    view.innerHTML = `<p class="eyebrow">Mapa · the palace on the map</p><h1>Where each locus really is</h1>
    <p class="sub">The real places behind your palace. ${pts.length - ph.length ? 'Pinellas Park, the origin, is across the ocean in Florida; the line from it is the road home.' : ''} The map tiles need the internet; without it you get the plain chart.</p>
    <div class="grid g2"><div class="panel" id="mapBox" style="min-height:520px;padding:0;overflow:hidden"></div><div class="panel locus-panel" id="lp">${ctx.locusPanel(D.rose.home)}</div></div>`;
    const box = document.getElementById('mapBox');
    let done = false;
    const fallback = () => {
      if (done || !box.isConnected) return; done = true;
      const lat = ph.map((l) => l.geo.lat), lon = ph.map((l) => l.geo.lon);
      const a = Math.min(...lat) - 1, b = Math.max(...lat) + 1, c0 = Math.min(...lon) - 1, d = Math.max(...lon) + 1;
      const X = (v) => 40 + ((v - c0) / (d - c0)) * 400, Y = (v) => 20 + ((b - v) / (b - a)) * 480;
      document.getElementById('mapBox').innerHTML = `<svg viewBox="0 0 520 520" style="width:100%">${ph.map((l) => `<g class="locus-dot" data-l="${esc(l.name)}" style="cursor:pointer"><circle cx="${X(l.geo.lon)}" cy="${Y(l.geo.lat)}" r="7" fill="${l.name === D.rose.home ? '#d98a9a' : '#5c8c82'}"/><text x="${X(l.geo.lon) + 10}" y="${Y(l.geo.lat) + 4}" font-size="12" fill="#f1ead9" font-family="Inter">${esc(l.name)}</text></g>`).join('')}</svg>`;
      document.querySelectorAll('#mapBox [data-l]').forEach((g) => { g.onclick = () => { document.getElementById('lp').innerHTML = ctx.locusPanel(g.dataset.l); }; });
    };
    const draw = () => {
      if (done || !box.isConnected) return;
      try {
        done = true;
        const map = L.map('mapBox', { scrollWheelZoom: false });
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 12, attribution: '&copy; OpenStreetMap' }).addTo(map);
        const home = pts.find((l) => l.name === D.rose.home);
        pts.forEach((l) => {
          const m = L.circleMarker([l.geo.lat, l.geo.lon], { radius: l.name === D.rose.home ? 10 : 7, color: l.name === D.rose.home ? '#d98a9a' : '#5c8c82', fillOpacity: 0.8 }).addTo(map);
          m.bindTooltip(l.name + ' · ' + (l.theme || '')); m.on('click', () => { document.getElementById('lp').innerHTML = ctx.locusPanel(l.name); });
          if (home && l !== home && l.geo.country !== 'USA') L.polyline([[home.geo.lat, home.geo.lon], [l.geo.lat, l.geo.lon]], { color: '#c6a15b', weight: 1, opacity: 0.5 }).addTo(map);
        });
        map.fitBounds(ph.map((l) => [l.geo.lat, l.geo.lon]), { padding: [30, 30] });
      } catch (e) { done = false; fallback(); }
    };
    if (window.L) { draw(); return; }
    const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'; document.head.appendChild(css);
    const js = document.createElement('script'); js.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'; js.onload = draw; js.onerror = fallback; document.head.appendChild(js);
    setTimeout(() => { if (!window.L) fallback(); }, 4000);
  },
};

/* ---------------- Mga Peg: Major System, English and Tagalog side by side ---------------- */
R.pegs = {
  label: 'Mga Peg', tl: 'major system',
  render(ctx, arg, q) {
    const { D, esc, view, spk, $ } = ctx;
    const w0 = q.get('w') || 'Rose';
    const rows = D.major || [];
    view.innerHTML = `<p class="eyebrow">Mga Peg · the Major System</p><h1>Numbers become sounds, sounds become pictures</h1>
    <p class="sub">Type any word to get its number in both systems and its Baybayin. Type a number to find vault words that carry it. Rose is 40 in both systems.</p>
    <div class="grid g2"><div class="panel">
      <div class="row"><input type="text" id="enc" value="${esc(w0)}" style="flex:1;font-size:1.1rem" placeholder="a word or a number"></div>
      <div id="encOut" style="margin-top:14px"></div></div>
      <div class="panel"><h3>Side by side</h3><div class="note-body"><table><thead><tr><th>#</th><th>English</th><th>peg</th><th>Tagalog</th><th>Baybayin</th><th>peg</th></tr></thead><tbody>
      ${rows.map((r) => `<tr><td><b>${esc(r.digit)}</b></td><td>${esc(r['english sounds'])}</td><td>${esc(r['english peg'])}</td><td>${esc(r['tagalog sounds'])}</td><td class="bay">${esc(r.baybayin)}</td><td>${esc(r['tagalog peg'])}</td></tr>`).join('') || '<tr><td colspan="6">Add pegs/Major System.md to the vault.</td></tr>'}
      </tbody></table></div><p class="small"><a class="wl" data-note="Major System">Read the Major System note</a> · <a href="tahanan-app.html">the 30 Grammar Pegs</a></p></div></div>`;
    const out = () => {
      const v = $('#enc').value.trim();
      if (/^\d+$/.test(v)) {
        const tl = D.words.filter((w) => w.major_tl === v), en = D.words.filter((w) => w.major_en === v);
        const near = D.words.filter((w) => w.major_tl && w.major_tl.startsWith(v) && w.major_tl !== v).slice(0, 12);
        $('#encOut').innerHTML = `<h3>${esc(v)}</h3><p class="small muted">Tagalog-sound pegs in your vault:</p><div>${tl.map((w) => `<button class="pill" data-note="${esc(w.name)}">${esc(w.tl)} · ${esc(w.en)}</button>`).join('') || '<span class="muted small">none yet</span>'}</div>
          <p class="small muted" style="margin-top:10px">English-sound pegs:</p><div>${en.map((w) => `<button class="pill" data-note="${esc(w.name)}">${esc(w.tl)}</button>`).join('') || '<span class="muted small">none yet</span>'}</div>
          ${near.length ? `<p class="small muted" style="margin-top:10px">Longer words that start with ${esc(v)}:</p><div>${near.map((w) => `<button class="pill" data-note="${esc(w.name)}">${esc(w.tl)} ${esc(w.major_tl)}</button>`).join('')}</div>` : ''}`;
        return;
      }
      const parts = v.split(/\s+/).filter(Boolean);
      $('#encOut').innerHTML = parts.map((p) => `<div style="margin-bottom:14px"><div class="row"><b style="font-size:1.3rem">${esc(p)}</b> ${spk(p)}</div>
        <div class="stats" style="margin:8px 0"><div class="stat"><b>${esc(majorTl(p) || '–')}</b><span>Tagalog sounds</span></div><div class="stat"><b>${esc(majorEn(p) || '–')}</b><span>English sounds</span></div>
        <div class="stat"><b class="bay">${esc(baybayin(p))}</b><span>Baybayin</span></div><div class="stat"><b class="bay">${esc(baybayin(p, true))}</b><span>old style</span></div></div>
        <div class="small muted">${tlSounds(p).map((s) => `${esc(s)}${TL_DIGIT[s] ? '=' + TL_DIGIT[s] : ''}`).join(' · ')}</div></div>`).join('');
    };
    $('#enc').oninput = out; out();
  },
};

/* ---------------- Baybayin ---------------- */
R.baybayin = {
  label: 'Baybayin', tl: 'script',
  render(ctx) {
    const { D, esc, view, $ } = ctx;
    const note = ((D.collections || {}).baybayin || []).find((n) => n.type === 'script') || null;
    const pool = D.words.filter((w) => w.baybayin && w.tl.length <= 10);
    view.innerHTML = `<p class="eyebrow">Baybayin · the native script</p><h1>One letter, one syllable</h1>
    <div class="grid g2"><div class="panel"><h3>Write it</h3><input type="text" id="bIn" value="Rose at Belle sa Pasig" style="width:100%;font-size:1.05rem">
      <label class="chk" style="margin-top:8px"><input type="checkbox" id="bOld"> old style (no final consonants, r written as d)</label>
      <div class="bay" id="bOut" style="font-size:2.4rem;line-height:1.6;margin-top:10px;min-height:1.6em"></div>
      <h3 style="margin-top:18px">Read it</h3><p class="small muted">Which word is this?</p><div class="bay" id="qBay" style="font-size:3rem;text-align:center"></div><div class="row" id="qOpts" style="justify-content:center"></div><p class="answer" id="qRes" style="text-align:center"></p>
      <p class="small muted">If you see empty boxes, install the free Noto Sans Tagalog font.</p></div>
      <div class="panel"><div class="note-body">${note ? note.html : '<p class="muted">Add baybayin/Baybayin.md to the vault for the chart and history.</p>'}</div></div></div>`;
    const write = () => { $('#bOut').textContent = textBay($('#bIn').value, $('#bOld').checked); };
    $('#bIn').oninput = write; $('#bOld').onchange = write; write();
    let right = 0, n = 0;
    const quiz = () => {
      if (pool.length < 4) return;
      const opts = shuffle(pool).slice(0, 4), ans = opts[0];
      $('#qBay').textContent = ans.baybayin; $('#qRes').textContent = n ? `${right} / ${n}` : '';
      $('#qOpts').innerHTML = shuffle(opts).map((w) => `<button class="btn" data-w="${esc(w.name)}">${esc(w.tl)}</button>`).join('');
      $('#qOpts').querySelectorAll('[data-w]').forEach((b) => { b.onclick = () => { n++; if (b.dataset.w === ans.name) { right++; b.classList.add('primary'); } else b.style.borderColor = 'var(--ember)'; $('#qRes').textContent = `${ans.tl} · ${ans.en} · ${right} / ${n}`; setTimeout(quiz, 1100); }; });
    };
    quiz();
  },
};

/* ---------------- Kultura: stories, culture, media and the side wings ---------------- */
R.kultura = {
  label: 'Kultura', tl: 'stories · culture',
  render(ctx, arg, q) {
    const { D, esc, view, spk } = ctx;
    const col = D.collections || {};
    const skip = new Set(['baybayin', 'pegs']);
    const NAMES = { stories: 'Kuwentuhan · stories', kultura: 'Kultura', media: 'Media', 'side-wing': 'Side wings · War, Chinita, Rehiyon' };
    const groups = Object.keys(col).filter((k) => !skip.has(k));
    const g = q.get('g') || groups[0] || '';
    const items = col[g] || [];
    const cur = items.find((x) => x.name === arg) || items[0];
    view.innerHTML = `<p class="eyebrow">Kultura · stories, culture and the side wings</p><h1>The rooms beyond the grammar</h1>
    <p class="sub">Folktales, proverbs, the timeline, philosophy and the regional and side-wing notes. This room fills by itself as notes arrive in stories/, kultura/, media/ and side-wing/.</p>
    <div class="row" style="margin-bottom:12px">${groups.map((k) => `<a class="btn ${k === g ? 'primary' : ''}" href="#/kultura?g=${encodeURIComponent(k)}">${esc(NAMES[k] || k)} (${col[k].length})</a>`).join('') || '<span class="muted">No story or culture notes yet.</span>'}</div>
    ${cur ? `<div class="grid" style="grid-template-columns:minmax(220px,300px) minmax(0,1fr)"><div class="panel"><div class="list">${items.map((x) => `<button class="${x.name === cur.name ? 'on' : ''}" data-k="${esc(x.name)}">${esc(x.name)}<small>${esc(x.meta.wing || x.type)}${x.meta.locus ? ' · ' + esc(x.meta.locus) : ''}</small></button>`).join('')}</div></div>
      <div class="panel"><p class="eyebrow">${esc(cur.type)}</p><h2>${esc(cur.name)}</h2>
        ${cur.vocab.length ? `<details class="callout" open><summary>Vocabulary (${cur.vocab.length})</summary><div class="note-body"><table><tbody>${cur.vocab.map((v) => `<tr><td>${esc(v.tl)} ${spk(v.tl)}</td><td>${esc(v.en)}</td></tr>`).join('')}</tbody></table></div></details>` : ''}
        <div class="note-body">${cur.html}</div></div></div>` : ''}`;
    view.querySelectorAll('[data-k]').forEach((b) => { b.onclick = () => { location.hash = `#/kultura/${encodeURIComponent(b.dataset.k)}?g=${encodeURIComponent(g)}`; }; });
  },
};

window.DIWA_ROOMS = R;
})();
