# Diwa ng Tahanan · the app

Your Obsidian vault is the mind. This folder is the body that lets you practise with it.
You write in **TAHANAN Vault** in Obsidian. One script reads every note and turns it into the data
that two apps run on. Nothing here ever changes your notes.

```
tahanan_vault/
  TAHANAN Vault/        the mind: you edit this in Obsidian
  app/                  this folder
    build_data.py       reads the vault, writes data/, runs the Rose check
    data/               app_data.json and app_data.js (rebuilt every run, safe to delete)
    web/index.html      the browser app: Rose's palace, drill, exercises, grammar, words
    web/tahanan-app.html  your six classic modules, now reading the vault and saving locally
    streamlit_app.py    the same app in Streamlit, with progress saved to progress.json
    run_browser.bat / .sh     rebuild + open the browser app
    run_streamlit.bat / .sh   open the Streamlit app
```

## Every day (Windows)

1. Write or change notes in Obsidian as usual.
2. Double-click **run_browser.bat**. It rebuilds the data from the vault (overwriting the old copy)
   and opens the app in your browser. That's it.

Prefer Streamlit? Double-click **run_streamlit.bat**. The first time it installs Streamlit
(one minute); after that it just opens. It rebuilds from the vault by itself whenever a note changed.

On a Mac or Linux, use the `.sh` files instead (`sh run_browser.sh`).

## What you need

