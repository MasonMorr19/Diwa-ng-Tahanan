/* Diwa ng Tahanan: the extra rooms carried over from the Bashkir and Tatar palaces.
 * Each room is { label, tl, primary, render(ctx, arg, query) }. index.html adds them to the menu.
 * The Major System and Baybayin rules mirror app/tahanan_codes.py and the vault notes
 * pegs/Major System.md and baybayin/Baybayin.md.
 */
(function () {
'use strict';

/* ---------------- voice: recorded Filipino clips first, then the browser's own voice ---------------- */
const VOICE_KEY = 'diwa-voice';
let voices = [];
function loadVoices() { voices = (window.speechSynthesis && speechSynthesis.getVoices()) || []; }
if (window.speechSynthesis) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
function filVoices() {
  const f = voices.filter((v) => /^(fil|tl)/i.test(v.lang) || /filipino|tagalog|blessica|angelo/i.test(v.name));
  return f.sort((x, y) => (/natural|neural|online/i.test(y.name) ? 1 : 0) - (/natural|neural|online/i.test(x.name) ? 1 : 0));
}
function pickVoice() {
  /* Blessica everywhere: the saved choice, else the browser's own Blessica (Edge has her), else any Filipino voice */
  const saved = localStorage.getItem(VOICE_KEY), fv = filVoices();
  return voices.find((v) => v.name === saved) || fv.find((v) => /blessica/i.test(v.name)) || fv[0] || null;
}
function rate() { return Number(localStorage.getItem('diwa-rate') || 0.9); }
const AUDIO = () => (window.TAHANAN_DATA && window.TAHANAN_DATA.audio) || { files: {} };
const audioKey = (t) => String(t).normalize('NFC').trim().toLowerCase().replace(/\s+/g, ' ');
/* Recorded voices: Blessica is the default; a second voice (Meta MMS) is chosen in Tinig and kept in
   localStorage. A clip the chosen voice lacks falls back to the default voice. */
const CLIP_VOICE_KEY = 'diwa-clip-voice';
const SEP = '\u0001';
/* Cousin-language voices (Meta MMS Cebuano, Waray, Kapampangan) read only their own Rehiyon words:
   they are never offered as the Tagalog voice, and a word they lack is never read by a Tagalog clip. */
const COUSIN_VOICE = { Bisaya: 'facebook/mms-tts-ceb', Waray: 'facebook/mms-tts-war', Kapampangan: 'facebook/mms-tts-pam' };
const isCousin = (v) => Object.values(COUSIN_VOICE).includes(v);
function clipVoice() {
  const A = AUDIO(), v = localStorage.getItem(CLIP_VOICE_KEY);
  return v && v !== A.voice && !isCousin(v) && ((A.all && A.all[v]) || (A.voicePacks && A.voicePacks[v])) ? v : A.voice;
}
const voiceLabel = (v) => /mms-tts/.test(v) ? 'MMS (Meta)' : String(v).replace(/^fil-PH-|Neural$/g, '');
function clipFor(key, want) {
  const A = AUDIO();
  if (isCousin(want)) {
    const f = A.all && A.all[want] && A.all[want][key];
    if (f) return A.base + '/' + f;
    const P = A.voicePacks && A.voicePacks[want];
    return P && P.map[key] ? 'pack:' + want + SEP + key : null;
  }
  const v = want && ((A.all && A.all[want]) || (A.voicePacks && A.voicePacks[want])) ? want : clipVoice();
  if (v !== A.voice) {
    const f = A.all && A.all[v] && A.all[v][key];
    if (f) return A.base + '/' + f;
    const P = A.voicePacks && A.voicePacks[v];
    if (P && P.map[key]) return 'pack:' + v + SEP + key;
  }
  const f = A.files && A.files[key];
  if (f) return A.base + '/' + f;
  return A.packs && A.packs.map && A.packs.map[key] ? 'pack:' + key : null;
}
/* Phone copy: the clips are packed into audio/a-NN.mp3 bundles; fetch a bundle the first time one of its clips is needed */
const packCache = new Map(), clipUrls = new Map();
function packUrl(ref) {
  if (clipUrls.has(ref)) return Promise.resolve(clipUrls.get(ref));
  const cut = ref.indexOf(SEP), A = AUDIO();
  const P = cut < 0 ? A.packs : A.voicePacks[ref.slice(0, cut)], key = cut < 0 ? ref : ref.slice(cut + 1);
  const [s, off, len] = P.map[key], name = P.shards[s];
  if (!packCache.has(name)) {
    packCache.set(name, fetch(P.base + '/' + name).then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }));
    if (packCache.size > 8) packCache.delete(packCache.keys().next().value);   // keep phone memory small
  }
  return packCache.get(name).then((buf) => { const u = URL.createObjectURL(new Blob([buf.slice(off, off + len)], { type: 'audio/mpeg' })); clipUrls.set(ref, u); return u; });
}
let playing = null;
function stopAll() { if (playing) { if (playing.pause) playing.pause(); playing = null; } if (window.speechSynthesis) speechSynthesis.cancel(); }
/* Phones (iPhone above all) only let a page play sound from a touch. A bundle arrives after the touch,
   so every bundled clip plays through ONE audio element that the first touch on the page unlocks. */
const shared = typeof Audio !== 'undefined' ? new Audio() : null;
function silentWav() {
  const b = new Uint8Array(46), v = new DataView(b.buffer), w = (o, t) => [...t].forEach((c, k) => { b[o + k] = c.charCodeAt(0); });
  w(0, 'RIFF'); v.setUint32(4, 38, true); w(8, 'WAVE'); w(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, 8000, true); v.setUint32(28, 16000, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, 2, true);
  return 'data:audio/wav;base64,' + btoa(String.fromCharCode(...b));
}
if (shared && typeof document !== 'undefined') {
  const unlock = () => { if (shared.dataset.unlocked) return; shared.dataset.unlocked = '1'; shared.src = silentWav(); shared.play().catch(() => {}); };
  document.addEventListener('pointerdown', unlock, { capture: true, once: true });
  document.addEventListener('keydown', unlock, { capture: true, once: true });
}
function playClip(src, r, onend) {
  if (String(src).startsWith('pack:')) {
    const mine = {}; playing = mine;
    return packUrl(src.slice(5)).then((u) => {
      if (playing !== mine) return true;
      const a = shared; a.src = u; a.defaultPlaybackRate = r; a.playbackRate = r; a.preservesPitch = true; playing = a;
      a.onended = () => { if (playing === a) playing = null; if (onend) onend(); };
      return a.play().then(() => true);
    }).catch(() => false);
  }
  const a = new Audio(src); a.playbackRate = r; a.preservesPitch = true; playing = a;
  a.onended = () => { if (playing === a) playing = null; if (onend) onend(); };
  return a.play().then(() => true).catch(() => false);
}
function synth(text, r, onend) {
  if (!window.speechSynthesis || !text) { if (onend) onend(); return false; }
  const u = new SpeechSynthesisUtterance(text);
  const v = pickVoice();
  if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'fil-PH';
  u.rate = r;
  if (onend) u.onend = onend;
  speechSynthesis.speak(u);
  return true;
}
/* Same split as make_audio.sweep(): sentences, and parts around a dash or a middle dot */
const pieces = (t) => String(t).replace(/🌹/g, '').split(/(?<=[.!?…])\s+|\s+[—·]\s+/).map((x) => x.trim()).filter(Boolean);
let speakToken = 0;
/* voice (optional): a recorded voice to try first for this text, e.g. Angelo for the second poet
   in a Balagtasan; any clip that voice lacks comes from the usual voice. */
window.DIWA_SPEAK = function (text, onend, r, voice) {
  if (!text) return false;
  stopAll();
  const my = ++speakToken, sp = r || rate(), whole = clipFor(audioKey(String(text).replace(/🌹/g, '')), voice);
  if (whole) { playClip(whole, sp, onend).then((ok) => { if (!ok) synth(text, sp, onend); }); return true; }
  /* No single recording: play it piece by piece, the recorded voice for every piece that has one */
  const ps = pieces(text);
  if (ps.length < 2 || !ps.some((x) => clipFor(audioKey(x)))) return synth(text, sp, onend);
  let k = 0;
  const next = () => {
    if (my !== speakToken) return;
    if (k >= ps.length) { if (onend) onend(); return; }
    const t = ps[k++], src = clipFor(audioKey(t), voice);
    if (src) playClip(src, sp, next).then((ok) => { if (!ok) synth(t, sp, next); });
    else synth(t, sp, next);
  };
  next();
  return true;
};
window.DIWA_STOP = () => { speakToken++; stopAll(); };
window.DIWA_HAS_CLIP = (text, voice) => !!clipFor(audioKey(text), voice);
const ANGELO = 'fil-PH-AngeloNeural';
/* Does this recorded voice itself hold a clip for the text (no fall-back)? */
function voiceHas(v, text) {
  const A = AUDIO(), k = audioKey(text);
  return !!((A.all && A.all[v] && A.all[v][k]) || (A.voicePacks && A.voicePacks[v] && A.voicePacks[v].map[k]));
}

