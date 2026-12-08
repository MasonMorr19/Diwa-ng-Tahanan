# Lab runbook: putting the downloaded models to work

*Written 2026-12-08, ready to start 2026-12-11. Goes with `/mnt/project-files/plans/next-week-2026-12-14.md` (the ideas). This file is the **how**: files, data shapes, commands, tests and "done when" checks for each step.*

Rose binds everything. Every new note is 3 steps or fewer from Rose. Every war or conflict thread ends on a peace word.

---

## 0. What is on the PC now (measured 2026-12-08)

| Tool | Size | Speed on the PC | Good for | Not for |
|---|---|---|---|---|
| **RoBERTa-Tagalog large** (jcblaise, CC BY-SA 4.0) | 2.5 GB (1.2 GB duplicate) | loads 22 s, 0.6 s a sentence | fill-the-gap, naturalness | chatting, translating |
| **Whisper small** (faster-whisper, MIT) | 0.45 GB | a few seconds a sentence | the coach, minimal pairs | judging accent like a person |
| **sd-turbo** (Stability, non-commercial) | 4.8 GB | 32–53 s a picture | pictures at night, offline | opposites (drops half the scene) |
| **FLUX.1-schnell Space** (online, your HF login) | 0 GB | 16 s a picture | opposites, rerolls | more than about 5 GPU minutes a day |
| **Qwen3 4B** (Ollama) | 2.3 GB + 3.4 GB program | about 2.5 words/s | English-side drafts (BashTat story outlines, summaries) | **Tagalog facts**: it said *ng* means "my" |
| **LaBSE** (not yet downloaded) | 1.8 GB | fast | OCM sorting, the Tatar/Bashkir tree | — |

**Test results that shape the plan:**
- "Pumunta ako ___ palengke" → *sa* 88%.
- "Bumili ako ___ isda" → *ng* 99%.
- "Binigyan ___ nanay ang bata ng rosas" → *ng* 59% / *ni* 40%. Two answers can both be right.
- "Maganda ___ umaga" → *ang* 79%. This is the counterexample: the real phrase is *Magandang umaga*, so the gap must be a **whole word chosen from a confusion set** (*maganda / magandang*), not a bare marker slot.

---

## 1. The one pattern every step follows: "PC lab → JSON → app"

Heavy models never run in CI or on the phone. Each step has the same shape:

```
tools/lab/<step>.py           runs on the PC (python tools/lab/<step>.py), uses a model
  -> TAHANAN Vault/_data/lab/<step>.json   committed; small, plain JSON; carries model name + date
  -> app/build_data.py add_lab()           reads it into data.lab.<step> (nothing if missing)
  -> app/web/rooms.js                      the room or drill uses it offline (PC and phone)
tools/lab/<step>.py --check   in health.yml: checks the JSON's shape and rules WITHOUT the model
app/tests/test_lab_<step>.py  fake model (like test_ocm_sort.py), so CI never downloads anything
```

Every lab JSON starts with:
```json
{"model": "jcblaise/roberta-tagalog-large", "made": "2026-12-11", "tool": "butas", "version": 1, "items": [...]}
```

**Shared helper `tools/lab/common.py`** (step 1.0, first PR):
- `load_fillmask()`, which caches the pipeline and pins `top_k`.
- `pll(sentence)`, the pseudo-log-likelihood: hide each token in turn and sum the log-probabilities. This is what lets us score *whole* candidate words and multi-token words.
- `write_json(path, tool, model, items)`, which writes with sorted keys and a fixed order (idempotent, rule 14).
- `PRIVATE = {"tingin", "pinsan_lab"}`, the collections the public phone copy must drop (see 1.6 and 1.7).

**One fix to `tools/build_phone.py make_public()`, done in the same first PR:** drop `data.lab.tingin` and `data.lab.pinsan` and any note under `tingin/`. Assert that none of their strings are in the public data, the same way `PRIVATE_WORDS` works today.

**How the PC runs a step:** I push the branch. You (or Remote Control) fetch the changed files from GitHub into `tahanan_vault`, run `python tools/lab/<step>.py`, and commit the JSON from `Desktop\dnt_git` to the working branch. Then I open, check and merge the PR and republish the phone copies, patching only the base files when the audio bundles are unchanged.

---

## 1.1 Butas: fill the gap with smart wrong answers (RoBERTa) · PR 1–2