* **Python 3.8 or newer** from [python.org](https://www.python.org/downloads/). Tick "Add Python to PATH"
  when installing. The browser app needs nothing else.
* **Streamlit**, only for the Streamlit app. `run_streamlit` installs it for you
  (or: `python -m pip install -r requirements.txt`).

## A real Filipino voice

Browsers other than Microsoft Edge have no proper Filipino voice, and Google's voice runs syllables together (it says *ala* and *aala* the same).
Double-click **make_audio.bat** once. It records every word, word form, sentence and syllable in your vault with Microsoft's free neural
Filipino voice (Blessica; `make_audio.bat --voice angelo` for the male voice) into `TAHANAN Vault/_audio/`. It needs the internet only while
it records (about 700 short clips, a few minutes, around 10 MB). After that the app plays the recordings everywhere, offline, and they travel
with the vault when you zip it. Run it again after adding notes; only the new text is recorded.

In **Tinig**, *Pantig · by syllable* says a word or sentence one syllable at a time and lights up each beat, so a doubled vowel (a·a·la) or a
hyphen's glottal stop (pag-ibig) is heard as its own beat. `_audio/` is private like `people/`: keep it out of any public copy if you prefer.

## Moving your mind to another computer

1. Zip the whole `tahanan_vault` folder (right-click → Send to → Compressed folder).
2. Unzip it anywhere on the other computer.
3. Open `TAHANAN Vault` in Obsidian (*Open folder as vault*), and double-click `app/run_browser.bat`.

Your practice progress lives in the browser (or in `app/progress.json` for Streamlit).
To carry it along: in the browser app, click **export progress** at the bottom of the page, put the
`progress.json` file in the `app` folder, and on the new computer click **import progress**.
The Streamlit app reads that same file, so progress moves between the two apps as well.
The Streamlit app is for you alone: it runs on your own computer and is never hosted. It has the same rooms except the microphone scoring; for sound there, run `py -m pip install gTTS` once.

## What the apps do

| View | What it is |
|---|---|
| **Tahanan** | Rose at the centre, your 24 loci around her, Pasig (her home) marked. Click a place to walk its seven stations, see Rose's image and each station's seal (statue, action, peg, sentence), and open the exercise that lives there. *Walk the palace* tours every locus from Pasig and back; *Walk this locus's stairs* climbs the seven stations, and can say each word aloud. On a wide screen the wheel stays in view while you read the stations; on a phone the loci are also a list of buttons under it. The *lanterns lit* tile opens the next seven dark seal sentences, starting at Pasig: practise one and its lantern lights. |
| **Pagsasanay** | Sentence drill with spaced repetition: five boxes, a sentence you know waits longer, one you miss comes back tomorrow. Three modes: Tagalog → English, English → Tagalog, and *build the sentence* from shuffled words. Filter by rule, by locus, by Rose or by peace words. Keyboard: space to show, 1 / 2 / 3 to grade. **A day's practice** is every review that is due plus a few new cards (10 by default; *New cards a day* sets 5 to 30 or no limit). New cards come Rose first, then the easier and shorter lines. *Lingguhan · your weeks* under the drill shows how many new Tagalog words you met each week for the last 12 weeks, and how many you know well (box 3 or higher). Days start at your own midnight. One-word lines sit in the *Words* deck, not with sentences. After *Show*, a line names the rule behind the card with a link to it. |
| **Hurno** (verb forge) | Every verb root with a Forms table, as a focus × aspect grid (completed, incompleted, contemplated) with Baybayin under each form and 🔈 to hear it. *Quiz me* hides about half the forms for you to forge. *More forms* adds the recent past (ka- + first syllable), the plain form and a command for simple -um-, mag- and ma- roots (⚠ worked out, not yet checked by a speaker). *Time-word quiz* gives kahapon, ngayon or bukas and asks for the matching form. |
| **Tinig** (listen and speak) | Hear a sentence, say it back, and the microphone scores how close you were (Chrome or Edge). *Shadow* plays it and listens straight after. Pick a Filipino voice and a slower speed; on Windows, add the Filipino voice under Settings › Time & language › Speech. Short lines come first (or pick a level), and after you speak each word of the sentence shows what the microphone heard under it: ✓, the word it heard instead, or — if it heard nothing. |
| **Aral** (study guides) | Each guide in `study/`: its goal and minutes, the canvas map drawn in the app (drag, zoom, click a card to open the note), tick-off tasks that are saved with your progress, the *Check yourself* questions as fold-outs, and the beats you can hear whole or syllable by syllable. *Next task* jumps to the first box you have not ticked. *Practise it* at the end offers the guide's exercises, a drill for each rule it teaches, and the next unfinished guide. |
| **Parirala** (phrase bank) | Every set in `phrases/`, each phrase with 🔈, ·a· (by syllable), its beats and links to its words, plus an English-first quiz. Opens one set at a time (the last one you used); *Every phrase* lists them all under set headings. *Casual and polite* comes from the vault's Phrase Bank: everyday phrases by situation, with the polite *po* version in its own column. |
| **Links between rooms** | A grammar note offers *Drill N sentences that use this*, its exercises and its study guides. A word lists the sentences that use it (by link or by any of its forms), with *Drill these*, a jump to Hurno for verbs, and the phrase sets it appears in. Hurno can drill every sentence with the root. `#/drill?word=kain` drills one word's sentences. |
| **Exercises** | All exercise notes. Fill-the-blank items (`___`) become boxes the app marks right or wrong against the answer key (the `**A**`, `**B**` sections, numbered to match), showing the right word and the key's note after *Check*; items the key can't be read for safely stay unmarked. Other parts have a box to write answers in (saved), the answer key folded until you want it, and a *done* tick. The room opens on the first exercise you have not finished; filter the list by locus or rule; *Mark as done* offers the next one. Baybayin practice is numbered B. |
| **Pugad** (nested hearth) | Zoom from the world to the country, island, province and finally the loci, each place nested inside a larger one. Each circle shows how many lanterns are lit inside it (🏮 lit/all). |
| **Mapa** | Your real places on an interactive map of the Philippines that lives inside the app (Leaflet and Natural Earth province shapes in `web/vendor` and `web/map`), so it works with no internet and behind a VPN. Drag, zoom, hover a province, click a place; gold lines run home to Pasig; *Fly to Pinellas Park* crosses the ocean. An optional online background (Esri satellite, terrain or quiet grey) can be picked from the Background menu; the built-in map stays the default. Under the map, a **history timeline** collects every vault note with a `year` (and `locus`): a slider walks through the years and clicking an event flies to its place. *Fly to* lists every locus; the how-to sits in a fold-out. *▶ Walk the timeline* steps through history one event at a time and flies to each place. |
| **Balagtasan** | Reads `balagtasan/` notes (`## Panig 1 …`, `## Panig 2 …`, `## Lakandiwa …` sections of `- *Tagalog* · English` lines). Shows both sides with audio, asks for your synthesis before the lakandiwa's, and saves both answers in `progress.teach['b:<note>']`. *▶ Play the debate* reads Panig 1 then Panig 2 line by line, lighting each line; the lakandiwa joins once you have written your synthesis. Buttons drill the peace word and both sides. *Your own Panig* is a box to write a side of your own. |
| **Mga Peg** | The Major System with English sounds and Tagalog sounds side by side. Type a word for both numbers and its Baybayin; type a number to find vault words that carry it. *The station pegs, 0 to 99* lists every peg word and the stations that use it (👑 marks a station past 99 reusing a peg); *Peg quiz* asks number → word and word → number. |
| **Baybayin** | Type anything and see it in Baybayin (modern or old style), then a four-choice reading quiz from your own words. The fonts come from the vault's _fonts folder, so no install is needed. *Trace it* shows each letter of your word big and faint to draw over with a finger or mouse. The quiz goes both ways (Baybayin → word, word → Baybayin). A short note explains how foreign names such as Rose are written by sound. |
| **Rehiyon** | Words from the other Philippine languages, starting with Kapampangan: sound, meaning, Tagalog bridge (click to open the Tagalog note), forms, example and the source picture. Filter by theme or Limbúlan season, or *Quiz me* on meanings. Reads notes with `type: regional-word` under `rehiyon/`. 🔈 reads the regional word with the Filipino voice (close, not a native speaker). The quiz also runs backwards: meaning → regional word. |
| **Kultura** | Story, culture and side-wing notes, with their vocabulary tables. Fills up as notes arrive in the vault. Notes sit on five shelves (stories; culture and ideas; history and peace; places; connection maps); working folders such as drill banks stay out. It opens on the first story. The *Loob muna* box adds *Setting and feeling* (where, who says it to whom, how it feels). |

The palace panel shows each locus's proverb from `salawikain/` (`type: salawikain`, `locus`, `tl`, `en`, `meaning`). The drill's **weak links first** box sorts cards by their note's distance from Rose (from the build's `rose_check`).
| **Balarila / Salita** | Every grammar note and word note, searchable. Wikilinks open the linked note. Balarila lists rules as a *learning path* (the order the study guides, then the exercises, first use them; A to Z is a choice), each with a plain title from its summary and *Next on the path*. Salita shows each word's drill status (word card box, sentences practised and known) and ●○ dots in the list. |
| **Rose check** | Which notes lead back to Rose, through which links, and which are still loose. A health card on top: % tied, loose notes, average steps to Rose and how many are more than 3 steps away, with *What is counted* explained. |
| **Six modules** | Genii Loci, Contraction Walk, Chain, Palace Builder, Wheels and Grammar Pegs, now using the vault's loci and chains and saving in this browser. |

