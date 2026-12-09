# 02 · What is built, part by part

*State on 2026-12-09, `main` after PR 100. The README has the full guide; this page is the short map of what exists and where.*

## Definitions (kept stable)

- **Locus**: a real place in the palace (26 of them). **Station**: one of the seven stairs of a locus (*To Be … To Intend*), numbered 1–182. **Seal**: what a station holds (item, statue, action, peg, sentence). **Peg**: the Major System word for a number (Rose = 40). **Pook**: a barangay or nayon inside a locus, with three rooms. **Drill**: a generated practice note or the app's Leitner deck. **Lantern**: a station whose seal sentence you have practised; it never goes out.

## 1. The vault (`TAHANAN Vault/`, the master copy)

| Wing | Folder | Size today | Notes |
|---|---|---|---|
| Rose hub and people | `people/` | Rose + codenamed rings | Rose binds everything; others only under codenames; private |
| Memory palace | `loci/` | 26 loci, 182 stations | five walks, all filled |
| Pook | `pook/` | 34 | two per Philippine locus, PSGC-coded |
| Grammar | `grammar/` | 93 | colour per word job, bank:: and drill:: lines |
| Words | `words/` | 1,086 | plus 140 regional words in `rehiyon/` (Kapampangan 59, Bisaya ~81) |
| Sentences | `sentences/` | 329 | colour-coded, locus and level |
| Sentence bank | `sentence-bank/`, `_data/tatoeba/` | 94 banks, 9,381 Tatoeba rows | CC BY 2.0 FR, tagged by grammar |
| Drills | `drills/` | 75 | `tools/make_drills.py`, fixed seed |
| Exercises | `exercises/` | 51 | folded answer keys |
| Phrases | `phrases/` | 39 sets | incl. Usapan, Casual and polite |
| Study guides | `study/` | 10 | S01–S10, canvas maps |
| Stories | `kuwento/` | 51 | 39 Joi Barrios companions (own words) + 12 own stories |
| Culture | `kultura/` | 17 | emic view first |
| Diplomacy | `diplomasya/` | 10 | + Diplomacy web map |
| History | `kasaysayan/` | 29 | Rizal to the peace talks; both readings where sides disagree |
| Labour library and ideas | `aklatan/`, `kaisipan/` | 19 sources, 9 concepts | rights tiers: quote / summarise / describe |
| Balagtasan | `balagtasan/` | 10 debates | synthesis is a peace word |
| Proverbs, idioms, expressions | `salawikain/`, `sawikain/`, `pahayag/` | 13 / 35 / 18 | 2+ sources each |
| Riddles and verse | `bugtong/`, `tula/` | 46 / 9 | old spelling in closed folds |
| Tagalog Tree | `puno/` | 34 branches, 97 twigs | 68% of a 1,818-word Fermi estimate |
| Cousins | `pinsan/` | 3 sets | Bisaya and Kapampangan |
| Memory wheel | `gulong/` | 4 notes + poster | Gulong ng Loob data |
| Maps | `connections/` | 21 | Opposites, Sound twins, Mix-ups, Dialectics, Pacific crossings… |
| Chains, bridges | `chains/`, `side-wing/` | 32 / 9 | every locus chained; war and Chinita bridges end on peace |
| Planned loci | `planned/` | 5 pins | outside the station count |
| Media | `_audio/`, `_media/larawan/` | 5,430 clips, 76 pictures | Blessica voice; pictures made once |

## 2. The browser app (`app/web/index.html` + `rooms.js`)

Rooms: **Tahanan** (palace wheel, seals, lanterns), **Pagsasanay** (Leitner drill, daily cap, weekly tracker), **Hurno** (verb forge), **Tinig** (voice, mic, coach), **Aral** (study guides), **Parirala** (phrases), **Exercises**, **Puno** (the tree), **Pugad** (nested places), **Mapa** (offline map, barangays, timeline, two capitals), **Balagtasan**, **Mga Peg**, **Baybayin** (tracing, quizzes), **Rehiyon**, **Kultura**, **Balarila / Salita**, **Rose check**, **Larawan** (pictures). All offline; progress in the browser (`diwa-progress-v1`), export/import as JSON.

## 3. The seven classic modules (`app/web/tahanan-app.html`, generated)

Genii Loci · Contraction Walk · Chain · Palace Builder · Wheels · Grammar Pegs · **Gulong ng Loob** (Ikot, Pihit, Hagdan, Tatlong Pintuan). Kept as a separate page by the user's choice.

## 4. Other ways in

- **Streamlit** (`app/streamlit_app.py`): private and local only, never hosted.
- **Phone**: two claude.ai artifacts, a public copy without person notes and a private full copy, both at V_2.47, with Blessica audio bundles and the 76 pictures.
- **Notion**: the six-database copy *Tahanan databases* inside *Diwa ng Tahanan: Start Here* (the user's note-taking space; a one-way copy of the vault built 2026-12-07, last delta at 168 stations).
- **Hermes skills** (`hermes/`): tutor, inbox, vault rules.

## 5. Tools and generators (`tools/`, all re-runnable with the same result)

| Tool | Job |
|---|---|
| `vault_health.py` | notes, links, stations, steps to Rose, weak and broken links (posted on every PR) |
| `make_drills.py`, `make_theme_banks.py`, `tatoeba_tagger.py` | drills and banks from Tatoeba |
| `tree/` (scheme, leaves, grow, net, fruit, riddles, verse, usapan, cousins, poster, ocm_sort) | the Tagalog Tree and its fruit |
| `gulong/` | memory wheel notes and data |
| `larawan/` | picture prompts, painter (laptop or online), live server |
| `monthsary/` | the monthly carousel (private details stay out of repo docs) |
| `fetch_sources.py`, `add_us_states.py` | PSGC codes, barangay outlines, US state shapes |
| `build_phone.py` | both phone copies, bumps `tools/phone/VERSION` |
| `app/tools/make_audio.py`, `voice_test.py`, `coach.py` | recordings, ear contest, pronunciation coach |

## 6. Checks (CI on every PR)

`health.yml`: vault health, app build, compile check, every generator's `--check`. `app.yml`: unit tests, offline Playwright smoke of every room, screen fit (320–768 px, two text sizes), no text on text, monthsary and Larawan tests.

## 7. On the PC (outside the repo)

`Desktop\tahanan_vault` (vault + app, synced by md5-checked packages), `Larawan\` pictures, RoBERTa-Tagalog (2.5 GB), Ollama + qwen3:4b (2.4 GB, English-side jobs only), faster-whisper for the coach, the user's Hugging Face sign-in (never handled by Claude).

Rose at the root, *kapayapaan* at the crown.
