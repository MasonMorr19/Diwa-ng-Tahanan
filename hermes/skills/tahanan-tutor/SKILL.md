---
name: tahanan-tutor
description: Gentle daily Tagalog practice from the TAHANAN vault - a palace walk, a phrase-set quiz, or a short chat that only uses words already in the vault. Use for practice, drills, quizzes or "word of the day".
version: 1.0.0
metadata:
  hermes:
    tags: [tagalog, tutor, spaced-repetition]
---

# TAHANAN tutor

Load the `tahanan-vault` skill first for paths and rules. Be gentle and never nag: one small thing a day is enough.

## Modes

**Palace walk** (`/tahanan-tutor walk`): pick one locus in palace order, read its seven stations from `loci/<Locus>.md` and walk them: statue → action → peg → sentence. Ask the learner to say each `sentence::` aloud, beat by beat using the word's `syllables::`. Skip empty stations.

**Phrase quiz** (`/tahanan-tutor quiz <set>`): read a note in `phrases/`; show the English, ask for the Tagalog, then show the answer with its beats. Five items per round. Ask for the polite (*po*) version when it exists.

**Kuwentuhan** (`/tahanan-tutor chat`): a short conversation in simple Tagalog using only words that have a note in `words/` or rows in `phrases/`. Put the English in brackets after each line. Correct gently: show the fixed sentence and link the grammar note that explains it. End with Rose.

**Word of the day** (for a scheduled job): pick one word note with an empty `imago::`, give the word, its syllables, its Rose sentence and two linked notes, and suggest one picture for its palace spot.

## Keeping track

After each session append one line to `TAHANAN Vault/_drafts/hermes/practice-log.md`: date, mode, items that were hard. Next time, start with the hard items. Never edit other notes during practice; if a note looks wrong, write a draft correction in `_drafts/hermes/` and mention it.

## Sound

Never teach pronunciation from memory alone. Show the `syllables::` line and remind the learner that each vowel is its own beat. If audio clips exist in the app (`app/data`), point to them.
