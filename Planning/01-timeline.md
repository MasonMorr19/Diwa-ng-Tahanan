# 01 · Timeline: what was done, day by day

*Written 2026-12-09 from the merged pull requests (1–100), the commit history (405 commits on `main`), project notes and the plans in `docs/plans/`. Newest at the bottom. Times are the dates the work merged.*

The project began on **2026-12-06** with one ask: build an Obsidian second brain for Tagalog first, with Rose at the centre and *kapayapaan* (peace) as the subject, then feed it into an app. Everything below grew from that.

---

## Before the repo (2026-12-06, morning)

- **Plan first.** The thinking was presented before building, as asked: vault layout, Rose palace, app plan ([plan doc](https://claude.ai/artifact/BHUPAT8b7rheWs9EUu9pio), approved 2026-12-06).
- **Sources read:** the uploaded Tagalog cheatsheet and subject–verb PDFs, five HTML tools (tahanan-app, grammar-pegs, genii-loci-constructor, chain-visualizer, contraction-walk) and the War-Studies app (one file, `war_studies_v2.html`: 62 hanzi, 36 stratagems, a 10-station palace).
- **Vault built on the PC** at `Desktop\tahanan_vault\TAHANAN Vault`: grammar, words, sentences, exercises, 13 loci × 7 stairs = 91 stations, people (codenames), chains, side-wing bridges (war and Chinita, each ending on a peace word), templates, colour key.
- **Corrections taken in:** Rose's home station is **Pasig** (not Caloocan); the second person is **Belle** (not Ana); Pasig = hometown, Bulacan = hearth, Marilao = hospital (malasakit), Caloocan = inner light.
- **App built** (`app/`): zero-dependency `build_data.py` → browser app (palace, Leitner drill, exercises, grammar, words, Rose check) + patched classic modules + private Streamlit version.
- **Bashkir/Tatar palaces studied** (the user's earlier apps) and a rooms plan approved ([plan](https://claude.ai/artifact/FXVFa511KKZgirSUdGCkZn)): Hurno verb forge, Tinig voice, Pugad nest, Mapa, Mga Peg (Major System, Tagalog and English side by side), Baybayin, Kultura, Rehiyon, station seals.
- **Kapampangan wing** from about 210 screenshots (59 words, seasons, *Rice in 12 languages*), Phrase Bank (~75 casual/polite *po* pairs), Script fonts (Noto Tagalog, Hanunoo, Buhid, Tagbanwa), connection maps and study guides S01–S09.

## Day 1 in GitHub · 2026-12-06 (PRs 1–17)

| PR | What |
|---|---|
| 1 | The full vault, the app and the Hermes skills enter the private repo |
| 2 | Health check on every push (`tools/vault_health.py`, `health.yml`) |
| 3 | Kapampangan wing tied to 39 Tagalog cousin words |
| 4 | App tests on every push (unit + offline Playwright smoke test) |
| 5 | Pinellas Park stations from the user's memories; Two Coasts map |
| 6–10 | Grammar from the books; seals and stations for Baguio, Zambales, Boracay, then Bohol, Cabagan, Palawan, Siargao, Tacloban: **palace finished, 91/91** |
| 11 | Sentence Bank: 9,030 Tatoeba sentences sorted by grammar (86 banks) |
| 12 | Culture wing (kapwa, loob, dap-ay, sandugo…) and diplomacy wing |
| 13 | Kuwentuhan: reading companions for 39 Joi Barrios stories |
| 14 | Food wing (*Kain tayo*), neutral Pugad wording, Esri map instead of OpenStreetMap |
| 15 | README rewritten as a full guide |
| 16 | Six modules round two; province life, market, courtship from 12 vlog transcripts (facts only, cited by title) |
| 17 | Drill generator: 74 drills from the sentence bank |

## Day 2 · 2026-12-07 (PRs 18–52)

| PR | What |
|---|---|
| 18 | Bigger text with A−/A+; lanterns lit instead of streaks and due counts; phone layout; module guides |
| 19 | The best-practice rules brought into the app: Turo (teach it back) and Loob muna (inside view first) |
| 20 | Mix-ups: where word-for-word fails (open/on, close/off, one word for he and she, hanzi vs Baybayin) |
| 21 | Phone build script with a version stamp (V_1) |
| 22 | Bigger Baybayin and Tagalog; four new maps (Loanword roads, Respect ladder, Time river, Feelings compass) |
| 23 | History wing: Rizal, Katipunan, Kartilya, Malolos, Anakbayan, Bread and Roses |
| 24 | Balagtasan debates (thesis, antithesis, a peace-word synthesis), dialectics map, Bayan Ko, proverb seals, timeline, weak links first |
| 25–28 | Marxist and labour wing: Aklatan (19 sources in three rights tiers), 40 labour words, Kaisipan concepts + S10 Praxis, the labour arc 1902–today, reading lessons and debates B08–B10 |
| 29 | Every screen fits at any text size (fit test in CI) |
| 30 | **Second walk**: Laguna, Maynila (Tondo), Pampanga, Cebu, stations 92–119 |
| 31 | Pook: 34 barangays and nayon inside the loci, three rooms each |
| 32 | Bisaya wing: 76 Cebuano words with Tagalog cousins |
| 33 | Online sources in the app (learn-more links, 1,382 barangay outlines, credits note *Pinagmulan*) → **phone V_2** |
| 34–36 | Monthly carousel generator for Rose; public and private phone copies; web-checked tile lines |
| 37 | Photo vocabulary (hugot, strength, sweets, pamahiin, Visayan love lines) |
| 38 | **Third walk** "Amerika": Morro Bay, Stockton, San Francisco, Delano, Los Angeles (120–154) |
| 39 | **Fourth walk**: Saint Malo and the Hawaii sakadas (155–168) |
| 40 | Planned loci, the whole US on the map, St. Louis 1904 as a history note |
| 41, 45 | English 2 pt smaller, Tagalog keeps its size; clicks keep the scroll place |
| 42 | **Tagalog Tree** (Puno): OCM-style branches, word tags, gap report |
| 43 | +351 sentences and 7 theme banks; US loci refined (asparagus strike 1948, Pacific crossings) |
| 44 | Phone V_2.11 |
| 46 | Idioms, culture-bound expressions, anthropology words (each with 2+ sources) |
| 48–52 | Tree filled: nouns (three rounds), 46 verbs, the Net (opposites, kind of, part of, made from, found at): 37% → 68% of the 1,818-word estimate |

## Day 3 · 2026-12-08 (PRs 53–100)

| PR | What |
|---|---|
| 53 | No overlapping text anywhere (palace wheel, map labels, Pugad, tables); overlap test in CI |
| 54–59 | **Puno room**: the tree as a picture, Balete vines for the Net, seasons sky and the dates of the Filipino year, poster view and SVG in Obsidian |
| 60 | Drill bug fixed: Bisaya lines leaking in as `word]]` cards |
| 61–62 | Phone V_2.23; A−/A+ kept on the rooms row |
| 63–67 | Bugtong (riddles) with "why it works", tula from *Dakilang Asal* (1907), Bisaya body words; old spellings behind a show/hide switch |
| 68, 80 | Conversational Tagalog (Usapan): fillers, reactions, short dialogues, short spoken forms, *po at opo*, Taglish |
| 69–79 | Every room from the room-by-room review: daily cap on new cards + weekly word tracker, links between rooms, bank sentences tagged, exercise blanks marked, palace chips, Hurno forms + time quiz, Tinig levels, Aral next task, Pugad lanterns, Mapa fly-to + timeline walk, peg list and quiz, Baybayin tracing, Rehiyon reverse quiz, Kultura shelves, Balagtasan play, grammar learning path, Rose health card |
| 81–86 | **Seventh module, Gulong ng Loob** (Bruno memory wheels): Ikot, Pihit, Hagdan (Enriquez's ladder of kapwa), Tatlong Pintuan (three gates of speech), then wheel links across the app |
| 87 | Mapa: the two capitals (★ today, ☆ former and state) |
| 89 | **Fifth walk**: Juneau and Washington DC (169–182) → **26 loci, 182 stations** |
| 90 | Ear contest: Tagalog voices compared blind; the user picked **Edge Blessica** |
| 92–95 | **Larawan** memory pictures (made once on the PC, shown in the app), chunks of 5, online painter (FLUX via the user's own Hugging Face login), OCM sorter, Blessica in every room |
| 96 | Pronunciation coach: Whisper listens on the PC, the recording is deleted before the answer |
| 97–99 | 5,430 Blessica recordings and 76 pictures in GitHub and on both phone copies (V_2.47) |
| 100 | Lab runbook for the downloaded models (RoBERTa-Tagalog, Whisper, LaBSE, Qwen) and BashTat |
| 108 | **StoryMap**: the palace as a scrolling map story centred on Rose (7 chapters, 41 cards, offline maps); private artifact copy (2026-12-14) |

Also on 2026-12-08, outside the repo: RoBERTa-Tagalog and Ollama + Qwen 4B installed on the PC and tested; the next-week plan written (`/mnt/project-files/plans/next-week-2026-12-14.md`).

## Day 4 · 2026-12-09

- This **Planning** folder and a matching Notion record page.

## 2026-12-20

- **Hidden links** (`tools/hidden_links.py`): looks at the vault without Rose to find wings that never meet, notes only Rose holds and surprising pairs; links 209 sentences, sayings and cousin words to their word notes; new maps *Tulay · hidden links* and *Kambal at linlang* (false friends such as Bisaya *gubat* = war).
- **ex-51 Linlang**: false-friends exercise at Cebu (which shore? two meanings, drifted cousins, a peace line).
- **Pananampalataya**: faith words and the feast months joined to the calendar and church wing (13 faith words and 5 months had only Rose before).
- **Katawan ng wika**: map of body-part idioms; the idioms wing touched only one other wing before.
- **Cousin sentences**: 80 Wiktionary sentences in Bisaya, Kapampangan and Waray; every cousin word gets `tl-uses` links to Tagalog riddles, idioms and sentences; generators now keep hand `tulay::` lines.

---

**Running totals today** (from `python tools/vault_health.py`): 2,431 notes, 30,635 links, 182/182 stations, every note within 3 steps of Rose, 0 broken links, 1 weak note, 534 ⚠️ marks, nothing teacher-verified yet. Phone copies at **V_2.47**.

*Kapayapaan* closes the timeline, as it closes every thread.
