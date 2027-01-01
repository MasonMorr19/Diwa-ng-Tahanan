# Diwa ng Tahanan · Mind of the Hearth

> *Kapayapaan* (peace) first. Rose at the centre. One Obsidian vault for the mind, one app for practice.

**Diwa ng Tahanan** is a Tagalog learning system built around peace. It has two halves:

- **TAHANAN Vault** is an Obsidian Zettelkasten (a second brain). It holds grammar, words, phrases, sentences, exercises, stories, culture, diplomacy and a 182-station memory palace (five walks: the Philippines twice, Filipino California, Saint Malo and Hawaii, then the two capitals Juneau and Washington DC). Everything is cross-linked, and every note leads back to **Rose**.
- **app/** reads the vault and turns it into practice: a browser app with sixteen rooms, the seven classic modules, and a private Streamlit version. All of it runs offline.

Diplomacy makes the most connections, but Rose binds everything.

**Build a memory level:** [BLUE ATLAS · shared level-building handbook](docs/blue-atlas-level-building.md) gives BashTat and Diwa a common method for turning a sourced word into a mental image, anchor, tether, interactive scene, spaced rehearsal and portable learning material. It includes one complete Bashkort and one Tagalog exercise proposal, the offline Design Lab and Pulse experiments, graphics/TV planning and a Claude/Qwen/Codex handoff. The handbook distinguishes tested prototypes from future integration.

---

## Contents

- [BLUE ATLAS: evolution of the agent workshop](#blue-atlas-evolution-of-the-agent-workshop)
1. [At a glance](#at-a-glance)
2. [The idea](#the-idea)
3. [Repository layout](#repository-layout)
4. [Quick start](#quick-start)
5. [The vault](#the-vault)
6. [The memory palace](#the-memory-palace)
7. [Learning material](#learning-material)
8. [Connection maps](#connection-maps)
   - [The Tagalog Tree](#the-tagalog-tree)
9. [The app](#the-app)
10. [Monthsary posts](#monthsary-posts)
11. [Hermes agent skills](#hermes-agent-skills)
12. [Health checks, tests and CI](#health-checks-tests-and-ci)
13. [How changes are made](#how-changes-are-made)
14. [Conventions for anyone editing](#conventions-for-anyone-editing)
15. [Privacy, sources and licences](#privacy-sources-and-licences)
16. [Roadmap](#roadmap)
17. [Glossary](#glossary)

---

## At a glance

| | |
|---|---|
| Notes in the vault | **2,431** Markdown notes, about **30,600** links between them |
| Memory palace | **26** loci × **7** stairs = **182** stations, all filled (first walk 1–91, second walk 92–119, third walk 120–154, fourth walk 155–168, fifth walk 169–182) |
| Grammar | **93** grammar notes, each with a colour, examples and a sentence bank |
| Words | **1,086** word notes, plus **495** regional words (Kapampangan, Bisaya, Waray) in the Rehiyon wing |
| Sentences | **329** colour-coded sentence notes and **9,381** tagged Tatoeba sentences in **94** banks (86 by grammar, 8 by theme) |
| Practice | **51** exercises with folded answer keys, **39** phrase sets, **75** drills, **10** interactive study guides |
| Reading | **39** story companions (Joi Barrios) + 12 own stories, **17** culture notes, **10** diplomacy notes, **29** history notes |
| Ties to Rose | every note is at most **3 steps** from Rose; **0** broken links |
| App | browser app (16 rooms) + seven classic modules + private Streamlit app, fully offline |

The numbers come from `python tools/vault_health.py` on 2026-12-09; the health check reports the live figures on every pull request.

---

## The idea

1. **Peace is the subject.** War and conflict words show up (the *side-wing*), but every one of those notes ends on a peace word. The diplomacy wing follows treaties, envoys and people-to-people ties from war to reconciliation.
2. **Rose is the hub.** Each palace locus has a Rose image. Each sentence, exercise, chain and person note links to her directly or through a short path. The build runs a **Rose check** that lists anything still loose.
3. **Zettelkasten first, code second.** Notes are written for Obsidian: YAML frontmatter, `key:: [[link]]` relations, callouts. The app only *reads* the vault. It never writes to it.
4. **Memory palace.** Thirteen real places (loci), each with seven stairs (*To Be … To Intend*). Every station holds a seal: an item, a statue, an action, a Major System peg and a sentence.
5. **Honest about certainty.** Nothing is teacher-verified yet. Every note carries `verified: "no"`, and uncertain Tagalog is marked ⚠️.

---

## Repository layout

```
Diwa-ng-Tahanan/
├── README.md                 this file
├── AGENTS.md                 short guide for coding agents (Codex, Claude Code): layout, checks, rules
├── .gitignore                built data, progress, zips, inbox and Obsidian workspace files stay out
├── .github/workflows/
│   ├── health.yml            vault health report + app build + compile check, posted on every PR
│   └── app.yml               unit tests + offline Playwright smoke test of every room
├── tools/
│   ├── vault_health.py       counts notes, links, stations, steps to Rose, weak and broken links
│   ├── hidden_links.py       the connection keeper: wing blind spots, surprising pairs, words only Rose holds; --apply adds safe links
│   ├── fetch_sources.py      refreshes the PSGC list and barangay outlines, cut to the palace towns
│   ├── gulong/               gulong_data.py + make_gulong.py: the memory wheel notes and _data/gulong/gulong.json
│   ├── butas/                make_butas.py: the Butas gap drill, _data/butas/butas.json from the Tatoeba bank
│   ├── saksi/                make_corpus.py: word and word-pair counts from the Tatoeba bank for the Tatlong Saksi room
│   ├── tingin/               make_tingin.py: Philippine rows of the learningarena/Anthropology set for the private Tingin room (harm list dropped)
│   ├── larawan/              make_prompts.py (vault → _data/larawan/prompts.json), generate.py + larawan.bat (all pictures, made once), serve.py + larawan_live.bat (on the spot)
│   ├── storymap/             content.py + build_storymap.py: the StoryMap page (app/web/storymap.html), make_world.py for app/web/map/world.js
│   ├── build_phone.py        builds the phone copies (private, and public with --public), bumps tools/phone/VERSION
│   └── monthsary/            makes the monthly Instagram carousel for Rose (tiles, caption, check list)
├── Share/                   for other people: Obsidian guide + starter vault, Hermes guide + starter skills, side-by-side routine (no private notes)
├── Planning/                 the project record: timeline, what is built, decisions, open items, where things live
├── docs/plans/               step-by-step build plans (lab runbook)
├── TAHANAN Vault/            the Obsidian vault (open this folder as a vault)
├── app/                      the study apps, built from the vault (details in app/README.md)
│   ├── build_data.py         vault → app/data/app_data.json + app_data.js, runs the Rose check
│   ├── tahanan_codes.py      Major System (Tagalog + English), Baybayin, syllable splitter
│   ├── streamlit_app.py      private local Streamlit version of the app
│   ├── run_browser.bat/.sh   rebuild data, open the browser app
│   ├── run_streamlit.bat/.sh open the Streamlit app (installs Streamlit the first time)
│   ├── make_audio.bat/.sh    record Filipino neural-voice audio for every word and sentence
│   ├── coach.bat             pronunciation coach: Whisper listens in Tinig, on this computer only
│   ├── voice_test.bat        ear contest: compare Tagalog voices blind (Edge, Piper, MMS)
│   ├── requirements.txt      streamlit (only needed for the Streamlit app)
│   ├── tools/                make_audio.py (Blessica, or `--voice mms`), voice_test.py, patch_classic.py
│   ├── tests/                test_app.py (unit), smoke.js (Playwright, offline), fit.js (screen fit) and overlap.js (no text on text)
│   └── web/
│       ├── index.html        the browser app (palace, drill, exercises, grammar, words, Rose check)
│       ├── rooms.js          the extra rooms (forge, voice, nest, map, pegs, Baybayin, Rehiyon …)
│       ├── storymap.html     the StoryMap: the palace as a scrolling map story, centred on Rose (generated)
│       ├── tahanan-app.html  the seven classic modules, generated from tahanan-app.original.html
│       ├── fonts/            Philippine script fonts (copied from the vault on build)
│       ├── map/ph-map.js     Natural Earth province shapes for the offline map
│       ├── map/ph-barangays.js  barangay outlines of the 20 palace towns (PSA/NAMRIA, made by fetch_sources.py)
│       └── vendor/leaflet/   local copy of Leaflet, so the map needs no CDN
└── hermes/                   skills for Hermes Agent (tutor, inbox, vault rules)
```

---

## Quick start

### Windows

1. Install **Python 3.8+** from [python.org](https://www.python.org/downloads/) and tick *Add Python to PATH*.
2. Open `TAHANAN Vault` in [Obsidian](https://obsidian.md) with *Open folder as vault*.
3. Double-click **`app/run_browser.bat`**. It rebuilds the data from the vault and opens the app.
4. Optional:
   - **`app/run_streamlit.bat`** for the Streamlit version.
   - **`app/make_audio.bat`** once, to record a real Filipino voice (needs the internet only while it records).

### macOS or Linux

```sh
sh app/run_browser.sh          # rebuild + open the browser app
sh app/run_streamlit.sh        # Streamlit version
sh app/make_audio.sh           # optional: record audio
python3 tools/vault_health.py  # health report in the terminal
```

### First notes to open

`00 Start Here` · `02 Learning Path` · `01 Cheatsheet` · `study/Study Guides` · `connections/Connections` · `Station prompts` · `people/Rose`

### Carrying it to another computer

Zip the whole `tahanan_vault` folder (vault + app + hermes), unzip it anywhere and run `app/run_browser.bat`. The vault is self-contained: fonts, audio, images and data all live inside it. See `00 Carry This Vault.md`.

To move your practice progress, use **export progress** in the browser app. That saves `progress.json`, which the Streamlit app reads too.

---

## The vault

### Folders

| Folder | Notes | `type` | What lives there |
|---|---:|---|---|
| root (`00 Start Here`, maps, indexes) | 15 | `index`, `guide` | Start Here, Learning Path, Cheatsheet, Grammar Map, Word Index, Sentence Index, Exercise Map, Locus Map, Phrase Bank, Sentence Bank, Station prompts, Color Key |
| `grammar/` | 93 | `grammar` | one rule per note (markers, focus, aspect, affixes, particles, linkers, questions …) + `Grammar sources` |
| `words/` | 468 | `word` | roots with forms tables, `## Sound` syllables, Rose sentence, relations, palace fields |
| `sentences/` | 228 | `sentence` | every word coloured by its job, English, rules, locus, level 1–3 |
| `sentence-bank/` | 94 | `sentence-bank` | Tatoeba sentences per grammar note (20 shown + cover-and-recall), and 8 theme banks (food, work, sea, travel, family, weather, remembering, peace) made by `tools/make_theme_banks.py` |
| `drills/` | 75 | `drill`, `hub` | One practice drill per grammar note from the sentence bank (fill the gap, build it, say it in Tagalog), made by `tools/make_drills.py` |
| `phrases/` | 33 | `phrases` | phrase sets by situation (greetings, love language, at the table, at the carinderia, just now and later, words of strength, hugot lines, sweets, love in the Visayas …) |
| `exercises/` | 49 | `exercise` | ex-01 … ex-48, sections A–F, answers in a folded `[!success]` callout |
| `loci/` | 17 | `locus` | the 17 palace places, each with 7 station seals |
| `pook/` | 59 | `pook` + hub | 58 sub-loci (2 per locus: a real **barangay** or a **nayon**, plus a third for a church or shrine, and 3 **language pook**: Catbalogan for Waray, Carbon Market for Bisaya, Angeles for Kapampangan), 3 rooms each, plus the hub `Mga Pook` |
| `study/` | 11 | `study-guide` | S01–S10 interactive guides + hub; canvas maps in `study/maps/`, a links PDF |
| `kasaysayan/` | 25 | `history`, `hub` | Rizal, the Katipunan and its Kartilya, the Church in the Katipunan years (Hermano Pule 1841, GomBurZa 1872, Fr. Mariano Sevilla, Aglipay 1902, with an overview after Ileto's *Pasyon and Revolution*), *Mga Martir* (Lorenzo Ruiz, Pedro Calungsod, Kolbe, Romero), the Malolos Republic, Anakbayan, Bread and Roses (*Tinapay at rosas*), the *Bayan Ko* reading lesson and the labour arc 1902 to today (first union, first Mayo Uno, Lope K. Santos, 1930, Hukbalahap, land reform, the 1968 split, the 1974 settlement, peace talks), each with a year and a locus (they feed the Mapa timeline) and ending on a peace word |
| `aklatan/` | 20 | `source`, `hub` | the library: Marxist classics, Filipino scholarship (Constantino, Ileto, Scott, Agoncillo), Tagalog workers' texts (Lagman), *Banaag at Sikat*, *Dalawang Magbubukid*, the 1963 Land Reform Code and the documents of two parties. Each note: who, when, my summary, Tagalog to take, how to read it, rights tier, peace word |
| `kaisipan/` | 10 | `concept`, `hub` | ideas in the Feynman shape: dialectics, historical materialism, class, labour power and surplus value, the commodity, praxis, consciousness and ideology, banking education, *kapwa* and class. Each note: say it simply, a Filipino example, where it breaks, where it comes from, words, your turn, peace word |
| `rasad/` | 7 | `hub`, `concept`, `tuklas` | **Rasadkhana ni Rose**, Rose's Observatory: one sky over every palace. The hub, the *Tusi couple* (two wheels make a straight line, as root + affix make a word), *Ang Malaking Debate* (the real al-Qūnawī–al-Ṭūsī letters, mind and heart) and *Ang ugat na S-L-M* (the peace root in *salamat*, *сәлам*, *selam*, with false twins), plus three *Tuklas* puzzles (-um-, the linker, the future) for the Rasadkhana room. Shows in Kultura |
| `balagtasan/` | 12 | `balagtasan`, `hub` | eleven debates in verse: thesis (*Panig 1*), antithesis (*Panig 2*) and the lakandiwa's synthesis, each tied to a locus; the hub tells the 1924 history |
| `salawikain/` | 14 | `salawikain`, `hub` | thirteen proverbs, one seal per locus, shown in the palace panel |
| `puno/` | 36 | `hub`, `sanga`, `index` | the **Tagalog Tree**: 34 branches of life (OCM culture codes) with their twigs and word leaves, the Net link key and the gap report; made by `tools/tree/grow.py` |
| `gulong/` | 4 | `gulong` | the **memory wheel** (seventh module): the hub *Gulong ng Loob*, the Rose wheel *Gulong ni Rose* (one word, sentence and picture per Baybayin letter) the ladder *Hagdan ng Kapwa* and the speech gates *Tatlong Pintuan*; made by `tools/gulong/make_gulong.py` |
| `sawikain/` | 36 | `idiom`, `hub` | 35 idioms (*butas ang bulsa*, *balat-sibuyas*, *ningas-kugon* …): the word-for-word picture, what it means from the inside, who says it to whom, an example and two or more sources each |
| `pahayag/` | 19 | `pahayag`, `hub` | 18 culture-bound expressions (*bahala na*, *utang na loob*, *pakikisama*, *tampo*, *lambing*, *gigil*, *tao po* …) where a dictionary gloss fails, plus a list of ones still waiting for a second source |
| `connections/` | 18 | `map` | Pacific crossings, Paggawa at puhunan, Dialectics, Opposites, Root families, Sound twins, Peg words, Cousin words, Landscape words, Peace thread, Diplomacy web, Hapag web, Mix-ups, Loanword roads, Respect ladder, Time river, Feelings compass |
| `kultura/` | 21 | `culture`, `hub` | kapwa, loob, the pakikipagkapwa ladder, dap-ay, bodong, sandugo, rice, calendars, hudhud, houses, food and care, the Filipino year, *pamahiin* (beliefs elders pass on), *pananampalataya* (faith in everyday words) |
| `diplomasya/` | 10 | `diplomacy` | public, people-to-people, economic and defence diplomacy, destination image, Moro diplomacy, envoys, peace with Japan |
| `kuwento/` | 50 | `story` | companions for 39 Joi Barrios stories (own summaries, words, questions), 8 short stories of my own written mostly from words you already have (M01–M10; M04–M10 walk through Filipino America), and the Kuwentuhan hub |
| `chains/` | 14 | `chain` | links between loci (fixed, reversed or fluid) that feed the Chain module |
| `side-wing/` | 9 | `bridge` | war and Chinita bridges, each ending on a peace word |
| `places/` | 16 | `place` | real places behind the loci (Two Coasts map, Chocolate Hills, San Juanico Bridge, Morro Rock, Little Manila, the International Hotel, Agbayani Village, Historic Filipinotown, Lake Borgne, Hanapepe …) |
| `planned/` | 6 | `planned-locus`, `hub` | planned loci: capitals, former capitals and Indigenous places (Quezon City, Kawit, Iloilo, Corregidor, Palanan; Juneau and Washington DC became full loci on 2026-12-08), each with sourced facts and seed words; map pins now, stations later. Kept outside the station count |
| `people/` | 8 | `person` | Rose, Belle and codenamed guardians (private) |
| `rehiyon/` | 500 | `regional-word` | Kapampangan wing: 173 words (59 from posts + 114 sourced), the Limbúlan seasons, *Rice in 12 languages* (private); **Bisaya wing**: 213 Cebuano words with Tagalog cousins and the `Bisaya` hub; **Waray wing**: 109 words and the `Waray` hub |
| `baybayin/`, `pegs/` | 3 | `script`, `peg-system` | Baybayin chart and practice; the Tagalog and English Major System |
| `_data/tatoeba/` | | | `tags.tsv`: 9,381 English–Tagalog pairs with grammar tags and vault-word links (351 added 2026-12-07 from the LASER copy of the Tatoeba test set, tagged by `tools/tatoeba_tagger.py`) |
| `_data/butas/` | | | `butas.json`: the Butas gap drill (sets, rules, 1,147 gaps), made by `tools/butas/make_butas.py`; never edit by hand |
| `_data/saksi/` | | | `corpus.json`: how often each word (6,657) and each word pair (23,088) appears in the 9,379 Tatoeba sentences, the crowd witness of the Tatlong Saksi room. Made by `tools/saksi/make_corpus.py`; never edit by hand |
| `_data/tingin/` | | | `tingin.json`: 70 old-ethnography rows about the Philippines from *learningarena/Anthropology* (Apache-2.0), out of 143 Philippine rows; 73 that measure bodies or rank people were dropped and never kept. Made by `tools/tingin/make_tingin.py --src <parquet>`; **private copy only** |
| `_fonts/` | | | Noto Sans Tagalog, Hanunoo, Buhid and Tagbanwa + `tahanan-fonts.css` |
| `_media/` | | | pictures for the Rehiyon wing (private) |
| `_templates/` | 4 | | Grammar rule, Locus, Sentence, Word |
| `_drafts/` | | | drafts from Hermes; nothing here counts until it is merged |

Folders starting with `_` are ignored by the app and by the health check's note count.

### The colour key

Each word's job has a colour, and the same squares appear in sentences, grammar notes and the app (`Color Key.md`, CSS in `.obsidian/snippets/tahanan.css`):

🟫 noun · 🟦 verb · ⬛ descriptor · 🟧 linker / connector · 🟩 pronoun / question word · 🟨 marker · 🟪 affix · 🟥 particle · ⬜ rule

### Note shape

```yaml
---
type: "word"            # word, grammar, sentence, exercise, locus, phrases, chain, bridge, story …
cat: "verb"             # drives the colour
tags: [g/verb]
cssclasses: [g-verb]
verified: "no"          # "yes" only after a teacher or dictionary check
---
```

The body uses an Obsidian callout for the summary, then sections such as `## Forms`, `## Sound` (`syllables:: ku·ma·in`), `## Rose sentence` and **`## Relations`**:

```
## Relations
- pattern:: [[um-pattern]], [[in-pattern]]
- family:: [[Root families]]
- locus:: [[Bulacan]]
- person:: [[Rose]]
```

Relations use Dataview-style `key:: [[link]]` lines, so Obsidian's graph, Dataview and the app can all follow them.

### Scripts in Obsidian

The Philippine script fonts are inlined in the CSS snippet as base64, so Baybayin and its cousins also render on a phone copy of the vault. `00 Script Check.md` tests them. Kulitan isn't in Unicode yet, so it appears only as pictures.

---

## The memory palace

Seventeen loci are walked in palace order, in two walks. Each locus has seven stairs, and each stair is a station:

**I To Be · II To Live · III To Think · IV To Imagine · V To Reason · VI To Understand · VII To Intend**

| Stations | Locus | Theme |
|---|---|---|
| 1–7 | Pinellas Park | Origin |
| 8–14 | Bulacan | Hearth |
| 15–21 | Marilao | Hospital (*malasakit*) |
| 22–28 | Caloocan | Inner light |
| 29–35 | Pasig | River · hometown, **Rose's home station** |
| 36–42 | Baguio | Pines, cold |
| 43–49 | Zambales | Coves |
| 50–56 | Boracay | Fellowship |
| 57–63 | Bohol | Fellowship |
| 64–70 | Cabagan | Garden |
| 71–77 | Palawan | Found again |
| 78–84 | Siargao | Arrival |
| 85–91 | Tacloban | Return (91 loops back to station 1) |
| 92–98 | Laguna (Calamba) | Source: the lake the Pasig River flows out of; Rizal's birthplace |
| 99–105 | Maynila (Tondo) | Gathering: the river mouth, the Katipunan, the first unions |
| 106–112 | Pampanga | Kindred: the Kapampangan cousins next door |
| 113–119 | Cebu | Crossing: the Bisaya heart; 119 comes home to Pasig |
| 120–126 | Morro Bay, California | Landing: the first Filipinos on what is now US soil, 18 October 1587 |
| 127–133 | Stockton | Belonging: Little Manila, the manongs and the Delta farms |
| 134–140 | San Francisco | Shelter: Manilatown and the International Hotel (1977) |
| 141–147 | Delano | Solidarity: the 1965 grape strike and Agbayani Village |
| 148–154 | Los Angeles | Remembering: Historic Filipinotown; 154 comes home to Pasig |
| 155–161 | Saint Malo, Louisiana | Haven: the Manilamen's stilt village on Lake Borgne (Hearn 1883; lost 1915) |
| 162–168 | Hawaii | Labour: the sakadas, 1906–1946; Hanapēpē 1924; 168 comes home to Pasig |
| 169–175 | Juneau | Family: Alaskeros and Lingít families, the Filipino Community Hall; Alaska's capital (☆) |
| 176–182 | Washington DC | Exile: the Commonwealth government in exile, 1942–1945; the US capital (★); 182 comes home to Pasig |

**The second walk** follows the water: lake → river mouth → the cousin language → across the sea → home to Rose in Pasig. From station 100 the peg pictures are the first walk's pegs **wearing a crown** (*korona* = one hundred): 104 is the sun of station 4, crowned. See `pegs/Major System.md`.

**The third walk, *Amerika*** (hub `loci/Amerika.md`) crosses the Pacific on the galleon road (chain *Maynila → Morro Bay*) and follows Filipino California in the order it happened: the first landing (1587) → the farm town → the city hotel → the strike → the named neighbourhood → home to Rose. Each locus has a place note, a short own story (M04–M08), an exercise (ex-42 to ex-46) and, where there is one, a history note (*Paglapag 1587*, *Welga ng Delano 1965*, *I-Hotel 1977*). Every fact is from at least two sources, named in the locus note; where sources disagree (how many police at the I-Hotel, "largest in the US" or "largest outside the Philippines"), both figures are given. The US loci get their pook as neighbourhoods (*nayon*), not barangays, since PSGC codes are Philippine only: see *Pook in the Amerika walk* below. **The fourth walk** (same hub) goes to the Gulf and the islands: Saint Malo, the Manilamen's marsh village (history *Saint Malo 1915*, place Lake Borgne, M09, ex-47), and Hawaii, the sakadas (history *Unang sakada 1906*, place Hanapepe, M10, ex-48). The founding date of Saint Malo (1763, 1765 or the 1800s) and the sakada totals (about 120,000 to 1934, or 125,917 to 1946) are disputed, so both are given. **Refined 2026-12-07:** Stockton got its history note (*Welga ng asparagus 1948*, where one source says the strike won small gains and another calls it a costly defeat), three more chains (*Delano → Hawaii*, *San Francisco → Los Angeles*, *Saint Malo → Maynila*), the map *Pacific crossings*, rows in the Diplomacy web, and stories M04–M10 each gained *Behind the story*, *Talk about it* (an inside-view question), a fourth question and a *Next in the thread* link, so the seven stories read as one path. **Planned loci** (`planned/`, hub *Planned loci*) are pins on the Mapa for places that will become loci later: capitals and former capitals of both countries and Indigenous places where they meet. Each one has sourced facts, seed words and ideas for its stations, but no stations, so the palace count stays honest. Loci that were once capitals carry a `capital:` field and a ★ on the map (Maynila, Cebu, Baguio, Tacloban, Bulacan, Pampanga). *Cariño 1909* (Ibaloi native title, Baguio) and *St. Louis 1904* (the World's Fair, with a section on what we can learn) are the Indigenous history notes. **The fifth walk, the two capitals** (2026-12-08, same hub) turned two planned pins into full loci: **Juneau** (Family, 169–175: Filipino cannery and mine workers who married into Lingít families; place *Filipino Community Hall*, M11, ex-49; the community's founding year is 1935 in one source and 1956 in two others, so both are given) and **Washington DC** (Exile, 176–182: the government in exile, Quezon's death in 1944 and the return in 1945; history *Pamahalaan sa Washington 1942*, M12, ex-50). Chains *Stockton → Juneau* (the seasonal circuit), *Juneau → Washington DC* (☆ to ★) and *Washington DC → Pasig*. New words *yelo* and *bulwagan*.

Each station is a `### I · To Be` heading with `item::`, `meaning::`, `sounds::`, `imago::` and `reviewed::` lines. Each one also carries a **seal**:

- **statue**: who stands there
- **action**: what they do
- **peg**: the Tagalog Major System word for the station number
- **sentence**: a linked sentence note

Most seals outside Pinellas Park are proposals, waiting to be replaced with the learner's own images. `Station prompts.md` gives a scene and a suggested word for each station.

### Pook: places inside places

Every locus holds two **pook** (*place*): a real **barangay** (named from the official PSA list, with its PSGC code) or a **nayon** (a village or neighbourhood that is not an official barangay, such as Monumento or Divisoria). 34 in the Philippine loci and Pinellas Park, from Kapitolyo and Malinao in Pasig to Pari-an and Mactan in Cebu.

**Pook in the Amerika walk** (2026-12-14, first batch of 8): *Lafayette Street* (the last blocks of Little Manila) and *Filipino Plaza* (built by the community in 1972) in Stockton; *Kearny Street* (Manilatown and the I-Hotel) and *SoMa Pilipinas* (the 2016 cultural district) in San Francisco; *Filipino Hall* (the 1965 strike vote and shared kitchen) and *Forty Acres* (the union's land, the 1968 fast, the 1970 contracts) in Delano; *Unidad Park* (the 1995 mural) and *Lake Street Park* (the Filipino WWII veterans' memorial, ending on *kapayapaan*) in Los Angeles. Each fact is in two sources, named in the note; where they differ (the freeway's dates, 7 or 8 September 1965), both are given. **Second batch** (same day): *Coleman Park* (the 1587 landing and the 1995 marker) and *Embarcadero* (Filipino American History Month) in Morro Bay; *Manila Village* (the shrimp-drying platform on stilts, lost to Hurricane Betsy in 1965) and *Jean Lafitte* (its marker) for Saint Malo; *Plantation Village* and the *FilCom Center* in Waipahu for Hawaii; *Manila Square* and the *A-J Mine* in Juneau; the *Shoreham Hotel* and *Massachusetts Avenue* (the old chancery, a Philippine National Historical Landmark since 2018) in Washington DC. Every US locus now has its two pook. Where only one source was found (the marker's 2026 move in Morro Bay), the note says so.

- **Three stations each**, numbered after the station they hang from: Kapitolyo hangs from Pasig's station 29, so its rooms are 29.1, 29.2, 29.3. The palace keeps its 119 numbers.
- **The stations are rooms:** the door (*pintuan*), the main room (*sala*) and the window (*bintana*). You step in, sit, and look out.
- **Each room is a full seal** (item, meaning, sounds, image, statue, action, peg, sentence), and the **seven stairs go on inside**: a locus's first pook carries stairs I–III, its second IV–VI.
- **A third pook for a church or shrine** hangs from the locus's stair VII (*To Intend*), so its rooms speak in the contemplated aspect (*magdadasal*, will pray). The second is **San Jose (Bulakan)** (rooms 14.1–14.3), the old Asuncion church where Fr. Mariano Sevilla, who wrote the Flores de Mayo prayers, is remembered; the Bulacan walk's other pook now carry church facts too: Barasoain in *San Gabriel* (PD 260, 1973) and the 2021 minor basilica in *Poblacion (Santa Maria)*, with both dates where sources differ. The third is **Intramuros** (rooms 105.1–105.3: San Agustin, UNESCO 1993; Manila Cathedral; Fort Santiago and Rizal's last walk). The chain **Pasig → Maynila** walks the Pasig River as a river of churches in 8 stops, from Pasig Cathedral (in the *Malinao* pook, a cathedral since 2003) past Guadalupe, Malacañang and Quiapo to Binondo Church (San Lorenzo Ruiz's parish, in the *Binondo* pook) and the bay. The first is **Santa Rosa I (Marilao)**, the barangay of the **National Shrine of the Divine Mercy** (rooms 21.1–21.3: *awa* mercy, *dasal* prayer, *tiwala* trust; new words *awa*, *habag*, *dambana*). Facts come from Wikipedia, GCatholic and GMA News; single-source facts carry ⚠️. A `home-church::` line in a pook's `## Rose` section stays in the private copy: `build_phone.py --public` removes it, and a test checks that.
- **Every door sentence nests the place**: *Nasa lungsod ng Pasig ang Barangay Kapitolyo.* (grammar note `place-nesting`, from Barrios's *Learning Tagalog*).
- In a note: `type: pook`, `kind`, `locus`, `parent_station`, `unit`, `psgc`, `lat`, `lon`, a `nasa::` line, `## Facts`, and rooms as `### 29.1 · Pintuan · To Be` with `room::`, `stair::`, the seal fields and `sentence:: *Tagalog* · English`.

The **Major System** (`pegs/Major System.md`) maps sounds to digits in both Tagalog and English; *Rose* = 40 in both. `connections/Peg words` gives every word note its number.

---

## Learning material

| Strand | Where | Notes |
|---|---|---|
| **Grammar** | `grammar/`, `Grammar Map` | 92 rules from markers (*ang, ng, sa, si/ni/kay*) to focus, aspect, affixes (*-um-, mag-, ma-, -in, -an, i-, maki-, makipag-, ka- -an, pagkaka-*), particles and sentence patterns. Sources in `Grammar sources`, all in our own words. |
| **Words** | `words/`, `Word Index` | Verb roots carry focus × aspect tables. Every word has syllables for the audio, a Rose sentence and a palace slot. Spanish and Chinese loanwords have their own notes. |
| **Sentences** | `sentences/`, `Sentence Index`, `Rose Practice Sentences` | Colour-coded word by word, levels 1–3, each tied to a locus and its rules. |
| **Sentence bank** | `sentence-bank/`, `Sentence Bank` | 86 grammar banks + 8 theme banks from Tatoeba. Each theme bank names the loci it feeds (work → Stockton, Delano, Hawaii; sea → Morro Bay, Saint Malo; remembering → San Francisco, Los Angeles...). New rows are tagged by `tools/tatoeba_tagger.py`, which learns its patterns from the rows already tagged (checked on 900 unseen rows: grammar tags 96% right, 87% found; word links 99% right). tatoeba.org itself is blocked from the build machines, so the newest rows come from the Tatoeba test set kept in Facebook Research's LASER repository. |
| **Drills** | `drills/`, `Drills` | 74 drills, ~1,400 items. `py tools\make_drills.py` rewrites them (`--seed N` for a fresh set); `py tools\make_drills.py --quiz ang` runs a quick quiz in the terminal. |
| **Phrase sets** | `phrases/`, `Phrase Bank` | Casual vs polite (*po*) pairs in 16 situations, plus 32 sets with *Say it in beats*. The December photo batch added **Just now and later** (*kakauwi ko lang*, *kanina pa ako rito*, *sa susunod na lang*), **Words of strength** (*Huwag kang mag-alala. Kasama mo ako.*), **Hugot lines** (nine lines pulled from the heart, each a grammar lesson), **Sweets and kilig lines** (halo-halo, taho, leche flan, ube halaya, bibingka and four food puns) and **Love in the Visayas** (Cebuano and Hiligaynon next to Tagalog). Practice: `ex-41`. |
| **Exercises** | `exercises/`, `Exercise Map` | 49 exercises, each tied to a locus and a list of rules. |
| **Study guides** | `study/` | S01–S10 (S10 *Praxis*: reflect, act, reflect again): goals, minutes, tick-off tasks, *Check yourself* fold-outs, beats and an Obsidian canvas map. |
| **Culture** | `kultura/` | Kapwa and loob, peace pacts, rice, calendars, houses, *Kain tayo* (food and care), province life, the market and sari-sari store, courtship and feasts, and *Mga pamahiin* (tikbalang weddings, no whistling at night, salt and itchy palms: inside view first, two sources each). *Pananampalataya* puts the faith words (*Diyos, Hesus, Bibliya, kapilya, kandila, Muslim, templo*) into daily speech and the feast months, gives the 2020 census picture of many faiths, and ends on the Bangsamoro peace (2014 agreement, 2019 vote). The month words in *Mga petsa* now link to their word notes. Vlog references are listed by title in `Vlog sources`. |
| **Diplomacy** | `diplomasya/`, `connections/Diplomacy web` | Every locus has a diplomacy thread, from war to treaty. |
| **Stories** | `kuwento/`, `Kuwentuhan` | Companion notes for 39 stories, beginner to advanced: own summary, key words, grammar and questions. No book text. Plus M01 *Miss na kita*, M02 *Tubig para sa lahat* and M03 *Ngayon*: beginner stories built from vault words (*ngayon, tubig, ikaw, miss*), each showing what share of its words you already know. |
| **Balagtasan** | `balagtasan/`, `connections/Dialectics` | Debates in verse: *Ilog o Dagat, Umaga o Gabi, Salita o Gawa, Sarili o Kapwa, Tinapay o Rosas, Galit o Patawad, Kahapon o Bukas*, and from the labour wing *Sahod o Dangal, Lupa o Puhunan, Reporma o Rebolusyon* (synthesis: peace with justice), and from Rose's Observatory *Isip o Puso* (Ṭūsī and Qūnawī; synthesis: *karunungan*). Write your own synthesis before the lakandiwa speaks. The hub explains thesis → antithesis → synthesis (Hegel, Marx) honestly. |
| **Rasadkhana** | `rasad/` (`tuklas` notes) | Rose's Observatory: *derive the rule yourself*. See five forms, write the rule in your own words, test it on two new roots, then open the grammarian's rule and the counterexample and mend yours. A star lights for each puzzle once you have a rule and a mended rule. Three puzzles so far: *-um-*, the linker *na/-ng*, the future (*kakain*). Add more by copying a `Tuklas` note. |
| **Butas** | `_data/butas/butas.json` (made by `tools/butas/make_butas.py`) | The gap drill: 1,147 real Tatoeba sentences with one small word hidden, and the English shown so there is one meaning. You pick from the words learners really confuse: *ang · ng · sa* before a noun, *si · ni · kay* before a name, *ng · nang*, and the three aspect forms when a time word (*kahapon, araw-araw, bukas*) settles it. A wrong answer shows the rule and links the grammar note. Spaced in boxes (0, 1, 2, 4, 8, 16 days) with the same new-cards-a-day cap as the drill. **Two answers fit?** saves the sentence for checking. No AI model yet: the RoBERTa ranking from the lab runbook can reorder the choices later on the PC. |
| **Tatlong Saksi** | `_data/saksi/corpus.json` + the vault's words and verb forms | *Three witnesses* for a sentence you made, or one an AI drafted, before it goes into the vault. All offline. **1 The rules:** a marker twice, *si/ni/kay* before something that is not a name, *ang/ng* before a name, *ng* before a verb (maybe *nang*), and a verb form that clashes with a time word (*kakain … kahapon* is red; the progressive and the *-um-* infinitive only get amber, because *Umaalis ako bukas* and *Gusto kong bumalik ka bukas* are right). **2 The crowd:** which word pairs were heard in Tatoeba, and words nobody knows. **3 The meaning:** do the vault glosses of your words show up in your English? Green, amber or red for each; a sentence still stays ⚠️ until a speaker says yes. **Ask a speaker first** lists the 30 vault sentences (not from Tatoeba, not checked) the witnesses are least sure of; **Save for a speaker** keeps your own. Checked against the 1,166 Tatoeba sentences: 0 reds, 23 ambers. RoBERTa and LaBSE can join later as a fourth and fifth witness on the PC. |
| **Pintuan ng Kapayapaan** | `rasad/Pintuan ng Kapayapaan.md` (type `gate`; its table is the master) | *The Peace Gate*, where this palace meets BashTat's three Minds: *kapayapaan* · Tatar *тынычлык* · Bashkir *тыныслыҡ* · Turkish *barış*, each with its root, ending, a sourced example and two or more sources. Three are "calm + an ending" (*payapa*, *тыныч*, *тыныс*); *barış* is the counterexample. A small quiz opens each door. In both phone copies; BashTat has the same gate with recorded voices. |
| **Tingin ng Dayuhan** (private) | `_data/tingin/tingin.json` + hub `tingin/Tingin ng Dayuhan.md` | *The outsider's gaze*: an old sentence about Filipinos, always shown as a quote with its dataset row, never as a fact. You choose **emic or etic**, write **what Rose would say** back (saved in your progress), then see its OCM branch and the kapwa and loob notes. The public phone build drops the rows, the hub and its index entry and asserts that none is left, and the room hides itself there. |
| **Proverbs** | `salawikain/` | One *salawikain* per locus as its seal, e.g. Marilao: *Ang sakit ng kalingkingan, damdam ng buong katawan*. |
| **History** | `kasaysayan/`, `Kasaysayan` | Rizal (born in Calamba, Laguna), the Katipunan (founded in Tondo, Maynila; monument in Caloocan), the Malolos Republic (Bulacan), Anakbayan (*makibaka* and the *maki-* prefix) and Bread and Roses, the rose that Rose binds. **Bayan Ko** (1929 words, public domain; the music is not included) is a line-by-line reading lesson. Two more reading lessons in old spelling (*ng̃, mg̃a*): **Dalawang Magbubukid** (1913, two farmers argue about land) and **Dilim at Kaliwanagan** (*Banaag at Sikat* ch. XXX, 1906, two friends argue about wealth and how history moves). **The labour arc** runs from the 1902 printers' union and the first *Mayo Uno* (1903) through Lope K. Santos (born in Pasig, father of Filipino grammar), the 1930 party in Tondo, the Hukbalahap (Pampanga), three land reform laws, the 1968 split and the 1974 settlement to the peace talks since 1986. The second walk adds the **Laguna Copperplate Inscription** (900 CE, the oldest Philippine writing: a debt forgiven before witnesses) and **Mactan 1521**. **The Church in the Katipunan years** (*Ang Simbahan at ang Katipunan*, 2026-12-20): a brotherhood of prayer crushed in 1841 (Hermano Pule), three priests executed in 1872 (GomBurZa, to whom Rizal dedicated *El Filibusterismo*), a Bulacan priest exiled who wrote the Flores de Mayo songs (Fr. Mariano Sevilla), and the revolution's chaplain who became the first bishop of a Filipino church (Aglipay, 1902). Following Ileto, the overview shows the Katipunan speaking in the words of the *pasyon*; KKK here is always the Katipunan. **Mga Martir** (*martir* is from the Greek for *witness*) remembers four Catholics who gave their lives without striking back: San Lorenzo Ruiz (Binondo → Nagasaki, 1637), San Pedro Calungsod (Guam, 1672), St Maximilian Kolbe (Auschwitz, 1941, whose cell is copied in the shrine's Little Poland museum) and St Óscar Romero (San Salvador, 1980), each from two sources, with a note on what such stories can miss. Where sides disagree, both readings are given and party texts are only described. Shows in Kultura and on the Mapa timeline. |
| **Library** | `aklatan/`, `Aklatan` | 19 sources in three rights tiers: *quote* (public domain), *summary* (own words only) and *describe* (party documents, attributed, never reprinted, always beside the rival party's account). |
| **Ideas** | `kaisipan/`, `Kaisipan` | Nine concept notes from the library, each explained simply, with a Filipino example and an honest *where it breaks* section (critics included). Study guide S10 *Praxis* walks the reflect → act → reflect loop. Shows in Kultura. |
| **Labour words** | `connections/Paggawa at puhunan`, 40 words tagged `labour` | Work, money, land, class, struggle and change, with root families (*gawa → paggawa → manggagawa*) and new mix-ups (*uri* kind/class, *tubo* profit/pipe/sugarcane, *masa* masses/dough, *kasama* companion/comrade/tenant). They join the word drill. |
| **Mix-ups** | `connections/Mix-ups`, phrase set `On and off, open and close`, words tagged `mixup` | Literal-translation traps and words English needs a sentence for (*kilig, sayang, pasalubong*). Shows in Parirala and Kultura. |
| **Food** | `connections/Hapag web`, `At the table`, `At the carinderia`, ex-34 | Meals, dishes, pantry, cooking verbs, taste and table manners. |
| **Regional** | `rehiyon/kapampangan/`, `Kapampangan`, `Limbúlan`, `rehiyon/bisaya/`, `Bisaya` | Kapampangan words with Tagalog cousins (`connections/Cousin words`). **Bisaya** (Cebuano): 81 everyday words in 11 themes (greetings, people, food, nature, numbers, questions, heart and peace, and feelings such as *gikapoy* tired and *bagag nawong* thick-faced), first phrases, and `connections/Bisaya cousins` with three patterns to listen for: the kept *l* (*bulan*/*buwan*, *dalan*/*daan*, *uli*/*uwi*), false friends (*bukid* = mountain, *langgam* = bird) and words that are simply the same. *Kalinaw* is Bisaya for peace. Practice: `ex-40 Bisaya bridge`. Lives at the Cebu locus. **More words**: 72 Bisaya and 84 Kapampangan everyday words, each found in both the Austronesian Basic Vocabulary Database and Wiktionary (`connections/More Bisaya words`, `connections/More Kapampangan words`). **Waray** (`rehiyon/waray/`, `Waray`, `connections/Waray cousins`): 101 words of Samar and Leyte, every one in two or more sources (two ABVD word lists, the Austronesian Comparative Dictionary, Wiktionary, Wikipedia, Wikibooks, a Swarthmore grammar wiki), with four patterns to hear (Tagalog *l* → Waray *r*: *ulan*/*uran*; *s* → *h*: *siya*/*hiya*; the kept *l*: *araw*/*adlaw*; false friends: Waray *aso* is smoke). Lives at the Tacloban locus. Words seen in one source wait on the hub. |
| **Scripts** | `baybayin/` | Baybayin chart and practice; the app converts any text. |

---

## Connection maps

`connections/Connections.md` is the hub. Each map is a different reason for two notes to belong together, and every member note links back.

| Map | The link it makes |
|---|---|
| Opposites | two words pulled apart |
| Paggawa at puhunan | labour and capital: words by theme and root family |
| Dialectics | two opposites and the third word that holds both |
| Root families | one root, many words |
| Sound twins | one beat, stress or letter apart |
| Peg words | a word is a number (Major System) |
| Cousin words | Kapampangan ↔ Tagalog |
| Waray cousins | Waray ↔ Tagalog, by theme |
| More Bisaya words / More Kapampangan words | sourced everyday words ↔ Tagalog |
| Landscape words | words ↔ palace places |
| Peace thread | conflict word → peace word |
| Diplomacy web | every locus ↔ a diplomacy thread |
| Hapag web | every food word laid out as one table |
| Mix-ups | where word-for-word fails: *open* the light = turn it on, *kill* it = turn it off, one word for he and she, and sound signs (Baybayin) vs meaning signs (Chinese 戰爭 / 和平) |
| Loanword roads | words that travelled in: Sanskrit (*guro*), Arabic (*salamat*), Hokkien Chinese (*kuya, ate, lumpia, pansit*), Spanish, English |
| Respect ladder | *ka* → *kuya/ate* → *po/kayo* → *mano po* |
| Time river | *kahapon → kanina → ngayon → mamaya → bukas*, with verb aspect |
| Feelings compass | *loob* feelings: toward others, inside, rising, falling |
| Pacific crossings | the roads under the US loci: galleon, sakada, seasonal circuit (Alaska canneries ↔ California farms), organisers (Seattle → Stockton → Delano), memory (I-Hotel → Historic Filipinotown) |
| Two Coasts (`places/`) | Pinellas Park ↔ Ontario |
| Katawan ng wika | the body in sayings: 26 idioms and proverbs hung on 14 body words (*ulo, dila, mukha, palad, loob*…), ending on the little-finger proverb (kapwa) |
| Tulay · hidden links | the bridges not built yet (made by `tools/hidden_links.py`) |
| Kambal at linlang | same spelling in a cousin language and Tagalog: true twin, drifted cousin or false friend (Bisaya *gubat* = war, Tagalog *gubat* = forest); practise with exercise ex-51 *Linlang* |

### Hidden links: keeping and finding connections

Rose links to almost every note, so "everything is within 3 steps of Rose" is always true and hides how the wings meet each other. `tools/hidden_links.py` takes Rose and the index notes out for a moment and looks at what is left:

- **Wing blind spots.** How many direct links join each pair of folders. On 2026-12-20, 300 of 435 wing pairs had none (for example `rehiyon` ↔ `sentences`, `kuwento` ↔ `rehiyon`), and the idioms, poems and proverbs touched only one or two other wings.
- **Notes only Rose holds.** Without Rose the vault falls into 245 pieces; 235 notes (mostly words such as the months and *Diyos*) hang on Rose alone.
- **Surprising pairs.** Two notes in different wings that share rare words but sit 3 or more steps apart.

`--apply` adds only two kinds of line, rebuilt from scratch each run (running it twice changes nothing):

- `- words-inside:: [[w]]` in sentences, idioms, proverbs, riddles, poems, stories, debates and phrases, for content words written in *italics* that have their own word note. Words whose note holds only one of two common meanings (*tayo*, *puno*, *daan*, *talon*, *gabi*, *bago*) are skipped: these were the counterexamples on the first run.
- `- same-form:: [[w]]` in a Bisaya, Waray or Kapampangan word spelled exactly like a Tagalog word, sorted by hand into true twin, cousin or false friend in `connections/Kambal at linlang.md`.

- `- tl-uses:: [[note]]` in a Bisaya, Waray or Kapampangan word: up to three Tagalog riddles, idioms, sayings or sentences that use its Tagalog bridge word (riddles first). This is the bridge from the cousin languages to the Tagalog text wings, which never met before.

Hand-made bridges use `- tulay:: [[other note]] · why`. Every generator (`tools/tree/*`, `tools/rehiyon/*`, `tools/gulong/*`) passes the note on disk through `tools/auto_lines.py` before it rebuilds a note, so the auto lines **and your tulay lines** survive a rebuild. `--check` fails CI if a bridge link breaks or the auto lines are out of date.

**Cousin sentences.** `tools/rehiyon/make_island_sentences.py` writes *Bisaya sentences*, *Kapampangan sentences* and *Waray sentences* in `rehiyon/`: the example sentences Wiktionary gives for the cousin words already in the vault (56 Bisaya, 23 Kapampangan, 1 Waray), each with its English, the word note and the Tagalog bridge word. The data is kept in `tools/rehiyon/wiktionary_examples.json` so it rebuilds offline; `--fetch` refreshes it from kaikki.org. Waray is thin on Wiktionary: that gap is written in the note, not filled with guesses. First hand bridge: Kapampangan *Tau pu?* ↔ Tagalog *Tao po?* (at the gate).

```sh
python3 tools/hidden_links.py                   # report
python3 tools/hidden_links.py --apply --write   # add safe links, rebuild the two map notes
python3 tools/hidden_links.py --check           # what CI runs
```


### The Tagalog Tree

`puno/Tagalog Tree.md` files every word by the part of life it belongs to, the way the old Bashkir palace did with two tools:

- **OCM codes** (the Outline of Cultural Materials from the Human Relations Area Files) say *which part of life*. The tree has **34 branches** (*sanga*), such as 05 Food and drink or 14 Transport and travel, each tagged with the OCM codes it borrows from, and **97 twigs** (*sangay*), such as 14.1 Vehicles.
- **BashkortNet** said *how words touch*. The tree's **Net** uses relation lines: `sanga::`, `kasingkahulugan::` (synonym), `kasalungat::` (opposite), `uri-ng::` (kind of), `bahagi-ng::` (part of), `gawa-sa::` (made from), `nasa::` (found at), `ugat::` (same root), `hiram-sa::` (loanword), `kultura::` and `alamat::`. They are plain Obsidian links, so they show in the graph.

Rose is the roots (each branch opens with a Rose sentence), grammar is the trunk, words are leaves, and sentences, idioms and proverbs are fruit. A word on two branches is a **bridge leaf**.

**Machine helper (OCM sorter):** `py tools/tree/ocm_sort.py` on the PC reads every word and sentence with the free LaBSE meaning model (109 languages, Tagalog included; about 1.8 GB, downloaded once, runs on the processor) and writes `puno/Mungkahi ng makina.md`: sentences sorted by twig, words that may sit on the wrong twig (**second look**), words and sentences that fit **no twig well** (candidates for new OCM twigs, the HRAF expansion), and **near twins** (sentences that say almost the same thing). It only suggests. The hand-sorted tree in `leaves.py` stays the master, and every suggestion is a machine guess for a person to check.

`puno/Gap report.md` compares each twig with a target word count and counts the Tatoeba sentences that touch it, so you can see where vocabulary is thin. Change `tools/tree/leaves.py` (which word hangs where) or `tools/tree/scheme.py` (branches, twigs, targets), then run:

New nouns come from `tools/tree/nouns_data.py` (candidates per twig). `make_leaves.py` makes a word note only when a sentence pair in the vault's Tatoeba bank uses the word with that meaning, and quotes up to two short pairs as examples. Pairs on heavy topics are skipped, because the app is gentle and often shared. Candidates without that evidence wait in `puno/Naghihintay.md`. A second round (`MORE` in the same file) fills the twigs that were still thin, such as vehicles, colours, the market, prayer and parts of the day. A third round (`THIRD`) covers the twigs still thin after that: pronouns in their ang, ng and sa forms (*ako, ko, akin*), linkers and particles (*ngunit, kapag, daw, yata, po, opo*), months, numbers, qualities of things, feelings, faith, music and sport. A candidate with a fourth field (`"descriptor"`, `"pronoun"`, `"linker"` or `"particle"`) is written with that word class instead of noun, and `EXCLUDE` in `make_leaves.py` drops single example sentences by id.

Verbs come from `tools/tree/verbs_data.py` (root, actor class *um*, *mag* or *ma*, twig). `make_verbs.py` builds the three actor-focus forms by rule (*umupo, umuupo, uupo*; *nagtanong, nagtatanong, magtatanong*) and keeps a verb only if at least one built form appears in a Tatoeba pair with the right meaning. Forms seen in Tatoeba are shown in bold. Object-focus forms are left out on purpose, because their endings (*-in* or *-hin*, dropped vowels) can't be built safely by rule. A root that is both a noun and a verb (*sagot*, *tanong*) gets one note with both.

The **Net** lines themselves come from `tools/tree/net_data.py`: opposites and same-meaning pairs (written on both words), *kind of* (aso → hayop, kotse → sasakyan), *part of* (mata → mukha → katawan; purok → barangay → bayan → lalawigan → bansa), *made from* (kubo → kawayan, bigas → palay) and *found at* (isda → dagat, kapre → puno). Where a word has two senses the line says which one, for example `kasalungat:: [[mura]] (price: dear vs cheap)` on *mahal*. Pairs already on a hand-made `opposite::` line are left to the Opposites map. `net.py` owns only those six keys; the other generators write the same lines, so reruns change nothing.

Idioms, culture-bound expressions and anthropology words live as data in `tools/tree/idioms_data.py` and `tools/tree/anthro_data.py` (every entry lists its sources). `make_fruit.py` writes them into `sawikain/`, `pahayag/` and `words/`; it only overwrites notes it made itself (`made-by: tree`) and stops on a name clash.

**Bugtong (riddles)** live in `tools/tree/riddles_data.py`. A riddle becomes a note in `bugtong/` only when two independent sources give the same picture and answer; each note has the riddle, its answer in a fold, a Baybayin line, the old form, sources and a Rose line. Riddles found in one source stay in the table on `bugtong/Mga Bugtong.md`, printed exactly as the source has them. The main old source is Frederick Starr, *A Little Book of Filipino Riddles* (1909, public domain, Project Gutenberg #14358), with riddles in Tagalog, Pampangan and Bisayan (his Bisayan looks like Hiligaynon). In the Puno room riddles hang as ❓ fruit showing the riddle, not the answer.

Every riddle note has a **Why it works** section that explains the picture when it is not literal (the 'seven holes' of a face, the 'sea' inside a coconut). Second sources for the 1909 riddles come from present-day lists (FilipiKnow, Noypi, Philnews, Kapitbisig, Pinoy Edition), a 1956-1966 school notebook (Corpuz), a 1953 Batangas town history and a 2012 school blog. When a Kapampangan or Bisayan riddle in Starr has the same picture as a Tagalog one, it sits in that Tagalog note under *The same picture in another language*. Riddles still waiting for a second source get a *What they mean* table on the hub.

**Tula (short verse)** live in `tools/tree/verse_data.py`, written by `make_verse.py` into `tula/`. They come from public-domain Tagalog books on Project Gutenberg; the first is Aurelio Tolentino's *Dakilang Asal* (1907), a rhymed handbook of manners. Each note keeps the lines exactly as printed (old spelling such as *n~g*) next to my modern spelling and English, marked ⚠️, with any doubtful reading named. They hang on the tree as 📜 fruit.

**Usapan (conversational Tagalog)** lives in `tools/tree/usapan_data.py`, written by `make_usapan.py` as six phrase sets in `phrases/`, so they also show in the Parirala room: *Usapan - Fillers* (*ano, kuwan, kasi, parang, basta, di ba, alam mo, pala, eh, naku, ayun*, each with what it does, who says it to whom and two sources), *Usapan - Quick reactions* (*Talaga?*, *Hindi nga?*, *Sabi ko na nga ba.*) and *Usapan - Short dialogues* (four tiny conversations), *Usapan - Short spoken forms* (*'to, 'yan, 'yung, 'wag, 'di, ba't, ayoko, nung, meron* next to their book forms), *Usapan - Po at opo* (the same line said to a friend and to an elder, the rules, and where the sources disagree about *ho*) and *Usapan - Taglish* (*nag-enjoy, mag-shopping, magteteyk-awt* and the doubled-syllable rule). The De Vos *Learning Tagalog* course is one of the sources, summarised in my own words; no book text is copied. Every example line is a Tatoeba sentence checked against the vault bank, or quoted from a named source. They hang on the tree as 💬 fruit.

**Old spelling is hidden by default.** Old printed forms (Starr 1909, Tolentino 1907, Santiago Vela 1905) sit in a closed `> [!old]- Old spelling` fold in every note, so Obsidian shows them only when you click. In the app, a note with such a fold gets a 📜 *Old spelling: hidden · show* switch at the top; it opens or closes every old-spelling fold and is remembered (`diwa-old-spelling`).

**Pinsan (Bisaya cousin words)** live in `tools/tree/cousins_data.py`, written by `make_cousins.py` into `pinsan/`. Each set is a table: English, today's Cebuano (Bisaya) with stress marks, Badlit (the same Baybayin letters) and the Tagalog leaf; the spelling printed in Gregorio de Santiago Vela's 1905 phrasebook *Mga Paquigpulong sa Iningles ug Binisaya* (public domain, Project Gutenberg #41540) is in the old-spelling fold. Every word has two sources: the 1905 book and Wiktionary's Cebuano entry. False friends are flagged (Bisaya *baba* is the mouth, Tagalog *baba* is down). Sets so far: the body (*Ang lawas*) and the house and table (*Ang balay*, where over half the words are Spanish loans both languages share). A first **Kapampangan** set (*Pinsan - Kapampangan na katawan*, nine body words) uses the Austronesian Basic Vocabulary Database list by Eduardo John A. Balatbat and Wiktionary; it has no script column, because Kapampangan's own old script is Kulitan, not Baybayin. Sets hang on the tree as 🤝 fruit.

```
python3 tools/tree/make_fruit.py    # write idioms, expressions and anthropology words
python3 tools/tree/make_riddles.py  # write bugtong/ (riddles with two sources) and the Mga Bugtong hub
python3 tools/tree/make_verse.py    # write tula/ (short verse from public-domain Tagalog books) and a hub per book
python3 tools/tree/make_cousins.py  # write pinsan/ (Bisaya cousin words beside their Tagalog leaves)
python3 tools/rehiyon/make_rehiyon.py  # write the Waray wing and the sourced Bisaya/Kapampangan words (data in tools/rehiyon/*_data.py)
python3 tools/tree/make_usapan.py   # write the Usapan phrase sets (fillers, reactions, dialogues, short forms, po/opo, Taglish)
python3 tools/tree/make_leaves.py   # write nouns that have Tatoeba evidence
python3 tools/tree/make_verbs.py    # write verbs whose built forms appear in Tatoeba
python3 tools/tree/grow.py          # rewrite puno/, _data/puno/tree.json (the app's Puno room) and the sanga:: lines
node tools/tree/poster.js           # after app/build_data.py: draw puno/Puno.svg for Obsidian with the app's own tree code (--check in app.yml)
python3 tools/tree/net.py           # write the Net lines (opposites, kind of, part of...)
python3 tools/tree/grow.py --check  # exit 1 if the vault is out of date
python3 tools/tree/report.py        # print the gap table
```

---

## The app

Everything is described in detail in **[`app/README.md`](app/README.md)**. In short:

### Browser app (`app/web/index.html`)

| Room | What it does |
|---|---|
| **Tahanan** | Rose at the centre with the 26 loci. Each station shows its number, and a station that holds a pook shows a ⌂ button; under the stations, **Mga pook** opens each barangay or nayon with its three rooms. Walk any locus's seven stations, see each seal, or auto-walk the whole palace. Each locus shows its **salawikain** (proverb seal). The counters show sentences, exercises, stations filled and **lanterns lit**: a station's lantern lights once you have practised its seal sentence, and it never goes out. On a wide screen the wheel stays in view while you read the stations; on a phone the loci are also a list of buttons under it. The *lanterns lit* tile opens the next seven dark seal sentences, starting at Pasig: practise one and its lantern lights. |
| **Pagsasanay** | Sentence drill with five Leitner boxes. Three modes: Tagalog → English, English → Tagalog, and build the sentence. Filter by rule, locus, Rose or peace. **Weak links first** puts the cards whose notes sit furthest from Rose at the front. **A day's practice** is every review that is due plus a few new cards (10 by default; *New cards a day* sets 5 to 30 or no limit). New cards come Rose first, then the easier and shorter lines. *Lingguhan · your weeks* under the drill shows how many new Tagalog words you met each week for the last 12 weeks, and how many you know well (box 3 or higher). Days start at your own midnight. A *level* filter (1 short, 2, 3 long) works on every sentence: bank sentences get a level from their length and, where their words fit, a locus (shown with ·?). One-word lines sit in the *Words* deck, not with sentences. The *The wheel* deck holds the Gulong ng Loob lines (Rose wheel, kapwa ladder, speech-gate better lines). After *Show*, a line names the rule behind the card with a link to it. |
| **Hurno** | Verb forge: every root as a focus × aspect grid with Baybayin; *Quiz me* hides forms. *Drill all sentences with* a root practises every sentence that uses one of its forms. *More forms* adds the recent past (ka- + first syllable), the plain form and a command for simple -um-, mag- and ma- roots (⚠ worked out, not yet checked by a speaker). *Time-word quiz* gives kahapon, ngayon or bukas and asks for the matching form. |
| **Tinig** | Listen and speak: a recorded neural voice or the browser voice, microphone scoring, shadowing and syllable-by-syllable playback. Short lines come first (or pick a level), and after you speak each word of the sentence shows what the microphone heard under it: ✓, the word it heard instead, or — if it heard nothing. |
| **Aral** | The study guides with canvas maps, saved tasks and fold-out questions. *Next task* jumps to the first box you have not ticked. *Practise it* at the end offers the guide's exercises, a drill for each rule it teaches, and the next unfinished guide. |
| **Parirala** | Every phrase set with audio, beats and an English-first quiz. Opens one set at a time (the last one you used); *Every phrase* lists them all under set headings. *Casual and polite* comes from the vault's Phrase Bank: everyday phrases by situation, with the polite *po* version in its own column. |
| **Exercises** | Fill-the-blank items are boxes the app marks right or wrong against the answer key; other parts take written answers (saved). Open the answer key, tick *done*. The room opens on the first exercise you have not finished; filter the list by locus or rule; *Mark as done* offers the next one. Baybayin practice is numbered B. |
| **Puno** | The Tagalog Tree as one picture, drawn offline from `TAHANAN Vault/_data/puno/tree.json` (written by `tools/tree/grow.py`). A Narra crown of 34 branches: everyday life low and wide, ideas, faith, history and peace at the top, *kapayapaan* over the crown. Grammar is the trunk (tap it for Balarila), and the roots go down to Rose's loci (tap one to open it in the palace). Leaves are words in the vault, brown dots are bare stalks still to fill, orange fruit are idioms and expressions, a parol hangs on a full branch, and grey seeds are waiting words. Tap a branch (or pick it from the list) for its Rose line, twigs, words, fruit and seeds; zoom with + / − and drag to pan. **Balete vines** are the Net (`tools/tree/net.py`): coloured lines between branches for *kasalungat* (opposite, dashed), *kasingkahulugan*, *uri-ng*, *bahagi-ng*, *gawa-sa* and *nasa*. A chosen branch lights its vines and lists every link of its words; hover or tap a row to light that vine; the **Balete** button hides them. **Sky:** the background follows the season of the Philippine year (*Amihan*, *Tag-init*, *Habagat*, *Tag-ulan, pa-amihan*; a PAGASA general guide, regions differ), small parols hang in the crown in the ber months, and a line names the next date from *Mga petsa*. The season buttons preview the other skies. **Poster** (`#/puno/poster`) shows the whole tree with a key of all 34 branches, ready to print or save as PDF. No progress tracking here. |
| **Pugad** | From the wide world to the hearth: places nested inside places, down to the loci and their pook. Each circle shows how many lanterns are lit inside it (🏮 lit/all). |
| **Mapa** | Interactive offline map of the Philippines (plus all 50 US states and DC), with **Fly to** buttons (one, **Fly to California**, fits the whole third walk in view) and an optional Esri satellite, terrain or grey background. Small gold dots are the 52 **pook**; click one to open its rooms (or link straight to one with `#/map?pook=Kapitolyo`). Zoom in past level 11 and the **real barangay outlines** of every locus town appear (1,382 barangays in 20 towns): hover one for its name, click it to open its locus, and the pook glow gold on their own barangay, joined by PSGC code. **The whole United States** fits every US locus and pin in view. A ★ marks a country's capital today (Maynila and Washington DC; set by `capital-now:` in the note's frontmatter), a ☆ a former capital or a state capital (Juneau, Alaska's capital). **★ Dalawang kabisera · the two capitals** flies from Maynila to Washington DC and shows what ties them (the 1942–1945 government in exile). Hollow dashed rings are **planned loci** (click one for its sources). Below it, a **history timeline**: slide through the years and click an event to fly to its locus. *Fly to* lists every locus; the how-to sits in a fold-out. *▶ Walk the timeline* steps through history one event at a time and flies to each place. |
| **Balagtasan** | The debates side by side, *Panig 1* and *Panig 2*, with audio. Write your synthesis, then open the lakandiwa's and note what each of you kept. Saved in your progress. *▶ Play the debate* reads Panig 1 then Panig 2 line by line, lighting each line; the lakandiwa joins once you have written your synthesis. Buttons drill the peace word and both sides. *Your own Panig* is a box to write a side of your own. It is a duet: Panig 1 and the lakandiwa speak in Blessica, Panig 2 in Angelo (the second poet), every line a real recording. |
| **Mga Peg** | Major System encoder, Tagalog and English side by side. *The station pegs, 0 to 99* lists every peg word and the stations that use it (👑 marks a station past 99 reusing a peg); *Peg quiz* asks number → word and word → number. |
| **Baybayin** | Live transliteration + a reading quiz from your own words. *Trace it* shows each letter of your word big and faint to draw over with a finger or mouse. The quiz goes both ways (Baybayin → word, word → Baybayin). A short note explains how foreign names such as Rose are written by sound. |
| **Rehiyon** | Bisaya, Kapampangan and Waray words: pick the language, then a theme; each word shows its sound, meaning and Tagalog bridge, with a quiz. Kapampangan words also have pictures and seasons. 🔈 reads the regional word in its own language's voice (Meta MMS Cebuano, Waray or Kapampangan) once the PC has recorded it, and stays silent otherwise (a Tagalog voice would say it wrong). The quiz also runs backwards: meaning → regional word. |
| **Kultura** | Culture, story and side-wing notes with their vocabulary. Each note says **where it comes from**, and a **Loob muna** box asks for the inside (Filipino) view first, then your own comparison. Notes sit on five shelves (stories; culture and ideas; history and peace; places; connection maps); working folders such as drill banks stay out. It opens on the first story. The *Loob muna* box adds *Setting and feeling* (where, who says it to whom, how it feels). |
| **Balarila / Salita** | Searchable grammar and word notes; wikilinks open in place. Every grammar note has a **Turo · teach it back** box: say it simply, your own example, where it gets fuzzy, and a sentence that breaks it. Each rule links to its drill, exercises and study guides; each word lists the sentences that use it, with a drill button and, for verbs, a jump to Hurno. Balarila lists rules as a *learning path* (the order the study guides, then the exercises, first use them; A to Z is a choice), each with a plain title from its summary and *Next on the path*. Salita shows each word's drill status (word card box, sentences practised and known) and ●○ dots in the list. |
| **Rose check** | Which notes lead back to Rose, and by which path. A health card on top: % tied, loose notes, average steps to Rose and how many are more than 3 steps away, with *What is counted* explained. |
| **Seven modules** | Opens `tahanan-app.html` (below). |

### The seven classic modules (`app/web/tahanan-app.html`)

| Module | What it does |
|---|---|
| **Genii Loci** | Codenamed guardians, each with a Filipino virtue and saying, rings of closeness (*kaibigan … kapwa*) with a phrase for each ring, and a panel of values (*bayanihan, pakikisama, paggalang …*). |
| **Contraction Walk** | Seven reflective steps, *To Be … To Intend*, each with its Tagalog name, a Tagalog sentence starter and an *At the table* prompt, ending at a mirror. |
| **Chain** | Links between loci from the vault's `chains/` notes (every locus is linked), plus a Tagalog grammar mode and the English agreement mode. |
| **Palace Builder** | All 26 loci; each station starts from the vault's seal (item, meaning, image, statue, action, peg, sentence) and can be made your own. |
| **Wheels** | Spin verb × focus × aspect × pronoun into sentences, including food verbs (*tikim, ihaw, prito, hain …*) and province verbs (*sakay, tanim, ani, tinda, igib …*). |
| **Grammar Pegs** | Two decks: 24 Tagalog rules on the palace's Tagalog peg words (*tuwa, ina, ama …*), and 30 English agreement rules (Tie, Noah, Ham …). |
| **Gulong ng Loob** | The seventh module, after Giordano Bruno's memory wheels: a centre (Rose, peg 40, or any vault word) with the 18 Baybayin letters turning around it, each holding one word, sentence and picture. **Ikot** (one wheel), **Pihit** (two wheels: letter × Net relation asks a question) , **Hagdan** (Enriquez's eight levels of kapwa, Rose on the top rung) and **Tatlong Pintuan** (three gates a sentence passes before you speak) are all built. |

This file is **generated**: edit `tahanan-app.original.html`, then run `python app/tools/patch_classic.py`.

### The seven modules: a guided tour

Open **Seven modules** from the app's top bar (or `app/web/tahanan-app.html`). Every module has a folded **How to use** box at the top: click it when you want the steps. Use **A−/A+** in the top bar to change the text size (it is shared with the main app).

A gentle first week: day 1 Genii Loci, day 2 Palace Builder (one locus), day 3 Wheels, day 4 Grammar Pegs, day 5 Chain, day 6 Contraction Walk, day 7 Gulong ng Loob (turn the Rose wheel once, slowly).

#### Genii Loci

Six guardians watch over the palace. Each one is a helper you invent, so the people in your life can stay private.

1. Pick a guardian card (Tala, Dakila, Ilog, Lakan, Kova, Balik). Read its virtue and the Tagalog line under it out loud.
2. Give it a codename, a locus from the dropdown, and a ring of closeness: kaibigan, kapatid, tagapayo, kasama or kapwa.
3. Fill **Role** (what it does in the palace) and **Notes** (what keeps its story alive). One sentence each is enough.
4. Say the ring's saying, like *Mano po* for tagapayo, and open the **Ugali** panel to read the value the guardian keeps.

5. Make one of your own: **＋ Your own guardian** adds a seventh (eighth, ninth…) card where you also choose its virtue and Tagalog line, e.g. *malasakit · May malasakit siya sa lahat.* (She cares for everyone.)

*Everything saves to this browser by itself, with no internet: open `app/run_browser.bat` (or `app/web/tahanan-app.html`) on any computer. To keep your guardians safe or carry them to another computer, press **💾 Save to a file** and keep `genii-loci.json` in your vault folder; **📂 Load a file** brings them back. **Reset all to defaults** starts over.*

#### Contraction Walk

Seven slow steps from noticing a place to planning your return. It is a reflection walk, not a test.

1. Start at step I (*Narito*, I am here). Read the Tagalog step name and the sentence starter, e.g. *Ito ang ___.*
2. Name a locus for the step, then finish the starter in Tagalog in the reflection box. Short and real beats long and perfect.
3. Press **Next** through step VII (*Magbalak*, *Babalik ako sa ___*).
4. At the Fountain and Mirror, look back over all seven answers and write the pattern you see.

*Nothing is timed or graded. **Clear this walk** starts a fresh one.*

#### Chain

A web of threads between your places and between grammar rules. Each thread is a reason one thing calls up another.

1. Choose a mode at the top: **Palace** (places), **Tagalog grammar** (how the rules lean on each other, e.g. *ang* to *ng*), or **English agreement**.
2. Click a node or a thread to read why the two are linked.
3. In Palace mode, add your own thread: pick **From**, **To**, a resonance word (pines, water, hearth) and a type, then **Add to the chain**.
4. Try to say the link out loud: *Ang ilog sa Pasig ay parang ...*

*Threads you add save to this browser. **Remove this thread** deletes one.*

#### Palace Builder

All 26 loci and 182 stations, already filled with the seals from your vault. Make each station your own.

1. Choose a locus, then open a station. The seal (statue, action, peg, sentence) is shown under it.
2. Picture the statue doing the action at that spot. Say the station sentence aloud twice.
3. Change the item, meaning, sound or image if a better one comes to you. What you type wins over the vault version.
4. Tick **Watered today** when you have walked a station, and use **Walk this locus** to hear all seven in order.

***Sync with the spreadsheet** copies your stations out or pastes them back in.*

#### Wheels

Three wheels (root, focus, aspect) that turn one verb root into its forms, then into sentences.

1. On **Spin**, turn the root, focus and aspect wheels with ‹ and ›, or press **Spin the wheels** for a random set. Read the form aloud.
2. Go to **Form drill**: type the form the wheels ask for and press **Check**. Use **Hint** if stuck.
3. Go to **Sentence drill**: build the sentence (the places are your loci), then **Next sentence**.
4. Keep **Reference** open when a pattern feels slippery: it shows how each pattern makes its three aspects.

*Good first roots: *kain*, *sakay*, *luto*, *akyat*.*

#### Grammar Pegs

Each grammar rule hangs on a peg word from the Major System, so a station number calls up a rule.

1. Start on the **Tagalog grammar** deck (24 rules). Use the filter chips to pick markers, verbs, aspect or particles.
2. Read a card: the number, its peg word, and the rule. Picture the peg word doing the rule.
3. Turn on **Quiz mode**: see the number or peg, say the rule, then flip to check.
4. Switch to **English agreement** (30 rules) only when you want the English side.

*Cards you mark as known are saved to this browser.*

#### Gulong ng Loob (the seventh module)

A memory wheel is a memory palace bent into a circle: the centre is the subject, the letters around it are the places. The idea comes from Giordano Bruno's memory wheels as Martin Faulks explains them (*Giordano Bruno's Memory Wheels and How to Use Them*, a YouTube talk); the letters here are the Baybayin letters, each with its Tagalog Major digit.

Example: Rose sits in the centre (peg 40). Turn the ring to ᜆ *ta* (digit 1): the word is *tahanan*, and the sentence is *Nasa tahanan ang puso ko, kasama si Rose* (My heart is at home, with Rose).

1. Press **🌹 Rose · 40**. The ring starts at ᜀ *a*. Read the word, say the sentence aloud, see the picture.
2. Press **Turn ›** to move one letter on (or click a letter). Don't skip: the order is the point. ᜍ *ra* and ᜐ *sa* carry a rose dot: r = 4, s = 0, Rose's peg.
3. Under **Make it yours**, write your own picture and sentence for any letter. They save to this browser.
4. Type any vault word (try *kapayapaan*) and press **Put in the centre**. Each letter gets a word that is linked to it on the Tagalog Tree or the Net, else a word from the same twig or branch; **Another word** shows the next one. Empty letters are yours to fill.
   You can also put a **branch of the Tree** in the centre (its words fill the letters, e.g. *05 Pagkain at inumin*: *adobo, isaw, ulam, kanin …*) or a **locus** (its seven station items and the words placed there). The main app links straight in: **☸️ Put it in the wheel** on every word in Salita, **☸️ Turn this branch on the wheel** in Puno, and **☸️ Turn it on the wheel** on every locus in the palace.

5. Open **Pihit · two wheels**. The outer ring is the letters, the inner ring the six Net relations (*kasalungat, kasingkahulugan, uri ng, bahagi ng, gawa sa, nasa*). Turn each with its ‹ › (or press **Spin both**). Where they meet, the wheel asks about a word that starts with that letter, e.g. ᜋ *ma* × *kasalungat*: *Ano ang kasalungat ng mahal?* → *mura*. Type the answer and press **Check**, or **Show**. Two things you know give you a third, as on the old paper volvelles and in Ramon Llull's art of combination.
6. **Where the wheels meet** counts the words at every letter and relation; click a number to go there. The dots are open questions: pairs the Net does not have yet.

7. Open **Hagdan · the ladder**. Virgilio Enriquez's eight levels of interaction run from *pakikitungo* (civility: *Magandang umaga po*) to *pakikiisa* (being one with: *Kasama mo ako, anuman ang mangyari, Rose*). Press **Climb ↑** one rung at a time; each rung has Enriquez's gloss, plain words, a phrase and who you meet there. Under **Who stands here for you?** write a codename (never a real name) and what you would say. The eight levels are confirmed in two sources (Enriquez's *Kapwa* paper and the Tuttle *Learning Tagalog* culture notes, lesson 19); the vault note is `gulong/Hagdan ng Kapwa.md`.

8. Open **Tatlong Pintuan · three gates**, the habit wheel from the talk. A sentence you want to say passes three gates: *Totoo ba?* (is it true? 🪶/🪨), *Mabuti ba ang hangarin?* (is it meant well? ❤️/⚡), *Kailangan ba?* (is it needed? ✋/✖). Answer **Oo** or **Hindi** at each gate. If a gate stops it: **Manahimik**, stay quiet, and read the better line. If it passes all three: **Magsalita**, say it aloud. Eight practice scenes (one, *May utang daw…*, teaches *daw* as hearsay; one at a wake follows a counsellor's advice in GMA News), or type your own sentence and walk it through. The vault note is `gulong/Tatlong Pintuan.md`.

9. In the main app's drill, choose the deck **The wheel**: the 18 Rose-wheel sentences, the 8 ladder phrases and the better lines from the speech gates, in the same boxes and daily cap as every other card.

The Rose wheel is also a picture, `gulong/Gulong ni Rose.svg`, shown in its vault note and ready to print.

*The Rose wheel lives in the vault (`gulong/Gulong ni Rose.md`), written by `python3 tools/gulong/make_gulong.py` from `tools/gulong/gulong_data.py`. Its sentences are my own and not yet speaker-checked (⚠️).*

### How the app teaches

The project's working rules are built into the rooms:

- **Feynman, explain it simply.** *Turo · teach it back* in every grammar note: if you can explain it in plain everyday words, you understand it; the fuzzy spot is your next question.
- **Look for the counterexample.** The same box asks for a sentence that seems to break the rule.
- **Inside view first, then reflect.** Kultura's *Loob muna* box asks how a Filipino would explain the custom before you compare it with your own world.
- **Say where it comes from.** Culture notes show their source line.
- **Gentle, cumulative progress.** Lanterns lit instead of streaks or due counts.

Answers are saved in the browser with your other progress (`teach` in `progress.json`).

### Text size and phones

- **Baybayin and the other Philippine scripts** draw 40% larger than the Latin text around them (`size-adjust` in `_fonts/tahanan-fonts.css`, also in the Obsidian snippet), and Tagalog words in tables, bold text, tiles and lists are one step larger than English.
- **English is 2pt smaller than Tagalog's base size.** English body text, note text, intro paragraphs and the big page and module titles are cut by 2pt (`--en-down` in `app/web/index.html` and `tahanan-app.html`; the same cut in the Streamlit styles). Subheadings (h3, callout titles), tabs, labels and other small text keep their size, and Tagalog words, headings, prompts and tiles keep their larger size.
- **Clicking keeps your place.** Choosing a word, a note, a station or an answer inside a room no longer jumps to the top of the page; only moving to a different room starts at the top. `app/tests/smoke.js` checks both.
- **A− / A+** (at the end of the second row of rooms in the main app's top bar, and in the seven modules' top bar) makes all text smaller or bigger (five steps, starting one step above normal). The choice is remembered in that browser and shared by both pages.
- **Fits any screen at any text size.** On a phone the menus become one row you swipe sideways, side-by-side panels stack, wide tables scroll inside their own box, and long words break instead of pushing the page wider. `app/tests/fit.js` checks every room and all seven modules at 320, 375, 412 and 768 px wide, at the normal text size and at the largest A+ size, and fails if anything sticks out.
- **Nothing sits on top of anything else.** `app/tests/overlap.js` reads every visible line of text in every room and all seven modules (map name labels and drawings included) on a desktop (1366 px) and a phone (390 px), at normal and A+ text, and fails if two lines cross. What it led to: the palace wheel gives each half of the circle its own column of names, pushed apart so Hawaii and Pinellas Park (and any loci added later) never collide, and on a phone it shows bigger names without the theme line; the Mapa hides Baybayin when zoomed out and holds back a name that would land on another one until you zoom in (Rose's home first, then capitals; hovering a dot still shows it); Pugad draws its places as separate circles side by side; table headers wrap only between words; the Aral maps put link labels where no card covers them; the Wheels module writes the aspect names outside the ring; the six modules' "Diwa ng Tahanan" button sits at the top instead of floating over the text.
- **On the phone** the app lives as two claude.ai artifacts, republished together after every PR with the same version (`tools/phone/VERSION`: V_2 → V_2.1 → V_2.2 …):
  - **private** (only you): the full app, built with `python3 tools/build_phone.py` into `/home/user/diwa-phone`.
  - **public** (anyone with the link): `python3 tools/build_phone.py --same --public --out /home/user/diwa-phone-public`. Rose stays; every other person note is left out, and the second person in the examples is renamed *Bea*. The build stops if the old name is still anywhere.
  **Blessica on the phone:** both copies carry the recordings, packed into about 50 bundles of 1.5 MB (`audio/a-NN.mp3`; one file per clip would be thousands). A bundle downloads the first time a 🔈 needs one of its clips, so the page still opens fast. The public copy packs only clips for text that is in the public data, and the build stops if a recording of the second person's name or a private line would slip in. The Larawan pictures made so far are copied too (`larawan/`, about 72 KB each), so the Larawan room and the palace stations show them on the phone.
  Drilling, the palace, the map, the seven modules and Baybayin work there. Three things don't work in an artifact: microphone scoring, the *Export progress* download, and progress that reliably survives (the browser may clear it).
- The vault itself is already on the phone as `Remote_Tahanan` in Obsidian, and the drill notes in `drills/` work there.

### Streamlit (`app/streamlit_app.py`)

It has the same rooms (no microphone scoring) and saves progress to `app/progress.json`. It is **private and local only**, never hosted.

### Audio

`make_audio` uses Microsoft's free Filipino neural voices (Blessica, or Angelo with `--voice angelo`) through `edge-tts`. It saves clips to `TAHANAN Vault/_audio/` with an `index.json`. **Blessica everywhere:** it records every text the app can say behind a 🔈 button, in every room (riddles, idioms, verse, the wheel, the tree, place rooms, the palace walk), not only Tinig, and each sentence of a long text on its own. When a long text has no single clip, the app plays it sentence by sentence from the recorded pieces. Only text with no recording at all falls back to the browser voice, and then it picks the browser's own Blessica when there is one (Microsoft Edge has her). Re-run `make_audio.bat` after adding notes: it records only what is new.

**Verse lines and the Balagtasan duet.** Verse in notes, written `- *Tagalog line* · English` (Balagtasan, riddles, idioms, poems, sayings), is recorded too, line by line; the cousin languages in `pinsan/` and `rehiyon/` are skipped, because a Tagalog voice would say them wrong. They get their own voices instead: `py app/tools/make_audio.py --voice cousins` records every Bisaya, Waray and Kapampangan word with Meta's MMS voices for those languages (`facebook/mms-tts-ceb`, `-war`, `-pam`, CC BY-NC 4.0, run on the PC, about 2 s a word). Each cousin clip is read slower (0.75 for one or two words, so the last beat is not rushed) with silence before (0.25 s) and after (0.6 s), so short and long words both leave a gap. **Beats:** every cousin word is given to the voice spelled in beats from `TAHANAN Vault/_audio/say_as.tsv` (e.g. *abaga* → `ah-ba-ga`, *baha* → `bah-ha`, *bag-o* → `bah-go`), so no sound is swallowed. Rows written by hand in the review page always win; `py app/tools/cousin_beats.py` fills a row for every other word by the same rule (it matches 20 of the 22 hand spellings; `--check` shows them side by side). **Proofreading:** after a run, open `TAHANAN Vault/_audio/review_cousins.html` offline; Space plays the next clip, tick *Redo* on any wrong one and type a *Say it as* spelling if it needs help, then 💾 Save gives `redo.txt` and `say_as.tsv`. Put both in `_audio` and run `py app/tools/make_audio.py --voice cousins --redo "TAHANAN Vault/_audio/redo.txt"` to record only those again (`--again` re-records every cousin word). `--ways ways.tsv` with `--redo` tries other spellings (`lang<TAB>word<TAB>a|b`) with new seeds and saves the one heard best to `say_as.tsv`. **Listening check:** each cousin word is recorded in up to four takes (two seeds, with and without a held ending), Meta's MMS speech recogniser (`facebook/mms-1b-all`, CC BY-NC 4.0, ~4 GB once, offline after) writes down what it hears in each, and the take heard clearest is kept; the review page's *Heard as* column shows that transcript and marks ⚠ the words still unclear (score under 0.85), with an *only ⚠* filter. `--no-check` records one take without listening. The score is the better of two readings: the letters the recogniser wrote down, and how likely it finds the intended word next to its own best guess (CTC fit), so an invented extra sound in front of a short word no longer marks a good clip red. `make_audio.bat --voice cousins --red` records again only the words still red (below 0.85), with 24 takes each (6 seeds, with and without a pause mark, at pace 0.75 and 0.65), keeps the best and stops early at 0.95. **Stress marks:** `python3 tools/rehiyon/make_stress.py` writes `rehiyon/Stress marks.md`: every cousin word with the beat that carries the stress (*dáhon*, *kamót*, *banà*, *dugô*), from three dictionaries that mark it (Wiktionary via kaikki.org, the Austronesian Comparative Dictionary, ABVD), shown when two agree or marked *1 source*; when they disagree no mark is shown and both readings are listed. The Rehiyon room shows the marked word (the clip is still filed under the plain one). The same run writes `grammar/Tagalog stress marks.md` for the 1,089 Tagalog words (*báhay*, *batà*, *kamáy*, *dugô*; 1,006 marked, 300 by two or more sources). For Tagalog, Wiktionary leaves a malumay head unmarked, so its stress is read from the /phonemic/ pronunciation. The Salita room shows the marked word with its sources. `py app/tools/cousin_beats.py --restress redo.txt` respells the words you marked Redo with the length on the stressed beat (*asawa* → *a-sah-wa*), unless you typed a spelling yourself. `--restress all --add-to redo.txt` does it for every word with a stress mark and queues the changed ones to record again with `--redo`. **Choosing a voice:** `py app/tools/voice_compare.py` writes `TAHANAN Vault/_audio/compare/compare.html` (not committed): 20 words per language in every voice that loads on the PC (Meta MMS with the beats; `Coco-18/kapampangan-tts-model`, listening only until its licence is known; QnVoice Cebuano `CholoAsis/qnvoice-cebuano-voxcpm2` when `--qnvoice` points at its `speak.py`), side by side, so the ear decides. While it runs, each clip prints a live line such as `Waray 37 / 109 · about 2 min 10 s left`, so a recording window shows its progress. These voices are never offered as the Tagalog voice, and a cousin word they have not recorded is never read by a Tagalog clip. `py app/tools/make_audio.py --voice angelo --only balagtasan` records just the debates in Angelo's voice, about 130 lines: the app then gives Panig 2 to Angelo, so ▶ *Play the debate* sounds like two poets.

**A second Tagalog voice (Meta MMS).** `py app/tools/make_audio.py --voice mms --limit 500` records Meta's MMS Tagalog voice (`facebook/mms-tts-tgl`, a small model that runs on the laptop, about 2-3 s a clip; CC BY-NC 4.0, fine for personal study). `--limit` makes one chunk at a time; run it again for the next chunk. Blessica stays the first voice unless you add `--default`. MMS reads only plain letters, so the recorder drops accents and puts a hyphen between two identical vowels: **kapayapaan** is given as *kapayapa-an*, so all five syllables (ka·pa·ya·pa·an) are said and not four. In **Tinig**, a "Recorded voice" menu switches between Blessica and MMS (remembered on that device); a line MMS has not recorded yet still plays in Blessica. The phone copies carry the second voice in their own bundles (`audio/b-NN.mp3`) with the same public-copy filter.

The app plays those clips first and falls back to the browser voice. Syllables are kept apart, so *a·a·la* never blurs into *ala*.

**Pronunciation coach (`app/coach.bat`).** The browser's microphone check in Chrome or Edge sends your voice to Google or Microsoft. With `coach.bat` open, Tinig shows **🎧 This computer (private)** as the listener: the app records the sentence you say, Whisper (`faster-whisper`, model `small`, the one from the ear contest, MIT licence) transcribes it on your processor, and the recording is deleted before the answer comes back. You get the same word-by-word score, plus the words Whisper was unsure of (under 50% confidence), which are often the sounds to practise. Press **■ Done** when you finish, or it stops by itself. `coach.bat --model medium` is more accurate for Tagalog but slower. Whisper is a machine guess, not a native speaker, so a low score can be its fault. Only the app opened from disk or from this computer may call it (`http://127.0.0.1:8766`).

**Ear contest (`app/voice_test.bat`).** Which voice sounds most like real Tagalog? The same 12 tricky lines (*ala/aala*, *ng/nang*, *baka/baka*, *mga*, *po/opo*, Taglish, a proverb, a two-voice greeting) are read by every engine: Edge Blessica and Angelo, the Piper `tl_PH` Filipino voice from Hugging Face, and Meta's MMS Tagalog model. `app/voice_test/voices.html` plays them as A, B, C… in a shuffled order with no names. You press **★ best** for each line, and only then does it show which engine won. `--whisper` also lets faster-whisper listen back to every clip and counts the words it recovers: a robot clarity check, not a judge of how natural it sounds. Engines that fail to install are skipped and named on the page. The Piper and MMS voices are non-commercial licences (fine for personal study), and the clips stay on your computer (`app/voice_test/` is git-ignored). The winner can then become the voice `make_audio` records with.

### Lab plans

`docs/plans/lab-runbook.md` is the step-by-step plan for putting the downloaded models to work (RoBERTa-Tagalog fill-the-gap and naturalness triage, Whisper minimal pairs and coach upgrades, the LaBSE OCM map, the private outsider's-gaze and cousin rooms, Qwen/Kimi as second opinions, and the BashTat palace). Every step follows one pattern: the model runs once on the PC, writes a small JSON into `TAHANAN Vault/_data/lab/`, and the app reads it offline.

### Larawan: memory pictures

A mental picture sticks better than a line read a hundred times, so every connection in the palace can become one strange, active picture. `tools/larawan/make_prompts.py` reads the vault and writes `_data/larawan/prompts.json`: one prompt per station (its image, statue, action and peg), per chain (both places on one road) and per opposite pair (one picture split in two). That is 248 pictures today. Each has a fixed seed, so the same prompt always gives the same picture. The small model reads only the first 77 tokens (about 55 words), so the style comes first and each prompt is cut to 45 words, scene first, then the peg, then who and what. Kapwa rule: Rose is drawn only as a woman seen from behind with a red rose, Belle and the codenamed people as "a friend", and no prompt asks for a real person's face (the test checks this).

`tools/larawan/larawan.bat` (or `py tools/larawan/generate.py --limit 5` for one chunk) makes the pictures **once**, in chunks of 5 with a short rest between chunks (closing the window between chunks loses nothing), on your own computer with the small `stabilityai/sd-turbo` model. It needs no graphics card and makes one 512 px picture in about a minute on a laptop processor. A picture already made with the same prompt and settings is skipped. Pictures go to `Larawan/` next to the vault, with `Larawan/index.html`, a gallery where you see the picture first, say the word, then tap to check. A copy goes to `TAHANAN Vault/_media/larawan/` so Obsidian can show it with `![[st-001-….jpg]]`. Neither folder is committed. **In the app:** the **Larawan** room (`#/larawan`, or **🖼️ Pictures here** on any locus) shows every station's picture grouped by locus, picture first with the word behind a tap, plus chains and opposites. Each palace station shows its picture too. With `larawan_live.bat` running, the room can make missing pictures, **🎲 Try again**, paint your own scenes and **💾 Save a copy** to your Downloads. The painter accepts calls only from the app opened from disk or from this computer, never from a website. The phone copies carry every picture made so far (rebuilt with each phone version). **Other versions:** if a second file sits beside a picture with the same name, such as `st-010-bulacan-to-think.png` from another painter or `st-001-… - Copy.jpg`, the card gets a **🔁 Other version (1 of 2)** button that flips between them; it is never counted as a new picture. **Moving between pictures:** above every locus sits a strip with one small icon per picture (its station number in the corner, 🖼️ when it is not painted yet). An icon with other versions shows 🔁 and slowly turns through them. Tap an icon or a picture to open the viewer: one big picture at a time, ◀ ▶ (or the arrow keys, or a swipe on the phone) through every picture on the page, 🔁 for its other versions, *What word lives here?* to check yourself, ✕ or Esc to close. Big versions (PNG, or over 400 KB) are shrunk to 768 px JPEG for the phone; the vault keeps the full size. All 248 pictures are made (2026-12-10): sd-turbo on the laptop, FLUX online, and six Qwen versions as alternates. Every person in them is AI-made and stands for no real person. **Online painter:** pick **☁️ Hugging Face** in the room or the gallery (or run `generate.py --online --limit 5`) to paint on the official FLUX.1-schnell Space (Apache-2.0 model) instead of the laptop. It uses your own free Hugging Face account: run `hf auth login` once and paste a *read* token. A free account gets about 5 GPU minutes a day, roughly 4 to 15 pictures. When they run out, the button says so. Only the prompts are sent, and they never name Rose or anyone else. A picture made online is kept like any other: the overnight laptop run will not repaint it. **On the spot:** `tools/larawan/larawan_live.bat` (`serve.py`) opens the same gallery at `http://127.0.0.1:8765/` (this computer only). Every missing picture has a **🖼️ Make this picture** button, and a **Make your own picture** box paints any scene you type. Your own pictures are kept under *Mine*. If a picture misses the point (sd-turbo often drops a person or the peg), **🎲 Try again** paints a new version with the next seed, and that version is kept from then on, also by the overnight run. It still paints each picture only once, one at a time. SD-Turbo's licence is Stability AI's non-commercial community licence: fine for study, not for selling the pictures. `--model` takes another diffusers model if you later have a graphics card.

### StoryMap (`app/web/storymap.html`)

A scrolling story of the palace, in the style of an ArcGIS StoryMap, opened from **StoryMap** in the app's top bar. It starts with one map of all 26 loci, with gold lines running home to Pasig (marked in rose). Seven chapters follow, each made of cards that have a small map of their own: *Ang Puso* (Rose, Belle, Pasig, Bulacan, Marilao, Caloocan), *Kapwa at Loob*, *Araw-araw*, *Ang mga Isla*, *Kasaysayan tungo sa Kapayapaan*, *Diplomasya* and *Amerika*. It closes with *Balik kay Rose*, a walk through every locus that ends at home.

- Each card gives a large Tagalog line, the vault notes it comes from, and its sources. Every conflict card ends on a *salitang pangkapayapaan* (peace word). A ⚠️ marks a fact the vault marks uncertain, or Tagalog that no speaker has checked.
- The maps are fully offline: Leaflet from `vendor/`, Natural Earth country outlines in `map/world.js`, and the provinces and US states in `map/ph-map.js`. There is no tile server. A map that crosses the Pacific is centred on the Pacific when that is the shorter way round.
- **Private.** It names Rose and Belle, so it is not in the phone copies (`build_phone.py` drops the link) or in `Share/`. A self-contained copy is a private claude.ai artifact.
- To change it, edit `tools/storymap/content.py` and run `python3 tools/storymap/build_storymap.py`. CI fails if the page is out of date (`--check`). `--inline OUT.html` writes the single-file copy for the artifact. Every place must have coordinates in `P`, and the closing route must visit every locus: the build stops if not.

### Offline by design

The app never needs a CDN. Leaflet, the map shapes, the barangay outlines and the fonts all ship in `app/web/`. The online map backgrounds are opt-in.

**Online sources, three ways in** (full list with terms in the vault note `Pinagmulan.md`, opened from "sources and credits" at the bottom of every page):

1. **Bundled**: PSA place codes (PSGC) and PSA/NAMRIA barangay outlines, Natural Earth provinces, Tatoeba sentences, Noto script fonts, your recorded audio. `python3 tools/fetch_sources.py` refreshes the PSGC list and the outlines on any computer that reaches github.com and pypi.org (they change every quarter).
2. **Learn more ↗ links**: every single-word Tagalog note links to Wiktionary and the KWF Diksiyonaryo; Bisaya, Kapampangan and Waray words to a Wiktionary search; each locus to its Wikipedia article; pook, places, history, culture and concept notes to a Wikipedia search. They show in the note window, the locus panel and each pook, and open only when tapped.
3. **Your own links**: a line `learn:: [label](https://...)` in any note adds a link. Markdown links in notes are now clickable too (the Tatoeba numbers in the sentence bank, the Gutenberg shelf and the Lawphil laws in `Pinagmulan`).

---

## Monthsary posts

On the 1st of every month, `tools/monthsary/` makes an Instagram carousel for Rose: up to 20 portrait tiles (1080 × 1350) that squeeze the vault into small bilingual lessons, with Bisaya, Kapampangan and Baybayin where they fit. Every tile ends on a line to Rose, and the last tile ends on *kapayapaan*.

```sh
python3 tools/monthsary/monthsary.py --png                  # the next monthsary, PNGs too (needs Node + Playwright)
python3 tools/monthsary/monthsary.py --date 2027-02-01      # any month; HTML + caption only
python3 tools/monthsary/monthsary.py --date 2027-02-01 --clean   # hide the ⚠️ marks once a speaker has checked them
python3 -m unittest discover -v tools/monthsary              # tests
```

Output goes to `monthsary/<yyyy-mm>/` (ignored by git): `tiles.html` (open it in a browser to see every tile), `tile-01.png …`, `caption.txt` (paste into Instagram) and `review.md` (the ⚠️ lines to check with a speaker, plus the date sources).

**What changes each month by itself:** the cover count (*ikalimang buwan*, and *unang taon* on each anniversary), the proverb of the month (from `salawikain/`), this month's first Friday, the "this month" tile, the twelve-month wheel, and seasonal tiles: ber months (Sept–Jan), Bonifacio (Nov–Jan), Rizal (Dec, Jan, June).

**Files:** `calendar_ph.py` (holidays and moving feasts: Easter, Sacred Heart, Heroes Day, first Fridays, each checked in two sources), `content.py` (the tiles; add new lesson tiles here), `style.py` (look), `tiles_html.py`, `captions.py`, `render.js` (screenshots; fails if text overflows a tile). The vault note `kultura/Mga petsa - the Filipino year.md` holds the same calendar for study.

---

## Hermes agent skills

For people who want to use Obsidian and Hermes themselves, with no private notes and no Tagalog content, see **[`Share/`](Share/README.md)**.

`hermes/` teaches [Hermes Agent](https://hermes-agent.nousresearch.com) how this vault works:

| Skill | Job |
|---|---|
| `tahanan-vault` | folders, note shapes, privacy and peace rules |
| `tahanan-tutor` | palace walk, phrase quiz, short Tagalog chat, word of the day |
| `tahanan-inbox` | screenshots or links → draft notes |

Hermes writes **only** to `TAHANAN Vault/_drafts/hermes/`; drafts are merged by hand or on request. Setup steps are in `hermes/README.md`.

---

## BLUE ATLAS: evolution of the agent workshop

BLUE ATLAS is the shared development and review workflow connecting the language palaces. It is **inspired by GitHub's pull-request process**, but does not replace Git, the vaults or the offline applications. Each task has an owner, a portable handoff, a reviewed draft, an explicit approval and a record of what changed. Research approval is not permission to record audio or release an application.

**Three optional paths for an idea:** explore a standalone legacy prototype, ask one specialist for a focused manual draft, or deliberately queue a coordinated Workbench review. The v3.3 Experiment Desk keeps an editable local backlog, mode choice, priority, review-candidate queue and revision history without reusing prior task approvals. BA-PILOT-001's H1 standalone heritage journey (five illustrated scenes, twelve knowledge markers and the original nineteen pending captions) is an example of free exploration. No private evidence or provider calls travel automatically. v3.3 is now the authoritative live staging board after owner acceptance; fluent-speaker, recording and release approvals remain separate. See the [Workbench's own README and portable source](https://github.com/MasonMorr19/BashTat-Palace/tree/main/tools/blue-atlas-workbench).

### From containers to one shared workbench

```text
Debian Container Pilot (also verified on Fedora)
    -> Palace Audio Library
    -> BLUE ATLAS Agent Workshop
    -> Agent Workbench V1 and V2
    -> Unified Agent Workbench
```

| Stage | What it established |
|---|---|
| Debian Container Pilot | Isolated, rootless Podman workers on Debian and Fedora; the same task packet passed nine deterministic container checks on each. Windows uses Docker for the existing isolated Hermes companion. |
| Palace Audio Library | A local catalog for comparing recordings, exact script IDs, languages, source and rights metadata, pronunciation flags and missing lines before spending recording credits. |
| Agent Workshop | A shared task list and portable Markdown/JSON handoffs between research, language review, audio planning, engineering and cultural review. |
| Workbench V1 and V2 | Manual prompts, local browser review, saved drafts and reusable task packets. |
| Unified Agent Workbench | A single authoritative local board, SQLite-backed revisions and approvals, downstream invalidation when upstream material changes, and a shared authenticated link between Debian and Fedora. |

### The agent team

```text
Research & language       Dialogue & audio       World engineering        Cultural review
      Qwen              ->     Claude         ->   ChatGPT / Codex       -> Peace Bot (Barış)
         ^                       ^
         +-- Sauna / Kimi -------+   optional independent research and review

              BLUE ATLAS task packets / Hermes Agent container workflow
```

- **Qwen** compares multilingual expressions, sources and uncertainties. **Claude** prepares scripts, pronunciation review flags, audio reuse and credit estimates. **ChatGPT/Codex** builds and tests isolated staging previews and proposes world integration.
- **Peace Bot (Barış)** is the independent cultural and sourcing review lane. **Sauna** is an optional WhatsApp/web research companion and **Kimi** an optional research/agent lane. Their reports are reviewed before entering the shared handoff; they are not required for the main path.
- **Hermes Agent** is the intended coordinator and container-based execution layer. The Windows Hermes container and rootless Linux worker pilots are established; cross-provider calls, automatic Telegram/WhatsApp routing and unattended multi-agent execution are **not yet live**. Current handoffs are manual, portable JSON/Markdown packets and local command previews.
- The Workbench runs independently of the offline Palace runtime. A task moves through draft, review and approval; the next lane receives approved material. The human reviewer can reject or revise a draft. A GitHub pull request and normal project tests are still required for release.


**Three bot transports:** Memory Palace Bot (task status and learning), Claude Bot (dialogue/audio planning through its separate Claude Code channel), and Peace Bot/Barış (Hermes-based cultural review). They use unique bot identities; they do not automatically see each other's histories or share credentials. See the [BLUE ATLAS operational workflow](https://github.com/MasonMorr19/BashTat-Palace/blob/main/docs/blue-atlas-agent-workflow.md) for current status, manual packet routing, staging gates and the proposed R/Obsidian research worker.

### First staged pilot: BA-PILOT-001

The first shared pilot is a fictional Tagalog jeepney learning journey (boarding, fare and alighting). Qwen researched wording; Claude prepared a 19-line bilingual script; Codex built a separate silent caption preview using those exact lines. The local draft has 18 unique potential speech recordings; the preview passed 18 browser interaction checks on each Linux laptop. It is **not a released Palace scene**, not a claim about a real transit route, and not fluent-speaker-approved. The owner returned Peace Bot's independent staging review: PASS for caption-only staging, HOLD for cultural/linguistic approval, recording and release pending human fluent review. Audio generation, private voice use, spending, publication and map changes require separate approval.

The approach is portable to Windows, Debian and Fedora, and keeps the private task state, credentials, personal recordings and unlicensed drafts outside Git. Only reviewed, redistributable project material belongs in the public repositories.

See [Hermes agent skills](hermes/README.md), the shared [BashTat Palace project](https://github.com/MasonMorr19/BashTat-Palace) and its [Hermes Peace Bot setup](https://github.com/MasonMorr19/BashTat-Palace/blob/main/docs/hermes-peace-bot.md). Preserve the vault as the source of truth; the Workbench does not write directly into it.

---

## Health checks, tests and CI

| Workflow | Runs | Fails when |
|---|---|---|
| **Health check** (`health.yml`) | `tools/vault_health.py`, `tools/hidden_links.py --check`, `app/build_data.py`, `py_compile` on all Python, `node --check` on all JS. Posts the report on the PR. | front matter is left unclosed, two notes share a name, a note shape the app reads is broken, or the build or compile fails. Broken links and weak notes are reported, not failed. |
| **App** (`app.yml`) | `python -m unittest discover app/tests` and `tools/monthsary`, a full build, then `node app/tests/smoke.js`: headless Chromium opens every room offline; then `node app/tests/fit.js`: every room fits phone and tablet screens; then `node app/tests/overlap.js`: no text overlaps other text. | any test or room fails |

The health report covers:

- notes and links
- stations filled
- notes within 3 steps of Rose
- weak notes (2 links or fewer)
- broken links
- unverified notes and ⚠️ marks
- the biggest hubs and note types

Run it locally:

```sh
python3 tools/vault_health.py                 # report in the terminal
python3 tools/hidden_links.py --check         # bridges intact, auto links up to date
python3 -m unittest discover app/tests        # unit tests
python3 app/build_data.py                     # build + Rose check
node app/tests/smoke.js                       # needs `npm i playwright` and Chromium
node app/tests/fit.js                         # every room fits 320–768 px screens
node app/tests/overlap.js                     # no text on top of other text, desktop and phone
```

---

## How changes are made

- **Small, frequent commits.** Every vault or app change is committed and pushed straight away, on a `claude/...` branch with a pull request.
- **Green, then merge.** When the Health check and App workflows pass, the PR is merged with a merge commit, so the many small commits stay in the history.
- **PC first, repo second.** Vault edits land in the Obsidian vault on the PC first. The repo is updated to match, and both sides are md5-checked before and after each update.
- **The README grows with the project.** Every PR that changes what the vault or app can do also updates this README in the same PR.
- **Ownership.** One working thread owns `TAHANAN Vault/`, `tools/vault_health.py` and `health.yml`. Another owns `app/` and `app.yml`. Whoever touches the other side says so.

---

## Conventions for anyone editing

- Keep `verified: "no"` until a teacher or dictionary confirms the Tagalog, and mark doubts with ⚠️.
- New notes start from `_templates/`. Use the frontmatter and the colour for the note's job.
- End `## Relations` with `- person:: [[Rose]]`, or link to a note that reaches her.
- People other than Rose (men especially) appear under **codenames** only.
- Summaries of books and papers are **in our own words**. No copied book text.
- Shapes the app depends on (tell the app side before changing them):
  - Phrase sets: keep the `## Phrases` table (`| Tagalog | English | Links |`) and `## Say it in beats` bullets as `- X → *X·beats*`.
  - Words: `syllables::` under `## Sound` overrides the automatic splitter.
  - Study guides: tick-off tasks are saved by **position**, so add new tasks at the end of a section.
  - Exercises: `rules`, `locus`, `station` frontmatter and the `> [!success]- Answer key` callout.
  - Loci: station headings `### I · To Be` … `### VII · To Intend`.
- Never hand-edit `app/web/tahanan-app.html`; edit the original and run `patch_classic.py`.

---

## Privacy, sources and licences

**This repository is public** (the owner's choice, 2026-12-21). It holds personal notes (Rose, Belle, `people/`), plus `rehiyon/` and `_media/`, whose words and pictures come from other people's posts. A public copy must leave out:

`TAHANAN Vault/people/` · `TAHANAN Vault/rehiyon/` · `TAHANAN Vault/_media/` · `TAHANAN Vault/_audio/` (optional) · personal lines about Rose and Belle

| Material | Source | Licence / terms |
|---|---|---|
| Tatoeba sentences (`_data/tatoeba/`, `sentence-bank/`) | [Tatoeba](https://tatoeba.org), English–Tagalog export of 2021-03-26 | CC BY 2.0 FR; each row links to its sentence page |
| Province and state shapes (`app/web/map/ph-map.js`; US states added by `tools/add_us_states.py`) | [Natural Earth](https://www.naturalearthdata.com) | public domain |
| Barangay outlines (`app/web/map/ph-barangays.js`) | PSA and NAMRIA 2023, via OCHA/HDX and [barangay-boundaries-repository](https://github.com/bendlikeabamboo/barangay-boundaries-repository) v2026.4.13.0 | CC BY-IGO 3.0 (credit PSA, NAMRIA, OCHA); simplified to about 500 m |
| Place codes (`pook/`, `_data/psgc/`) | PSA PSGC 3rd quarter 2026, via the `barangay` package on PyPI | Philippine government work, no copyright (RA 8293 §176); credit PSA |
| Learn-more links | Wiktionary, Wikipedia, KWF Diksiyonaryo, Project Gutenberg, Lawphil | linked only, nothing copied |
| Map library (`app/web/vendor/leaflet/`) | [Leaflet](https://leafletjs.com) | BSD-2-Clause |
| Optional map backgrounds | Esri World Imagery, World Topo, Light Gray | Esri terms of use; online only, off by default |
| Script fonts (`_fonts/`) | Google Noto Sans Tagalog, Hanunoo, Buhid, Tagbanwa | SIL Open Font License |
| Audio (`_audio/`, made locally) | Microsoft Edge neural voices via `edge-tts` | personal study use |
| California history (`loci/` third walk, `kasaysayan/`, `places/`) | Wikipedia, National Park Service, KQED, San Francisco Chronicle, FoundSF, HMdB, Duke *Migration Memorials*, PBS SoCal, Welga Digital Archive (UC Davis), littlemanila.org, History.com, Inquirer, ILWU Local 142, Hawaii DAGS | facts in our own words; each note names its sources |
| Grammar books, anthropology papers, Joi Barrios stories | uploaded by the owner | summarised in our own words only |
| Phrase screenshots (@tagalogtayoph, @vocalecta, kapampangan.words, @ronssszs, @ling_app) | social posts | paraphrased; credited in each note; the images themselves are not in the repo |

None of the Tagalog has been checked by a teacher yet.

---

## Roadmap

The full project record (timeline, what is built, decisions with reasons, open items and links) is in **[`Planning/`](Planning/README.md)**.

- ~~**Drill generator**~~ done: `tools/make_drills.py` writes `drills/`. Next: an app room that reads the drill notes.
- **More regional wings**: ~~Bisaya~~ done (213 words, `rehiyon/bisaya/`); ~~Waray~~ done (109 words, `rehiyon/waray/`); Ilocano next.
- **More open data** (see `Pinagmulan` and the research notes): Wiktionary words via kaikki.org, Wikidata facts and NHCP markers by PSGC code, Lingua Libre recordings. They need a network that reaches those sites, so they wait for `fetch_sources.py` to grow on the PC.
- **Your own seals**: replace proposed station images with real memories.
- **Vlogger transcripts**: mine NoteGPT transcripts of Filipino vlogs for everyday phrases, without adding the videos themselves to the vault.
- ~~**Marxist and labour wing**~~ done (library, labour words, ideas, S10 Praxis, the labour arc on the timeline, two reading lessons, debates B08 to B10). Next: more Tagalog workers' texts as reading lessons when a public-domain copy turns up.
- **Public edition**: a stripped copy without the private folders.

---

## Glossary

| Tagalog | Meaning | In this project |
|---|---|---|
| *Diwa* | mind, spirit | the vault as a second brain |
| *Tahanan* | home, hearth | the project, the vault, the home room |
| *Kapayapaan* | peace | the subject of everything |
| *Pagsasanay* | practice | the drill room |
| *Hurno* | oven, forge | the verb forge |
| *Tinig* | voice | listen-and-speak room |
| *Aral* | lesson, study | study guides |
| *Parirala* | phrase | phrase bank room |
| *Pugad* | nest | nested places room |
| *Balarila / Salita* | grammar / word | the reference rooms |
| *Kultura · Diplomasya · Kuwento* | culture · diplomacy · story | the three reading wings |
| *Hapag* | dining table | the food map |
| *Rehiyon* | region | regional languages wing |
| *Kain tayo!* | Let's eat! | the food wing's motto |

---

*Maligayang pag-aaral.* Happy studying.
