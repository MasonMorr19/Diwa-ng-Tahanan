# AGENTS.md — Diwa ng Tahanan (Tagalog Mind)

Guide for coding agents (Codex, Claude Code, …). The README is the full manual; this is the short version.

## What this is
A Tagalog learning project centred on peace (*kapayapaan*) and on Rose, the hub every note ties back to.
`TAHANAN Vault/` is an Obsidian vault (the master copy). Everything else is generated from it.
Sister project: **BashTat-Palace** (Bashkort, Tatar and Turkish Minds), a separate public repo.

## Layout
- `TAHANAN Vault/` — the vault: `words/`, `grammar/`, `sentences/`, `loci/` (palace stations), `pook/` (places inside places), `exercises/`, `rasad/`, `kultura/`, `rehiyon/` (private), `people/` (private), `_data/` (generated).
- `app/` — the study apps. `app/build_data.py` turns the vault into `app/data/app_data.json`/`.js`. Browser app `app/web/index.html` + `rooms.js`. Streamlit `app/streamlit_app.py` (private, local only).
- `tools/` — generators and checks (`vault_health.py`, `hidden_links.py`, `build_phone.py`, `butas/`, `saksi/`, `tingin/`, `larawan/`, `storymap/`, `monthsary/`, `phone/VERSION`).
- `Planning/` — timeline, decisions, open items. `docs/plans/` — build plans. `hermes/` — agent skills. `Share/` — public starter kit.

## Run the checks before you say "done"
```sh
python3 tools/vault_health.py
python3 tools/hidden_links.py --check
python3 app/build_data.py
python3 -m unittest discover app/tests
python3 -m unittest discover tools/monthsary
node app/tests/smoke.js      # needs playwright + Chromium
node app/tests/fit.js
node app/tests/overlap.js
```
Generators with `--check` (run the generator, then `--check`): `tools/storymap/build_storymap.py`, `tools/larawan/make_prompts.py`, `tools/saksi/make_corpus.py`, `node tools/tree/poster.js`.

## Rules
1. **The vault is the master.** Never hand-edit generated files (`app/data/*`, `app/web/tahanan-app.html`, `_data/` outputs); change the source and rerun the generator. Generators are idempotent (fixed seeds).
2. **Small steps.** One idea per commit, a branch and PR per change, merge only when the Health check and App workflows are green.
3. **Update `README.md` in the same PR** as any change to what the vault or app can do.
4. **Privacy.** `people/`, `rehiyon/`, `_media/`, personal lines and the Tingin room stay out of any public copy (`tools/build_phone.py --public` scrubs them). Real people other than Rose appear only under codenames; ask the owner before adding any real person's or institution's name.
5. **Sources.** Confirm a language or culture fact in two independent sources; say where each claim comes from. Keep `verified: "no"` and ⚠️ until a teacher or dictionary confirms the Tagalog. No copied book text: summaries in our own words.
6. **Peace first.** Every war or conflict thread ends on a peace word, and every note reaches Rose within 3 steps (`## Relations` ends with `- person:: [[Rose]]` or a link that reaches her).
7. **Offline first.** No CDNs; the app must work behind a VPN on an old laptop. Desktop layouts use most of the screen width; phones may collapse to one column; keep Tagalog text large.
8. **Shapes the app reads** (don't change without updating `build_data.py`): loci headings `### I · To Be` … `### VII · To Intend`; exercises `rules`/`locus`/`station` + `> [!success]- Answer key`; phrase tables `| Tagalog | English | Links |`.
9. **Phone copy.** Each app change bumps `tools/phone/VERSION` via `python3 tools/build_phone.py`; commit that file.
10. **Long jobs on the PC** (audio, pictures) run in a visible titled window with progress and time left.
11. **Git.** Work on your own branch and open a PR; never push to `main`, never force-push, never commit secrets, tokens or private texts.
12. Ask before anything that can't be undone or goes public.