## The Rose check

Every locus, person, exercise, sentence, chain and bridge note should lead back to **Rose**: either it
links to her, or it links to a note that does (up to four steps). Maps and indexes don't count,
because they link to everything. The build prints the score and lists loose notes, so you know
what to tie in next time you are in Obsidian.

## Conventions the script reads

Nothing here is required; a note without these fields still shows up.

* Frontmatter `type`: `locus`, `sentence`, `exercise`, `grammar`, `word`, `person`, `chain`, `bridge`.
* `verified: "yes"` once a teacher or dictionary has checked the Tagalog.
* Sentences: `english`, and optionally `rules: [...]`, `locus`, `level`.
* Loci: `theme`, and stations as `### I · To Be` headings followed by `item::`, `meaning::`,
  `sounds::`, `imago::`, `reviewed::` lines.
* Exercises: `rules`, `locus`, `station`, sections as `## A · …`, and the answers in a
  `> [!success]- Answer key` callout.
* Practice tables: any `## Group · [[rule]]` section with a `| # | Tagalog | English |` table.
  A link with an alias inside a cell (`[[maayong buntag (Bis)|maayong buntag]]`) stays one cell. Tables that
  also have a Bisaya, Kapampangan or other language column count last, so a proper sentence note wins a tie.
* Sentence banks (`type: sentence-bank`) give their rows the rule in `grammar:` and the links in the *Vault words* column.
  Any sentence without a `level` gets one from its length (up to 4 words = 1, up to 8 = 2, longer = 3), and one without a
  `locus` is placed at the locus whose seed words or station items it uses most. Both are marked in `auto`, and the drill
  shows an auto-placed locus as `Pasig ·?`. A short list of crude words keeps a few community-written Tatoeba lines out.
* Rose's palace order and her image for each place come from the table in `people/Rose.md`.

## Publishing on GitHub later

`data/` and `progress.json` are listed in `.gitignore`, so only the code and your notes are shared,
and anyone can rebuild the data. Before you publish, decide whether `people/` and personal notes about
Rose and Belle should stay private; you can move them out of the folder you publish.

## Rebuilding the classic modules

`web/tahanan-app.html` is made from your original `tahanan-app.html` by
`python tools/patch_classic.py path/to/tahanan-app.html`. Run it again if you change the original.