**Goal:** a drill where the wrong answers are the ones a Tagalog learner would really be tempted by.

**Confusion sets** (`tools/lab/butas_sets.py`, hand-written, 2 sources each for every rule):

| Set | Candidates | Rule it trains | Sources to cite |
|---|---|---|---|
| markers | ang · ng · sa · si · ni · kay · nina · kina | which noun is in focus, owner, place | Wikipedia "Tagalog grammar"; tagalog.com lessons; De Vos (facts only) |
| ng/nang | ng · nang | object/owner vs "when / so that / manner" | two of: tagalog.com, Ling, FilipinoPod101 |
| linker | *word* · *word*-ng · *word* na | *magandang umaga*, *pulang bahay*, *bahay na pula* | same as above |
| aspect | the 3 Hurno forms (*kumain / kumakain / kakain*) | time words: *kahapon, ngayon, bukas* | Hurno data (already in vault) |
| focus | actor vs object form (*kumain / kinain*) | who is in focus | Hurno data |

**Algorithm (`tools/lab/butas.py`):**
1. For each sentence in `data.sentences` with `verified` not "no" **or** `source` = Tatoeba (2,141 now), find every word that belongs to a confusion set. One sentence can give several gaps; keep at most 2 a sentence, the rarest set first.
2. For each gap, build the full sentence with each candidate and score it with `pll()`. Rank.
3. Keep the gap only if the **true word ranks 1st, or 2nd within 0.2 of the top**. Otherwise the model disagrees with the vault, so the sentence goes to `review` (often a typo, sometimes the model is wrong).
4. **Distractors** are the 3 best-scoring wrong candidates.
5. **Two answers** (*ng / ni*): when a wrong candidate scores within 0.15 of the true one **and** the pair is on an allow-list (`ng~ni`, `sa~kay`, `ang~si`), mark `also_ok` and explain why in a note field. Don't let the model decide that alone: the allow-list comes from the sources.
6. Fixed order, no randomness at build time. The app shuffles at play time with a seed from the date.

**JSON item:**
```json
{"id": "s-0412", "tl": "Pumunta ako sa palengke.", "gap": 2, "answer": "sa",
 "choices": ["sa", "ng", "kay", "ang"], "also_ok": [], "set": "markers", "score_gap": 1.7}
```

**App:** a new **Butas** mode in Pagsasanay, plus a 🕳️ button on each palace station that has a Butas item.
- Show the sentence with the gap in big type (and in Baybayin under it).
- Show 4 choices. Wrong answer → show the rule from the set, the sentence spoken by Blessica, and "also correct" when `also_ok`.
- Progress goes in `P.butas` (same Leitner boxes as the drill), counting toward the daily new-card cap.

**Tests:** fake PLL (a dictionary of scores) checks ranking, `also_ok`, at most 2 gaps a sentence, and idempotence. `--check` checks every `answer` is in `choices`, choices are unique, and no choice is empty. Then smoke, fit and overlap with the new route `#/drill?mode=butas`.

**Done when:**
- At least 600 gaps, with the true answer 1st in ≥ 85% of verified sentences, and the review list written to `lab/Butas review.md`.
- A screenshot on phone width shows the room.
- The phone V bump is published.

**Cost:** PC run about 40 min (2,141 sentences × 2 gaps × 4–8 candidates × PLL). Me: 2 PRs, about 2–3 hours.

---

## 1.2 Tunog-tama: which ⚠️ sentences need a speaker first (RoBERTa) · PR 3

**Goal:** a triage list, not a verdict. 534 ⚠️ marks are my own sentences.

**Algorithm (`tools/lab/natural.py`):**
1. For each sentence, compute the surprisal of every token (`-log p` with that token hidden).
2. Ignore names and rare words: tokens of words that are proper nouns (capitalised mid-sentence, or in `data.loci` / people names), numbers, and words whose own `pll` as a single word is very low (rare vocabulary is not unnatural grammar).
3. The score is the **mean of the 3 worst remaining tokens**. Name the worst word.
4. **Calibrate on Tatoeba sentences** (human-written): the cut-off is their 5th percentile. A ⚠️ sentence below it goes on the list.

**Output:**
- `_data/lab/natural.json`, with items `{id, tl, score, worst_word, below_cutoff}`.
- A vault note `lab/Ask a speaker.md` (type index, made-by "natural", links to each sentence note and to [[Rose]]), listing the 30 lowest with the surprising word in bold.

