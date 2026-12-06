# Tatoeba sentence data

`tags.tsv` holds 9,030 English-Tagalog sentence pairs from [Tatoeba](https://tatoeba.org), licensed CC BY 2.0 FR.
Columns: tgl_id, eng_id, tagalog, english, grammar (comma list of vault grammar notes), words (comma list of vault word notes).
Sentence pages: https://tatoeba.org/en/sentences/show/<id>

Source export: English-Tagalog pairs, 2021-03-26 (copy in the public GitHub repo JohnAllen/tato).
Tags were added by a pattern script on 2026-12-06 and are not checked by a person.
The vault notes that use these rows are in `sentence-bank/` and the hub `Sentence Bank.md`.
