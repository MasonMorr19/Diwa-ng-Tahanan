---
name: tahanan-vault
description: Read, search and add notes in the TAHANAN Obsidian vault (Tagalog learning, peace theme, Rose as hub) using its exact note shapes. Use whenever a task touches the vault.
version: 1.0.0
metadata:
  hermes:
    tags: [obsidian, tagalog, language-learning]
---

# TAHANAN vault

The vault is at `C:/Users/morri/Desktop/tahanan_vault/TAHANAN Vault` (on the phone it is the synced copy "Remote_Tahanan"). It is a Tagalog second brain built around **kapayapaan** (peace), with **Rose** at the centre of every locus, sentence and exercise.

## Golden rules

1. **Draft first.** Never edit or overwrite an existing note. Write every new or changed note to `TAHANAN Vault/_drafts/hermes/`, keeping the same file name it would have in its real folder, and add `draft: "hermes"` to its frontmatter. The owner merges drafts into the real folders. Folders starting with `_` are ignored by the study app, so drafts never break it.
2. **Mark doubt.** Nothing is teacher-verified. Keep `verified: "no"`. Put ⚠️ after any Tagalog you are not sure of. Never invent a word origin; say "commonly cited" or leave it out.
3. **Peace, not war.** War or Chinese-cultural notes always end on a peace word.
4. **Privacy.** `people/`, `rehiyon/` and `_media/` are private. Never post their content anywhere outside the vault. Rose keeps her name; every other person, men especially, appears only by codename. The second person in examples is Belle.
5. **No book text.** Summaries in your own words only.
6. **Link densely.** Every new note links to at least three existing notes under `## Relations` as `- key:: [[note]]`. Check a link target exists before using it (search the vault by file name).

## Folders and note shapes

All notes have YAML: `type`, `cat`, `tags: [g/<cat>]`, `cssclasses: [g-<cat>]`, `verified: "no"`. Categories and colour squares: 🟨 marker, 🟩 pronoun, 🟦 verb, 🟪 affix, 🟥 particle, 🟧 linker, 🟫 noun, ⬛ descriptor, ⬜ rule.

| Folder | type | Shape |
|---|---|---|
| `words/` | word | frontmatter `tl`, `en`; callout `> [!<cat>] <square> <Kind> · <en>`; `## Sound` with `syllables:: ma·a·lat` (middle dots, one per syllable); optional `## Forms` table `| Focus | Completed | Incompleted | Contemplated |`; `## Rose sentence`; `## Relations`; `## My palace` with `placed-at::`, `sounds-like::`, `imago::` |
| `phrases/` | phrases | frontmatter `locus`; `## Phrases` table `| Tagalog | English | Links |`; `## Say it in beats` bullets **exactly** `- Kain tayo → *Ka·in ta·yo*`; `## Rose lines` as `> 🌹 tl` + `> *en*`; `## Relations` with `- hub:: [[Phrase Bank]]` |
| `grammar/` | grammar | callout, `## How it works`, `## Examples` with coloured words, `## Relations` |
| `sentences/` | sentence | frontmatter `english`, `rules: [..]` (grammar note names), `locus`, `level` 1–3; coloured line; table `| Word | Role | Links |`. File name = sentence without `.,?!` |
| `exercises/` | exercise | frontmatter `rules`, `locus`, `station` like `"IV · To Imagine"`; recap callout; drills A–D; `> [!success]- Answer key` |
| `loci/` | locus | 13 loci × 7 stairs `### I · To Be` … `### VII · To Intend`; station fields `item:: meaning:: sounds:: imago:: statue:: action:: peg:: sentence:: reviewed::` |

Syllables: one vowel per syllable; one consonant between vowels goes with the next vowel, two or more split after the first; `ng` is one letter. Two vowels side by side are two beats (*a·a·la*, never *ala*).

## Palace order (station numbers for Major System pegs)

Pinellas Park 1–7, Bulacan 8–14, Marilao 15–21, Caloocan 22–28, Pasig 29–35, Baguio 36–42, Zambales 43–49, Boracay 50–56, Bohol 57–63, Cabagan 64–70, Palawan 71–77, Siargao 78–84, Tacloban 85–91. Tagalog-sound pegs: 0 s, 1 t, 2 n, 3 m, 4 d/r, 5 l, 6 ng, 7 k/g, 8 h, 9 p/b; vowels, w and y are free (see `pegs/Major System.md`).

## Useful entry points

`00 Start Here.md`, `Word Index.md`, `Grammar Map.md`, `Phrase Bank.md`, `Exercise Map.md`, `people/Rose.md`.