**App:** in Rose check, a small card: "Ask a speaker: 30 sentences, the machine's best guess at which of my sentences sound least natural."

**Done when:**
- The cut-off is printed with its Tatoeba basis.
- 5 random Tatoeba sentences are **not** flagged (a counterexample check).
- The note links back to Rose.

**Cost:** PC about 20 min. Me: 1 PR, about 1.5 hours.

---

## 1.3 Pares: minimal-pair ear trainer (Blessica + Whisper) · PR 4

**Day-1 research (me, before any code):** confirm each pair in 2 sources and write `tools/lab/pairs_data.py`.

| Pair | Meanings | Why it is hard |
|---|---|---|
| ala / aala | (memory) / will remember | doubled vowel = an extra beat |
| baka / baká | cow / maybe | stress |
| pala / palá | shovel / so, after all | stress |
| ng / nang | marker / when, so that | written differently, said the same: **ear test only for *nang* as "when"**, otherwise a reading drill |
| ulan / ulán? | to verify | |

**Risk to test first:** does edge-tts Blessica actually change stress when given *baká* with an accent mark? Record both spellings, then (a) you listen and (b) Whisper transcribes. If she says them the same, stress pairs stay a **reading** drill with the accent marks shown, and only the doubled-vowel pairs are ear pairs.

**App:** a **Pares** panel in Tinig.
1. Blessica says one of the two.
2. You tap which one you heard. After 10, you see a score.
3. "Now you say it" (coach, if running): Whisper checks whether it heard the intended word.

The texts are added to `make_audio.sweep()` so the clips exist. On the PC, `make_audio.bat` records only the new ones.

**Done when:** each pair has 2 sources, its clips play, the drill works with and without the coach, and smoke runs on the new route.

**Cost:** me 1 PR, about 2 hours, plus 30 min of sourcing.

---

## 1.4 Coach upgrades (Whisper) · PR 5

1. **Practise list:** words Whisper was unsure of (< 50%) go to `P.coach.unsure` with a count. A "Practise these 5" button plays each word slowly with Blessica, then listens.
2. **Duet mode:** in Usapan short dialogues, Blessica reads speaker A and you say speaker B.
3. **Model choice in the page:** when `/ping` says `small`, show "for more accurate Tagalog, run `coach.bat --model medium`". That is about 1.5 GB more; ask the user before downloading it.

**Done when:** the coach test with a fake Whisper covers the list, and a Playwright run with a fake microphone and fake coach shows all three.

**Cost:** 1 PR, about 2 hours.

---

## 1.5 OCM map: run the sorter, colour the tree (LaBSE) · PR 6

1. **PC:** `python tools/tree/ocm_sort.py` downloads LaBSE (1.8 GB, ask before; 34.7 GB free) and writes `ocm_suggestions.json` + `puno/Mungkahi ng makina.md`.
2. **Commit both.** Add `--check` (schema only) to health.yml.
3. **Heat map:** `tools/tree/poster.js` gets a `heat` option, where each bough is shaded by `filled / target` from `tree.json`. Draw it as a second view `#/puno/heat`. The **"no good home" list** becomes the candidate list for new OCM twigs.
4. **New twigs** only after you choose them. Each needs its OCM code from the public OCM list (HRAF) and 2 sources for any cultural claim.

**Done when:** the poster `--check` is still green, the heat view is screenshotted, and the "no good home" top 20 is posted to you with suggested OCM codes.

**Cost:** PC about 15 min. Me: 1 PR, about 2 hours.

---

## 1.6 Tingin ng Dayuhan, the outsider's gaze (Anthropology set) · PR 7 · PRIVATE

**Ground rules:**
- The dataset is Apache-2.0, but it is drawn from colonial-era books: about 1,000 rows use "savage" or "primitive", and about 1,050 are skull measurements.
- We use **only Philippine rows**, never the skull or racial rows, and it lives in the **private copy only** (your decision 2026-12-08).
- Every row is shown as a quote from an outsider, never as a fact.

