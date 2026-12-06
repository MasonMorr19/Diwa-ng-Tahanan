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
| **Tahanan** | Rose at the centre, your 13 loci around her, Pasig (her home) marked. Click a place to walk its seven stations, see Rose's image and each station's seal (statue, action, peg, sentence), and open the exercise that lives there. *Walk the palace* tours every locus from Pasig and back; *Walk this locus's stairs* climbs the seven stations, and can say each word aloud. |
| **Pagsasanay** | Sentence drill with spaced repetition: five boxes, a sentence you know waits longer, one you miss comes back tomorrow. Three modes: Tagalog → English, English → Tagalog, and *build the sentence* from shuffled words. Filter by rule, by locus, by Rose or by peace words. Keyboard: space to show, 1 / 2 / 3 to grade. |
| **Hurno** (verb forge) | Every verb root with a Forms table, as a focus × aspect grid (completed, incompleted, contemplated) with Baybayin under each form and 🔈 to hear it. *Quiz me* hides about half the forms for you to forge. |
| **Tinig** (listen and speak) | Hear a sentence, say it back, and the microphone scores how close you were (Chrome or Edge). *Shadow* plays it and listens straight after. Pick a Filipino voice and a slower speed; on Windows, add the Filipino voice under Settings › Time & language › Speech. |
| **Exercises** | All exercise notes, with a box to write answers in (saved), the answer key folded until you want it, and a *done* tick. |
| **Pugad** (nested hearth) | Zoom from the world to the country, island, province and finally the loci, the way Bizhbulyak sat inside Ufa inside Bashkortostan. |
| **Mapa** | The real places on a map (needs the internet; without it you get a plain chart). Lines run home to Pasig. |
| **Mga Peg** | The Major System with English sounds and Tagalog sounds side by side. Type a word for both numbers and its Baybayin; type a number to find vault words that carry it. |
| **Baybayin** | Type anything and see it in Baybayin (modern or old style), then a four-choice reading quiz from your own words. Install the free *Noto Sans Tagalog* font if you see boxes. |
| **Kultura** | Story, culture and side-wing notes, with their vocabulary tables. Fills up as notes arrive in the vault. |
| **Balarila / Salita** | Every grammar note and word note, searchable. Wikilinks open the linked note. |
| **Rose check** | Which notes lead back to Rose, through which links, and which are still loose. |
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
* Rose's palace order and her image for each place come from the table in `people/Rose.md`.

## Publishing on GitHub later

`data/` and `progress.json` are listed in `.gitignore`, so only the code and your notes are shared,
and anyone can rebuild the data. Before you publish, decide whether `people/` and personal notes about
Rose and Belle should stay private; you can move them out of the folder you publish.

## Rebuilding the classic modules

`web/tahanan-app.html` is made from your original `tahanan-app.html` by
`python tools/patch_classic.py path/to/tahanan-app.html`. Run it again if you change the original.