/* Syllables: the same rules as tahanan_codes.syllables(). 'aala' -> a · a · la, a hyphen is a glottal stop. */
const SYL_V = 'aeiouáàâéèêíìîóòôúùû';
let SYL_GIVEN = null;
function givenSyllables(w) {
  if (!SYL_GIVEN) { SYL_GIVEN = {}; ((window.TAHANAN_DATA || {}).words || []).forEach((x) => { if (x.syllables && x.syllables.length) SYL_GIVEN[String(x.tl).toLowerCase()] = x.syllables.map((y) => y.toLowerCase()); }); }
  return SYL_GIVEN[w];
}
function syllables(word) {
  const w = (({ rose: 'ros', belle: 'bel' })[String(word).toLowerCase()] || String(word)).normalize('NFC').toLowerCase();
  const given = givenSyllables(w); if (given) return given.slice();
  const units = []; for (let i = 0; i < w.length;) { if (w.startsWith('ng', i)) { units.push('ng'); i += 2; } else { const c = w[i]; if (/[-'’]/.test(c)) units.push('-'); else if (/\p{L}/u.test(c)) units.push(c); i++; } }
  const chunks = []; let buf = []; units.forEach((u) => { if (u === '-') { if (buf.length) chunks.push(buf); buf = []; } else buf.push(u); }); if (buf.length) chunks.push(buf);
  const out = [];
  chunks.forEach((ch) => {
    const vi = ch.map((u, k) => (SYL_V.includes(u) ? k : -1)).filter((k) => k >= 0);
    if (!vi.length) { out.push(ch.join('')); return; }
    let start = 0;
    vi.forEach((v, n) => { let end; if (n + 1 < vi.length) { const cons = vi[n + 1] - v - 1; end = v + 1 + (cons <= 1 ? 0 : cons - 1); } else end = ch.length; out.push(ch.slice(start, end).join('')); start = end; });
  });
  return out.filter(Boolean);
}
window.DIWA_SYLLABLES = syllables;
document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('[data-syl]'); if (b) { e.preventDefault(); window.DIWA_SAY_SYLLABLES(b.dataset.syl); } });
/* Say text one syllable at a time. onStep(wordIndex, syllableIndex) lets the page light up the chip being said. */
window.DIWA_SAY_SYLLABLES = function (text, onStep, onend) {
  stopAll();
  const ws = String(text).split(/\s+/).map((x) => x.replace(/^[^\p{L}]+|[^\p{L}-]+$/gu, '')).filter(Boolean);
  const steps = []; ws.forEach((w, wi) => syllables(w).forEach((s, si, arr) => steps.push({ wi, si, s, last: si === arr.length - 1 })));
  let k = 0, cancelled = false; const myToken = {}; window.__diwaSyl = myToken;
  const next = () => {
    if (window.__diwaSyl !== myToken || cancelled) return;
    if (k >= steps.length) { if (onStep) onStep(-1, -1); if (onend) onend(); return; }
    const st = steps[k++]; if (onStep) onStep(st.wi, st.si);
    const gap = st.last ? 520 : 260, after = () => setTimeout(next, gap);
    const src = clipFor('syl:' + st.s);
    if (src) playClip(src, 0.95, after).then((ok) => { if (!ok) synth(st.s, 0.7, after); });
    else synth(st.s, 0.7, after);
  };
  next();
  return () => { cancelled = true; stopAll(); };
};
function clipVoices() {
  const A = AUDIO(), out = [];
  if (A.voice) out.push([A.voice, Object.keys(A.files || {}).length || (A.packs && A.packs.map ? Object.keys(A.packs.map).length : 0)]);
  Object.entries(A.all || {}).forEach(([v, f]) => { if (v !== A.voice) out.push([v, Object.keys(f).length]); });
  Object.entries(A.voicePacks || {}).forEach(([v, P]) => { if (v !== A.voice && !(A.all && A.all[v])) out.push([v, Object.keys(P.map).length]); });
  return out.filter(([v, n]) => n && !isCousin(v));
}
function voiceStatus(esc) {
  const A = AUDIO(), n = Object.keys(A.files || {}).length;
  const np = A.packs && A.packs.map ? Object.keys(A.packs.map).length : 0;
  const cv = clipVoices();
  if (cv.length > 1) return `<label class="ok small">Recorded voice <select id="vClip">${cv.map(([v, k]) => `<option value="${esc(v)}" ${v === clipVoice() ? 'selected' : ''}>${esc(voiceLabel(v))} · ${k} clips</option>`).join('')}</select></label>`;
  if (np) return `<span class="ok small">Recorded voice: ${esc(voiceLabel(A.voice))} · ${np} clips (each bundle downloads the first time you need it)</span>`;
  if (n) return `<span class="ok small">Recorded voice: ${esc(voiceLabel(A.voice))} · ${n} clips, plays offline</span>`;
  const fv = filVoices();
  return `<span class="muted small">${fv.length ? 'Using ' + esc(fv[0].name) + '. ' : 'No Filipino voice in this browser. '}For a real Filipino voice, double-click <b>make_audio.bat</b> once (internet needed while it records), or open the app in Microsoft Edge, which has the natural voices Blessica and Angelo.</span>`;
}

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
// Line up the target words with the words heard (longest common run), so each word shows what was heard in its place.
function alignWords(t, h) {
  const n = t.length, m = h.length, L = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = t[i] === h[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  const out = []; let i = 0, j = 0;
  while (i < n || j < m) {
    if (i < n && j < m && t[i] === h[j]) { out.push([t[i++], h[j++]]); continue; }
    // a target word and a heard word both unmatched here: pair them as a swap
    if (i < n && j < m && L[i + 1][j + 1] === L[i][j]) { out.push([t[i++], h[j++]]); continue; }
    if (i < n && (j >= m || L[i + 1][j] >= L[i][j + 1])) out.push([t[i++], '']); else out.push(['', h[j++]]);
  }
  return out;
}
window.DIWA_ALIGN = alignWords;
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
    const timeQuiz = q.get('quiz') === 'time', quiz = q.get('quiz') === '1' || timeQuiz;
    const ASP = ['Completed', 'Incompleted', 'Contemplated'], ASP_TL = ['naganap', 'nagaganap', 'magaganap'];
    if (!cur) { view.innerHTML = '<div class="panel empty">No verb notes with a Forms table yet.</div>'; return; }
    const foci = Object.keys(cur.forms);
    const hidden = new Set(); if (quiz && !timeQuiz) foci.forEach((f, i) => ASP.forEach((_, j) => { if (Math.random() < 0.55) hidden.add(i + ':' + j); }));
    const cell = (f, i, j) => { const form = cur.forms[f][j]; const id = i + ':' + j;
      return hidden.has(id) ? `<td><input type="text" data-ans="${esc(form)}" placeholder="?" style="width:100%"></td>` : `<td><b>${esc(form)}</b> ${spk(form)}<div class="bay muted small">${esc(baybayin(form))}</div></td>`; };
    const uses = window.DIWA_USES || ((s, w) => s.words && s.words.some((x) => (x.links || []).includes(w.name)));
    const exAll = D.sentences.filter((s) => s.en && uses(s, cur)), ex = exAll.slice(0, 6);
    const pat = (cur.relations && cur.relations.pattern) || [];
    // More forms, worked out by rule from the actor row, only for the plain -um-, mag- and ma- patterns
    const root = (cur.name || '').toLowerCase(), ak = foci.find((f) => /^actor/.test(f)), done = ak ? String(cur.forms[ak][0]).toLowerCase() : '';
    const syl1 = (root.match(/^[^aeiou]*[aeiou]/) || [root.slice(0, 2)])[0];
    const umForm = /^[aeiou]/.test(root) ? 'um' + root : root.replace(/^([^aeiou]+)/, '$1um');
    const kind = done === umForm ? 'um' : (done === 'nag' + root || done === 'nag-' + root) ? 'mag' : done === 'na' + root ? 'ma' : '';
    const inf = kind === 'um' ? done : kind ? 'm' + done.slice(1) : '';
    const more = kind ? [['just did (recent past)', 'ka' + syl1 + root], ['to …, the plain form', inf], ['asking someone to', inf + ' ka']] : [];
    // Time-word quiz: the time word picks the aspect
    const TIMES = [['Kahapon', 0], ['Ngayon', 1], ['Bukas', 2]];
    const tq = [];
    if (timeQuiz) foci.forEach((f) => { if (!/^(actor|object)/.test(f)) return; TIMES.forEach(([tw, j]) => tq.push({ f, tw, j, form: cur.forms[f][j], tail: /^actor/.test(f) ? 'si Rose.' : 'ni Rose ito.' })); });
    tq.sort(() => Math.random() - 0.5);
    view.innerHTML = `<p class="eyebrow">Hurno ng Pandiwa · verb forge</p><h1>Every form of a root, in one grid</h1>
    <p class="sub">The affix chooses the focus (who or what is the topic); the repeated first syllable marks the aspect. Tap 🔈 to hear a form. Quiz mode hides about half the forms for you to forge.</p>
    <div class="grid" style="grid-template-columns:minmax(200px,260px) minmax(0,1fr)">
      <div class="panel"><div class="list">${verbs.map((w) => `<button class="${w.name === cur.name ? 'on' : ''}" data-v="${esc(w.name)}">${esc(w.tl)}<small>${esc(w.en)}</small></button>`).join('')}</div></div>
      <div class="panel"><p class="eyebrow">root · ${esc(cur.en)}</p><h2>${esc(cur.tl)} ${spk(cur.tl)} <span class="bay muted">${esc(cur.baybayin)}</span></h2>
        <div class="row" style="margin:6px 0 12px">${pat.map((p) => `<button class="pill" data-note="${esc(p)}">${esc(p)}</button>`).join('')}
          <a class="btn" href="#/forge/${encodeURIComponent(cur.name)}${quiz && !timeQuiz ? '' : '?quiz=1'}">${quiz && !timeQuiz ? 'Show all forms' : 'Quiz me'}</a><a class="btn" href="#/forge/${encodeURIComponent(cur.name)}${timeQuiz ? '' : '?quiz=time'}" title="Kahapon, Ngayon or Bukas picks the aspect">${timeQuiz ? 'Show all forms' : 'Time-word quiz'}</a>${quiz ? '<button class="btn primary" id="chk">Check</button><span id="score" class="small"></span>' : ''}</div>
        ${timeQuiz ? `<p class="small muted">The time word picks the aspect: <i>kahapon</i> (yesterday) → completed, <i>ngayon</i> (now) → incompleted, <i>bukas</i> (tomorrow) → contemplated. Type the form of <b>${esc(cur.tl)}</b> that fits. ⚠ The frames (<i>… si Rose.</i>, <i>… ni Rose ito.</i>) are templates, not yet checked by a speaker.</p>
        <ol class="note-body time-quiz">${tq.map((x) => `<li>${x.tw}, <input type="text" data-ans="${esc(x.form)}" placeholder="${esc(cur.tl)} · ${esc(x.f)}" style="width:11em"> ${x.tail}</li>`).join('')}</ol>` : `
        <div class="note-body"><table><thead><tr><th>Focus</th>${ASP.map((a, j) => `<th>${a}<div class="muted small">${ASP_TL[j]}</div></th>`).join('')}</tr></thead>
        <tbody>${foci.map((f, i) => `<tr><th>${esc(f)}</th>${ASP.map((_, j) => cell(f, i, j)).join('')}</tr>`).join('')}</tbody></table></div>
        ${more.length && !quiz ? `<h3 style="margin-top:14px">More forms</h3><div class="note-body"><table><tbody>${more.map(([k, v]) => `<tr><th>${k}</th><td><b>${esc(v)}</b> ${spk(v.replace(/ ka$/, ''))}</td></tr>`).join('')}</tbody></table>
          <p class="small muted">Worked out by rule from <i>${esc(done)}</i> (${kind === 'um' ? '-um-' : kind + '-'} verb) ⚠ not yet checked by a speaker.</p></div>` : ''}`}
        ${ex.length ? `<h3 style="margin-top:16px">In your sentences</h3><ul class="note-body">${ex.map((s) => `<li>${esc(s.tl)} ${spk(s.tl)} <span class="muted small">${esc(s.en)}</span></li>`).join('')}</ul>
        <div class="row"><a class="btn primary" href="#/drill?word=${encodeURIComponent(cur.name)}&all=1">Drill ${exAll.length > 1 ? 'all ' + exAll.length + ' sentences' : 'this sentence'} with ${esc(cur.tl)}</a><a class="btn" href="#/words/${encodeURIComponent(cur.name)}">Open in Salita</a></div>` : ''}
        <p class="small muted" style="margin-top:12px">Forms come from the word note’s Forms table: <a class="wl" data-note="${esc(cur.name)}">open ${esc(cur.name)}</a>.</p></div></div>`;
    view.querySelectorAll('[data-v]').forEach((b) => { b.onclick = () => { location.hash = '#/forge/' + encodeURIComponent(b.dataset.v) + (timeQuiz ? '?quiz=time' : quiz ? '?quiz=1' : ''); }; });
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
    const level = q.get('level') || '';
    const lv = (s) => s.level || (words(s.tl).length <= 4 ? 1 : words(s.tl).length <= 8 ? 2 : 3);
    let pool = D.sentences.filter((s) => s.en && words(s.tl).length > 1 && (!locus || s.locus === locus) && (!level || String(lv(s)) === level));
    // short lines first: shuffled inside each level, level 1 before 2 before 3
    pool = shuffle(pool).map((s, k) => [s, k]).sort((a, b) => lv(a[0]) - lv(b[0]) || a[1] - b[1]).map((x) => x[0]);
    let i = 0;
    const fv = filVoices();
    view.innerHTML = `<p class="eyebrow">Pakinig at Salita · listen and speak</p><h1>Hear it, say it, shadow it</h1>
    <p class="sub">Listen to the sentence, then say it back. In Chrome or Edge the microphone checks how close you were. With <b>coach.bat</b> open, Whisper listens on this computer instead (🎧, private: nothing leaves your PC) and also shows the words it was unsure of. Shadowing plays the sentence and starts listening as soon as it ends, so you echo it straight away.</p>
    <div class="panel" style="margin-bottom:14px"><div class="row">
      <select id="vLocus"><option value="">All loci</option>${loci.map((l) => `<option ${l === locus ? 'selected' : ''}>${esc(l)}</option>`).join('')}</select>
      <select id="vLevel" aria-label="Sentence length"><option value="">Short first, then longer</option>${[['1', 'Level 1 · up to 4 words'], ['2', 'Level 2 · 5 to 8 words'], ['3', 'Level 3 · longer']].map(([v, t]) => `<option value="${v}" ${v === level ? 'selected' : ''}>${t}</option>`).join('')}</select>
      <select id="vVoice">${(fv.length ? fv : voices).map((v) => `<option ${pickVoice() && pickVoice().name === v.name ? 'selected' : ''} value="${esc(v.name)}">${esc(v.name)} (${esc(v.lang)})</option>`).join('') || '<option>Default voice</option>'}</select>
      <select id="vEar" aria-label="Who listens" style="display:none"><option value="local">🎧 This computer (private)</option><option value="browser">Browser listener</option></select>
      <label class="chk">speed <input type="range" id="vRate" min="0.5" max="1.2" step="0.05" value="${rate()}"></label>
      <span style="margin-left:auto;max-width:520px">${voiceStatus(esc)}</span>
    </div></div>
    <div class="panel card"><p class="eyebrow" id="vCount"></p><div class="prompt" id="vTl"></div><div class="answer" id="vEn"></div>
      <div class="row" style="justify-content:center;margin-top:14px"><button class="btn" id="vPlay">🔈 Listen</button><button class="btn" id="vSlow">🐢 Slowly</button><button class="btn" id="vSyl">Pantig · by syllable</button><button class="btn primary" id="vSay">🎙 Say it</button><button class="btn" id="vShadow">Shadow</button><button class="btn" id="vNext">Next ›</button></div>
      <div id="vRes" class="answer" style="min-height:3em"></div></div>
    <div class="panel" style="margin-top:14px"><p class="eyebrow">Pantig · syllable by syllable</p><h3>Every vowel is its own beat</h3>
      <p class="small muted">Tagalog is spoken in syllables. A doubled vowel is two beats, so <b>aala</b> (a·a·la, will remember) is longer than <b>ala</b> (a·la); a hyphen is a catch in the throat, as in pag-ibig. Type a word or sentence, then hear it beat by beat.</p>
      <div class="row"><input type="text" id="sIn" value="aala" style="flex:1;min-width:200px"><button class="btn primary" id="sGo">Say it by syllable</button><button class="btn" id="sWhole">Say it whole</button>
        <button class="btn" data-pair="ala">ala</button><button class="btn" data-pair="aala">aala</button><button class="btn" data-pair="maalaala">maalaala</button><button class="btn" data-pair="umuulan">umuulan</button><button class="btn" data-pair="pag-ibig">pag-ibig</button></div>
      <div id="sChips" style="font-size:1.6rem;margin-top:12px;line-height:2.2"></div></div>`;
    const show = () => { const s = pool[i]; if (!s) { $('#vTl').textContent = 'No sentences here yet.'; return; } $('#vCount').textContent = `${i + 1} / ${pool.length}${s.locus ? ' · ' + s.locus : ''}`; $('#vTl').textContent = s.tl; $('#vEn').textContent = s.en; $('#vRes').innerHTML = ''; };
    /* Pronunciation coach: Whisper on this computer (app/coach.bat), nothing leaves the PC */
    const COACH = 'http://127.0.0.1:8766';
    let coachOn = false, heardWords = null, stopRec = null;
    const onPC = location.protocol === 'file:' || /^(127\.0\.0\.1|localhost)$/.test(location.hostname);   // the phone copy has no coach
    (onPC ? fetch(COACH + '/ping') : Promise.reject()).then((r) => r.json()).then((p) => { if (!p.ok) return; coachOn = true; const e = $('#vEar'); if (!e) return; e.style.display = ""; e.value = localStorage.getItem('diwa-ear') || 'local'; }).catch(() => {});
    const useCoach = () => coachOn && ($('#vEar') || {}).value !== 'browser';
    const listenLocal = (target) => new Promise((res) => {
      if (!navigator.mediaDevices || !window.MediaRecorder) { $('#vRes').innerHTML = '<span class="bad small">This browser cannot record. Try Chrome, Edge or Firefox.</span>'; res(null); return; }
      navigator.mediaDevices.getUserMedia({ audio: true }).then((stream) => {
        const rec = new MediaRecorder(stream), parts = [];
        rec.ondataavailable = (e) => { if (e.data.size) parts.push(e.data); };
        rec.onstop = () => {
          stream.getTracks().forEach((t) => t.stop()); stopRec = null; $('#vSay').textContent = '🎙 Say it';
          $('#vRes').innerHTML = '<span class="muted">Whisper is listening back… (a few seconds)</span>';
          fetch(COACH + '/hear', { method: 'POST', body: new Blob(parts, { type: rec.mimeType || 'audio/webm' }) }).then((r) => r.json()).then((j) => {
            if (j.error) { $('#vRes').innerHTML = `<span class="bad small">Coach: ${esc(j.error)}</span>`; res(null); return; }
            heardWords = j.words || []; res([j.heard || '']);
          }).catch(() => { $('#vRes').innerHTML = '<span class="bad small">The coach window closed. Double-click coach.bat again.</span>'; res(null); });
        };
        rec.start();
        const ms = 1800 + 600 * words(target).length, t = setTimeout(() => rec.state === 'recording' && rec.stop(), ms);
        stopRec = () => { clearTimeout(t); if (rec.state === 'recording') rec.stop(); };
        $('#vSay').textContent = '■ Done';
        $('#vRes').innerHTML = `<span class="muted">Nakikinig… say it now (stops by itself after ${Math.round(ms / 1000)} s, or press ■ Done)</span>`;
      }).catch((e) => { $('#vRes').innerHTML = `<span class="bad small">Microphone: ${esc(e.name || e)}. Allow the microphone for this page and try again.</span>`; res(null); });
    });
    const listen = () => new Promise((res) => {
      heardWords = null;
      if (useCoach()) { listenLocal(pool[i].tl).then(res); return; }
      if (!Rec) { $('#vRes').innerHTML = '<span class="muted small">This browser has no speech recognition. Open the page in Chrome or Edge, or double-click <b>coach.bat</b> so this computer can listen.</span>'; res(null); return; }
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
      const target = words(s.tl), said = words(best[0]), pairs = alignWords(target, said);
      ctx.logToday('reviews'); if (pct >= 80) ctx.logToday('correct'); ctx.saveP();
      $('#vRes').innerHTML = `<div><b class="${pct >= 80 ? 'ok' : pct >= 55 ? '' : 'bad'}">${pct}%</b> ${pct >= 90 ? 'Ang galing!' : pct >= 80 ? 'Magaling!' : pct >= 55 ? 'Malapit na (almost)' : 'Subukan ulit (try again)'}</div>
        <div class="word-pairs">${pairs.map(([t, h]) => `<span class="wp ${t && t === h ? 'ok' : 'bad'}"><b>${esc(t || '+')}</b><small>${t === h ? '✓' : h ? esc(h) : '—'}</small></span>`).join('')}</div>
        <div class="muted small">Top: the sentence. Under each word: what the ${heardWords ? 'coach on this computer' : 'microphone'} heard (— = missed, + = an extra word). Whole line heard: “${esc(best[0])}”</div>${unclear()}`;
    };
    /* Words Whisper was unsure of: often the sounds to practise (or Whisper's own weak spot) */
    const unclear = () => {
      if (!heardWords) return '';
      const low = heardWords.filter((w) => w.p < 0.5);
      return low.length ? `<div class="small" style="margin-top:6px">🎧 Whisper was unsure of: ${low.map((w) => `<b>${esc(w.w)}</b> <span class="muted">(${Math.round(w.p * 100)}%)</span>`).join(', ')}. Listen again to those, then say them slowly. Whisper is a machine guess, not a native speaker.</div>` : '<div class="small muted" style="margin-top:6px">🎧 Whisper was sure of every word it heard.</div>';
    };
    $('#vPlay').onclick = () => window.DIWA_SPEAK(pool[i] && pool[i].tl);
    $('#vSlow').onclick = () => window.DIWA_SPEAK(pool[i] && pool[i].tl, null, 0.65);
    $('#vSay').onclick = () => (stopRec ? stopRec() : score());
    $('#vEar').onchange = () => localStorage.setItem('diwa-ear', $('#vEar').value);
    const chips = (t) => { $('#sChips').innerHTML = String(t).split(/\s+/).filter(Boolean).map((w, wi) => `<span style="margin-right:18px;white-space:nowrap">${syllables(w).map((sy, si) => `<span class="pill" data-ch="${wi}-${si}" style="font-size:1.3rem;padding:4px 10px">${esc(sy)}</span>`).join('<span class="muted">·</span>')}</span>`).join(''); };
    const light = (wi, si) => { view.querySelectorAll('[data-ch]').forEach((c) => { const on = c.dataset.ch === wi + '-' + si; c.style.background = on ? 'var(--brass)' : ''; c.style.color = on ? 'var(--night)' : ''; }); };
    const bySyl = (t) => { chips(t); window.DIWA_SAY_SYLLABLES(t, light); };
    $('#sIn').oninput = () => chips($('#sIn').value);
    $('#sGo').onclick = () => bySyl($('#sIn').value);
    $('#sWhole').onclick = () => window.DIWA_SPEAK($('#sIn').value, null, 0.8);
    view.querySelectorAll('[data-pair]').forEach((b) => { b.onclick = () => { $('#sIn').value = b.dataset.pair; bySyl(b.dataset.pair); }; });
    $('#vSyl').onclick = () => { if (pool[i]) { $('#sIn').value = pool[i].tl; bySyl(pool[i].tl); } };
    chips($('#sIn').value);
    $('#vShadow').onclick = () => window.DIWA_SPEAK(pool[i] && pool[i].tl, () => setTimeout(score, 150)) || score();
    $('#vNext').onclick = () => { i = (i + 1) % Math.max(1, pool.length); show(); };
    const go = () => { const p = new URLSearchParams(); if ($('#vLocus').value) p.set('locus', $('#vLocus').value); if ($('#vLevel').value) p.set('level', $('#vLevel').value); location.hash = '#/voice' + (p.toString() ? '?' + p : ''); };
    $('#vLocus').onchange = go; $('#vLevel').onchange = go;
    $('#vVoice').onchange = () => localStorage.setItem(VOICE_KEY, $('#vVoice').value);
    if ($('#vClip')) $('#vClip').onchange = () => { localStorage.setItem(CLIP_VOICE_KEY, $('#vClip').value); stopAll(); };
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
    // nested circles: each group a circle sized by its loci, Rose's home circle marked.
    // They sit side by side in a wrapping row (HTML, not one fixed SVG), so they never overlap or clip on any screen.
    let svg = '';
    if (groups) {
      const most = Math.max(...groups.map(([, list]) => list.length));
      svg = `<div class="nest-row">` + groups.map(([name, list]) => {
        const mine = ringOf(list), d = Math.round(130 + 110 * Math.sqrt(list.length / most));
        const [lit, all] = list.reduce((a, l) => { const [x, y] = ctx.lanternsOf(l); return [a[0] + x, a[1] + y]; }, [0, 0]);
        return `<a class="nest-ring locus-dot${mine ? ' mine' : ''}" data-p="${esc(path.concat([name]).join('|'))}" href="#/nest?p=${encodeURIComponent(path.concat([name]).join('|'))}" style="--d:${d}px">`
          + `<span class="nest-name">${esc(name)}</span><span class="nest-sub">${list.length} ${list.length === 1 ? 'locus' : 'loci'}${mine ? ' · Rose’s home' : ''}</span>${all ? `<span class="nest-sub" title="${lit} of ${all} lanterns lit">🏮 ${lit}/${all} lit</span><span class="nest-bar" aria-hidden="true"><i style="width:${Math.round(100 * lit / all)}%"></i></span>` : ''}</a>`;
      }).join('') + `</div>`;
    }
    view.innerHTML = `<p class="eyebrow">Pugad · the nested hearth</p><h1>From the wide world to the hearth</h1>
    <p class="sub">Places sit inside places, like nesting bowls: the world holds the islands, the islands hold the provinces, the provinces hold your loci, and each locus holds its <i>pook</i>: real barangays and villages, each with three rooms. Click a circle to go in. ${home ? `Rose’s home, ${esc(home.name)}, sits in ${esc(home.geo.region)}, ${esc(home.geo.island)}.` : ''}</p>
    <div class="row" style="margin-bottom:12px">${crumbs.map(([n, p], k) => `<a class="btn ${k === crumbs.length - 1 ? 'primary' : ''}" href="#/nest${p ? '?p=' + encodeURIComponent(p) : ''}">${esc(n)}</a>`).join('<span class="muted">›</span>')}</div>
    ${groups ? `<div class="panel">${svg}</div>` : `<div class="grid g2"><div class="panel"><div class="list">${items.map((l) => `<button data-l="${esc(l.name)}">${esc(l.name)}<small>${esc(l.theme || 'theme open')} · ${l.stations.length} stairs · ${ctx.lanternsOf(l)[0]} lit${(D.pook || []).some((p) => p.locus === l.name) ? ' · ' + (D.pook || []).filter((p) => p.locus === l.name).length + ' pook' : ''}</small></button>`).join('')}</div></div><div class="panel locus-panel" id="lp">${ctx.locusPanel(items[0] && items[0].name)}</div></div>`}`;
    view.querySelectorAll('[data-p]').forEach((g) => { g.onclick = () => { location.hash = '#/nest?p=' + encodeURIComponent(g.dataset.p); }; });
    view.querySelectorAll('[data-l]').forEach((b) => { b.onclick = () => { document.getElementById('lp').innerHTML = ctx.locusPanel(b.dataset.l); }; });
  },
};

/* ---------------- Mapa: works offline (local Leaflet + bundled province shapes) ---------------- */
function loadOnce(src, css) {
  return new Promise((ok, bad) => {
    if (css) { if (!document.querySelector(`link[href="${src}"]`)) { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = src; document.head.appendChild(l); } ok(); return; }
    if (document.querySelector(`script[src="${src}"]`)) { ok(); return; }
    const sc = document.createElement('script'); sc.src = src; sc.onload = ok; sc.onerror = bad; document.head.appendChild(sc);
  });
}
function inRing(pt, ring) {
  let c = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < ((xj - xi) * (pt[1] - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function inFeature(pt, f) {
  const g = f.geometry, polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  return polys.some((poly) => inRing(pt, poly[0]) && !poly.slice(1).some((h) => inRing(pt, h)));
}

/* ---------------- Kasaysayan timeline (under the Mapa) ---------------- */
function timelineEvents(D) {
  const out = [];
  Object.entries(D.collections || {}).forEach(([g, list]) => list.forEach((n) => {
    const y = /(\d{3,4})/.exec(String((n.meta || {}).year || ''));
    if (y) out.push({ year: +y[1], label: String(n.meta.year), name: n.name, title: n.meta.title_tl || n.name, locus: n.meta.locus || '', group: g, summary: n.summary || '' });
  }));
  return out.sort((a, b) => a.year - b.year || a.name.localeCompare(b.name));
}
function timelineHTML(ctx, ev) {
  if (!ev.length) return '';
  const { esc } = ctx;
  const lo = ev[0].year, hi = ev[ev.length - 1].year;
  const saved = +(localStorage.getItem('diwa-timeline-year') || hi);
  const y = Math.min(hi, Math.max(lo, saved));
  return `<div class="panel" style="margin-top:12px"><p class="eyebrow">Kasaysayan · timeline</p>
    <div class="row"><b id="tlYear" style="font-size:calc(22px*var(--fz,1));min-width:4ch">${y}</b>
      <input type="range" id="tlRange" min="${lo}" max="${hi}" value="${y}" style="flex:1;min-width:180px" aria-label="Show history up to this year">
      <span class="muted small">${lo} to ${hi}</span><button class="btn" id="tlWalk">▶ Walk the timeline</button></div>
    <p class="small muted">Slide through the years. Click an event to see its place on the map.</p>
    <div id="tlList" class="timeline">${ev.map((e, i) => `<button class="tl-ev" data-i="${i}" ${e.year > y ? 'hidden' : ''}><b>${esc(e.label)}</b> ${esc(e.title)}<small>${esc(e.locus || 'no locus')} · ${esc(e.group)}</small></button>`).join('')}</div></div>`;
}
function bindTimeline(ctx, ev, go) {
  const r = document.getElementById('tlRange');
  if (!r) return;
  const show = () => {
    const y = +r.value; document.getElementById('tlYear').textContent = y; localStorage.setItem('diwa-timeline-year', y);
    let last = null;
    document.querySelectorAll('#tlList .tl-ev').forEach((b) => { const e = ev[+b.dataset.i]; b.hidden = e.year > y; b.classList.remove('on'); if (e.year <= y) last = b; });
    if (last) last.classList.add('on');
  };
  r.oninput = show; show();
  // Walk the timeline: step through every event from the first, flying to each place, until the end or Stop
  let timer = null;
  const w = document.getElementById('tlWalk');
  const stop = () => { clearInterval(timer); timer = null; w.textContent = '▶ Walk the timeline'; };
  w.onclick = () => {
    if (timer) { stop(); return; }
    let i = 0; w.textContent = '■ Stop';
    const step = () => {
      if (!document.body.contains(w) || i >= ev.length) { stop(); return; }
      const e = ev[i++]; r.value = e.year; show();
      const b = document.querySelector(`#tlList .tl-ev[data-i="${i - 1}"]`);
      document.querySelectorAll('#tlList .tl-ev.on').forEach((x) => x.classList.remove('on')); if (b) { b.classList.add('on'); b.scrollIntoView({ block: 'nearest' }); }
      go(e);
    };
    step(); timer = setInterval(step, 2600);
  };
  document.querySelectorAll('#tlList .tl-ev').forEach((b) => { b.onclick = () => { const e = ev[+b.dataset.i]; go(e); if (!e.locus) ctx.openNote && ctx.openNote(e.name); }; b.ondblclick = () => ctx.openNote && ctx.openNote(ev[+b.dataset.i].name); });
}
R.map = {
  label: 'Mapa', tl: 'map',
  render(ctx, arg, q) {
    const { D, esc, view } = ctx;
    const pooks = (D.pook || []).filter((p) => p.geo && p.geo.lat != null);
    const wantPook = q && q.get ? q.get('pook') : '';
    const pts = D.loci.filter((l) => l.geo && l.geo.lat != null);
    // Planned loci (planned/, type planned-locus): pins with sources, no stations yet
    const planned = ((D.collections || {}).planned || []).filter((n) => n.type === 'planned-locus' && n.meta && n.meta.lat != null && n.meta.lat !== '');
    const ph = pts.filter((l) => l.geo.country !== 'USA');
    const away = pts.filter((l) => l.geo.country === 'USA');
    const events = timelineEvents(D);
    const BASES = {
      none: { label: 'Built-in map only (works offline)' },
      sat: { label: 'Satellite (Esri)', url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', attr: 'Imagery &copy; Esri, Maxar, Earthstar Geographics', op: 0.85 },
      topo: { label: 'Terrain (Esri)', url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}', attr: 'Tiles &copy; Esri', op: 0.6 },
      gray: { label: 'Quiet grey (Esri)', url: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', attr: 'Tiles &copy; Esri', op: 0.5 },
    };
    let baseKey = localStorage.getItem('diwa-map-base') || 'none';
    if (!BASES[baseKey]) baseKey = 'none';
    const base = BASES[baseKey], online = baseKey !== 'none';
    view.innerHTML = `<p class="eyebrow">Mapa · the palace on the map</p><h1>Where each locus really is</h1>
    <p class="sub">Every locus on a real map, offline. Pick a place to fly there, or walk the history timeline underneath.</p>
    <details class="panel how-to" style="margin-bottom:12px"><summary>How to use the map</summary><p class="small">The islands are drawn from a map that lives inside the app, so this works with no internet and behind any VPN. Drag to move, scroll or pinch to zoom, hover a province for its name, click a place to open it. Gold lines run home to Pasig. Small gold dots are the <i>pook</i>: barangays and villages inside each locus. Zoom in close and the real barangay outlines of each locus town appear: hover one for its name, and the pook glow gold. A ★ marks a country's capital today (Maynila and Washington DC); a ☆ marks a former capital or a state capital (Juneau, Alaska's). hollow dashed rings are <i>planned loci</i>, places with sources whose stations come later.</p></details>
    <div class="panel" style="margin-bottom:12px"><div class="row">
      <label class="chk">Fly to <select id="mFly" aria-label="Fly to a locus"><option value="">choose a place…</option><optgroup label="Pilipinas">${ph.map((l) => `<option>${esc(l.name)}</option>`).join('')}</optgroup>${away.length ? `<optgroup label="Away from the islands">${away.map((l) => `<option>${esc(l.name)}</option>`).join('')}</optgroup>` : ''}</select></label>
      ${[...new Set(away.map((l) => l.geo.region))].filter((r) => away.filter((l) => l.geo.region === r).length > 1).map((r) => `<button class="btn primary" data-fly-region="${esc(r)}">Fly to ${esc(r)}</button>`).join('')}<button class="btn" data-fly-us="1">The whole United States</button><button class="btn" data-fly-caps="1" title="Fly from Maynila to Washington DC">★ Dalawang kabisera · the two capitals</button><button class="btn" data-fly="">Back to the islands</button>
      <label class="chk">Background <select id="mBase">${Object.entries(BASES).map(([k, b]) => `<option value="${k}" ${k === baseKey ? 'selected' : ''}>${esc(b.label)}</option>`).join('')}</select></label></div></div>
    <div class="grid g2"><div class="panel" id="mapBox" style="height:clamp(420px,78vh,760px);align-self:start;position:sticky;top:8px;padding:0;overflow:hidden;background:#0b1424"></div><div class="panel locus-panel" id="lp">${ctx.locusPanel(D.rose.home)}</div></div>
    ${timelineHTML(ctx, events)}`;
    const box = document.getElementById('mapBox');
    const showLocus = (n, pk) => {
      document.getElementById('lp').innerHTML = ctx.locusPanel(n);
      if (pk) { const d = document.getElementById('pook-' + pk.replace(/[^A-Za-z0-9]/g, '-')); if (d) { d.open = true; d.scrollIntoView({ block: 'nearest' }); } }
    };
    let mapRef = null;
    document.getElementById('mFly').onchange = (e) => {
      const l = pts.find((x) => x.name === e.target.value); if (!l) return;
      showLocus(l.name); if (mapRef) mapRef.flyTo([l.geo.lat, l.geo.lon], 8, { duration: 1.2 });
    };
    bindTimeline(ctx, events, (ev) => {
      const l = pts.find((x) => x.name === ev.locus);
      if (!l) return;
      showLocus(l.name);
      if (mapRef) mapRef.flyTo([l.geo.lat, l.geo.lon], Math.max(mapRef.getZoom(), 8), { duration: 0.8 });
    });
    const fallback = () => {
      if (!box.isConnected) return;
      const lat = ph.map((l) => l.geo.lat), lon = ph.map((l) => l.geo.lon);
      const a = Math.min(...lat) - 1, b = Math.max(...lat) + 1, c0 = Math.min(...lon) - 1, d = Math.max(...lon) + 1;
      const X = (v) => 40 + ((v - c0) / (d - c0)) * 400, Y = (v) => 20 + ((b - v) / (b - a)) * 480;
      box.innerHTML = `<svg viewBox="0 0 520 520" style="width:100%">${ph.map((l) => `<g data-l="${esc(l.name)}" style="cursor:pointer"><circle cx="${X(l.geo.lon)}" cy="${Y(l.geo.lat)}" r="7" fill="${l.name === D.rose.home ? '#d98a9a' : '#5c8c82'}"/><text x="${X(l.geo.lon) + 10}" y="${Y(l.geo.lat) + 4}" font-size="12" fill="#f1ead9" font-family="Inter">${esc(l.name)}</text></g>`).join('')}</svg>`;
      box.querySelectorAll('[data-l]').forEach((g) => { g.onclick = () => showLocus(g.dataset.l); });
    };
    const draw = () => {
      if (!box.isConnected) return;
      const L = window.L, GEO = window.DIWA_GEO;
      const map = L.map(box, { zoomSnap: 0.25, attributionControl: true, preferCanvas: false });
      mapRef = map;
      map.attributionControl.setPrefix('');
      const islands = L.latLngBounds(ph.map((l) => [l.geo.lat, l.geo.lon])).pad(0.15);
      map.fitBounds(islands);
      if (online) L.tileLayer(base.url, { maxZoom: 14, opacity: base.op, attribution: base.attr }).addTo(map);
      if (GEO) {
        const lit = new Set();
        GEO.features.forEach((f) => { if (pts.some((l) => inFeature([l.geo.lon, l.geo.lat], f))) lit.add(f.properties.name); });
        L.geoJSON(GEO, {
          style: (f) => ({ color: '#3d5a6c', weight: 0.8, fillColor: lit.has(f.properties.name) ? '#c6a15b' : '#1d3346', fillOpacity: lit.has(f.properties.name) ? (online ? 0.25 : 0.45) : (online ? 0.08 : 0.9) }),
          onEachFeature: (f, layer) => {
            layer.bindTooltip(f.properties.name + (f.properties.region ? ' · ' + f.properties.region.replace(/\s*\(.*\)/, '') : ''), { sticky: true });
            layer.on('mouseover', () => layer.setStyle({ weight: 2, color: '#e6c98a' }));
            layer.on('mouseout', () => layer.setStyle({ weight: 0.8, color: '#3d5a6c' }));
          },
        }).addTo(map);
        map.attributionControl.addAttribution('Shapes: Natural Earth');
      }
      // Barangay outlines of every locus town (map/ph-barangays.js, made by tools/fetch_sources.py): shown from zoom 11
      const BR = window.DIWA_BRGY;
      if (BR) {
        map.createPane('brgy').style.zIndex = 405;
        const byCode = new Map(pooks.filter((p) => p.psgc).map((p) => [p.psgc, p]));
        const pookOf = (f) => byCode.get(f.properties.p) || pooks.find((p) => p.locus === f.properties.l && p.name.toLowerCase() === f.properties.n.replace(/\s*\(.*\)$/, '').toLowerCase());
        const brgy = L.geoJSON(BR, {
          pane: 'brgy', renderer: L.canvas({ pane: 'brgy', padding: 0.3 }),
          style: (f) => { const p = pookOf(f); return { color: p ? '#ffd98a' : '#a8e0d2', weight: p ? 2.2 : 1, opacity: 0.9, fillColor: p ? '#e6c374' : '#0b1424', fillOpacity: p ? 0.55 : 0.35 }; },
          onEachFeature: (f, layer) => {
            const p = pookOf(f);
            layer.bindTooltip(`<b>${esc(f.properties.n)}</b> · barangay · ${esc(f.properties.t)}${p ? ' · ⌂ pook' : ''}`, { sticky: true, className: 'diwa-tip' });
            layer.on('click', () => showLocus(f.properties.l, p ? p.name : ''));
          },
        });
        const showB = () => { const on = map.getZoom() >= 11; if (on && !map.hasLayer(brgy)) brgy.addTo(map); else if (!on && map.hasLayer(brgy)) map.removeLayer(brgy); };
        map.on('zoomend', showB); showB();
        map.attributionControl.addAttribution('Barangays: PSA, NAMRIA (CC BY-IGO)');
      }
      const home = pts.find((l) => l.name === D.rose.home);
      ph.forEach((l) => { if (home && l !== home) L.polyline([[home.geo.lat, home.geo.lon], [l.geo.lat, l.geo.lon]], { color: '#c6a15b', weight: 1.2, opacity: 0.6, dashArray: '4 4', interactive: false }).addTo(map); });
      pts.forEach((l) => {
        const isHome = l === home;
        const m = L.circleMarker([l.geo.lat, l.geo.lon], { radius: isHome ? 10 : 7, color: '#0b1424', weight: 2, fillColor: isHome ? '#d98a9a' : '#5cc0a8', fillOpacity: 1, pane: 'markerPane' }).addTo(map);
        const dir = { Caloocan: 'left', Bulacan: 'top', Marilao: 'left', 'San Francisco': 'left' }[l.name] || 'right';
        const off = { left: [-8, 0], top: [0, -8], right: [8, 0] }[dir];
        m.bindTooltip(`${capStar(l.capital_now, l.capital)}<b>${esc(l.name)}</b>${l.baybayin ? ` <span class="bay">${esc(l.baybayin)}</span>` : ''}`, { permanent: true, direction: dir, offset: off, className: 'diwa-tip' + (dir !== 'right' ? ' near-home' : '') });
        m.on('mouseover', () => { if (l.theme) m.getTooltip().setContent(`${capStar(l.capital_now, l.capital)}<b>${esc(l.name)}</b> · ${esc(l.theme)}${l.capital ? ' · ' + esc(l.capital) : ''}${l.baybayin ? ` <span class="bay">${esc(l.baybayin)}</span>` : ''}`); });
        m.on('mouseout', () => { m.getTooltip().setContent(`${capStar(l.capital_now, l.capital)}<b>${esc(l.name)}</b>${l.baybayin ? ` <span class="bay">${esc(l.baybayin)}</span>` : ''}`); });
        m.on('click', () => { showLocus(l.name); map.flyTo([l.geo.lat, l.geo.lon], Math.max(map.getZoom(), 9), { duration: 0.8 }); });
      });
      // Planned loci: hollow dashed rings; click opens the note with its sources
      planned.forEach((n) => {
        const m = L.circleMarker([+n.meta.lat, +n.meta.lon], { radius: 7, color: '#e6c98a', weight: 2, dashArray: '3 3', fill: true, fillColor: '#0b1424', fillOpacity: 0.6, pane: 'markerPane' }).addTo(map);
        const star = capStar(n.meta['capital-now'], n.meta.capital);
        m.bindTooltip(`${star}<b>${esc(n.name)}</b> · planned${n.meta.capital ? ' · ' + esc(n.meta.capital) : ''}`, { direction: 'top', offset: [0, -6], className: 'diwa-tip' });
        m.on('click', () => { if (ctx.openNote) ctx.openNote(n.name); });
      });
      // Pook: barangay and nayon inside each locus, as small gold diamonds
      pooks.forEach((p) => {
        const m = L.circleMarker([p.geo.lat, p.geo.lon], { radius: 4, color: '#0b1424', weight: 1.5, fillColor: '#e6c374', fillOpacity: 1, pane: 'markerPane' }).addTo(map);
        m.bindTooltip(`<b>${esc(p.name)}</b> · ${esc(p.kind)} · ${esc(p.locus)}`, { direction: 'top', offset: [0, -4], className: 'diwa-tip' });
        m.on('click', () => { showLocus(p.locus, p.name); map.flyTo([p.geo.lat, p.geo.lon], Math.max(map.getZoom(), 12), { duration: 0.8 }); });
      });
      if (wantPook) {
        const p = pooks.find((x) => x.name === wantPook);
        if (p) { showLocus(p.locus, p.name); map.setView([p.geo.lat, p.geo.lon], 12); }
      }
      // Keep the permanent name labels from piling up: Baybayin hides when zoomed out, and a
      // label that would sit on top of one already shown waits until you zoom in (home first,
      // then capitals, then the rest; hovering a dot still shows its name).
      const tips = pts.map((l) => ({ l, m: null }));
      map.eachLayer((ly) => { const t = ly.getTooltip && ly.getTooltip(); if (t && t.options.permanent) { const it = tips.find((x) => ly.getLatLng && x.l.geo.lat === ly.getLatLng().lat && x.l.geo.lon === ly.getLatLng().lng); if (it) it.m = ly; } });
      const rank = (l) => (l.name === D.rose.home ? 0 : l.capital ? 1 : 2);
      tips.sort((p, q) => rank(p.l) - rank(q.l));
      const declutter = () => {
        box.classList.toggle('far', map.getZoom() < 7.5);
        const shown = [], frame = box.getBoundingClientRect();
        tips.forEach(({ m }) => {
          const el = m && m.getTooltip() && m.getTooltip().getElement();
          if (!el) return;
          el.style.visibility = '';
          if (getComputedStyle(el).display === 'none') return;
          const r = el.getBoundingClientRect();
          const clash = shown.some((q) => r.left < q.right + 2 && r.right > q.left - 2 && r.top < q.bottom + 1 && r.bottom > q.top - 1);
          const off = r.right > frame.right + 1 || r.left < frame.left - 1;
          if (clash || off) el.style.visibility = 'hidden'; else shown.push(r);
        });
      };
      tips.forEach(({ m }) => { if (!m) return; m.on('mouseover', () => { const el = m.getTooltip().getElement(); if (el) { el.style.visibility = ''; el.style.zIndex = 900; } }); m.on('mouseout', () => { const el = m.getTooltip().getElement(); if (el) el.style.zIndex = ''; declutter(); }); });
      map.on('zoomend moveend', declutter); declutter();
      view.querySelectorAll('[data-fly]').forEach((btn) => { btn.onclick = () => {
        const l = pts.find((x) => x.name === btn.dataset.fly);
        if (l) { map.flyTo([l.geo.lat, l.geo.lon], 8, { duration: 1.2 }); showLocus(l.name); } else map.flyToBounds(islands, { duration: 1.2 });
      }; });
      // The two capitals today: fly to Maynila, then across to Washington DC, and say what ties them
      view.querySelectorAll('[data-fly-caps]').forEach((btn) => { btn.onclick = () => {
        const caps = pts.filter((x) => x.capital_now).map((x) => ({ name: x.name, lat: x.geo.lat, lon: x.geo.lon, cap: x.capital, now: x.capital_now }))
          .concat(planned.filter((n) => n.meta['capital-now']).map((n) => ({ name: n.name, lat: +n.meta.lat, lon: +n.meta.lon, cap: n.meta.capital, now: n.meta['capital-now'], planned: true })));
        if (!caps.length) return;
        const ph0 = caps.find((c) => c.now === 'Philippines') || caps[0], us0 = caps.find((c) => c !== ph0);
        map.flyTo([ph0.lat, ph0.lon], 7, { duration: 1.2 });
        if (us0) setTimeout(() => { if (box.isConnected) map.flyTo([us0.lat, us0.lon], 6, { duration: 2 }); }, 2600);
        const lp = document.getElementById('lp');
        if (lp) lp.innerHTML = `<p class="eyebrow">★ Dalawang kabisera · the two capitals</p><h2>${esc(ph0.name)} and ${esc(us0 ? us0.name : '')}</h2>
          ${caps.map((c) => `<div class="callout"><div class="callout-title">★ ${esc(c.name)} · ${esc(c.now)}</div><p class="small">${esc(c.cap)}</p><p class="small"><a data-note="${esc(c.name)}">Open the ${c.planned ? 'planned locus' : 'locus'} note</a></p></div>`).join('')}
          <p class="small">Kabisera means capital. For almost three years (1942–1945) the Philippine government in exile worked from Washington; the Washington DC note gives the dates and sources.</p>`;
      }; });
      // The whole United States: every away locus and every planned pin outside the Philippines
      view.querySelectorAll('[data-fly-us]').forEach((btn) => { btn.onclick = () => {
        const us = away.map((x) => [x.geo.lat, x.geo.lon]).concat(planned.filter((n) => n.meta.country === 'USA').map((n) => [+n.meta.lat, +n.meta.lon]));
        if (us.length) map.flyToBounds(L.latLngBounds(us).pad(0.1), { duration: 1.2 });
      }; });
      // A region with several away loci (California's third walk): fit them all in view
      view.querySelectorAll('[data-fly-region]').forEach((btn) => { btn.onclick = () => {
        const here = away.filter((x) => x.geo.region === btn.dataset.flyRegion);
        if (here.length) { map.flyToBounds(L.latLngBounds(here.map((x) => [x.geo.lat, x.geo.lon])).pad(0.25), { duration: 1.2 }); showLocus(here[0].name); }
      }; });
    };
    document.getElementById('mBase').onchange = (e) => { localStorage.setItem('diwa-map-base', e.target.value); ctx.rerender ? ctx.rerender() : window.dispatchEvent(new HashChangeEvent('hashchange')); };
    loadOnce('vendor/leaflet/leaflet.css', true)
      .then(() => Promise.all([loadOnce('vendor/leaflet/leaflet.js'), loadOnce('map/ph-map.js').catch(() => null), loadOnce('map/ph-barangays.js').catch(() => null)]))
      .then(draw)
      .catch((e) => { console.warn('map fallback', e); fallback(); });
  },
};

/* ---------------- Mga Peg: Major System, English and Tagalog side by side ---------------- */
R.pegs = {
  label: 'Mga Peg', tl: 'major system',
  render(ctx, arg, q) {
    const { D, esc, view, spk, $ } = ctx;
    const w0 = q.get('w') || 'Rose';
    const rows = D.major || [];
    // The station pegs, 0 to 99: each station's peg field reads "N · word (meaning)…"; stations past 99 reuse the peg of N-100 "wearing a korona"
    const PG = {};
    D.loci.forEach((l) => (l.stations || []).forEach((st) => {
      const m = /^(\d+)\s*·\s*([^(:⚠]+?)\s*(?:\(([^)]*)\))?(?=\s|:|$)/.exec(st.peg || ''); if (!m) return;
      const n = +m[1] % 100, p = PG[n] = PG[n] || { n, word: '', en: '', warn: false, at: [] };
      if (+m[1] < 100 || !p.word) { p.word = m[2].trim(); p.en = m[3] || p.en; }
      p.warn = p.warn || /⚠/.test(st.peg); p.at.push({ locus: l.name, roman: st.roman, crown: +m[1] >= 100 });
    }));
    const pegNums = Object.keys(PG).map(Number).sort((a, b) => a - b);
    const quizOn = q.get('quiz') === '1';
    view.innerHTML = `<p class="eyebrow">Mga Peg · the Major System</p><h1>Numbers become sounds, sounds become pictures</h1>
    <p class="sub">Type any word to get its number in both systems and its Baybayin. Type a number to find vault words that carry it. Rose is 40 in both systems.</p>
    <div class="grid g2"><div class="panel">
      <div class="row"><input type="text" id="enc" value="${esc(w0)}" style="flex:1;font-size:1.1rem" placeholder="a word or a number"></div>
      <div id="encOut" style="margin-top:14px"></div></div>
      <div class="panel"><h3>Side by side</h3><div class="note-body"><table><thead><tr><th>#</th><th>English</th><th>peg</th><th>Tagalog</th><th>Baybayin</th><th>peg</th></tr></thead><tbody>
      ${rows.map((r) => `<tr><td><b>${esc(r.digit)}</b></td><td>${esc(r['english sounds'])}</td><td>${esc(r['english peg'])}</td><td>${esc(r['tagalog sounds'])}</td><td class="bay">${esc(r.baybayin)}</td><td>${esc(r['tagalog peg'])}</td></tr>`).join('') || '<tr><td colspan="6">Add pegs/Major System.md to the vault.</td></tr>'}
      </tbody></table></div><p class="small"><a class="wl" data-note="Major System">Read the Major System note</a> · <a href="tahanan-app.html">the 30 Grammar Pegs</a></p></div></div>
    ${pegNums.length ? `<div class="panel" style="margin-top:14px"><div class="row" style="justify-content:space-between"><h3 style="margin:0">The station pegs, 0 to 99</h3>
      <a class="btn ${quizOn ? '' : 'primary'}" href="#/pegs${quizOn ? '' : '?quiz=1'}">${quizOn ? 'Show the list' : 'Peg quiz'}</a></div>
      <p class="small muted">Each palace station has a number, and each number a picture word built from its sounds. Stations past 99 reuse the peg of the last two digits, wearing a <i>korona</i> (crown) 👑.</p>
      ${quizOn ? `<div id="pq" class="card" style="text-align:center"></div>` : `<div class="note-body"><table class="peg-list"><thead><tr><th>#</th><th>Peg</th><th>Used at</th></tr></thead><tbody>
      ${pegNums.map((n) => { const p = PG[n]; return `<tr><td><b>${n}</b></td><td><b>${esc(p.word)}</b> ${spk(p.word)}${p.en ? ` <span class="muted small">${esc(p.en)}</span>` : ''}${p.warn ? ' <span title="not yet checked by a speaker">⚠</span>' : ''}</td><td class="small">${p.at.map((a) => `<a href="#/?locus=${encodeURIComponent(a.locus)}">${esc(a.locus)} ${esc(a.roman)}${a.crown ? ' 👑' : ''}</a>`).join(' · ')}</td></tr>`; }).join('')}</tbody></table></div>`}</div>` : ''}`;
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
    // Peg quiz: a number appears, say or type its peg word; a peg word appears, give its number
    if (quizOn && pegNums.length) {
      let right = 0, asked = 0;
      const ask = () => {
        const n = pegNums[Math.floor(Math.random() * pegNums.length)], p = PG[n], back = Math.random() < 0.5;
        $('#pq').innerHTML = `<p class="eyebrow">${asked} asked · ${right} right</p><div class="prompt">${back ? esc(p.word) : n}</div>
          <p class="small muted">${back ? 'Which number is this peg?' : 'Which word is the peg for this number?'}</p>
          <div class="row" style="justify-content:center"><input type="text" id="pqIn" autocomplete="off" style="max-width:220px" aria-label="Your answer"><button class="btn primary" id="pqGo">Check</button></div><div id="pqRes" class="answer"></div>`;
        const go = () => {
          const v = $('#pqIn').value.trim().toLowerCase(), bare = (t) => t.toLowerCase().normalize('NFD').replace(/[^a-z-]/g, ''), ok = back ? +v === n && v !== '' : bare(v) === bare(p.word);
          asked++; if (ok) right++;
          $('#pqRes').innerHTML = `<b class="${ok ? 'ok' : 'bad'}">${ok ? 'Tama!' : 'Hindi pa'}</b> ${n} · ${esc(p.word)}${p.en ? ' (' + esc(p.en) + ')' : ''} <span class="muted small">at ${p.at.map((a) => esc(a.locus + ' ' + a.roman)).join(', ')}</span> <button class="btn" id="pqNext">Next ›</button>`;
          $('#pqNext').onclick = ask; $('#pqNext').focus();
        };
        $('#pqGo').onclick = go; $('#pqIn').onkeydown = (e) => { if (e.key === 'Enter') go(); }; $('#pqIn').focus();
      };
      ask();
    }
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
      <p class="small muted">Names from other languages are written by sound, not by English letters. <i>Rose</i> is said “rows”, so it becomes ro + s: ᜇᜓᜐ᜔. There is no separate letter for r: it shares ᜇ with d. Spellings of foreign names vary from writer to writer; this is one common way.</p>
      <h3 style="margin-top:18px">Trace it</h3><p class="small muted">Copy each letter of the word above with your finger or mouse, over the faint guide.</p>
      <div class="row" style="align-items:center"><canvas id="tr" width="260" height="260" style="width:min(260px,70vw);aspect-ratio:1;border:1px solid var(--panel-edge);border-radius:12px;touch-action:none;background:rgba(241,234,217,.03)"></canvas>
        <div><p id="trInfo" class="small"></p><div class="row"><button class="btn" id="trPrev">‹</button><button class="btn" id="trClear">Clear</button><button class="btn primary" id="trNext">Next letter ›</button></div></div></div>
      <h3 style="margin-top:18px">Read it</h3><div class="row"><select id="qDir" aria-label="Quiz direction"><option value="read">Baybayin → word</option><option value="write">word → Baybayin</option></select></div><p class="small muted" id="qAsk">Which word is this?</p><div class="bay" id="qBay" style="font-size:3rem;text-align:center"></div><div class="row" id="qOpts" style="justify-content:center"></div><p class="answer" id="qRes" style="text-align:center"></p>
      <p class="small muted">The script font travels with your vault (_fonts), so this shows on any computer.</p></div>
      <div class="panel"><div class="note-body">${note ? note.html : '<p class="muted">Add baybayin/Baybayin.md to the vault for the chart and history.</p>'}</div></div></div>`;
    // Tracing: one Baybayin letter (with its kudlit or virama) at a time, big and faint, to draw over
    const cv = $('#tr'), cx = cv.getContext('2d');
    let glyphs = [], gi = 0, drawing = false;
    const glyphFont = () => getComputedStyle($('#bOut')).fontFamily;
    const paint = () => {
      cx.clearRect(0, 0, 260, 260); const g = glyphs[gi] || '';
      cx.fillStyle = 'rgba(201,162,90,.22)'; cx.font = `170px ${glyphFont()}`; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(g, 130, 140);
      $('#trInfo').textContent = glyphs.length ? `Letter ${gi + 1} of ${glyphs.length}` : 'Type a word above.';
    };
    const setGlyphs = () => { glyphs = Array.from($('#bOut').textContent.replace(/\s+/g, '').matchAll(/[\u1700-\u1711\u171f][\u1712-\u1715]?/g)).map((m) => m[0]); gi = Math.min(gi, Math.max(0, glyphs.length - 1)); paint(); };
    const pos = (e) => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * 260 / r.width, (e.clientY - r.top) * 260 / r.height]; };
    cv.onpointerdown = (e) => { drawing = true; cv.setPointerCapture(e.pointerId); const [x, y] = pos(e); cx.beginPath(); cx.moveTo(x, y); cx.strokeStyle = '#f1ead9'; cx.lineWidth = 9; cx.lineCap = cx.lineJoin = 'round'; };
    cv.onpointermove = (e) => { if (!drawing) return; const [x, y] = pos(e); cx.lineTo(x, y); cx.stroke(); };
    cv.onpointerup = cv.onpointercancel = () => { drawing = false; };
    $('#trClear').onclick = paint;
    $('#trNext').onclick = () => { if (glyphs.length) gi = (gi + 1) % glyphs.length; paint(); };
    $('#trPrev').onclick = () => { if (glyphs.length) gi = (gi - 1 + glyphs.length) % glyphs.length; paint(); };
    const write = () => { $('#bOut').textContent = textBay($('#bIn').value, $('#bOld').checked); gi = 0; setGlyphs(); };
    $('#bIn').oninput = write; $('#bOld').onchange = write; write();
    let right = 0, n = 0;
    const quiz = () => {
      if (pool.length < 4) return;
      const opts = shuffle(pool).slice(0, 4), ans = opts[0], rev = $('#qDir').value === 'write';
      $('#qAsk').textContent = rev ? 'Which is this word in Baybayin?' : 'Which word is this?';
      $('#qBay').textContent = rev ? ans.tl : ans.baybayin; $('#qBay').classList.toggle('bay', !rev); $('#qRes').textContent = n ? `${right} / ${n}` : '';
      $('#qOpts').innerHTML = shuffle(opts).map((w) => `<button class="btn${rev ? ' bay' : ''}" ${rev ? 'style="font-size:1.6rem"' : ''} data-w="${esc(w.name)}">${esc(rev ? w.baybayin : w.tl)}</button>`).join('');
      $('#qOpts').querySelectorAll('[data-w]').forEach((b) => { b.onclick = () => { n++; if (b.dataset.w === ans.name) { right++; b.classList.add('primary'); } else b.style.borderColor = 'var(--ember)'; $('#qRes').textContent = `${ans.tl} · ${ans.en} · ${right} / ${n}`; setTimeout(quiz, 1100); }; });
    };
    $('#qDir').onchange = quiz;
    quiz();
  },
};

/* ---------------- Hanap: one search box across the whole vault ---------------- */
const fold = (t) => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
let SEARCH = null;
function searchIndex(D) {
  if (SEARCH) return SEARCH;
  const out = [];
  const add = (kind, title, sub, go, extra) => { if (title) out.push({ kind, title: String(title), sub: String(sub || ''), go, hay: fold(title + ' ' + (sub || '') + ' ' + (extra || '')) }); };
  (D.words || []).forEach((w) => add('Salita · word', w.tl, w.en, { note: w.name }, [w.major_tl, Object.values(w.forms || {}).flat().join(' ')].join(' ')));
  (D.grammar || []).forEach((g) => add('Balarila · grammar', g.name, g.summary || g.cat, { note: g.name }));
  (D.sentences || []).forEach((x) => add('Pangungusap · sentence', x.tl, x.en, x.note ? { note: x.note } : { say: x.tl }, (x.rules || []).join(' ') + ' ' + (x.locus || '')));
  (D.phrases || []).forEach((ps) => ps.phrases.forEach((ph) => add('Parirala · phrase', ph.tl, ph.en + ' · ' + ps.name, { hash: '#/phrases/' + encodeURIComponent(ps.name) }, ph.beats)));
  (D.regional || []).forEach((r) => add('Rehiyon · ' + r.lang, r.word, r.en + (r.tl ? ' · ' + r.tl : ''), { hash: '#/rehiyon/' + encodeURIComponent(r.name) }, r.name));
  (D.study || []).forEach((g) => add('Aral · study guide', g.name, g.goal, { hash: '#/study/' + encodeURIComponent(g.name) }, g.center));
  (D.exercises || []).forEach((e) => add('Gawain · exercise', e.name, (e.rules || []).join(', '), { hash: '#/exercises/' + encodeURIComponent(e.name) }, e.locus));
  (D.loci || []).forEach((l) => { add('Locus', l.name, l.theme, { note: l.name }, (l.seeds || []).join(' ')); (l.stations || []).forEach((st) => { if (st.item) add('Station · ' + l.name + ' ' + st.roman, st.item, st.meaning, { note: l.name }, [st.statue, st.action, st.peg, st.sentence, st.imago].join(' ')); }); });
  (D.people || []).forEach((p) => add('Tao · person', p.name, p.codename, { note: p.name }));
  Object.entries(D.collections || {}).forEach(([g, list]) => list.forEach((n) => add('Kultura · ' + g, n.name, n.summary, { hash: '#/kultura/' + encodeURIComponent(n.name) + '?g=' + encodeURIComponent(g) })));
  SEARCH = out;
  return out;
}
R.search = {
  label: 'Hanap', tl: 'search', hidden: true,
  render(ctx, arg, q) {
    const { D, esc, view, spk, $ } = ctx;
    const qq = q.get('q') || '';
    const terms = fold(qq).split(/\s+/).filter(Boolean);
    const idx = searchIndex(D);
    let hits = [];
    if (terms.length) {
      hits = idx.map((e) => {
        if (!terms.every((t) => e.hay.includes(t))) return null;
        const t0 = fold(e.title), full = fold(qq).trim();
        const score = (t0 === full ? 100 : t0.startsWith(full) ? 60 : t0.includes(full) ? 40 : 10) - Math.min(e.title.length, 40) / 10;
        return [score, e];
      }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, 120).map((x) => x[1]);
    }
    const groups = {}; hits.forEach((h) => { (groups[h.kind.split(' · ')[0]] = groups[h.kind.split(' · ')[0]] || []).push(h); });
    view.innerHTML = `<p class="eyebrow">Hanap · search</p><h1>${qq ? `“${esc(qq)}”` : 'Search the whole vault'}</h1>
      <p class="sub">${qq ? `${hits.length}${hits.length === 120 ? '+' : ''} matches across words, grammar, sentences, phrases, regional words, study guides, exercises and stations.` : 'Type Tagalog or English, with or without accents. Press / anywhere to jump here.'}</p>
      <div class="panel" style="margin-bottom:14px"><input type="search" id="sq" value="${esc(qq)}" placeholder="kain, eat, nang, Rose, 7992…" style="width:100%;font-size:1.1rem"></div>
      ${Object.entries(groups).map(([g, list]) => `<div class="panel" style="margin-bottom:12px"><p class="eyebrow">${esc(g)} · ${list.length}</p>${list.map((h, i) => `<div class="note-body" style="padding:6px 0;border-bottom:1px solid var(--panel-edge)"><a class="wl" data-hit="${esc(g)}:${i}"><b>${esc(h.title)}</b></a> ${/sentence|phrase|word/.test(h.kind) ? spk(h.title) : ''} <span class="muted small">${esc(h.sub)}</span>${h.kind.includes(' · ') && !/^(Salita|Balarila|Pangungusap|Parirala|Aral|Gawain)/.test(h.kind) ? ` <span class="pill">${esc(h.kind.split(' · ').slice(1).join(' · '))}</span>` : ''}</div>`).join('')}</div>`).join('') || (qq ? '<div class="panel empty">Nothing found. Try fewer letters, or the English meaning.</div>' : '')}`;
    view.querySelectorAll('[data-hit]').forEach((a) => { a.onclick = (e) => { e.preventDefault(); e.stopPropagation(); const [g, i] = a.dataset.hit.split(/:(?=\d+$)/); const h = groups[g][+i];
      if (h.go.note && ctx.NOTES[h.go.note]) ctx.openNote(h.go.note); else if (h.go.hash) location.hash = h.go.hash; else if (h.go.say) ctx.speak(h.go.say); else if (h.go.note) ctx.openNote(h.go.note); }; });
    const inp = $('#sq'); let tmr;
    inp.oninput = () => { clearTimeout(tmr); tmr = setTimeout(() => { history.replaceState(null, '', '#/search?q=' + encodeURIComponent(inp.value)); R.search.render(ctx, '', new URLSearchParams('q=' + encodeURIComponent(inp.value))); const n = $('#sq'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); }, 180); };
    inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length);
  },
};

/* ---------------- Aral: study guides with tick-off tasks and their canvas maps ---------------- */
const CANVAS_COLORS = { 1: '#c75a5a', 2: '#d68a3c', 3: '#c6a15b', 4: '#5c8c6a', 5: '#4f9bb0', 6: '#9a7ac8' };
function canvasSVG(cv, esc) {
  if (!cv || !cv.nodes.length) return '';
  const xs = cv.nodes.flatMap((n) => [n.x, n.x + n.width]), ys = cv.nodes.flatMap((n) => [n.y, n.y + n.height]);
  const minX = Math.min(...xs) - 40, minY = Math.min(...ys) - 40, W = Math.max(...xs) - minX + 40, H = Math.max(...ys) - minY + 40;
  const byId = Object.fromEntries(cv.nodes.map((n) => [n.id, n]));
  const c = (n) => [n.x + n.width / 2, n.y + n.height / 2];
  // Edge labels go on top of the cards, at the first spot along their line that covers no card and no other label.
  const placed = [], hits = (r, q) => r.x < q.x + q.w && r.x + r.w > q.x && r.y < q.y + q.h && r.y + r.h > q.y;
  const cards = cv.nodes.map((n) => ({ x: n.x, y: n.y, w: n.width, h: n.height }));
  let labels = '';
  const edges = cv.edges.map((e) => { const a = byId[e.fromNode], b = byId[e.toNode]; if (!a || !b) return ''; const [x1, y1] = c(a), [x2, y2] = c(b);
    if (e.label) {
      const w = String(e.label).length * 12 + 12, h = 28;
      const at = (t) => { const x = x1 + (x2 - x1) * t, y = y1 + (y2 - y1) * t; return { x: x - w / 2, y: y - h / 2, w, h, cx: x, cy: y }; };
      const tries = [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8].map(at);
      const mid = at(0.5), nudge = [];
      for (let i = -6; i <= 6; i++) for (let j = -6; j <= 6; j++) nudge.push({ ...mid, x: mid.x + i * 30, cx: mid.cx + i * 30, y: mid.y + j * 16, cy: mid.cy + j * 16, d: i * i * 900 + j * j * 256 });
      nudge.sort((p, q) => p.d - q.d);
      const free = (r) => !cards.some((q) => hits(r, q)) && !placed.some((q) => hits(r, q));
      const box = tries.find(free) || nudge.find(free) || tries.find((r) => !placed.some((q) => hits(r, q))) || tries[0];
      placed.push(box);
      labels += `<text x="${box.cx}" y="${box.cy + 8}" text-anchor="middle" font-size="22" fill="#e6c98a" font-family="Tahanan PH Scripts, Inter" paint-order="stroke" stroke="#0b1424" stroke-width="6">${esc(e.label)}</text>`;
    }
    return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#c6a15b" stroke-opacity=".55" stroke-width="3"/>`; }).join('');
  const nodes = cv.nodes.map((n) => { const col = CANVAS_COLORS[n.color] || '#3d5a6c';
    const body = n.type === 'text' ? (n.html || esc(n.label)) : `<b style="font-size:30px">${esc(n.label)}</b>`;
    return `<g ${n.note ? `data-note="${esc(n.note)}" style="cursor:pointer"` : ''}><rect x="${n.x}" y="${n.y}" width="${n.width}" height="${n.height}" rx="18" fill="#132036" stroke="${col}" stroke-width="${n.note ? 4 : 2}"/>
      <foreignObject x="${n.x + 12}" y="${n.y + 10}" width="${n.width - 24}" height="${n.height - 20}"><div xmlns="http://www.w3.org/1999/xhtml" class="cv-node" style="display:flex;align-items:center;justify-content:center;height:100%;text-align:center;color:#f1ead9;font:22px/1.3 'Tahanan PH Scripts',Inter,sans-serif;overflow:hidden"><div>${body}</div></div></foreignObject></g>`; }).join('');
  return `<svg class="canvas-map" viewBox="${minX} ${minY} ${W} ${H}" data-vb="${minX} ${minY} ${W} ${H}" style="width:100%;height:520px;background:#0b1424;border-radius:14px;touch-action:none">${edges}${nodes}${labels}</svg>`;
}
function panZoom(svg) {
  if (!svg) return;
  let [x, y, w, h] = svg.dataset.vb.split(' ').map(Number); const w0 = w;
  const set = () => svg.setAttribute('viewBox', `${x} ${y} ${w} ${h}`);
  svg.addEventListener('wheel', (e) => { e.preventDefault(); const k = e.deltaY > 0 ? 1.15 : 1 / 1.15; if (w * k > w0 * 3 || w * k < w0 / 6) return;
    const r = svg.getBoundingClientRect(), px = x + ((e.clientX - r.left) / r.width) * w, py = y + ((e.clientY - r.top) / r.height) * h;
    x = px - (px - x) * k; y = py - (py - y) * k; w *= k; h *= k; set(); }, { passive: false });
  let drag = null;
  svg.addEventListener('pointerdown', (e) => { if (e.target.closest('[data-note]')) return; drag = [e.clientX, e.clientY, x, y]; svg.setPointerCapture(e.pointerId); });
  svg.addEventListener('pointermove', (e) => { if (!drag) return; const r = svg.getBoundingClientRect(); x = drag[2] - ((e.clientX - drag[0]) / r.width) * w; y = drag[3] - ((e.clientY - drag[1]) / r.height) * h; set(); });
  svg.addEventListener('pointerup', () => { drag = null; });
}
R.study = {
  label: 'Aral', tl: 'study guides', primary: true,
  render(ctx, arg) {
    const { D, esc, view, spk, $ } = ctx;
    const guides = D.study || [];
    if (!guides.length) { view.innerHTML = `<p class="eyebrow">Aral · study guides</p><h1>Guided sessions</h1><div class="panel empty">No study guides yet. Notes with <code>type: study-guide</code> show up here.</div>`; return; }
    const P = ctx.P; P.study = P.study || {};
    const g = guides.find((x) => x.name === arg) || guides[0];
    const st = P.study[g.name] = P.study[g.name] || { done: {} };
    const pct = (x) => { const s = P.study[x.name]; if (!s || !x.tasks.length) return 0; return Math.round((x.tasks.filter((t) => s.done[t.id]).length / x.tasks.length) * 100); };
    // end of the guide: its exercises, a drill for each rule it links that has sentences, and the next guide
    const linked = new Set(g.links || []);
    const gEx = (D.exercises || []).filter((e) => linked.has(e.name));
    const gRules = (D.grammar || []).filter((r) => linked.has(r.name) && D.sentences.some((x) => (x.rules || []).includes(r.name)));
    const gi = guides.indexOf(g), nextG = guides.slice(gi + 1).concat(guides.slice(0, gi)).find((x) => pct(x) < 100) || null;
    const bySection = []; g.tasks.forEach((t) => { const last = bySection[bySection.length - 1]; if (last && last[0] === t.section) last[1].push(t); else bySection.push([t.section, [t]]); });
    view.innerHTML = `<p class="eyebrow">Aral · study guides</p><h1>${esc(g.name)}</h1>
      <p class="sub">${esc(g.goal || '')}${g.minutes ? ` <span class="pill">${esc(g.minutes)} min</span>` : ''}${g.center ? ` <button class="pill" data-note="${esc(g.center)}">${esc(g.center)}</button>` : ''}</p>
      <div class="grid" style="grid-template-columns:minmax(200px,270px) minmax(0,1fr)">
        <div class="panel"><div class="list">${guides.map((x) => `<button class="${x.name === g.name ? 'on' : ''}" data-g="${esc(x.name)}">${esc(x.name)}<small>${x.minutes ? esc(x.minutes) + ' min · ' : ''}${pct(x)}% done</small></button>`).join('')}</div></div>
        <div>
          ${g.canvas ? `<div class="panel" style="padding:10px;margin-bottom:14px"><div class="row" style="justify-content:space-between"><p class="eyebrow" style="margin:4px 6px">The map · drag to move, scroll to zoom, click a card to open the note</p><button class="btn" id="cvReset">Reset view</button></div>${canvasSVG(g.canvas, esc)}</div>` : ''}
          <div class="panel" style="margin-bottom:14px"><div class="row" style="justify-content:space-between"><h3 style="margin:0">Tick as you go</h3><span id="stPct" class="pill">${pct(g)}%</span></div>
            ${bySection.map(([sec, ts]) => `<p class="eyebrow" style="margin-top:14px">${esc(sec)}</p>${ts.map((t) => `<label class="chk note-body" style="display:flex;gap:10px;align-items:flex-start;margin:6px 0"><input type="checkbox" data-t="${esc(t.id)}" ${st.done[t.id] ? 'checked' : ''} style="margin-top:4px"><span>${t.html}</span></label>`).join('')}`).join('')}
            <div class="row" style="margin-top:10px"><button class="btn primary" id="stNext">${pct(g) === 100 ? (nextG ? 'Next guide ›' : 'All done ✓') : 'Next task ›'}</button><button class="btn" id="stClear">Start this guide again</button></div></div>
          ${g.questions.length ? `<div class="panel" style="margin-bottom:14px"><h3>Check yourself</h3>${g.questions.map((qq) => `<details class="callout c-question note-body"><summary>${qq.q}</summary><p>${qq.a}</p></details>`).join('')}</div>` : ''}
          ${g.beats.length ? `<div class="panel" style="margin-bottom:14px"><h3>Say it in beats</h3>${g.beats.map((b) => `<p class="note-body"><b>${esc(b.tl)}</b> ${spk(b.tl)} <button class="speak" data-syl="${esc(b.tl)}" title="Say it by syllable">·a·</button><br><span class="muted">${esc(b.beats)}</span></p>`).join('')}</div>` : ''}
          ${(gEx.length || gRules.length || nextG) ? `<div class="panel" style="margin-bottom:14px"><h3>Practise it</h3><div class="row">
            ${gEx.map((e) => `<a class="btn" href="#/exercises/${encodeURIComponent(e.name)}">${esc(e.name.replace(/^ex-/, 'Exercise '))}</a>`).join('')}
            ${gRules.map((r) => `<a class="btn" href="#/drill?rule=${encodeURIComponent(r.name)}">Drill ${esc(r.name)}</a>`).join('')}
            ${nextG ? `<a class="btn primary" href="#/study/${encodeURIComponent(nextG.name)}">Next guide: ${esc(nextG.name)} ›</a>` : ''}</div></div>` : ''}
          <details class="panel"><summary>The whole note</summary><div class="note-body">${g.html}</div></details>
        </div></div>`;
    view.querySelectorAll('[data-g]').forEach((b) => { b.onclick = () => { location.hash = '#/study/' + encodeURIComponent(b.dataset.g); }; });
    view.querySelectorAll('[data-t]').forEach((cb) => { cb.onchange = () => {
      if (cb.checked) st.done[cb.dataset.t] = ctx.today(); else delete st.done[cb.dataset.t];
      const was = st.finished; st.finished = pct(g) === 100 ? (st.finished || ctx.today()) : null;
      ctx.saveP(); $('#stPct').textContent = pct(g) + '%'; $('#stNext').textContent = pct(g) === 100 ? (nextG ? 'Next guide ›' : 'All done ✓') : 'Next task ›'; cb.closest('label').classList.remove('task-now'); const sm = view.querySelector('[data-g].on small'); if (sm) sm.textContent = (g.minutes ? g.minutes + ' min · ' : '') + pct(g) + '% done';
      if (!was && st.finished) { ctx.logToday('exercises'); ctx.saveP(); ctx.toast('Tapos na! Guide finished.'); }
    }; });
    // Next task: scroll to the first task not ticked yet and give it a glow
    $('#stNext').onclick = () => {
      const cb = Array.from(view.querySelectorAll('[data-t]')).find((c) => !c.checked);
      if (!cb) { if (nextG) location.hash = '#/study/' + encodeURIComponent(nextG.name); return; }
      const row = cb.closest('label'); view.querySelectorAll('.task-now').forEach((x) => x.classList.remove('task-now'));
      row.classList.add('task-now'); row.scrollIntoView({ block: 'center', behavior: 'smooth' }); cb.focus({ preventScroll: true });
    };
    $('#stClear').onclick = () => { P.study[g.name] = { done: {} }; ctx.saveP(); window.dispatchEvent(new HashChangeEvent('hashchange')); };
    const svg = view.querySelector('svg.canvas-map'); panZoom(svg);
    if ($('#cvReset')) $('#cvReset').onclick = () => { svg.setAttribute('viewBox', svg.dataset.vb); window.dispatchEvent(new HashChangeEvent('hashchange')); };
  },
};

/* ---------------- Parirala: the phrase bank ---------------- */
R.phrases = {
  label: 'Parirala', tl: 'phrase bank',
  render(ctx, arg, q) {
    const { D, esc, view, spk, $ } = ctx;
    const sets = D.phrases || [];
    if (!sets.length) { view.innerHTML = `<p class="eyebrow">Parirala · phrase bank</p><h1>Ready-made phrases</h1><div class="panel empty">No phrase notes yet. Notes with <code>type: phrases</code> and a “## Phrases” table show up here.</div>`; return; }
    const all = sets.flatMap((st) => st.phrases.map((p) => ({ ...p, set: st.name, locus: st.locus })));
    const quiz = q.get('quiz') === '1', every = q.get('all') === '1';
    // one set at a time: with no set named, open the last one you used (or the first)
    if (!arg && !every) { const last = localStorage.getItem('diwa-phrase-set'); const go = sets.find((x) => x.name === last) || sets[0]; location.replace('#/phrases/' + encodeURIComponent(go.name) + (quiz ? '?quiz=1' : '')); return; }
    const cur = sets.find((x) => x.name === arg) || null;
    if (cur) localStorage.setItem('diwa-phrase-set', cur.name);
    const list = cur ? cur.phrases.map((p) => ({ ...p, set: cur.name, locus: cur.locus })) : all;
    const sylBtn = (t) => `<button class="speak" title="Say it by syllable" data-syl="${esc(t)}">·a·</button>`;
    const head = `<p class="eyebrow">Parirala · phrase bank</p><h1>${cur ? esc(cur.name) : 'Ready-made phrases'}</h1>
      <p class="sub">${cur && cur.summary ? esc(cur.summary) : `${all.length} phrases in ${sets.length} sets. 🔈 says it whole, ·a· says it beat by beat. Click a linked word to open its note.`}</p>
      <div class="panel" style="margin-bottom:14px"><div class="row"><a class="btn ${!cur ? 'primary' : ''}" href="#/phrases?all=1${quiz ? '&quiz=1' : ''}">Every phrase</a>
      <a class="btn ${quiz ? 'primary' : ''}" href="#/phrases${cur ? '/' + encodeURIComponent(cur.name) : ''}?${cur ? '' : 'all=1&'}${quiz ? '' : 'quiz=1'}">${quiz ? 'Back to the list' : 'Quiz me'}</a>
      ${cur && cur.locus ? `<button class="pill" data-note="${esc(cur.locus)}">${esc(cur.locus)}</button>` : ''}${cur ? `<button class="btn" data-note="${esc(cur.note || cur.name)}">Open the note</button>` : ''}</div></div>`;
    const side = `<div class="panel"><div class="list">${sets.map((x) => `<button class="${cur && x.name === cur.name ? 'on' : ''}" data-set="${esc(x.name)}">${esc(x.name)}<small>${x.phrases.length} phrases${x.locus ? ' · ' + esc(x.locus) : ''}</small></button>`).join('')}</div></div>`;
    let body;
    if (quiz) {
      const p = list[Math.floor(Math.random() * list.length)];
      body = `<div class="panel card" style="text-align:center"><p class="eyebrow">${esc(p.set)} · say it in Tagalog</p><div class="prompt">${esc(p.en)}</div>
        <div id="pAns" class="answer" style="min-height:3.2em"></div>
        <div class="row" style="justify-content:center;margin-top:12px"><button class="btn primary" id="pShow">Show</button><button class="btn" id="pOk" disabled>I knew it</button><button class="btn" id="pNext">Next ›</button></div></div>`;
      view.innerHTML = head + `<div class="grid" style="grid-template-columns:minmax(200px,280px) minmax(0,1fr)">${side}${body}</div>`;
      $('#pShow').onclick = () => { $('#pAns').innerHTML = `${esc(p.tl)} ${spk(p.tl)} ${sylBtn(p.tl)}${p.po ? `<div>with po: <b>${esc(p.po)}</b> ${spk(p.po)}</div>` : ''}${p.beats ? `<div class="muted small">${esc(p.beats)}</div>` : ''}`; $('#pOk').disabled = false; ctx.logToday('reviews'); ctx.saveP(); };
      $('#pOk').onclick = () => { ctx.logToday('correct'); ctx.saveP(); ctx.toast('Magaling!'); window.dispatchEvent(new HashChangeEvent('hashchange')); };
      $('#pNext').onclick = () => window.dispatchEvent(new HashChangeEvent('hashchange'));
    } else {
      // rows grouped under a heading (the set, or the situation in Casual and polite), so the name is not repeated on every row
      const hasPo = list.some((p) => p.po), cols = hasPo ? 4 : 3;
      const groupOf = (p) => (cur ? p.situation || '' : p.set);
      let lastG = null;
      const rowsHtml = list.map((p) => {
        const g = groupOf(p), headRow = g && g !== lastG ? `<tr class="grp"><th colspan="${cols}">${esc(g)}</th></tr>` : ''; lastG = g;
        return headRow + `<tr><td><b>${esc(p.tl)}</b> ${spk(p.tl)} ${sylBtn(p.tl)}${p.beats ? `<div class="muted small">${esc(p.beats)}</div>` : ''}</td>`
          + (hasPo ? `<td>${p.po ? `<b>${esc(p.po)}</b> ${spk(p.po)}` : '<span class="muted small">—</span>'}</td>` : '')
          + `<td>${esc(p.en)}</td><td>${p.links.map((l) => `<a class="wl" data-note="${esc(l)}">${esc(l)}</a>`).join(' · ')}</td></tr>`;
      }).join('');
      body = `<div class="panel note-body">${hasPo ? '<p class="small muted">Casual first; the polite version (with <b>po</b>) is for elders, strangers and shop staff.</p>' : ''}<table><thead><tr><th>Tagalog${hasPo ? ' · casual' : ''}</th>${hasPo ? '<th>With po</th>' : ''}<th>English</th><th>Words</th></tr></thead><tbody>${rowsHtml}</tbody></table></div>`;
      view.innerHTML = head + `<div class="grid" style="grid-template-columns:minmax(200px,280px) minmax(0,1fr)">${side}${body}</div>`;
    }
    view.querySelectorAll('[data-set]').forEach((b) => { b.onclick = () => { location.hash = '#/phrases/' + encodeURIComponent(b.dataset.set) + (quiz ? '?quiz=1' : ''); }; });
  },
};

/* ---------------- Rehiyon: words from the other Philippine languages ---------------- */
R.rehiyon = {
  label: 'Rehiyon', tl: 'regional words',
  render(ctx, arg, q) {
    const { D, esc, view, $ } = ctx;
    const all = D.regional || [];
    if (!all.length) {
      view.innerHTML = `<p class="eyebrow">Rehiyon · the other languages of the islands</p><h1>Words from beyond Manila</h1>
      <div class="panel empty">No regional words yet. Notes with <code>type: regional-word</code> under rehiyon/ show up here, starting with Kapampangan.</div>`;
      return;
    }
    const langs = [...new Set(all.map((w) => w.lang))];
    const themes = [...new Set(all.map((w) => w.theme).filter(Boolean))].sort();
    const seasons = [...new Set(all.map((w) => w.season).filter(Boolean))];
    const lang = q.get('lang') || langs[0], theme = q.get('theme') || '', season = q.get('season') || '';
    const quiz = q.get('quiz') === '1', back = q.get('dir') === 'back';
    const list = all.filter((w) => w.lang === lang && (!theme || w.theme === theme) && (!season || w.season === season));
    const href = (o) => { const p = new URLSearchParams({ lang, theme, season, quiz: quiz ? '1' : '', dir: back ? 'back' : '', ...o }); [...p.keys()].forEach((k) => { if (!p.get(k)) p.delete(k); }); return '#/rehiyon' + (o.w ? '/' + encodeURIComponent(o.w) : '') + '?' + p; };
    const sel = (id, opts, cur, blank) => `<select id="${id}">${blank ? `<option value="">${blank}</option>` : ''}${opts.map((o) => `<option ${o === cur ? 'selected' : ''}>${esc(o)}</option>`).join('')}</select>`;
    const head = `<p class="eyebrow">Rehiyon · ${esc(lang)}</p><h1>Words from beyond Manila</h1>
      <p class="sub">Each word with its sound, its meaning and its Tagalog bridge. Click the Tagalog to open that note in your vault. Quiz mode asks both ways: the word for its meaning, or the meaning for the word. 🔈 reads the word in this language's own recorded voice (Meta MMS) when the PC has made it (a Tagalog voice never reads these words, it would say them wrong). Marks like á show the stressed beat, from dictionaries (see the Stress marks note).</p>
      <div class="panel" style="margin-bottom:14px"><div class="row">${sel('rLang', langs, lang)}${sel('rTheme', themes, theme, 'All themes')}${seasons.length ? sel('rSeason', seasons, season, 'All seasons') : ''}
      <a class="btn ${quiz ? 'primary' : ''}" href="${href({ quiz: quiz ? '' : '1' })}">${quiz ? 'Back to the list' : 'Quiz me'}</a>${quiz ? `<a class="btn" href="${href({ dir: back ? '' : 'back' })}">${back ? `${esc(lang)} → meaning` : `meaning → ${esc(lang)}`}</a>` : ''}<span class="small muted">${list.length} words</span></div></div>`;
    const card = (w) => `<p class="eyebrow">${esc([w.pos, w.theme, w.season].filter(Boolean).join(' · '))}</p>
      <h2>${esc(w.accented || w.word)} ${ctx.spk(w.word, COUSIN_VOICE[w.lang])} <span class="muted small">${esc(w.sounds)}</span></h2>
      ${w.accented ? `<p class="small muted">Stress marks: ${esc(w.stress_src)} (W Wiktionary, A ACD, B ABVD; see Stress marks)</p>` : ''}
      <p style="font-size:1.15rem">${esc(w.en)}</p>
      ${w.tl ? `<p>Tagalog: ${w.tl_note ? `<a class="wl" data-note="${esc(w.tl_note)}">${esc(w.tl)}</a>` : `<b>${esc(w.tl)}</b>`} ${ctx.spk(w.tl)} <span class="bay muted">${esc(textBay(w.tl))}</span></p>` : ''}
      ${w.root ? `<p class="small">Root: <b>${esc(w.root)}</b></p>` : ''}
      ${w.forms.length ? `<h3>Forms</h3><ul class="note-body">${w.forms.map((f) => `<li>${esc(f)}</li>`).join('')}</ul>` : ''}
      ${Object.keys(w.example).length ? `<h3>Example</h3><div class="note-body">${['kap', 'tag', 'eng'].filter((k) => w.example[k]).map((k) => `<p><span class="pill">${k}</span> ${esc(w.example[k])}</p>`).join('')}</div>` : ''}
      ${w.rose_line && w.rose_line.length ? `<p class="rose-image">${esc(w.rose_line[0])} ${ctx.spk(w.rose_line[0])}<br><span class="small muted">${esc(w.rose_line[1] || '')}</span></p>` : ''}
      ${w.note ? `<p class="small muted">${esc(w.note)}</p>` : ''}
      ${w.image ? `<img src="${esc(w.image)}" alt="${esc(w.word)}" style="max-width:100%;max-height:340px;border-radius:12px;margin-top:10px" onerror="this.remove()">` : ''}
      <p class="small muted" style="margin-top:10px">${esc(w.source)}</p>`;
    if (quiz) {
      if (list.length < 2) { view.innerHTML = head + '<div class="panel empty">Need at least two words for a quiz.</div>'; return; }
      const ans = list[Math.floor(Math.random() * list.length)];
      const opts = shuffle([ans, ...shuffle(list.filter((w) => w !== ans && w.en !== ans.en)).slice(0, 3)]);
      view.innerHTML = head + (back
        ? `<div class="panel" style="text-align:center"><p class="eyebrow">Which ${esc(lang)} word means this?</p><h1>${esc(ans.en)}</h1><p class="muted">${ans.tl ? 'Tagalog: ' + esc(ans.tl) : ''}</p>
        <div class="row" style="justify-content:center;margin-top:12px">${opts.map((o, i) => `<button class="btn" data-i="${i}" style="font-size:calc(17px*var(--fz,1))">${esc(o.accented || o.word)}</button>`).join('')}</div>`
        : `<div class="panel" style="text-align:center"><p class="eyebrow">What does this mean?</p><h1>${esc(ans.accented || ans.word)} ${ctx.spk(ans.word, COUSIN_VOICE[ans.lang])}</h1><p class="muted">${esc(ans.sounds)}</p>
        <div class="row" style="justify-content:center;margin-top:12px">${opts.map((o, i) => `<button class="btn" data-i="${i}">${esc(o.en)}${o.tl ? ` <span class="muted small">(${esc(o.tl)})</span>` : ''}</button>`).join('')}</div>`)
        + `<div id="rRes" style="margin-top:14px"></div><a class="btn primary" href="${href({ n: Date.now() })}" style="margin-top:10px">Next</a></div>`;
      view.querySelectorAll('[data-i]').forEach((b) => { b.onclick = () => {
        const ok = opts[+b.dataset.i] === ans;
        ctx.logToday('reviews'); if (ok) ctx.logToday('correct'); ctx.saveP();
        $('#rRes').innerHTML = `<p style="color:var(${ok ? '--verdigris' : '--ember'})">${ok ? 'Tama!' : 'Not quite.'}</p><div class="panel" style="text-align:left">${card(ans)}</div>`;
        view.querySelectorAll('[data-i]').forEach((x) => { x.disabled = true; });
      }; });
    } else {
      const cur = list.find((w) => w.name === arg) || list[0];
      view.innerHTML = head + `<div class="grid" style="grid-template-columns:minmax(200px,280px) minmax(0,1fr)">
        <div class="panel"><div class="list">${list.map((w) => `<button class="${cur && w.name === cur.name ? 'on' : ''}" data-w="${esc(w.name)}">${esc(w.accented || w.word)}<small>${esc(w.en)}</small></button>`).join('')}</div></div>
        <div class="panel">${cur ? card(cur) : '<p class="empty">No words match.</p>'}</div></div>`;
      view.querySelectorAll('[data-w]').forEach((b) => { b.onclick = () => { location.hash = href({ w: b.dataset.w }); }; });
    }
    const go = (k) => (e) => { location.hash = href({ [k]: e.target.value }); };
    $('#rLang').onchange = go('lang'); $('#rTheme').onchange = go('theme'); if ($('#rSeason')) $('#rSeason').onchange = go('season');
  },
};

/* ---------------- Kultura: stories, culture, media and the side wings ---------------- */
R.kultura = {
  label: 'Kultura', tl: 'stories · culture',
  render(ctx, arg, q) {
    const { D, esc, view, spk } = ctx;
    const col = D.collections || {};
    // working folders (drill banks, the tree, single notes other rooms show) stay out; the rest sits on five shelves
    const skip = new Set(['baybayin', 'pegs', 'drills', 'sentence-bank', 'puno', 'grammar', 'loci', 'pook', 'study']);
    const SHELVES = [['Kuwento · stories', ['kuwento', 'stories', 'tula', 'bugtong', 'salawikain', 'sawikain', 'balagtasan']],
      ['Kultura · culture and ideas', ['kultura', 'kaisipan', 'rasad', 'pahayag', 'aklatan', 'media']],
      ['Kasaysayan · history and peace', ['kasaysayan', 'diplomasya', 'side-wing']],
      ['Lugar · places', ['places', 'planned', 'rehiyon']],
      ['Ugnayan · connection maps', ['connections', 'pinsan']]];
    const NAMES = { stories: 'Kuwentuhan · stories', kuwento: 'Kuwentuhan · stories', tula: 'Tula · poems', bugtong: 'Bugtong · riddles', sawikain: 'Sawikain · idioms', pahayag: 'Pahayag · sayings', diplomasya: 'Diplomasya · diplomacy', places: 'Places', planned: 'Planned loci', rehiyon: 'Rehiyon', connections: 'Connection maps', pinsan: 'Pinsan · cousin languages', kultura: 'Kultura', balagtasan: 'Balagtasan', aklatan: 'Aklatan · library', kaisipan: 'Kaisipan · ideas', rasad: 'Rasadkhana · Rose\'s Observatory', salawikain: 'Salawikain · proverbs', kasaysayan: 'Kasaysayan · history', media: 'Media', 'side-wing': 'Side wings · War, Chinita, Rehiyon' };
    const groups = Object.keys(col).filter((k) => !skip.has(k));
    const shelfOf = (k) => { const i = SHELVES.findIndex(([, ks]) => ks.includes(k)); return i < 0 ? SHELVES.length : i; };
    const shelves = SHELVES.map(([label, ks]) => [label, ks.filter((k) => col[k] && col[k].length && !skip.has(k))])
      .concat([['Iba pa · other', groups.filter((k) => shelfOf(k) === SHELVES.length)]]).filter(([, ks]) => ks.length);
    const g = q.get('g') || (col.kuwento ? 'kuwento' : groups[0]) || '';
    const shelf = shelves.find(([, ks]) => ks.includes(g)) || shelves[0];
    const items = col[g] || [];
    const cur = items.find((x) => x.name === arg) || items[0];
    const P = ctx.P;
    const src = cur && cur.meta ? [cur.meta.source, cur.meta.sources].filter(Boolean).join('; ') : '';
    view.innerHTML = `<p class="eyebrow">Kultura · stories, culture and the side wings</p><h1>The rooms beyond the grammar</h1>
    <p class="sub">Folktales, proverbs, the timeline, philosophy and the regional and side-wing notes. Five shelves: stories, culture and ideas, history and peace, places, and connection maps. The room fills by itself as notes arrive in the vault.</p>
    <div class="row" style="margin-bottom:8px">${shelves.map(([label, ks]) => `<a class="btn ${shelf && label === shelf[0] ? 'primary' : ''}" href="#/kultura?g=${encodeURIComponent(ks[0])}">${esc(label)} (${ks.reduce((n, k) => n + col[k].length, 0)})</a>`).join('') || '<span class="muted">No story or culture notes yet.</span>'}</div>
    ${shelf && shelf[1].length > 1 ? `<div class="row" style="margin-bottom:12px">${shelf[1].map((k) => `<a class="pill ${k === g ? 'on' : ''}" href="#/kultura?g=${encodeURIComponent(k)}">${esc(NAMES[k] || k)} · ${col[k].length}</a>`).join('')}</div>` : ''}
    ${cur ? `<div class="grid" style="grid-template-columns:minmax(220px,300px) minmax(0,1fr)"><div class="panel"><div class="list">${items.map((x) => `<button class="${x.name === cur.name ? 'on' : ''}" data-k="${esc(x.name)}">${esc(x.name)}<small>${esc(x.meta.wing || x.type)}${x.meta.locus ? ' · ' + esc(x.meta.locus) : ''}</small></button>`).join('')}</div></div>
      <div class="panel"><p class="eyebrow">${esc(cur.type)}</p><h2>${esc(cur.name)}</h2>
        ${cur.vocab.length ? `<details class="callout" open><summary>Vocabulary (${cur.vocab.length})</summary><div class="note-body"><table><tbody>${cur.vocab.map((v) => `<tr><td>${esc(v.tl)} ${spk(v.tl)}</td><td>${esc(v.en)}</td></tr>`).join('')}</tbody></table></div></details>` : ''}
        <div class="note-body">${cur.html}</div>
        ${src ? `<p class="small muted" style="margin-top:12px"><b>Where this comes from:</b> ${esc(src)}</p>` : ''}
        <details class="callout"><summary>Loob muna · the inside view first</summary>
          <p class="small muted">First say how a Filipino would explain this, in their own words and terms. Only then compare it with your own world, and notice what your view might miss.</p>
          ${[['inside', 'From the inside', 'How would a lola, a vendor or a friend explain it?'], ['setting', 'Setting and feeling', 'Where and when is this said or told? Who says it to whom, and how does it feel?'], ['outside', 'From my side', 'What does it remind me of at home, and where does that comparison fail?']].map(([k, l, h]) => `<label class="small" style="display:block;margin-top:8px"><b>${l}</b> <span class="muted">${h}</span><textarea data-emic="${k}" rows="2" style="width:100%;margin-top:4px">${esc(((P.teach || {})['k:' + cur.name] || {})[k] || '')}</textarea></label>`).join('')}
        </details></div></div>` : ''}`;
    view.querySelectorAll('textarea[data-emic]').forEach((ta) => { ta.oninput = () => { P.teach = P.teach || {}; const t = P.teach['k:' + cur.name] = P.teach['k:' + cur.name] || {}; t[ta.dataset.emic] = ta.value; t.date = new Date().toISOString().slice(0, 10); ctx.saveP(); }; });
    view.querySelectorAll('[data-k]').forEach((b) => { b.onclick = () => { location.hash = `#/kultura/${encodeURIComponent(b.dataset.k)}?g=${encodeURIComponent(g)}`; }; });
  },
};

/* ---------------- Balagtasan: thesis, antithesis, the lakandiwa's synthesis ---------------- */
function mdSections(md) {
  const out = {}; let cur = '';
  (md || '').split('\n').forEach((ln) => { const m = /^##\s+(.+)$/.exec(ln); if (m) { cur = m[1].trim(); out[cur] = []; } else if (cur) out[cur].push(ln); });
  return out;
}
function verseLines(lines) {
  return (lines || []).map((ln) => /^-\s+\*(.+?)\*\s+·\s+(.+)$/.exec(ln.trim())).filter(Boolean).map((m) => ({ tl: m[1], en: m[2] }));
}
/* ---------------- Butas: the gap drill ----------------
   Real Tatoeba sentences with one word hidden; the choices are the words a learner really mixes up
   (ang/ng/sa, si/ni/kay, ng/nang, the three aspect forms). Spaced like the drill: boxes 0,1,2,4,8,16 days. */
R.butas = {
  label: 'Butas', tl: 'fill the gap',
  render(ctx, arg, q) {
    const { D, esc, view, spk, today, toast } = ctx;
    const P = ctx.P;
    const B = D.butas;
    if (!B || !(B.items || []).length) { view.innerHTML = '<h1>Butas</h1><p class="sub">No gaps yet. Run tools/butas/make_butas.py.</p>'; return; }
    P.butas = P.butas || {};
    const DAYS = [0, 1, 2, 4, 8, 16];
    const addDays = (d, n) => { const x = new Date(d + 'T12:00:00'); x.setDate(x.getDate() + n); return x.toISOString().slice(0, 10); };
    const t = today();
    const set = q.get('set') || 'all';
    const NAMES = { all: 'All', markers: 'ang · ng · sa', personal: 'si · ni · kay', nang: 'ng · nang', aspect: 'aspect' };
    const pool = B.items.filter((x) => set === 'all' || x.set === set);
    // a fixed daily shuffle, so the order changes each day but not on every click
    let seed = 0; for (const c of t + set) seed = (seed * 31 + c.charCodeAt(0)) >>> 0;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const mix = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
    const due = pool.filter((x) => P.butas[x.id] && P.butas[x.id].due <= t);
    const cap = (P.settings && P.settings.newPerDay) || 10;
    const newToday = Object.values(P.butas).filter((v) => v.first === t).length;
    const fresh = mix(pool.filter((x) => !P.butas[x.id])).slice(0, Math.max(0, cap - newToday));
    const queue = mix(due).concat(fresh);
    const seen = Object.keys(P.butas).length;
    const head = `<p class="eyebrow">Butas · fill the gap</p><h1>Which word fits the gap?</h1>
      <p class="sub">Real sentences from Tatoeba with one small word hidden. The English tells you the meaning; the choices are the words learners really mix up. A wrong answer shows the rule.</p>
      <div class="row" style="flex-wrap:wrap;gap:6px">${Object.keys(NAMES).map((k) => `<a class="btn${k === set ? ' primary' : ''}" href="#/butas?set=${k}">${esc(NAMES[k])}${k !== 'all' && B.sets[k] ? ` <small>(${B.sets[k].count})</small>` : ''}</a>`).join('')}</div>
      <p class="small muted" style="margin-top:8px">${due.length} to review · ${fresh.length} new today · ${seen} of ${B.items.length} met so far</p>`;
    if (!queue.length) { view.innerHTML = head + '<div class="panel"><p>Tapos na! Nothing due in this set today. Come back tomorrow, or pick another set.</p></div>'; return; }
    const it = queue[0];
    const rule = B.sets[it.set] || {};
    view.innerHTML = head + `<div class="panel">
      <p class="eyebrow">${esc(NAMES[it.set] || it.set)}${P.butas[it.id] ? ' · box ' + P.butas[it.id].box : ' · new'}</p>
      <p class="tl-line" style="font-size:2rem;line-height:1.4;margin:8px 0" id="bzS">${esc(it.a)}<span style="border-bottom:3px solid var(--gold,#d9b15f);padding:0 1.2em">&nbsp;</span>${esc(it.b)}</p>
      <p class="muted" style="font-size:1.15rem">${esc(it.en)}</p>
      <div class="row" style="flex-wrap:wrap;gap:10px;margin-top:12px" id="bzC">${mix(it.choices).map((c) => `<button class="btn" style="font-size:1.4rem;min-width:7em" data-c="${esc(c)}">${esc(c)}</button>`).join('')}</div>
      <div id="bzR" style="margin-top:14px"></div></div>`;
    const full = it.a + it.answer + it.b;
    view.querySelectorAll('#bzC [data-c]').forEach((b) => {
      b.onclick = () => {
        const ok = b.dataset.c === it.answer;
        view.querySelectorAll('#bzC [data-c]').forEach((x) => { x.disabled = true; if (x.dataset.c === it.answer) x.classList.add('primary'); });
        if (!ok) b.style.borderColor = 'var(--ember,#c0675c)';
        const st = P.butas[it.id] || { box: 0, first: t };
        st.box = ok ? Math.min(DAYS.length - 1, st.box + 1) : 0;
        st.due = addDays(t, ok ? DAYS[st.box] : 0); st.last = t;
        if (!ok) st.misses = (st.misses || 0) + 1;
        P.butas[it.id] = st;
        ctx.logToday('reviews'); if (ok) ctx.logToday('correct'); ctx.saveP();
        document.getElementById('bzS').innerHTML = esc(it.a) + `<b style="color:var(--gold,#d9b15f)">${esc(it.answer)}</b>` + esc(it.b) + ' ' + spk(full);
        document.getElementById('bzR').innerHTML = `<p style="font-size:1.2rem">${ok ? '✓ Tama!' : '✗ Not quite. The word is <b>' + esc(it.answer) + '</b>.'}</p>
          ${ok ? '' : `<div class="callout"><div class="callout-title">The rule</div><p>${esc(rule.rule || '')}</p><p class="small">${(rule.grammar || []).map((g) => `<a data-note="${esc(g)}">${esc(g)}</a>`).join(' · ')}</p></div>`}
          <div class="row" style="gap:10px;margin-top:10px"><button class="btn primary" id="bzN">Next →</button>
          <button class="btn" id="bzF" title="Saved in your progress, so the sentence can be checked">Two answers fit?</button>
          <a class="small muted" href="https://tatoeba.org/en/sentences/show/${encodeURIComponent(it.src)}" target="_blank" rel="noopener">Tatoeba #${esc(it.src)}</a></div>`;
        document.getElementById('bzN').onclick = () => ctx.view && R.butas.render(ctx, arg, q);
        document.getElementById('bzF').onclick = () => { P.butasFlags = P.butasFlags || {}; P.butasFlags[it.id] = { date: t, picked: b.dataset.c }; ctx.saveP(); toast('Flagged for checking'); };
      };
    });
  },
};

/* ---------------- Tatlong Saksi: three witnesses for a new sentence ----------------
   Before a made-up sentence goes into the vault, three witnesses look at it, all offline:
   1 the grammar rules (markers, aspect with a time word, ng/nang), 2 the crowd (are its word
   pairs heard in the Tatoeba bank?), 3 the meaning (do the vault's glosses show up in the
   English?). None of them can say a sentence is right: it stays ⚠️ until a speaker confirms it. */
function saksiCheck(D, tl, en) {
  const S = D.saksi || { uni: {}, bi: '', bi_n: [] };
  if (!S._bi) { S._bi = new Map(); (S.bi || '').split('|').forEach((p, i) => { if (p) S._bi.set(p, S.bi_n[i] || 1); }); }
  const raw = String(tl || '').replace(/[’‘]/g, "'").match(/[A-Za-zÑñ][A-Za-zÑñ'-]*/g) || [];
  const toks = raw.map((w, i) => ({ w: w.toLowerCase(), cap: i > 0 && /^[A-ZÑ]/.test(w) }));
  const MARK = new Set(['ang', 'ng', 'sa', 'si', 'ni', 'kay', 'sina', 'nina', 'kina', 'ang mga', 'mga', 'na', 'at', 'ay', 'nang']);
  // word -> {root, aspect 0/1/2} from the vault's verb forms; word -> gloss
  if (!D._saksiForms) {
    const f = new Map(), g = new Map();
    (D.words || []).forEach((x) => {
      const tlw = String(x.tl || '').toLowerCase();
      if (tlw) g.set(tlw, String(x.en || '').toLowerCase());
      Object.values(x.forms || {}).forEach((arr) => (arr || []).forEach((v, i) => { if (v && i < 3) { f.set(String(v).toLowerCase(), { root: tlw, aspect: i }); if (!g.has(String(v).toLowerCase())) g.set(String(v).toLowerCase(), String(x.en || '').toLowerCase()); } }));
    });
    D._saksiForms = f; D._saksiGloss = g;
  }
  const FORMS = D._saksiForms, GLOSS = D._saksiGloss;
  const TIME = { kahapon: 0, kanina: 0, noong: 0, palagi: 1, lagi: 1, madalas: 1, bukas: 2, mamaya: 2 };
  const TNAME = ['completed (did)', 'progressive (does, is doing)', 'contemplated (will do)'];
  const words = toks.map((t) => t.w);
  // ---------- witness 1: the grammar rules ----------
  const g = [];
  for (let i = 0; i < toks.length; i++) {
    const a = words[i], b = words[i + 1], B = toks[i + 1];
    if (b && a === b && MARK.has(a)) g.push({ lv: 'red', msg: `"${a} ${a}": the same marker twice.` });
    if (['si', 'ni', 'kay', 'sina', 'nina', 'kina'].includes(a) && B && !B.cap) {
      if (!['ate', 'kuya', 'lola', 'lolo', 'tita', 'tito', 'nanay', 'tatay', 'inay', 'itay', 'lolay', 'mang', 'aling', 'g', 'gng', 'bb', 'dr', 'padre', 'san', 'santa'].includes(b)) g.push({ lv: 'amber', msg: `"${a} ${b}": si/ni/kay go before a person's name (or ate, kuya, lola…). Is "${b}" a name? If it is a thing, use ang/ng/sa.` });
    }
    if (['ang', 'ng'].includes(a) && B && B.cap) g.push({ lv: 'amber', msg: `"${a} ${raw[i + 1]}": before a person's name, Tagalog uses ${a === 'ang' ? 'si' : 'ni'}. Fine if ${raw[i + 1]} is a place or a thing.` });
    if (a === 'ng' && b && FORMS.has(b)) g.push({ lv: 'amber', msg: `"ng ${b}": before a verb, the linker is usually nang ("when", "so that", "in a … way").` });
  }
  // aspect against time words
  // "bukas ang mata" is "eyes open", not tomorrow
  const times = new Set(); words.forEach((w, i) => { if (w === 'araw-araw' || (w === 'araw' && words[i - 1] === 'araw')) times.add(1); else if (w in TIME && !(w === 'bukas' && words[i + 1] === 'ang')) times.add(TIME[w]); });
  const verbs = words.map((w) => ({ w, f: FORMS.get(w) })).filter((x) => x.f);
  if (times.size === 1 && verbs.length) {
    const want = [...times][0];
    // only did-vs-will is a sure clash: the progressive is fine for "was eating when…" and for a plan ("Umaalis ako bukas").
    verbs.forEach((v) => {
      if (v.f.aspect === want) return;
      // an -um- verb's completed form is also its infinitive ("Gusto kong bumalik ka bukas"), so it is never a sure clash
      const inf = v.f.aspect === 0 && /^[^aeiou]?um/.test(v.w);
      const sure = v.f.aspect + want === 2 && v.f.aspect !== 1 && !inf;
      g.push({ lv: sure ? 'red' : 'amber', msg: `"${v.w}" is ${TNAME[v.f.aspect]}, but the time word points to ${TNAME[want]}.${sure ? ` The ${['completed', 'progressive', 'contemplated'][want]} form of ${v.f.root} would fit.` : (inf ? ' But it is also the infinitive, which is right after gusto, maaari, kailangan or puwede.' : ' Often fine (a plan, a habit, or "was doing when…"), so just make sure it is what you mean.')}` });
    });
  }
  // ---------- witness 2: the crowd ----------
  const unknown = words.filter((w, i) => !toks[i].cap && !S.uni[w] && !GLOSS.has(w) && !MARK.has(w));
  const pairs = []; for (let i = 0; i + 1 < toks.length; i++) { if (toks[i].cap || toks[i + 1].cap) continue; pairs.push(words[i] + ' ' + words[i + 1]); }
  const heard = pairs.filter((p) => S._bi.has(p));
  const crowd = pairs.length ? heard.length / pairs.length : (unknown.length ? 0 : 1);
  // ---------- witness 3: the meaning ----------
  const stem = (w) => w.replace(/(ing|ed|es|s)$/, '').replace(/(.)\1$/, '$1');
  // the English past of the most common irregular verbs, so "ate" can match the gloss "eat"
  const IRR = { ate: 'eat', went: 'go', gone: 'go', saw: 'see', seen: 'see', came: 'come', took: 'take', gave: 'give', bought: 'buy', drank: 'drink', slept: 'sleep', made: 'make', did: 'do', said: 'say', told: 'tell', wrote: 'write', read: 'read', ran: 'run', swam: 'swim', sang: 'sing', left: 'leave', thought: 'think', brought: 'bring', taught: 'teach', found: 'find', got: 'get', knew: 'know', heard: 'hear', felt: 'feel', met: 'meet', sat: 'sit', stood: 'stand', spoke: 'speak', woke: 'wake', fell: 'fall', forgot: 'forget', lost: 'lose', paid: 'pay', sent: 'send', spent: 'spend', understood: 'understand', won: 'win', wore: 'wear', became: 'become', began: 'begin', cried: 'cry', tried: 'try', studied: 'study', men: 'man', women: 'woman', children: 'child', feet: 'foot' };
  const enSet = new Set((String(en || '').toLowerCase().match(/[a-z]+/g) || []).map((w) => stem(IRR[w] || w)));
  const SKIP = new Set(['ako', 'ka', 'ikaw', 'siya', 'kami', 'tayo', 'kayo', 'sila', 'ko', 'mo', 'niya', 'namin', 'natin', 'ninyo', 'nila', 'akin', 'iyo', 'kanya', 'atin', 'amin', 'po', 'opo', 'ba', 'din', 'rin', 'naman', 'pa', 'na', 'lang', 'lamang', 'nga', 'kasi', 'ito', 'iyan', 'iyon', 'dito', 'diyan', 'doon', 'hindi', 'huwag', 'may', 'mayroon', 'wala']);
  const content = words.filter((w, i) => !toks[i].cap && !MARK.has(w) && !SKIP.has(w) && GLOSS.has(w));
  const meaning = content.map((w) => {
    const gl = GLOSS.get(w); const keys = (gl.match(/[a-z]+/g) || []).filter((k) => k.length > 2 && !['the', 'and', 'for', 'something', 'someone', 'one', 'with', 'from', 'about'].includes(k)).map(stem);
    return { w, gl, ok: !en || keys.some((k) => enSet.has(k)) };
  });
  const mis = meaning.filter((m) => !m.ok);
  const gLv = g.some((x) => x.lv === 'red') ? 'red' : g.length ? 'amber' : 'green';
  const cLv = unknown.length > 1 || crowd < 0.34 ? 'red' : unknown.length || crowd < 0.67 ? 'amber' : 'green';
  const mLv = !en ? 'grey' : !content.length ? 'grey' : mis.length > content.length / 2 ? 'red' : mis.length ? 'amber' : 'green';
  return { grammar: { lv: gLv, notes: g }, crowd: { lv: cLv, unknown, pairs, heard, share: crowd }, meaning: { lv: mLv, list: meaning, mis } };
}

R.saksi = {
  label: 'Tatlong Saksi', tl: 'three witnesses',
  render(ctx, arg, q) {
    const { D, esc, view, spk, P } = ctx;
    if (!D.saksi) { view.innerHTML = '<h1>Tatlong Saksi</h1><p class="sub">No crowd data yet. Run tools/saksi/make_corpus.py.</p>'; return; }
    const DOT = { green: '🟢', amber: '🟡', red: '🔴', grey: '⚪' };
    const tl0 = q.get('tl') || (P.saksiDraft || {}).tl || 'Kumain ako ng mangga kahapon.';
    const en0 = q.get('en') || (P.saksiDraft || {}).en || 'I ate a mango yesterday.';
    view.innerHTML = `<p class="eyebrow">Tatlong Saksi · three witnesses</p><h1>Is this sentence ready for the vault?</h1>
      <p class="sub">Type a sentence you made (or one an AI drafted) and its English. Three witnesses look at it, all offline: <b>the rules</b>, <b>the crowd</b> of ${Object.keys(D.saksi.uni).length.toLocaleString()} words heard in ${D.saksi.sentences.toLocaleString()} Tatoeba sentences, and <b>the meaning</b> from the vault's own glosses. They can catch mistakes, but none of them can say a sentence is right. It stays ⚠️ until a speaker says yes.</p>
      <div class="grid" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr)">
        <label class="small"><b>Tagalog</b><textarea id="skT" rows="2" style="width:100%;font-size:1.35rem">${esc(tl0)}</textarea></label>
        <label class="small"><b>English</b><textarea id="skE" rows="2" style="width:100%;font-size:1.15rem">${esc(en0)}</textarea></label></div>
      <div class="row" style="gap:10px"><button class="btn primary" id="skGo">Call the witnesses</button><button class="btn" id="skSave">Save for a speaker</button></div>
      <div id="skOut" style="margin-top:12px"></div>
      <h2 style="margin-top:28px">Ask a speaker first</h2>
      <p class="sub">Vault sentences that did not come from Tatoeba and are not marked checked, where the witnesses are least sure. These are the ones to show Rose or a teacher first. The three dots are the rules, the crowd and the meaning. Tap one to call the witnesses.</p>
      <div id="skAsk"></div>
      <div id="skMine"></div>`;
    const card = (n, title, lv, body) => `<div class="panel" style="border-left:5px solid ${{ green: '#5c9c6b', amber: '#d9b15f', red: '#c0675c', grey: '#999' }[lv]}"><p class="eyebrow">Saksi ${n}</p><h3>${DOT[lv]} ${title}</h3>${body}</div>`;
    const run = () => {
      const tl = document.getElementById('skT').value, en = document.getElementById('skE').value;
      P.saksiDraft = { tl, en }; ctx.saveP();
      const r = saksiCheck(D, tl, en);
      const g = r.grammar.notes.length ? '<ul>' + r.grammar.notes.map((x) => `<li>${DOT[x.lv]} ${esc(x.msg)}</li>`).join('') + '</ul>' : '<p>No rule broken that I know how to check: markers, si/ni/kay, ng/nang, and the verb form against a time word.</p>';
      const c = `<p><b>${r.crowd.heard.length} of ${r.crowd.pairs.length}</b> word pairs were heard in Tatoeba${r.crowd.pairs.length ? ` (${Math.round(r.crowd.share * 100)}%)` : ''}.</p>
        ${r.crowd.pairs.length ? `<p class="small">${r.crowd.pairs.map((p) => `<span style="white-space:nowrap;margin-right:8px">${r.crowd.heard.includes(p) ? '✓' : '·'} ${esc(p)}</span>`).join('')}</p>` : ''}
        ${r.crowd.unknown.length ? `<p class="small">Words neither Tatoeba nor the vault knows: <b>${r.crowd.unknown.map(esc).join(', ')}</b>. Check the spelling.</p>` : ''}
        <p class="small muted">A pair not heard is not wrong; it is only unheard. Names are left out.</p>`;
      const m = r.meaning.list.length ? '<ul>' + r.meaning.list.map((x) => `<li>${x.ok ? '✓' : '✗'} <b>${esc(x.w)}</b> · ${esc(x.gl)}</li>`).join('') + '</ul>' + (r.meaning.mis.length ? '<p class="small">✗ means that word\'s vault gloss does not appear in your English. Maybe the English uses another word for it, or maybe the Tagalog says something else.</p>' : '') : '<p class="small muted">No vault words to compare yet.</p>';
      document.getElementById('skOut').innerHTML = `<p class="tl-line" style="font-size:1.5rem">${esc(tl)} ${spk(tl)} <span title="not checked by a speaker">⚠️</span></p>
        <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">${card(1, 'The rules', r.grammar.lv, g)}${card(2, 'The crowd', r.crowd.lv, c)}${card(3, 'The meaning', r.meaning.lv, m)}</div>`;
    };
    document.getElementById('skGo').onclick = run;
    document.getElementById('skSave').onclick = () => {
      const tl = document.getElementById('skT').value.trim(), en = document.getElementById('skE').value.trim(); if (!tl) return;
      P.saksiAsk = (P.saksiAsk || []).filter((x) => x.tl !== tl); P.saksiAsk.unshift({ tl, en, date: ctx.today() }); ctx.saveP(); ctx.toast('Saved for a speaker'); mine();
    };
    const mine = () => {
      const L = P.saksiAsk || [];
      document.getElementById('skMine').innerHTML = L.length ? `<h3 style="margin-top:18px">Your sentences waiting for a speaker</h3><ol>${L.map((x, i) => `<li><span class="tl-line">${esc(x.tl)}</span> ${spk(x.tl)} <span class="muted small">${esc(x.en)} · ${esc(x.date)}</span> <button class="btn small" data-skx="${i}">✓ a speaker said yes</button></li>`).join('')}</ol>` : '';
      document.querySelectorAll('[data-skx]').forEach((b) => { b.onclick = () => { const x = P.saksiAsk.splice(+b.dataset.skx, 1)[0]; P.saksiOk = P.saksiOk || []; P.saksiOk.push(Object.assign(x, { ok: ctx.today() })); ctx.saveP(); mine(); }; });
    };
    // the vault's own sentences that did not come from Tatoeba, least sure first
    const ask = (D.sentences || []).filter((s) => !/^sentence-bank/.test(s.source || '') && !s.verified).map((s) => {
      const r = saksiCheck(D, s.tl, s.en);
      const score = (r.grammar.lv === 'red' ? 3 : r.grammar.lv === 'amber' ? 1 : 0) + (1 - r.crowd.share) * 2 + r.crowd.unknown.length + (r.meaning.lv === 'red' ? 1 : 0);
      return { s, r, score };
    }).filter((x) => x.r.crowd.unknown.length * 2 < (x.s.tl.match(/[A-Za-zÑñ][A-Za-zÑñ'-]*/g) || []).length) // mostly-English puns are not for this list
      .sort((a, b) => b.score - a.score || a.s.tl.localeCompare(b.s.tl)).slice(0, 30);
    document.getElementById('skAsk').innerHTML = `<ol class="sk-ask">${ask.map((x) => `<li style="margin:8px 0"><a data-sk="${esc(x.s.tl)}" data-ske="${esc(x.s.en)}" style="cursor:pointer" class="tl-line">${esc(x.s.tl)}</a> <span class="small" title="rules · crowd · meaning">${DOT[x.r.grammar.lv]}${DOT[x.r.crowd.lv]}${DOT[x.r.meaning.lv]} ${Math.round(x.r.crowd.share * 100)}% heard</span><br><span class="small muted">${esc(x.s.en)}</span></li>`).join('')}</ol>`;
    view.querySelectorAll('[data-sk]').forEach((a) => { a.onclick = () => { document.getElementById('skT').value = a.dataset.sk; document.getElementById('skE').value = a.dataset.ske; run(); window.scrollTo(0, 0); }; });
    run(); mine();
  },
};

/* ---------------- Pintuan ng Kapayapaan: the Peace Gate ----------------
   Four words for peace (Tagalog, Tatar, Bashkir, Turkish) from rasad/Pintuan ng Kapayapaan.md. Three are
   "calm + an ending"; Turkish barış breaks the pattern. A small quiz opens each door. */
R.pintuan = {
  label: 'Pintuan ng Kapayapaan', tl: 'the Peace Gate',
  render(ctx) {
    const { D, esc, view, spk, P } = ctx;
    const G = D.pintuan;
    if (!G) { view.innerHTML = '<h1>Pintuan ng Kapayapaan</h1><p class="sub">Add rasad/Pintuan ng Kapayapaan.md to the vault.</p>'; return; }
    const doors = G.doors, open = P.pintuan = P.pintuan || {};
    const FLAG = { Tagalog: '🇵🇭', Tatar: '🕌', Bashkir: '🦅', Turkish: '🌹' };
    const card = (d) => `<div class="panel" style="border-top:5px solid ${open[d.lang] ? '#5c9c6b' : '#d9b15f'}">
      <p class="eyebrow">${FLAG[d.lang] || ''} ${esc(d.lang)} ${open[d.lang] ? '· bukas ✓' : ''}</p>
      <p class="tl-line" style="font-size:2rem;margin:4px 0">${esc(d.w)} ${d.lang === 'Tagalog' ? spk(d.w) : ''}</p>
      <p><b>${esc(d.root)}</b>${d.affix && d.affix !== '(none)' ? ` + <b>${esc(d.affix)}</b>` : ' <span class="muted">(its own word)</span>'}</p>
      <p class="small">The root: ${esc(d.rootmean)}</p>
      <p class="tl-line">${esc(d.ex)} ${d.lang === 'Tagalog' ? spk(d.ex) : ''}</p><p class="small muted">${esc(d.en)}</p>
      <p class="small muted">Sources: ${esc(d.src)}</p></div>`;
    const qs = doors.filter((d) => d.affix && d.affix !== '(none)').map((d) => ({ q: `${d.lang}: ${d.root} (calm) + ${d.affix} = ?`, a: d.w, lang: d.lang }))
      .concat([{ q: 'Which peace word is NOT built from a word for calm?', a: (doors.find((d) => d.affix === '(none)') || {}).w, lang: 'Turkish' }]);
    const k = (P.pintuanQ || 0) % qs.length, cur = qs[k];
    const opts = doors.map((d) => d.w);
    view.innerHTML = `<p class="eyebrow">Pintuan ng Kapayapaan · the Peace Gate</p><h1>Four doors, one peace</h1>
      <p class="sub">${esc(G.summary || '')} Why it matters and the sound bridge: <a class="wl" data-note="${esc(G.name)}">${esc(G.name)}</a>. Hear the Tatar, Bashkir and Turkish words in BashTat's Peace Gate.</p>
      <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">${doors.map(card).join('')}</div>
      <h2 style="margin-top:24px">Buksan ang pinto · open a door</h2>
      <div class="panel"><p style="font-size:1.25rem"><b>${esc(cur.q)}</b></p>
        <div class="row" style="gap:8px;flex-wrap:wrap">${opts.map((o) => `<button class="btn" data-pg="${esc(o)}">${esc(o)}</button>`).join('')}</div>
        <p id="pgOut" class="small"></p></div>
      <p class="sub" style="margin-top:18px">Peace begins as calm: <i>payapa</i> before <i>kapayapaan</i>. Every door here opens toward <a class="wl" data-note="Rose">Rose</a>. <i>Kapayapaan · тынычлык · тыныслыҡ · barış.</i></p>`;
    view.querySelectorAll('[data-pg]').forEach((b) => {
      b.onclick = () => {
        const ok = b.dataset.pg === cur.a;
        document.getElementById('pgOut').innerHTML = ok ? `✅ Yes: <b>${esc(cur.a)}</b>. The ${esc(cur.lang)} door opens.` : `Not this one. Look at the ${esc(cur.lang)} door above.`;
        if (ok) { open[cur.lang] = ctx.today(); P.pintuanQ = k + 1; ctx.saveP(); setTimeout(() => R.pintuan.render(ctx), 900); }
      };
    });
  },
};

/* ---------------- Tingin ng Dayuhan: the outsider's gaze (PRIVATE copy only) ----------------
   Old sentences about Filipinos from an ethnography dataset (tools/tingin/make_tingin.py), always shown as a
   quote, never as a fact. You say emic or etic, write what Rose would answer, then see the OCM branch.
   The public phone build drops the data, so this room hides itself there. */
R.tingin = {
  label: 'Tingin ng Dayuhan', tl: "the outsider's gaze",
  get hidden() { const D = window.TAHANAN_DATA; return !(D && D.tingin); },
  render(ctx, arg) {
    const { D, esc, view, P } = ctx;
    const T = D.tingin;
    if (!T || !(T.rows || []).length) { view.innerHTML = '<h1>Tingin ng Dayuhan</h1><p class="sub">No rows yet. Run tools/tingin/make_tingin.py on the dataset.</p>'; return; }
    const rows = T.rows, A = P.tingin = P.tingin || {};
    const left = rows.filter((r) => !A[r.idx] || !A[r.idx].rose);
    let i = arg != null && arg !== '' ? rows.findIndex((r) => String(r.idx) === String(arg)) : -1;
    if (i < 0) i = rows.indexOf(left[0] || rows[0]);
    const r = rows[i], a = A[r.idx] || {}, done = a.view && a.rose;
    const go = (k) => { location.hash = '#/tingin/' + rows[(k + rows.length) % rows.length].idx; };
    const c = T.counts || {};
    view.innerHTML = `<p class="eyebrow">Tingin ng Dayuhan · the outsider's gaze · private</p><h1>Old eyes, new eyes</h1>
      <p class="sub">Sentences about Filipinos from old ethnography, kept only when they are about the Philippines and do not measure or rank people (${(c.dropped_harm || 0).toLocaleString()} such rows were dropped and never kept). Each one is a quote from an outsider, <b>not a fact</b>. Read it, say whose view it is, and answer it the way <a class="wl" data-note="Rose">Rose</a> would. Why this room exists: <a class="wl" data-note="Tingin ng Dayuhan">Tingin ng Dayuhan</a>.</p>
      <p class="small muted">${rows.length - left.length} of ${rows.length} answered · row ${i + 1}</p>
      <div class="panel" style="border-left:5px solid #9a8f80"><p class="eyebrow">Lumang mata · old eyes · ${esc(T.source)} row ${r.idx}</p>
        <blockquote style="font-size:1.25rem;margin:8px 0">“${esc(r.input).replace(/\n+/g, '<br>')}”</blockquote>
        ${r.output ? `<p class="small"><b>The dataset's answer:</b> “${esc(r.output).replace(/\n+/g, '<br>')}”</p>` : ''}</div>
      <h3>1 · Kaninong tingin? · whose view is it?</h3>
      <div class="row" style="gap:8px"><button class="btn${a.view === 'emic' ? ' primary' : ''}" data-tv="emic">Emic: how the people see it</button><button class="btn${a.view === 'etic' ? ' primary' : ''}" data-tv="etic">Etic: an outsider's category</button></div>
      <h3>2 · Ano ang sasabihin ni Rose? · what would Rose say?</h3>
      <textarea id="tgRose" rows="3" style="width:100%;font-size:1.15rem" placeholder="In Tagalog, English or both">${esc(a.rose || '')}</textarea>
      <div class="row" style="gap:8px;margin-top:6px"><button class="btn primary" id="tgSave">Save and look closer</button><button class="btn" id="tgPrev">‹ Back</button><button class="btn" id="tgNext">Next ›</button></div>
      <div id="tgMore">${done ? more() : ''}</div>`;
    function more() {
      return `<div class="panel" style="margin-top:14px"><p class="eyebrow">Bagong mata · new eyes</p>
        <p><b>OCM branch:</b> ${r.ocm.map((o) => `${esc(o.code)} ${esc(o.name)}`).join(' · ')} <span class="small muted">(a rough guess from the row's words)</span></p>
        <p><b>Kept because it names:</b> ${esc(r.kept_because)}</p>
        <p>Before trusting the old sentence, read the Filipino view in Filipino terms: <a class="wl" data-note="Kapwa - shared self">Kapwa</a>, <a class="wl" data-note="Loob - the inner self">Loob</a>, the <a class="wl" data-note="Pakikipagkapwa ladder">Pakikipagkapwa ladder</a>. What does the outsider's sentence leave out?</p>
        <p class="small muted">No sourced emic answer is written for this row yet: it stays a question until two sources agree.</p></div>`;
    }
    view.querySelectorAll('[data-tv]').forEach((b) => { b.onclick = () => { A[r.idx] = Object.assign(A[r.idx] || {}, { view: b.dataset.tv }); ctx.saveP(); R.tingin.render(ctx, r.idx); }; });
    document.getElementById('tgSave').onclick = () => {
      const t = document.getElementById('tgRose').value.trim();
      if (!t) { ctx.toast('Write what Rose would say first'); return; }
      A[r.idx] = Object.assign(A[r.idx] || {}, { rose: t, date: ctx.today() }); ctx.saveP();
      if (!A[r.idx].view) ctx.toast('Also choose emic or etic');
      document.getElementById('tgMore').innerHTML = more();
    };
    document.getElementById('tgPrev').onclick = () => go(i - 1);
    document.getElementById('tgNext').onclick = () => go(i + 1);
  },
};

/* ---------------- Rasadkhana ni Rose: derive the rule yourself ----------------
   Evidence first, your own rule second, a test on new roots, then the grammarian's rule and the
   word that breaks it. A star lights when you have written a rule and looked for its counterexample. */
R.rasad = {
  label: 'Rasadkhana', tl: 'derive it yourself',
  render(ctx, arg) {
    const { D, esc, view, spk, P } = ctx;
    const all = (D.collections || {}).rasad || [];
    const list = all.filter((n) => n.type === 'tuklas');
    const hub = all.find((n) => n.type === 'hub');
    const cur = list.find((x) => x.name === arg) || list[0];
    if (!cur) { view.innerHTML = '<h1>Rasadkhana</h1><p class="sub">No puzzles yet. Add tuklas notes to rasad/ in the vault.</p>'; return; }
    const sec = mdSections(cur.md);
    const pick = (re) => sec[Object.keys(sec).find((k) => re.test(k))] || [];
    const rows = pick(/^Mga halimbawa/i).filter((l) => /^\|/.test(l.trim()) && !/^\|\s*-/.test(l.trim())).map((l) => l.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim()));
    const head = rows.shift() || [];
    const ex = verseLines(pick(/^Mga halimbawa/i));
    const pred = pick(/^Hulaan/i).map((l) => /^-\s+(.+?)\s+::\s+(.+?)\s+·\s+(.+)$/.exec(l.trim())).filter(Boolean).map((m) => ({ q: m[1], a: m[2], en: m[3] }));
    const prose = (re) => esc(pick(re).join(' ').trim()).replace(/\[\[([^\]|]+)(\|[^\]]+)?\]\]/g, '<a data-note="$1">$1</a>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>');
    const key = 'r:' + cur.name;
    const mine = ((P.teach || {})[key] || {});
    const lit = (n) => { const t = (P.teach || {})['r:' + n] || {}; return !!(t.rule && t.counter); };
    const norm = (t) => String(t || '').toLowerCase().replace(/[^a-z\u00f1 -]/g, '').replace(/\s+/g, ' ').trim();
    const m = cur.meta || {};
    view.innerHTML = `<p class="eyebrow">Rasadkhana ni Rose · Rose's Observatory</p><h1>Find the rule before anyone tells you</h1>
    <p class="sub">Look at the evidence, then write the rule in your own words. Test it on new roots, compare it with the grammarian's, and then look for the word that breaks it. People who work a rule out for themselves keep arriving at the same answer, the way astronomers under one sky did.</p>
    <p class="small">${list.map((x) => lit(x.name) ? '⭐' : '☆').join(' ')} <span class="muted">${list.filter((x) => lit(x.name)).length} of ${list.length} stars lit</span>${hub ? ` · <a data-note="${esc(hub.name)}">About the observatory</a>` : ''}</p>
    <div class="grid" style="grid-template-columns:minmax(220px,280px) minmax(0,1fr)">
      <div class="panel"><div class="list">${list.map((x) => `<button class="${x.name === cur.name ? 'on' : ''}" data-r="${esc(x.name)}">${lit(x.name) ? '⭐ ' : '☆ '}${esc((x.meta || {}).title_en || x.name)}<small>${esc((x.meta || {}).title_tl || '')} · ${esc((x.meta || {}).star || '')}</small></button>`).join('')}</div></div>
      <div class="panel">
        <p class="eyebrow">Tuklas · ${esc(m.star || '')}</p>
        <h2 class="tlh">${esc(m.title_tl || cur.name)} <span class="muted" style="font-size:1rem">${esc(m.title_en || '')}</span></h2>
        <h3>1 · The evidence</h3>
        <table class="tbl"><thead><tr>${head.map((h) => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((c, i) => `<td>${i === 1 ? '<b class="tl-line">' + esc(c) + '</b> ' + spk(c) : esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table>
        ${ex.map((l) => `<p><span class="tl-line">${esc(l.tl)}</span> ${spk(l.tl)}<br><span class="muted small">${esc(l.en)}</span></p>`).join('')}
        <label class="small" style="display:block;margin-top:12px"><b>2 · Your rule</b> <span class="muted">in your own words, as if you were explaining it to a friend.</span>
          <textarea id="rRule" rows="3" style="width:100%;margin-top:4px">${esc(mine.rule || '')}</textarea></label>
        <h3>3 · Test it</h3>
        ${pred.map((x, i) => `<div class="row" style="margin:6px 0"><span>${esc(x.q)} →</span><input id="rP${i}" value="${esc((mine.pred || [])[i] || '')}" style="max-width:220px" placeholder="your form"><span class="small muted" id="rA${i}"></span></div>`).join('')}
        <div class="row"><button class="btn" id="rCheck">Check my forms</button></div>
        <details class="callout" id="rGram" style="margin-top:12px"><summary>4 · The grammarian's rule</summary><p>${prose(/^Ang tuntunin/i)}</p>
          <label class="small" style="display:block;margin-top:8px"><b>Did yours match?</b> <span class="muted">what did you see that the grammarian said differently?</span>
          <textarea id="rAfter" rows="2" style="width:100%;margin-top:4px">${esc(mine.after || '')}</textarea></label></details>
        <details class="callout" id="rKontra" style="border-left-color:#c0675c"><summary>5 · The counterexample</summary><p>${prose(/^Kontra/i)}</p>
          <label class="small" style="display:block;margin-top:8px"><b>Mend your rule</b> <span class="muted">one line: how would you change it now?</span>
          <textarea id="rCounter" rows="2" style="width:100%;margin-top:4px">${esc(mine.counter || '')}</textarea></label></details>
        <p class="small muted" style="margin-top:10px">${m.grammar ? `<a data-note="${esc(m.grammar)}">Grammar note: ${esc(m.grammar)}</a> · ` : ''}<a data-note="${esc(cur.name)}">Open the full note</a> for sources.</p>
      </div></div>`;
    const save = (k, v) => { P.teach = P.teach || {}; const t = P.teach[key] = P.teach[key] || {}; t[k] = v; t.date = new Date().toISOString().slice(0, 10); ctx.saveP(); };
    document.getElementById('rRule').oninput = (e) => save('rule', e.target.value);
    document.getElementById('rAfter').oninput = (e) => save('after', e.target.value);
    document.getElementById('rCounter').oninput = (e) => save('counter', e.target.value);
    pred.forEach((x, i) => { document.getElementById('rP' + i).oninput = (e) => { const p = ((P.teach || {})[key] || {}).pred || []; p[i] = e.target.value; save('pred', p); }; });
    document.getElementById('rCheck').onclick = () => pred.forEach((x, i) => {
      const ok = norm(document.getElementById('rP' + i).value) === norm(x.a);
      document.getElementById('rA' + i).innerHTML = (ok ? '✓ ' : '✗ ') + `<b>${esc(x.a)}</b> ${spk(x.a)} · ${esc(x.en)}`;
    });
    view.querySelectorAll('[data-r]').forEach((b) => { b.onclick = () => { location.hash = '#/rasad/' + encodeURIComponent(b.dataset.r); }; });
  },
};

R.balagtasan = {
  label: 'Balagtasan', tl: 'debate in verse',
  render(ctx, arg) {
    const { D, esc, view, spk, P } = ctx;
    const list = ((D.collections || {}).balagtasan || []).filter((n) => n.type === 'balagtasan');
    const hub = ((D.collections || {}).balagtasan || []).find((n) => n.type !== 'balagtasan');
    const cur = list.find((x) => x.name === arg) || list[0];
    if (!cur) { view.innerHTML = '<h1>Balagtasan</h1><p class="sub">No debates yet. Add notes to balagtasan/ in the vault.</p>'; return; }
    const sec = mdSections(cur.md);
    const pick = (re) => Object.keys(sec).find((k) => re.test(k));
    const side = (re) => { const k = pick(re); return { title: k ? k.split('·').pop().trim() : '', lines: verseLines(k ? sec[k] : []) }; };
    const p1 = side(/^Panig 1/i), p2 = side(/^Panig 2/i), lk = side(/^Lakandiwa/i);
    const whyK = pick(/^Why/i);
    const why = whyK ? sec[whyK].join(' ').trim() : '';
    const key = 'b:' + cur.name;
    const mine = ((P.teach || {})[key] || {});
    const m = cur.meta || {};
    const verse = (s, side) => `<div class="verse">${s.lines.map((l, i) => `<p data-line="${side}-${i}"><span class="tl-line">${esc(l.tl)}</span> ${spk(l.tl, side === 2 ? ANGELO : '')}<br><span class="muted small">${esc(l.en)}</span></p>`).join('')}</div>`;
    view.innerHTML = `<p class="eyebrow">Balagtasan · debate in verse</p><h1>Opposites, and the word that holds both</h1>
    <p class="sub">Two poets argue opposite sides. Before the <b>lakandiwa</b> (the judge) speaks, write your own synthesis: keep what is true in both sides, then compare. Every debate ends on a peace word.</p>
    <div class="grid" style="grid-template-columns:minmax(220px,280px) minmax(0,1fr)">
      <div class="panel"><div class="list">${list.map((x) => `<button class="${x.name === cur.name ? 'on' : ''}" data-b="${esc(x.name)}">${esc(x.name)}<small>${esc((x.meta.thesis || '') + ' ↔ ' + (x.meta.antithesis || ''))} · ${esc(x.meta.locus || '')}${(P.teach || {})['b:' + x.name] && (P.teach || {})['b:' + x.name].mine ? ' · ✓' : ''}</small></button>`).join('')}</div>
        ${hub ? `<p class="small" style="margin-top:10px"><a data-note="${esc(hub.name)}">What is a balagtasan?</a> · <a data-note="Dialectics">Dialectics map</a></p>` : ''}</div>
      <div class="panel">
        <p class="eyebrow">Paksa · ${esc(m.locus || '')} · level ${esc(m.level || '1')}</p>
        <h2 class="tlh">${esc(m.title_tl || cur.name)} <span class="muted" style="font-size:1rem">${esc(m.title_en || '')}</span></h2>
        <div class="grid g2" style="margin-top:12px">
          <div class="callout"><div class="callout-title">Panig 1 · thesis · ${esc(p1.title)}</div>${verse(p1, 1)}</div>
          <div class="callout" style="border-left-color:#5cc0a8"><div class="callout-title">Panig 2 · antithesis · ${esc(p2.title)}</div>${verse(p2, 2)}</div>
        </div>
        <div class="row" style="margin-top:10px"><button class="btn primary" id="bPlay">▶ Play the debate</button><span class="small muted">Panig 1 (Blessica), then Panig 2 (${p2.lines[0] && voiceHas(ANGELO, p2.lines[0].tl) ? 'Angelo' : 'Blessica'}); the lakandiwa waits until you have written yours.</span></div>
        <label class="small" style="display:block;margin-top:12px"><b>Your synthesis</b> <span class="muted">one sentence, in Tagalog if you can. What is true on both sides?</span>
          <textarea id="bMine" rows="2" style="width:100%;margin-top:4px">${esc(mine.mine || '')}</textarea></label>
        <details class="callout" id="bLk"><summary>Lakandiwa · synthesis${m.synthesis ? ' · <b>' + esc(m.synthesis) + '</b>' : ''}</summary>${verse(lk, 3)}
          ${why ? `<p class="small" style="margin-top:8px"><b>Why this synthesis:</b> ${esc(why.replace(/\[\[([^\]|]+)(\|[^\]]+)?\]\]/g, '$1').replace(/\*/g, ''))}</p>` : ''}</details>
        <label class="small" style="display:block;margin-top:8px"><b>After reading it</b> <span class="muted">did the lakandiwa keep something you dropped, or the other way round?</span>
          <textarea id="bAfter" rows="2" style="width:100%;margin-top:4px">${esc(mine.after || '')}</textarea></label>
        ${m.synthesis ? `<div class="row" style="margin-top:10px"><a class="btn" href="#/drill?word=${encodeURIComponent(m.synthesis)}&all=1">Drill the peace word: ${esc(m.synthesis)}</a>${m.thesis ? `<a class="btn" href="#/drill?word=${encodeURIComponent(m.thesis)}&all=1">${esc(m.thesis)}</a>` : ''}${m.antithesis ? `<a class="btn" href="#/drill?word=${encodeURIComponent(m.antithesis)}&all=1">${esc(m.antithesis)}</a>` : ''}</div>` : ''}
        <label class="small" style="display:block;margin-top:12px"><b>Your own Panig</b> <span class="muted">two to four lines for a side of your choosing, or a third side nobody argued. Keep it simple; end on a peace word.</span>
          <textarea id="bPanig" rows="4" style="width:100%;margin-top:4px" placeholder="Sa ..., ...&#10;Ang ... ay ...!">${esc(mine.panig || '')}</textarea></label>
        <p class="small muted" style="margin-top:10px"><a data-note="${esc(cur.name)}">Open the full note</a> for words, grammar and questions.</p>
      </div></div>`;
    const save = (k, v) => { P.teach = P.teach || {}; const t = P.teach[key] = P.teach[key] || {}; t[k] = v; t.date = new Date().toISOString().slice(0, 10); ctx.saveP(); };
    document.getElementById('bMine').oninput = (e) => save('mine', e.target.value);
    document.getElementById('bAfter').oninput = (e) => save('after', e.target.value);
    document.getElementById('bPanig').oninput = (e) => save('panig', e.target.value);
    // Play the debate: each line in turn, lit while it is said; the lakandiwa only once you have your own synthesis
    let token = 0;
    const playBtn = document.getElementById('bPlay');
    playBtn.onclick = () => {
      const run = ++token;
      if (playBtn.dataset.on) { delete playBtn.dataset.on; playBtn.textContent = '▶ Play the debate'; window.DIWA_STOP(); view.querySelectorAll('.verse p.lit').forEach((x) => x.classList.remove('lit')); return; }
      playBtn.dataset.on = '1'; playBtn.textContent = '■ Stop';
      const seq = [].concat(p1.lines.map((l, i) => [1, i, l.tl]), p2.lines.map((l, i) => [2, i, l.tl]), (((P.teach || {})[key] || {}).mine || mine.mine) ? lk.lines.map((l, i) => [3, i, l.tl]) : []);
      if (seq.some((x) => x[0] === 3)) document.getElementById('bLk').open = true;
      const step = (k) => {
        if (run !== token) return;
        view.querySelectorAll('.verse p.lit').forEach((x) => x.classList.remove('lit'));
        if (k >= seq.length) { delete playBtn.dataset.on; playBtn.textContent = '▶ Play the debate'; return; }
        const [side, i, tl] = seq[k], el = view.querySelector(`[data-line="${side}-${i}"]`);
        if (el) { el.classList.add('lit'); el.scrollIntoView({ block: 'nearest' }); }
        let done = false; const next = () => { if (done) return; done = true; setTimeout(() => step(k + 1), 350); };
        // A duet: Panig 2 is the second poet (Angelo, when his clips are recorded); Panig 1 and the lakandiwa are Blessica
        window.DIWA_SPEAK(tl, next, null, side === 2 ? ANGELO : null);
        setTimeout(next, 1800 + tl.length * 110); // carry on even if the voice never reports the end
      };
      step(0);
    };
    view.querySelectorAll('[data-b]').forEach((b) => { b.onclick = () => { location.hash = '#/balagtasan/' + encodeURIComponent(b.dataset.b); }; });
  },
};

/* ---------------- Puno: the Tagalog Tree ----------------
 * Data: D.tree, written into the vault by tools/tree/grow.py (_data/puno/tree.json).
 * Narra crown (34 boughs, everyday life low, ideas and peace at the top), grammar trunk,
 * roots to Rose's loci. Leaves = words in the vault; bare stalks = the gap still to fill;
 * fruit = idioms and expressions; a parol hangs on a bough whose twigs are all full.
 * Drawn here as SVG, offline, no images. Progress tracking is left out on purpose.
 */
const PUNO_HEIGHT = ['01', '06', '05', '07', '31', '03', '10', '08', '17', '09', '26', '28', '12', '11', '13', '14', '16',
  '15', '32', '25', '19', '04', '02', '21', '34', '22', '18', '29', '27', '33', '30', '24', '20', '23'];
function punoLayout(branches) {
  const n = branches.length, pos = new Array(n);
  const order = PUNO_HEIGHT.filter((c) => branches.some((b) => b.code === c)).concat(branches.map((b) => b.code).filter((c) => !PUNO_HEIGHT.includes(c)));
  let lo = 0, hi = n - 1;
  order.forEach((c, i) => { if (i % 2 === 0) pos[lo++] = c; else pos[hi--] = c; });
  const a0 = 196, a1 = -16, cx = 500, cy = 500;
  const L = {};
  pos.forEach((c, i) => {
    const ang = (a0 + (a1 - a0) * i / (n - 1)) * Math.PI / 180;
    const R = i % 2 ? 420 : 350;
    const limb = Math.min(6, Math.floor(i * 7 / n));
    L[c] = { ang, R, i, limb, x: cx + R * Math.cos(ang), y: cy - R * Math.sin(ang) * 0.95 };
  });
  return L;
}
/* Balete vines: the Net links (net.py keys) between words, drawn as aerial roots between boughs. */
const PUNO_NET = {
  'kasalungat': ['#e07a6e', 'opposite of'], 'kasingkahulugan': ['#86b9dc', 'same meaning as'],
  'uri-ng': ['#9bc27a', 'a kind of'], 'bahagi-ng': ['#d9b26a', 'part of'],
  'gawa-sa': ['#b893dc', 'made of'], 'nasa': ['#e6a070', 'found in'],
};
function punoNet(T) {
  const w2b = {};
  T.branches.forEach((b) => b.twigs.forEach((t) => t.words.forEach((w) => { if (!(w in w2b)) w2b[w] = b.code; })));
  const links = [], vines = {}, seen = new Set();
  Object.entries(T.net || {}).forEach(([w, ls]) => ls.forEach(([k, x]) => {
    const sym = k === 'kasalungat' || k === 'kasingkahulugan';
    const id = k + ':' + (sym ? [w, x].sort().join('|') : w + '|' + x);
    if (seen.has(id)) return; seen.add(id);
    const a = w2b[w], b = w2b[x];
    links.push({ w, k, x, a, b });
    if (!a || !b || a === b || !PUNO_NET[k]) return;
    const key = [a, b].sort().join('-') + ':' + k;
    (vines[key] = vines[key] || { a, b, k, words: [] }).words.push(w, x);
  }));
  return { w2b, links, vines: Object.values(vines) };
}
/* Seasons sky: tree.seasons (grow.py, PAGASA general guide) and tree.year (kultura/Mga petsa). */
const PUNO_SKY = {
  'amihan': ['#1d3350', '#0b111c'], 'tag-init': ['#4a3a24', '#0b111c'],
  'habagat': ['#23304a', '#090e18'], 'pagitan': ['#28334a', '#0b111c'],
};
function punoSeason(T, month) { return (T.seasons || []).find((x) => x.months.includes(month)) || null; }
function punoNext(T, now) {
  const y = now.getFullYear(), today = new Date(y, now.getMonth(), now.getDate());
  let best = null;
  (T.year || []).forEach((r) => {
    if (r.d == null || r.m.length !== 1) return;
    for (const yy of [y, y + 1]) {
      const dt = new Date(yy, r.m[0] - 1, r.d);
      if (dt >= today && (!best || dt < best.dt)) best = { dt, r };
    }
  });
  return best;
}
function punoSkySVG(sky) {
  const o = [], key = sky.season ? sky.season.key : '';
  const c = PUNO_SKY[key] || ['#1d2c4a', '#0b111c'];
  o.push(`<defs><radialGradient id="pGlow" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="${c[0]}"/><stop offset="1" stop-color="${c[1]}" stop-opacity="0"/></radialGradient></defs>`);
  o.push('<rect x="0" y="0" width="1000" height="1000" fill="url(#pGlow)"/>');
  if (key === 'tag-init') {
    o.push('<g class="p-sky" pointer-events="none"><circle cx="880" cy="110" r="42" fill="#e6b45c" opacity=".55"/>');
    for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; o.push(`<line x1="${(880 + 54 * Math.cos(a)).toFixed(1)}" y1="${(110 + 54 * Math.sin(a)).toFixed(1)}" x2="${(880 + 70 * Math.cos(a)).toFixed(1)}" y2="${(110 + 70 * Math.sin(a)).toFixed(1)}" stroke="#e6b45c" stroke-width="3" opacity=".45"/>`); }
    o.push('</g>');
  } else if (key === 'habagat' || key === 'pagitan') {
    const n = key === 'habagat' ? 70 : 30;
    o.push('<g class="p-sky" pointer-events="none" stroke="#86b9dc" stroke-width="1.4" opacity=".35">');
    for (let k = 0; k < n; k++) { const x = (k * 137.5) % 1000, y = (k * 241) % 760; o.push(`<line x1="${x.toFixed(0)}" y1="${y}" x2="${(x - 9).toFixed(0)}" y2="${y + 26}"/>`); }
    o.push('</g>');
  } else if (key === 'amihan') {
    o.push('<g class="p-sky" pointer-events="none" stroke="#a9c6e0" stroke-width="2" fill="none" opacity=".3">');
    for (let k = 0; k < 6; k++) { const y = 90 + k * 110, x = k % 2 ? 40 : 700; o.push(`<path d="M${x} ${y} q60 -22 120 0 t120 0 q30 10 20 30"/>`); }
    o.push('</g>');
  }
  return o.join('');
}
function punoSVG(T, loci, sel, net, showVines, sky) {
  const L = punoLayout(T.branches);
  const out = [];
  const f = (v) => v.toFixed(1);
  // sky glow and ground
  out.push(punoSkySVG(sky || {}));
  out.push('<path d="M40 802 Q500 784 960 802" stroke="#4a3b28" stroke-width="3" fill="none"/>');
  // roots: one per locus, to Rose's places
  const roots = loci.length;
  loci.forEach((l, i) => {
    const t = roots > 1 ? i / (roots - 1) : 0.5;
    const ex = 110 + 780 * t, ey = 880 + 60 * Math.sin(Math.PI * t);
    out.push(`<path class="p-root" data-locus="${escA(l.name)}" d="M${f(470 + 60 * t)} 798 Q${f(500 + (ex - 500) * 0.35)} ${f(830 + 30 * Math.sin(Math.PI * t))} ${f(ex)} ${f(ey)}" stroke="#7a5b3a" stroke-width="${f(5 - 2.5 * Math.abs(t - 0.5))}" fill="none" stroke-linecap="round"><title>${escA(l.name)}${l.theme ? ' · ' + escA(l.theme) : ''}</title></path>`);
    out.push(`<circle class="p-root" data-locus="${escA(l.name)}" cx="${f(ex)}" cy="${f(ey)}" r="5" fill="#d98a9a"><title>${escA(l.name)}</title></circle>`);
  });
  out.push('<text x="500" y="985" text-anchor="middle" class="p-rose">Rose · ang mga ugat</text>');
  // canopy: soft Narra crown behind the boughs
  Object.values(L).forEach((p) => { out.push(`<circle cx="${f(500 + (p.x - 500) * 0.93)}" cy="${f(p.y + 8)}" r="${f(p.R > 380 ? 70 : 62)}" fill="#1f3a34" opacity=".35" pointer-events="none"/>`); });
  // seven main limbs fork from the trunk top; each bough grows from its limb's fork
  const limbs = {};
  Object.values(L).forEach((p) => { (limbs[p.limb] = limbs[p.limb] || []).push(p); });
  const fork = {};
  Object.entries(limbs).forEach(([k, ps]) => {
    const a = ps.reduce((s2, p) => s2 + p.ang, 0) / ps.length, r = 150;
    fork[k] = { x: 500 + r * Math.cos(a), y: 520 - r * Math.sin(a) * 0.9 };
    out.push(`<path d="M${f(500 + 10 * Math.cos(a))} 540 Q${f(500 + 60 * Math.cos(a))} ${f(500 - 40 * Math.sin(a))} ${f(fork[k].x)} ${f(fork[k].y)}" stroke="#6b4f33" stroke-width="${f(10 + 2.2 * ps.length)}" fill="none" stroke-linecap="round" pointer-events="none"/>`);
  });
  T.branches.forEach((b) => {
    const p = L[b.code], fk = fork[p.limb];
    const cxp = fk.x + (p.x - fk.x) * 0.5 + (p.y - fk.y) * 0.12, cyp = fk.y + (p.y - fk.y) * 0.5 - 30;
    const on = sel === b.code;
    out.push(`<path class="p-bough${on ? ' on' : ''}" data-b="${b.code}" d="M${f(fk.x)} ${f(fk.y)} Q${f(cxp)} ${f(cyp)} ${f(p.x)} ${f(p.y)}" stroke="${on ? '#e6c374' : '#6b4f33'}" stroke-width="${f(3 + 1.6 * b.twigs.length)}" fill="none" stroke-linecap="round"/>`);
  });
  // Balete vines between boughs: they wrap toward the trunk, like a strangler fig's aerial roots
  if (showVines && net) {
    net.vines.forEach((v) => {
      const p = L[v.a], q = L[v.b];
      const mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2, cxv = mx + (500 - mx) * 0.55, cyv = my + (560 - my) * 0.55;
      const lit = sel && (v.a === sel || v.b === sel);
      const n = v.words.length / 2;
      out.push(`<path class="p-vine${lit ? ' lit' : ''}${sel && !lit ? ' dim' : ''}" data-va="${v.a}" data-vb="${v.b}" data-words="${escA(v.words.join('|'))}" d="M${f(p.x)} ${f(p.y)} Q${f(cxv)} ${f(cyv)} ${f(q.x)} ${f(q.y)}" stroke="${PUNO_NET[v.k][0]}" stroke-width="${f(1.6 + Math.log2(1 + n))}" fill="none" stroke-linecap="round" stroke-dasharray="${v.k === 'kasalungat' ? '7 5' : 'none'}"><title>${escA(v.k)} · ${escA(PUNO_NET[v.k][1])}: ${escA(v.words.reduce((acc, w, i) => (i % 2 ? acc.concat(v.words[i - 1] + ' – ' + w) : acc), []).join(', '))}</title></path>`);
    });
  }
  // trunk (grammar) over the bough bases
  out.push('<path class="p-trunk" d="M456 800 C474 700 470 600 482 520 L518 520 C530 600 526 700 544 800 Z" fill="#6b4f33" stroke="#8a6a46" stroke-width="2"><title>Balarila · grammar is the trunk (open the grammar room)</title></path>');
  for (let k = 0; k < 6; k++) out.push(`<path d="M${476 - k * 2} ${f(580 + k * 36)} q24 -6 ${f(48 + k * 4)} 0" stroke="#8a6a46" stroke-width="1.5" fill="none" pointer-events="none"/>`);
  // twigs, leaves, bare stalks, fruit, parol, seeds, badges
  const badges = [];
  T.branches.forEach((b) => {
    const p = L[b.code], k = b.twigs.length;
    const dir = Math.atan2(-(p.y - 500), p.x - 500); // screen angle of the bough, y up
    let fruit = 0, seeds = 0;
    const full = b.twigs.every((t) => t.status === 'full');
    b.twigs.forEach((t, j) => {
      const da = k > 1 ? (j / (k - 1) - 0.5) * 1.0 : 0;
      const a = dir + da, len = 46;
      const ex = p.x + len * Math.cos(a), ey = p.y - len * Math.sin(a);
      out.push(`<path class="p-twig" data-b="${b.code}" d="M${f(p.x)} ${f(p.y)} L${f(ex)} ${f(ey)}" stroke="#6b4f33" stroke-width="2" stroke-linecap="round"/>`);
      const slots = 8, grown = Math.round(slots * Math.min(t.have, t.target) / t.target);
      for (let s = 0; s < slots; s++) {
        const u = (s + 1) / (slots + 1), side = s % 2 ? 1 : -1;
        const lx = p.x + (ex - p.x) * u + side * 7 * Math.sin(a), ly = p.y + (ey - p.y) * u + side * 7 * Math.cos(a);
        if (s < grown) out.push(`<ellipse data-b="${b.code}" cx="${f(lx)}" cy="${f(ly)}" rx="6" ry="3.2" transform="rotate(${f(-a * 180 / Math.PI + side * 35)} ${f(lx)} ${f(ly)})" fill="${s % 3 === 0 ? '#5c8c82' : s % 3 === 1 ? '#6fa48f' : '#4f7f6f'}"/>`);
        else out.push(`<circle data-b="${b.code}" cx="${f(lx)}" cy="${f(ly)}" r="1.6" fill="#8a6a46"/>`);
      }
      fruit += t.fruit.length; seeds += t.seeds.length;
    });
    for (let q = 0; q < Math.min(fruit, 5); q++) {
      const a = dir + (q - 2) * 0.22;
      out.push(`<circle data-b="${b.code}" cx="${f(p.x + 22 * Math.cos(a))}" cy="${f(p.y - 22 * Math.sin(a) + 10)}" r="4.2" fill="#b65c42"><title>${fruit} idiom${fruit === 1 ? '' : 's'}, expressions and riddles</title></circle>`);
    }
    if (full) out.push(`<g data-b="${b.code}" transform="translate(${f(p.x)} ${f(p.y + 26)})"><line x1="0" y1="-12" x2="0" y2="-4" stroke="#c6a15b"/><path d="M0 -6 L3 2 L11 2 L5 7 L7 15 L0 10 L-7 15 L-5 7 L-11 2 L-3 2 Z" fill="#e6c374"/><title>Parol: every twig on this bough is full</title></g>`);
    for (let q = 0; q < Math.min(Math.ceil(seeds / 6), 3); q++) out.push(`<ellipse cx="${f(500 + (p.x - 500) * 0.8 - 6 + q * 7)}" cy="${f(806 + (q % 2) * 3)}" rx="2.2" ry="1.4" fill="#a9a798" opacity=".7" pointer-events="none"/>`);
    badges.push(`<g class="p-badge${sel === b.code ? ' on' : ''}" data-b="${b.code}"><circle cx="${f(p.x)}" cy="${f(p.y)}" r="14"/><text x="${f(p.x)}" y="${f(p.y + 4.5)}" text-anchor="middle">${b.code}</text><title>${escA(b.tl)} · ${escA(b.en)}</title></g>`);
  });
  // ber months: small capiz lanterns hang along the crown (Setyembre to Disyembre)
  if (sky && sky.ber) {
    Object.values(L).forEach((p, k) => {
      if (k % 2) return;
      const x = 500 + (p.x - 500) * 1.12, y = p.y - 34;
      out.push(`<g class="p-sky" pointer-events="none" transform="translate(${f(x)} ${f(y)})"><line x1="0" y1="-10" x2="0" y2="-3" stroke="#c6a15b"/><path d="M0 -4 L2.5 1.5 L8 1.5 L3.5 5 L5 10.5 L0 7 L-5 10.5 L-3.5 5 L-8 1.5 L-2.5 1.5 Z" fill="${k % 4 ? '#e07a6e' : '#86b9dc'}" opacity=".85"/></g>`);
    });
  }
  // a rose by the roots on Rose's day of the month (private copy only: rose_day is not in the public data)
  if (sky && sky.rose) out.push('<g class="p-rose-bloom" transform="translate(395 960) scale(.85)"><title>Isang rosas para kay Rose · a rose for Rose</title><circle r="13" fill="#c2566e"/><path d="M-7 -2 q7 -12 14 0 q-7 9 -14 0z" fill="#e58aa0"/><circle r="4" fill="#f4c2cf"/><path d="M0 13 q-2 8 1 16" stroke="#5c8c82" stroke-width="3" fill="none"/></g>');
  out.push(...badges);
  out.push('<text x="500" y="30" text-anchor="middle" class="p-crown">kapayapaan</text>');
  return `<svg id="punoSvg" viewBox="0 0 1000 1000" role="img" aria-label="The Tagalog Tree: 34 branches, grammar trunk, roots to Rose">${out.join('')}</svg>`;
}
function escA(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]); }
let PUNO_CSS = false, PUNO_PREVIEW = null;
function punoCSS() {
  if (PUNO_CSS) return; PUNO_CSS = true;
  const s = document.createElement('style');
  s.textContent = `.puno-wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:18px;align-items:start}
@media (max-width:880px){.puno-wrap{grid-template-columns:minmax(0,1fr)}}
.puno-pic{position:relative;padding:8px}
#punoSvg{width:100%;height:auto;display:block;touch-action:none;cursor:grab;user-select:none}
#punoSvg .p-bough,#punoSvg .p-twig,#punoSvg [data-b],#punoSvg .p-root,#punoSvg .p-trunk{cursor:pointer}
#punoSvg .p-bough:hover{stroke:#c6a15b}
#punoSvg .p-badge circle{fill:#172038;stroke:#c6a15b;stroke-width:1.5}
#punoSvg .p-badge text{fill:#f1ead9;font:600 12px var(--mono);pointer-events:none}
#punoSvg .p-badge.on circle{fill:#c6a15b}#punoSvg .p-badge.on text{fill:#0b111c}
#punoSvg .p-root:hover{stroke:#d98a9a}
#punoSvg .p-rose{fill:#d98a9a;font:italic 20px var(--serif)}
#punoSvg .p-crown{fill:#e6c374;font:italic 22px var(--serif);letter-spacing:.08em}
.puno-zoom{display:flex;gap:6px;justify-content:flex-end;margin-bottom:6px}
.puno-zoom button,.puno-zoom a.btn{min-width:34px;text-decoration:none}
.puno-legend{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:8px;font-size:calc(12px*var(--fz,1));color:var(--capiz-dim)}
.puno-legend i{display:inline-block;width:12px;height:8px;border-radius:50%;margin-right:5px;vertical-align:middle}
.puno-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(190px,100%),1fr));gap:8px;margin-top:14px}
.puno-list button{text-align:left;background:#131c33;border:1px solid var(--panel-edge);border-radius:12px;padding:8px 10px;color:var(--capiz);cursor:pointer;min-width:0}
.puno-list button.on{border-color:var(--brass)}
.puno-list b{font-family:var(--mono);color:var(--brass);margin-right:6px}
.puno-list small{display:block;color:var(--capiz-dim);font-size:calc(11.5px*var(--fz,1))}
.puno-bar{height:5px;border-radius:3px;background:#2a3752;margin-top:5px;overflow:hidden}.puno-bar span{display:block;height:100%;background:#5c8c82}
.puno-twig{border-top:1px solid var(--panel-edge);padding-top:10px;margin-top:10px}
.puno-twig h4{margin:0 0 6px;font-size:calc(14px*var(--fz,1))}
.puno-seeds{color:var(--capiz-dim);font-size:calc(12.5px*var(--fz,1))}
.pill.fruit{border-color:#b65c42;color:#e8a58f}
#punoSvg .p-vine{opacity:.32;transition:opacity .2s}
#punoSvg .p-vine.dim{opacity:.1}#punoSvg .p-vine.lit,#punoSvg .p-vine.hot{opacity:.95}
#punoSvg .p-vine.hot{stroke-width:5px}
.puno-zoom .btn.on{border-color:var(--brass);color:var(--brass)}
.puno-net{display:grid;gap:4px;margin-top:6px}
.puno-net div{display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px;padding:3px 6px;border-radius:8px;min-width:0}
.puno-net div:hover,.puno-net div.hot{background:#18233d}
.puno-net i{font-style:normal;font-size:calc(12px*var(--fz,1));padding:1px 7px;border-radius:9px;border:1px solid}
.puno-poster{max-width:1000px;margin:0 auto}
.puno-poster-pic{background:#0b111c;border-radius:14px;padding:6px}
.puno-poster-key{columns:2 260px;column-gap:28px;padding-left:0;list-style:none;margin:14px 0}
.puno-poster-key li{break-inside:avoid;margin:3px 0;font-size:calc(13.5px*var(--fz,1))}
.puno-poster-key b{font-family:var(--mono);color:var(--brass);margin-right:4px}
@media print{body{background:#fff}nav,header,footer,#foot,.noprint,.topbar{display:none!important}.puno-poster{max-width:none}.puno-poster-key li,.puno-poster h1,.puno-poster .sub{color:#000}}
.puno-sky{margin:0 4px 8px;line-height:1.5}
.puno-seasons{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.puno-seasons .btn{font-size:calc(12.5px*var(--fz,1));padding:4px 10px}
.puno-seasons .btn.on{border-color:var(--brass);color:var(--brass)}
.puno-net a.bx{font-family:var(--mono);font-size:calc(12px*var(--fz,1))}`;
  document.head.appendChild(s);
}
function punoPoster(ctx, T) {
  const { D, esc, view } = ctx;
  punoCSS();
  const loci = (D.loci || []).map((l) => ({ name: l.name, theme: l.theme || '' }));
  const pct = Math.round(100 * T.have / T.target);
  const words = T.branches.reduce((s, b) => s + b.twigs.reduce((a, t) => a + t.words.length, 0), 0);
  const order = PUNO_HEIGHT.slice().reverse().map((c) => T.branches.find((b) => b.code === c)).filter(Boolean);
  view.innerHTML = `<div class="puno-poster"><p class="eyebrow noprint"><a href="#/puno">← back to the tree</a> · <a href="#" id="punoPrint">Print or save as PDF</a></p>
    <h1>Puno ng Tagalog <span class="muted">· the Tagalog Tree</span></h1>
    <p class="sub">${words} words on 97 twigs, ${pct}% of the tree's estimated size. Grammar is the trunk; the roots go down to Rose's places. Coloured vines are the Balete Net.</p>
    <div class="puno-poster-pic">${punoSVG(T, loci, '', punoNet(T), true, {})}</div>
    <ol class="puno-poster-key">${order.map((b) => `<li><b>${b.code}</b> <span class="tl-line">${esc(b.tl)}</span> <span class="muted">· ${esc(b.en)}</span></li>`).join('')}</ol>
    <p class="small muted">Branches listed from the crown (peace, history, faith, ideas) down to everyday life. Made from the vault by the Puno room.</p></div>`;
  const pr = document.getElementById('punoPrint');
  if (pr) pr.onclick = (e) => { e.preventDefault(); try { window.print(); } catch (err) { /* printing may be blocked in some viewers */ } };
  const svg = document.getElementById('punoSvg'); if (svg) svg.style.cursor = 'default';
}
// ★ a country's capital today (Manila, Washington DC); ☆ a former capital or a state capital
function capStar(now, any) { return now ? '★ ' : any ? '☆ ' : ''; }

R.puno = {
  label: 'Puno', tl: 'the Tagalog Tree', primary: true,
  render(ctx, arg) {
    const { D, esc, view } = ctx;
    const T = D.tree;
    if (!T || !T.branches) { view.innerHTML = '<h1>Puno</h1><p class="sub">No tree data yet. Run tools/tree/grow.py, then build the app again.</p>'; return; }
    punoCSS();
    if (arg === 'poster') { punoPoster(ctx, T); return; }
    const sel = T.branches.some((b) => b.code === arg) ? arg : '';
    const loci = (D.loci || []).map((l) => ({ name: l.name, theme: l.theme || '' }));
    const pct = Math.round(100 * T.have / T.target);
    const words = T.branches.reduce((s, b) => s + b.twigs.reduce((a, t) => a + t.words.length, 0), 0);
    const fruitN = T.branches.reduce((s, b) => s + b.twigs.reduce((a, t) => a + t.fruit.length, 0), 0);
    const fill = (b) => { const h = b.twigs.reduce((a, t) => a + Math.min(t.have, t.target), 0), g = b.twigs.reduce((a, t) => a + t.target, 0); return Math.round(100 * h / g); };
    const b = T.branches.find((x) => x.code === sel);
    const chip = (w) => `<span class="pill" data-note="${esc(w)}">${esc(w)}</span>`;
    const net = punoNet(T);
    let showVines = localStorage.getItem('diwa-puno-vines') !== '0';
    const now = new Date(), month = PUNO_PREVIEW ? PUNO_PREVIEW.months[0] : now.getMonth() + 1;
    const season = PUNO_PREVIEW || punoSeason(T, now.getMonth() + 1);
    const sky = { season, ber: month >= 9, rose: !PUNO_PREVIEW && T.rose_day != null && !(D.meta && D.meta.public) && now.getDate() === T.rose_day };
    const nx = punoNext(T, now);
    const MN = ['Enero', 'Pebrero', 'Marso', 'Abril', 'Mayo', 'Hunyo', 'Hulyo', 'Agosto', 'Setyembre', 'Oktubre', 'Nobyembre', 'Disyembre'];
    const skyBar = (T.seasons || []).length ? `<div class="puno-sky"><span class="tl-line">${esc(season ? season.tl : '')}</span> <span class="muted small">· ${esc(season ? season.en : '')}${PUNO_PREVIEW ? ' (preview)' : ''}${sky.ber && !PUNO_PREVIEW ? ' · ber months: the parols are up' : ''}</span>
      ${nx && !PUNO_PREVIEW ? `<br><span class="small">Susunod: <b class="tl-line">${esc(nx.r.tl)}</b>, ${MN[nx.dt.getMonth()]} ${nx.dt.getDate()} <span class="muted">· ${esc(nx.r.en)}</span></span>` : ''}
      <div class="puno-seasons"><button class="btn${PUNO_PREVIEW ? '' : ' on'}" data-season="">Ngayon</button>${T.seasons.map((x) => `<button class="btn${PUNO_PREVIEW && PUNO_PREVIEW.key === x.key ? ' on' : ''}" data-season="${esc(x.key)}" title="${esc(x.en)}">${esc(x.tl)}</button>`).join('')}</div></div>` : '';
    const kindTag = (k) => `<i style="color:${PUNO_NET[k][0]};border-color:${PUNO_NET[k][0]}">${esc(k)} · ${esc(PUNO_NET[k][1])}</i>`;
    const bLinks = b ? net.links.filter((l) => l.a === b.code || l.b === b.code) : [];
    const netBox = !b ? '' : bLinks.length ? `<div class="puno-twig"><h4>Balete · the Net <span class="muted">· ${bLinks.length} link${bLinks.length === 1 ? '' : 's'}</span></h4>
      <p class="small muted">Words on this branch tied to other words. Lines leaving the branch are drawn as vines; tap a row to light its vine.</p>
      <div class="puno-net">${bLinks.map((l) => `<div data-pair="${esc(l.w + '|' + l.x)}">${chip(l.w)}${kindTag(l.k)}${chip(l.x)}${l.a !== l.b && l.b ? `<a class="bx" href="#/puno/${l.a === b.code ? l.b : l.a}" title="the other branch">→ ${l.a === b.code ? l.b : l.a}</a>` : ''}</div>`).join('')}</div></div>`
      : '<p class="small muted" style="margin-top:12px">No Balete vines on this branch yet.</p>';
    const panel = b ? `<p class="eyebrow">Sanga ${b.code} · OCM ${esc(b.ocm)}</p><h2 class="tlh">${esc(b.tl)}</h2><p class="muted">${esc(b.en)} · ${fill(b)}% full</p>
      ${b.rose ? `<div class="callout"><div class="callout-title">Ugat · the Rose line</div><p><span class="tl-line">${esc(b.rose[0])}</span> ${ctx.spk(b.rose[0])}<br><span class="muted small">${esc(b.rose[1])}</span></p></div>` : ''}
      ${b.twigs.map((t) => `<div class="puno-twig"><h4>${esc(t.code)} ${esc(t.tl)} <span class="muted">· ${esc(t.en)}</span></h4>
        <p class="small muted">${t.have} of ${t.target} words · ${esc(t.status)}</p>
        <div class="puno-bar"><span style="width:${Math.min(100, Math.round(100 * t.have / t.target))}%"></span></div>
        <div style="margin-top:6px">${t.words.map(chip).join('')}</div>
        ${t.fruit.length ? `<div style="margin-top:4px">${t.fruit.map((x) => `<span class="pill fruit" data-note="${esc(x.note)}" title="${x.kind === 'idiom' ? 'idiom' : x.kind === 'bugtong' ? 'riddle (bugtong): guess first' : x.kind === 'tula' ? 'verse (tula)' : x.kind === 'pinsan' ? 'Bisaya cousin words' : x.kind === 'usapan' ? 'conversation (usapan)' : 'expression'}">${x.kind === 'bugtong' ? '❓ ' + esc(x.tl || 'bugtong') : x.kind === 'tula' ? '📜 ' + esc(x.tl || x.name) : x.kind === 'pinsan' ? '🤝 ' + esc(x.tl || x.name) : x.kind === 'usapan' ? '💬 ' + esc(x.tl || x.name) : esc(x.name)}</span>`).join('')}</div>` : ''}
        ${t.seeds.length ? `<p class="puno-seeds">Seeds waiting for a second source: ${t.seeds.map((s) => esc(s[0])).join(', ')}</p>` : ''}</div>`).join('')}
      ${netBox}
      <p class="small" style="margin-top:12px"><a data-note="${esc(b.note)}">Read the branch note</a> · <a href="#/puno">Whole tree</a> · <a href="tahanan-app.html#gulong?c=sanga:${esc(b.code)}">☸️ Turn this branch on the wheel</a></p>`
      : `<p class="eyebrow">Puno ng Tagalog</p><h2>Tap a branch</h2>
      <p class="sub">Each of the 34 branches is a part of life. Everyday things grow low and wide; ideas, faith, history and peace grow near the top. Grammar is the trunk, and the roots go down to Rose's places in the palace.</p>
      <p class="small">Leaves are words already in the vault. Small brown dots are bare stalks: room for words still to come. Orange fruit are idioms, expressions, riddles (❓ guess first, then open it for the answer) and verse (📜). A parol hangs on a branch when every twig is full. Grey seeds on the ground are words waiting for a second source.</p>
      <p class="small">Coloured vines are the Balete: the Net that ties words across branches (opposites dashed). Tap a branch to light its vines and list every link.</p>`;
    view.innerHTML = `<p class="eyebrow">Puno · the Tagalog Tree</p><h1>Every word on one tree</h1>
    <p class="sub">${words} words on 97 twigs, ${pct}% of the tree's estimated size, and ${fruitN} idioms, expressions, riddles and verses as fruit.</p>
    <div class="puno-wrap"><div class="panel puno-pic"><div class="puno-zoom"><button class="btn" data-z="1" title="Zoom in">+</button><button class="btn" data-z="-1" title="Zoom out">−</button><button class="btn" data-z="0" title="Whole tree">⟲</button><button class="btn${showVines ? ' on' : ''}" id="punoVines" title="Show or hide the Balete vines">Balete</button><a class="btn" href="#/puno/poster" title="The whole tree as a poster to print or save">Poster</a></div>
      ${skyBar}
      ${punoSVG(T, loci, sel, net, showVines, sky)}
      <div class="puno-legend"><span><i style="background:#5c8c82"></i>word (leaf)</span><span><i style="background:#8a6a46;width:5px;height:5px"></i>bare stalk</span><span><i style="background:#b65c42"></i>idiom or expression</span><span><i style="background:#e6c374"></i>parol: branch full</span><span><i style="background:#d98a9a"></i>root: a place of Rose's</span>${Object.entries(PUNO_NET).map(([k, v]) => `<span><i style="background:${v[0]};height:3px;border-radius:2px"></i>${esc(k)}</span>`).join('')}</div></div>
      <div class="panel" id="punoPanel">${panel}</div></div>
    <div class="puno-list">${T.branches.map((x) => `<button class="${x.code === sel ? 'on' : ''}" data-b="${x.code}"><b>${x.code}</b>${esc(x.tl)}<small>${esc(x.en)}</small><div class="puno-bar"><span style="width:${fill(x)}%"></span></div></button>`).join('')}</div>`;
    const go = (c) => { location.hash = '#/puno/' + c; };
    view.querySelectorAll('[data-b]').forEach((el) => { el.addEventListener('click', (e) => { if (moved) return; e.stopPropagation(); go(el.dataset.b); }); });
    view.querySelectorAll('.p-root').forEach((el) => { el.addEventListener('click', () => { if (!moved) location.hash = '#/?locus=' + encodeURIComponent(el.dataset.locus); }); });
    const trunk = view.querySelector('.p-trunk'); if (trunk) trunk.addEventListener('click', () => { if (!moved) location.hash = '#/grammar'; });
    view.querySelectorAll('[data-season]').forEach((bt) => { bt.onclick = () => { PUNO_PREVIEW = (T.seasons || []).find((x) => x.key === bt.dataset.season) || null; R.puno.render(ctx, arg); }; });
    const vt = document.getElementById('punoVines');
    if (vt) vt.onclick = () => { localStorage.setItem('diwa-puno-vines', showVines ? '0' : '1'); R.puno.render(ctx, arg); };
    view.querySelectorAll('.puno-net [data-pair]').forEach((row) => {
      const light = (on) => {
        const [w, x] = row.dataset.pair.split('|');
        row.classList.toggle('hot', on);
        view.querySelectorAll('.p-vine').forEach((v) => { const ws = v.dataset.words.split('|'); let hit = false; for (let i = 0; i < ws.length; i += 2) if (ws[i] === w && ws[i + 1] === x) hit = true; v.classList.toggle('hot', on && hit); });
      };
      row.addEventListener('mouseenter', () => light(true)); row.addEventListener('mouseleave', () => light(false));
      row.addEventListener('click', (e) => { if (e.target.closest('[data-note],a')) return; const on = !row.classList.contains('hot'); view.querySelectorAll('.puno-net .hot').forEach((r) => r.classList.remove('hot')); light(on); });
    });
    // zoom and pan by changing the viewBox
    const svg = document.getElementById('punoSvg');
    let vb = [0, 0, 1000, 1000], moved = false, drag = null;
    const setVB = () => svg.setAttribute('viewBox', vb.map((v) => v.toFixed(1)).join(' '));
    const zoom = (k, cx = vb[0] + vb[2] / 2, cy = vb[1] + vb[3] / 2) => {
      const w = Math.max(200, Math.min(1000, vb[2] / k));
      vb = [cx - (cx - vb[0]) * w / vb[2], cy - (cy - vb[1]) * w / vb[3], w, w];
      vb[0] = Math.max(-200, Math.min(1200 - w, vb[0])); vb[1] = Math.max(-200, Math.min(1200 - w, vb[1])); setVB();
    };
    view.querySelectorAll('[data-z]').forEach((bt) => { bt.onclick = () => { const z = +bt.dataset.z; if (z === 0) { vb = [0, 0, 1000, 1000]; setVB(); } else zoom(z > 0 ? 1.4 : 1 / 1.4); }; });
    if (b) { const p = punoLayout(T.branches)[b.code]; zoom(1.8, p.x, p.y); }
    svg.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, vb: vb.slice() }; moved = false; });
    svg.addEventListener('pointermove', (e) => {
      if (!drag || vb[2] >= 1000) return;
      const r = svg.getBoundingClientRect(), s = vb[2] / r.width, dx = (e.clientX - drag.x) * s, dy = (e.clientY - drag.y) * s;
      if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
      vb[0] = drag.vb[0] - dx; vb[1] = drag.vb[1] - dy; setVB();
    });
    const end = () => { drag = null; setTimeout(() => { moved = false; }, 0); };
    svg.addEventListener('pointerup', end); svg.addEventListener('pointerleave', end); svg.addEventListener('pointercancel', end);
  },
};

// ---------- Larawan: memory pictures by locus, made once on this computer ----------
const LARAWAN = 'http://127.0.0.1:8765';
function larawanCSS() {
  if (document.getElementById('larawan-css')) return;
  const st = document.createElement('style'); st.id = 'larawan-css';
  st.textContent = `.lw-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin:8px 0 22px}
.lw-card{background:var(--panel,#16202e);border:1px solid var(--line,#2a3546);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.lw-pic{position:relative;aspect-ratio:1;background:#0003;display:flex;align-items:center;justify-content:center}
.lw-pic img{width:100%;height:100%;object-fit:cover;display:block}
.lw-blank{padding:14px;font-size:calc(14px*var(--fz,1));line-height:1.4;color:var(--capiz,#9fb)}
.lw-body{padding:10px 12px;display:flex;flex-direction:column;gap:8px}
.lw-word{font-size:calc(22px*var(--fz,1));font-weight:600}
.lw-row{display:flex;flex-wrap:wrap;gap:6px}
.lw-locus{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-top:14px}
.lw-own[hidden],.lw-card [hidden]{display:none!important}
.lw-own{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.lw-own input{flex:1;min-width:220px;font-size:calc(17px*var(--fz,1));padding:8px}
.lw-strip{display:flex;gap:6px;overflow-x:auto;padding:6px 2px 10px;margin:6px 0 4px;scroll-snap-type:x proximity}
.lw-ico{flex:0 0 auto;width:64px;height:64px;border-radius:10px;border:2px solid var(--line,#2a3546);background:#0003;padding:0;overflow:hidden;cursor:pointer;position:relative;scroll-snap-align:start;display:flex;align-items:center;justify-content:center;font-size:calc(13px*var(--fz,1));color:var(--capiz,#9fb)}
.lw-ico img{width:100%;height:100%;object-fit:cover;display:block}
.lw-ico.on{border-color:var(--brass,#e6c374);box-shadow:0 0 0 2px var(--brass,#e6c374)}
.lw-ico .lw-n{position:absolute;left:3px;bottom:2px;font-size:11px;background:#000a;color:#fff;border-radius:6px;padding:0 4px}
.lw-ico .lw-cyc{position:absolute;right:3px;top:2px;font-size:11px;background:#000a;color:#fff;border-radius:6px;padding:0 3px}
.lw-pic img{cursor:zoom-in}
.lw-view{position:fixed;inset:0;z-index:9000;background:#05080dfa;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:10px;gap:8px}
.lw-view[hidden]{display:none!important}
.lw-view .lw-big{max-width:min(96vw,900px);max-height:62vh;flex:0 1 auto;display:flex;align-items:center;justify-content:center;touch-action:pan-y}
.lw-view .lw-big img{max-width:100%;max-height:62vh;border-radius:12px;display:block}
.lw-view .lw-big .lw-blank{max-width:560px;font-size:calc(18px*var(--fz,1))}
.lw-view .lw-cap{max-width:min(96vw,900px);text-align:center;font-size:calc(17px*var(--fz,1))}
.lw-view .lw-nav{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}
.lw-view .lw-nav .btn{font-size:calc(18px*var(--fz,1));min-width:54px}
.lw-view .lw-strip{max-width:min(96vw,900px)}`;
  document.head.appendChild(st);
}
async function larawanPing() {
  if (!(location.protocol === 'file:' || /^(127\.0\.0\.1|localhost)$/.test(location.hostname))) return null;   // the phone copy has no painter
  try { const r = await fetch(LARAWAN + '/ping', { cache: 'no-store' }); return r.ok ? await r.json() : null; } catch (e) { return null; }
}
R.larawan = {
  label: 'Larawan', tl: 'memory pictures',
  render(ctx, arg) {
    const { D, esc, view } = ctx;
    const L = D.larawan || { items: [], made: 0 };
    larawanCSS();
    const loci = (D.loci || []).map((l) => l.name);
    const sel = loci.includes(arg) ? arg : (['chains', 'opposites', 'pook', 'mine'].includes(arg) ? arg : '');
    const items = L.items.filter((i) => sel === '' ? i.kind === 'station' : sel === 'chains' ? i.kind === 'chain' : sel === 'opposites' ? i.kind === 'opposite' : sel === 'pook' ? i.kind === 'pook' : sel === 'mine' ? false : i.locus === sel);
    const card = (i) => `<div class="lw-card" data-id="${esc(i.id)}">
      <div class="lw-pic">${i.pic ? `<img src="${esc(i.pic)}" alt="" loading="lazy" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'lw-blank',textContent:'Picture not found on this computer'}))">`
        : `<div class="lw-blank">${esc(i.prompt || '')}</div>`}</div>
      <div class="lw-body">
        <button class="btn lw-rev">What word lives here?</button>
        <div class="lw-ans" hidden><div class="lw-word tl-line">${esc(i.word || i.title)}</div><div class="small">${esc(i.meaning || '')}</div><div class="muted small">${esc(i.title)}</div></div>
        <div class="lw-row">${i.pic ? '' : `<button class="btn lw-live lw-make" hidden>🖼️ Make this picture</button>`}
          <button class="btn lw-live lw-again" ${i.pic ? '' : 'hidden'} hidden>🎲 Try again</button>
          ${i.pic && (i.alts || []).length ? `<button class="btn lw-alt" title="Show another painter's version">🔁 Other version (1 of ${i.alts.length + 1})</button>` : ''}
          <button class="btn lw-save" ${i.pic ? '' : 'hidden'}>💾 Save a copy</button>
          ${i.locus ? `<button class="btn" data-note="${esc(i.locus)}">${esc(i.locus)}</button>` : ''}</div>
      </div></div>`;
    // One icon per picture, made or not; a picture with other versions cycles through them
    const ico = (i) => `<button class="lw-ico" data-open="${esc(i.id)}" title="${esc(i.title)}">${i.pic ? `<img src="${esc(i.pic)}" alt="" loading="lazy"${(i.alts || []).length ? ` data-cycle="${esc(JSON.stringify([i.pic, ...i.alts]))}"` : ''} onerror="this.remove()">` : '🖼️'}<span class="lw-n">${esc(i.station || (i.kind === 'chain' ? '⛓' : i.kind === 'opposite' ? '⇄' : i.kind === 'pook' ? i.room || '' : ''))}</span>${(i.alts || []).length ? `<span class="lw-cyc">🔁${i.alts.length + 1}</span>` : ''}</button>`;
    // A locus: its seven stations, then each pook (place inside it) with its three rooms
    const byPook = (xs) => [...new Set(xs.filter((i) => i.kind === 'pook').map((i) => i.pook))].map((n) => ['📍 ' + n, xs.filter((i) => i.pook === n)]);
    const groups = sel === '' ? loci.map((n) => [n, items.filter((i) => i.locus === n)])
      : sel === 'pook' ? byPook(items)
      : loci.includes(sel) ? [[sel, items.filter((i) => i.kind !== 'pook')], ...byPook(items)] : [[sel, items]];
    const madeHere = (xs) => xs.filter((i) => i.pic).length;
    view.innerHTML = `<h1>🖼️ Larawan</h1>
      <p class="sub">Memory pictures for every station, chain, pair of opposites and pook room. Look at the picture first, say the word, then tap to check.
        <b>${L.made}</b> of ${L.items.length} made so far.</p>
      <p class="small" id="lwStatus">Looking for the painter on this computer…</p>
      <form class="lw-own" id="lwOwn" hidden><input id="lwOwnT" placeholder="Make your own picture: describe a scene for a word…"><button class="btn primary">🖼️ Paint</button>
        <select id="lwWhere" class="btn" title="Where to paint"><option value="laptop">💻 this laptop</option><option value="online">☁️ Hugging Face (free daily minutes)</option></select></form>
      <div id="lwMine"></div>
      <div class="row" style="flex-wrap:wrap;gap:6px"><a class="pill${sel === '' ? ' on' : ''}" href="#/larawan">All stations</a>
        ${loci.map((n) => `<a class="pill${sel === n ? ' on' : ''}" href="#/larawan/${encodeURIComponent(n)}">${esc(n)}</a>`).join('')}
        <a class="pill${sel === 'chains' ? ' on' : ''}" href="#/larawan/chains">Chains</a><a class="pill${sel === 'opposites' ? ' on' : ''}" href="#/larawan/opposites">Opposites</a><a class="pill${sel === 'pook' ? ' on' : ''}" href="#/larawan/pook">Pook · places inside</a></div>
      ${groups.filter(([, xs]) => xs.length).map(([n, xs]) => `${sel === '' || sel === 'pook' || loci.includes(sel) ? `<div class="lw-locus"><h2 style="margin:0">${esc(n)}</h2><span class="muted small">${madeHere(xs)} of ${xs.length} pictures</span></div>` : ''}
        <div class="lw-strip" aria-label="Every picture here: tap one to open it">${xs.map(ico).join('')}</div>
        <div class="lw-grid">${xs.map(card).join('')}</div>`).join('')}
      <div class="lw-view" id="lwView" hidden role="dialog" aria-label="Picture viewer">
        <div class="lw-big" id="lwBig"></div>
        <div class="lw-cap"><div class="muted small" id="lwCount"></div><button class="btn" id="lwRev">What word lives here?</button><div id="lwAns" hidden></div></div>
        <div class="lw-nav"><button class="btn" id="lwPrev" title="Previous picture (←)">◀</button><button class="btn" id="lwVer" title="Other version">🔁</button><button class="btn" id="lwNext" title="Next picture (→)">▶</button><button class="btn" id="lwClose" title="Close (Esc)">✕</button></div>
        <div class="lw-strip" id="lwViewStrip"></div>
      </div>`;
    const byId = Object.fromEntries(L.items.map((i) => [i.id, i]));
    const save = async (src, name) => {
      try { const b = await (await fetch(src)).blob(); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }
      catch (e) { const a = document.createElement('a'); a.href = src; a.download = name; a.target = '_blank'; a.click(); }
    };
    const show = (cardEl, file) => { const pic = cardEl.querySelector('.lw-pic'); pic.innerHTML = `<img src="${LARAWAN}/${encodeURIComponent(file)}?t=${Date.now()}" alt="">`; };
    const wh = () => '&where=' + ((view.querySelector('#lwWhere') || {}).value || 'laptop');
    const paint = async (url, btn, done) => {
      const t0 = Date.now(), label = btn.textContent; btn.disabled = true;
      const tick = setInterval(() => { btn.textContent = '🎨 Painting… ' + Math.round((Date.now() - t0) / 1000) + ' s'; }, 1000);
      try { const r = await fetch(LARAWAN + url, { method: 'POST' }); const j = await r.json(); if (!r.ok) throw new Error(j.error || r.status); done(j); btn.textContent = label; }
      catch (e) { btn.textContent = '⚠️ ' + e.message; } finally { clearInterval(tick); btn.disabled = false; }
    };
    view.querySelectorAll('.lw-rev').forEach((b) => { b.onclick = () => { b.hidden = true; b.nextElementSibling.hidden = false; }; });
    view.querySelectorAll('.lw-card').forEach((c) => {
      const i = byId[c.dataset.id], mk = c.querySelector('.lw-make'), ag = c.querySelector('.lw-again'), sv = c.querySelector('.lw-save');
      let src = i.pic;
      const got = (j) => { show(c, j.file); src = `${LARAWAN}/${encodeURIComponent(j.file)}`; if (mk) mk.remove(); ag.dataset.ok = '1'; ag.hidden = !document.body.classList.contains('lw-on'); sv.hidden = false; };
      if (mk) mk.onclick = () => paint('/make?id=' + encodeURIComponent(i.id) + wh(), mk, got);
      ag.onclick = () => paint('/make?again=1&id=' + encodeURIComponent(i.id) + wh(), ag, got);
      if (i.pic) ag.dataset.ok = '1';
      sv.onclick = () => save(src, src.split('/').pop().split('?')[0] || i.file);
      const alt = c.querySelector('.lw-alt');
      if (alt) {
        const all = [i.pic, ...i.alts]; let k = 0;
        alt.onclick = () => { k = (k + 1) % all.length; src = all[k]; c.querySelector('.lw-pic').innerHTML = `<img src="${esc(src)}" alt="">`;
          alt.textContent = `🔁 Other version (${k + 1} of ${all.length})`; };
      }
    });
    /* The viewer: one picture at a time, ◀ ▶ (or ← →, or a swipe) through every picture on this page */
    const order = groups.flatMap(([, xs]) => xs);
    const V = view.querySelector('#lwView'), big = V.querySelector('#lwBig');
    let at = 0, ver = 0;
    const vers = (i) => (i.pic ? [i.pic, ...(i.alts || [])] : []);
    V.querySelector('#lwViewStrip').innerHTML = order.map(ico).join('');
    const draw = () => {
      const i = order[at], vs = vers(i);
      big.innerHTML = vs.length ? `<img src="${esc(vs[ver % vs.length])}" alt="">` : `<div class="lw-blank">${esc(i.prompt || '')}<br><br><span class="muted">Not painted yet.</span></div>`;
      V.querySelector('#lwCount').textContent = `${at + 1} / ${order.length} · ${i.locus || ''}${vs.length > 1 ? ` · version ${ver % vs.length + 1} of ${vs.length}` : ''}`;
      V.querySelector('#lwVer').hidden = vs.length < 2;
      const ans = V.querySelector('#lwAns'); ans.hidden = true; V.querySelector('#lwRev').hidden = false;
      ans.innerHTML = `<div class="lw-word tl-line">${esc(i.word || i.title)}</div><div class="small">${esc(i.meaning || '')}</div><div class="muted small">${esc(i.title)}</div>`;
      V.querySelectorAll('#lwViewStrip .lw-ico').forEach((b, k) => { b.classList.toggle('on', k === at); if (k === at) b.scrollIntoView({ block: 'nearest', inline: 'center' }); });
    };
    const go = (k) => { at = (k + order.length) % order.length; ver = 0; draw(); };
    const open = (id) => { const k = order.findIndex((x) => x.id === id); if (k < 0) return; V.hidden = false; go(k); };
    const close = () => { V.hidden = true; };
    V.querySelector('#lwPrev').onclick = () => go(at - 1);
    V.querySelector('#lwNext').onclick = () => go(at + 1);
    V.querySelector('#lwVer').onclick = () => { ver++; draw(); };
    V.querySelector('#lwClose').onclick = close;
    V.querySelector('#lwRev').onclick = (e) => { e.target.hidden = true; V.querySelector('#lwAns').hidden = false; };
    V.onclick = (e) => { if (e.target === V) close(); };
    let x0 = null;
    big.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
    big.addEventListener('pointerup', (e) => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 40) go(at + (dx < 0 ? 1 : -1)); });
    const keys = (e) => { if (!document.body.contains(V)) { document.removeEventListener('keydown', keys); return; } if (V.hidden) return;
      if (e.key === 'ArrowRight') go(at + 1); else if (e.key === 'ArrowLeft') go(at - 1); else if (e.key === 'Escape') close(); };
    document.addEventListener('keydown', keys);
    view.querySelectorAll('[data-open]').forEach((b) => { b.onclick = () => open(b.dataset.open); });
    V.querySelectorAll('#lwViewStrip [data-open]').forEach((b, k) => { b.onclick = () => go(k); });
    view.querySelectorAll('.lw-card').forEach((c) => { const im = c.querySelector('.lw-pic'); im.onclick = (e) => { if (e.target.tagName === 'IMG') open(c.dataset.id); }; });
    // Icons with other versions turn through them slowly; stops when you leave the room
    const cyc = [...view.querySelectorAll('img[data-cycle]')];
    if (cyc.length) {
      let tick = 0;
      const t = setInterval(() => {
        if (!document.body.contains(V)) { clearInterval(t); return; }
        tick++; cyc.forEach((im) => { const all = JSON.parse(im.dataset.cycle); im.src = all[tick % all.length]; });
      }, 2500);
    }
    larawanPing().then((p) => {
      const s = view.querySelector('#lwStatus'); if (!s) return;
      if (!p && (window.TAHANAN_DATA.meta || {}).phone_version) { s.innerHTML = 'New pictures are painted on the PC and arrive here with the next phone version.'; return; }
      if (!p) { s.innerHTML = 'To make pictures from here, double-click <b>tools/larawan/larawan_live.bat</b> on your PC (it paints on this computer, about a minute each, nothing is uploaded), then open this room again.'; return; }
      document.body.classList.add('lw-on');
      s.innerHTML = `🟢 The painter is running on this computer (${esc(p.model)}). Tap <b>🖼️ Make this picture</b> on any empty card, or paint your own scene.`;
      view.querySelectorAll('.lw-make').forEach((b) => { b.hidden = false; });
      view.querySelectorAll('.lw-again').forEach((b) => { b.hidden = !b.dataset.ok; });
      const f = view.querySelector('#lwOwn'); f.hidden = false;
      const W = view.querySelector('#lwWhere');
      W.value = localStorage.getItem('diwa-larawan-where') || 'laptop';
      if (!p.online) { W.options[1].disabled = true; W.options[1].text = '☁️ Hugging Face (needs your token: hf auth login)'; W.value = 'laptop'; }
      W.onchange = () => localStorage.setItem('diwa-larawan-where', W.value);
      f.onsubmit = (e) => {
        e.preventDefault(); const t = view.querySelector('#lwOwnT').value.trim(); if (!t) return;
        const box = document.createElement('div'); box.className = 'lw-grid';
        box.innerHTML = `<div class="lw-card"><div class="lw-pic"><div class="lw-blank"></div></div><div class="lw-body"><div class="lw-word"></div><div class="lw-row"><button class="btn">🎨</button><button class="btn" hidden>💾 Save a copy</button></div></div></div>`;
        box.querySelector('.lw-blank').textContent = t; box.querySelector('.lw-word').textContent = t;
        view.querySelector('#lwMine').prepend(box);
        const [b, sv] = box.querySelectorAll('button');
        paint('/own?text=' + encodeURIComponent(t) + wh(), b, (j) => { show(box.querySelector('.lw-card'), j.file); b.remove(); sv.hidden = false; sv.onclick = () => save(`${LARAWAN}/${encodeURIComponent(j.file)}`, j.file); });
      };
    });
  },
};

window.DIWA_ROOMS = R;
window.DIWA_PUNO = { svg: punoSVG, net: punoNet, layout: punoLayout }; // also used by tools/tree/poster.js
})();