**PC step `tools/lab/tingin.py`:**
1. Load the parquet with `datasets` (or `huggingface_hub.hf_hub_download`). Keep `data_statue == "clean"`.
2. Keep rows whose text matches a keyword list:
   - Philippin*, Tagal*, Filipin*, Luzon, Visaya*, Mindanao, Igorot, Ifugao, Bontoc, Moro, Manila, Pampang*, Ilocano, Negrito/Aeta (handle with care), barangay, datu
   - **or** with LaBSE similarity to the Philippine-related OCM twigs ≥ 0.45
3. **Drop** any row matching a harm list: skull, cranial, cephalic, race*, "savage", "primitive", "inferior". Keep a count of dropped rows for honesty, but never their text.
4. Write `_data/lab/tingin.json`: `{idx, type, input, output, ocm, kept_because}` (dataset row index for citation).

**Vault:** for each kept row (about 140, maybe fewer), a note `tingin/<idx>.md` (type `gaze`, private), with these sections:
- **Old eyes:** the quote plus "learningarena/Anthropology row idx N".
- **What it misses (emic):** a sourced answer (Enriquez for kapwa/loob/hiya; PSA/NCCA/historians for facts), 2 sources, or left as a question.
- **OCM:** the code.
- **Back to Rose:** one line.

The hub `tingin/Tingin ng Dayuhan.md` explains the room's purpose (reflexivity, rule 9).

**App:** a **Tingin** room, private only. Card front: the old sentence. You choose **"Emic or etic?"** and **"What would Rose say?"** (free text, saved). Then the sourced view.

**Phone:** `make_public` drops `tingin`, with an assert.

**Done when:** the harm list leaves 0 matches in kept rows, the public build asserts no `tingin` text, and every note links to Rose.

**Cost:** PC about 10 min. Me: 1–2 PRs, about 3 hours plus sourcing time.

---

## 1.7 Mga Pinsan, cousin cards (translation sets) · PR 8 · PRIVATE

1. **PC `tools/lab/pinsan_import.py`:**
   - Load the Bikol (103, Apache-2.0), Waray (508, no licence) and Cebuano (508, no licence) word lists.
   - From the 105k Tagalog–Cebuano set (no licence), keep **only pairs whose Tagalog side equals one of our own sentences** (exact match after `audio_key()` normalising). Expect a few hundred.
2. **Output** `_data/lab/pinsan.json`: `{tl, ceb?, bcl?, war?, from: [dataset names], checked: false}`.
3. **Checking (me, with WebFetch on kaikki.org):** a word becomes `checked: true` only when kaikki or the 1905 phrasebook agrees. Checked words graduate into real `rehiyon/` notes through the existing generators. Unchecked ones stay as ⚠️ candidates in the room.
4. **App:** in Rehiyon, a **"Three cousins"** card: Tagalog → Bisaya · Bikol · Waray, with a badge per word (✓ checked / ⚠ candidate). Start with the peace family: *kapayapaan* (Tag), *kalinaw* (Ceb), *katoninongan* (Bik?), *kamurayawan* (War?). All to verify.
5. **Sound patterns:** a small script counts letter changes between checked pairs. The page says "patterns in this list" and shows one counterexample for each pattern.

**Done when:** the public build drops it (assert), every shown word has its badge, and the peace family is complete or marked.

**Cost:** PC about 5 min. Me: 2 PRs, about 3 hours plus checking.

---

## 1.8 Pictures, part two · user-run

- **Opposites online:** `python tools/larawan/generate.py --online --only opposite --limit 5`, 5 at a time, until the quota message. About 16 s each. The free GPU minutes cover roughly a day's worth.
- **The rest on the PC:** `larawan.bat`, 5 at a time, skipping what exists. That's 172 to go, about 2.5 hours total.
- **Push every 10** (your rule), from `Desktop\dnt_git` to the working branch. Then I merge and republish the phone (`larawan/` patch only).

---

## 1.9 Qwen and Kimi: where they fit

- **Qwen (local):** English-side jobs only, such as a BashTat story outline, a summary of an English article, or quiz questions about an **English** text. It never writes Tagalog that goes into the vault.
  - Prompt files live in `tools/lab/prompts/` so the same question can be asked again (repeatable).
  - Or uninstall it to free 5.7 GB. Your call.
- **Kimi (kimi.com, browser):** long public-domain texts (Starr 1909 riddles, Tolentino 1907).
  - Ask for theme indexes and candidate riddles/verses with page references.
  - Bring back the list: I verify each against the Gutenberg text before anything becomes a note. Templates go in `tools/lab/prompts/kimi_*.md`.
- **"Second opinions" rule:**
  1. Ask two AIs.
  2. Where they disagree, that's the research question.
  3. Find 2 real sources.
  4. A Notion comment records the disagreement.

---

## 1.10 BashTat palace: the same tools, other languages · week of 12-14

**Day-1 checks (me):**
1. Whisper language list: `tt` Tatar, `ba` Bashkir.
2. MMS-TTS `tat` / `bak` model cards and licences.
3. LaBSE language list (is Bashkir in?).
4. Tatoeba sentence counts for tat and bak.
5. Mozilla Common Voice for both (licence CC0).

**Then:**
- Reuse `make_audio.py` with a `--engine mms` option for languages with no Microsoft voice.
- Run the ear contest with Tatar lines.
- Plant the OCM tree with the same 34 boughs so both trees can stand on one poster.
- Build the **Peace Gate** room: *kapayapaan ↔ тынычлык ↔ тыныслыҡ* (each in 2 sources).

**Decisions only you can make:** base app, new repo or a wing, and the five on the hand.

---

## 2. Order and calendar (from 2026-12-11)

| Day | Me (cloud) | PC (you or Remote Control, 0 Claude usage while running) | You decide |
|---|---|---|---|
| Thu 11 | 1.0 common + private hook (PR), 1.3 sourcing, 1.1 Butas PR 1 | fetch files, run `butas.py` | LaBSE download OK? |
| Fri 12 | Butas PR 2 (app), 1.2 natural PR | run `natural.py`, opposites online | — |
| Sat 13 | 1.3 Pares PR, 1.4 coach PR | `make_audio.bat` (new pair clips), pictures | stress pairs ear or reading? |
| Sun 14 | 1.5 OCM map PR; BashTat day-1 checks | `ocm_sort.py` | new OCM twigs; BashTat base app |
| Mon 15 → | 1.6 Tingin, 1.7 Pinsan, BashTat skeleton | `tingin.py`, `pinsan_import.py` | which rows/words to promote |

**Size guess (Fermi):** 8–10 PRs at 1.5–3 hours each, which works out to 2 PRs a day. Each PC run is 5–40 min at zero Claude usage. My usage is mostly code + tests, with screenshots at phone width only (rule 15).

## 3. Rules every step keeps

- **Sources:** 2 independent sources before a cultural or language fact. Model output is never a source.
- **Privacy:** private collections are asserted out of the public build. Never paste private notes into a cloud AI.
- **Idempotent generators** with `--check` in health.yml, and fake-model tests in CI.
- **README updated in the same PR.** Memory and Notion progress notes.
- **Release:** both phone copies republished with a version bump after each PR. Audio bundles are deterministic, so a patch of base files + `larawan/` is enough unless the audio changed.
- **Fail loudly:** asserts over silent skips, and md5 checks when copying to the PC.

---

## 4. Merged in from the PC's plan (`Desktop\tahanan_vault\NEXT_WEEK_IMPLEMENTATION.md`, same day)

The two plans agree on the pattern and the privacy rules. These items are only in the PC plan and now belong here too:

- **Ikalawang Tinig, a second voice:** Meta's MMS Tagalog voice (`facebook/mms-tts-tgl`, about 145 MB, CC-BY-NC) next to Blessica. A 🔁 button plays both, so the ear learns two speakers. It needs `make_audio.py --engine mms`, about 40 min to record everything on the PC, and its own bundles in the phone build. Ask before downloading.
- **"Pick the version that helps me remember":** in the Larawan gallery, keep both the PC and the online version of a picture, and let you choose. The choice is saved in `index.json`.
- **Three witnesses for new sentences:** a draft (Kimi or Claude) → RoBERTa naturalness + the grammar rules + LaBSE meaning check → your approval. A sentence stays ⚠️ until a speaker confirms it.
- **NLLB (2.5 GB):** listed on the PC as an optional translator for cousin candidates. Ask first. A machine translation is never a source, only a pointer.
- **Phone pictures and audio packs:** already DONE on 2026-12-08 (V_2.46 audio, V_2.47 pictures).
- **Already on the PC:** the Anthropology file in the git-ignored `_inbox\hf\` (checksum checked); ffmpeg, scipy and soundfile are present.

Peace word for the plan: *pag-unawa* (understanding).
