# Diwa ng Tahanan (Mind of the Hearth)

A Tagalog learning system built around peace (*kapayapaan*), with Rose at the centre.
The Obsidian vault is the mind; the app reads it and turns it into practice.

```
TAHANAN Vault/   the Obsidian Zettelkasten: grammar, words, phrases, sentences, exercises,
                 13 loci x 7 stations, connection maps, study guides
app/             browser app + private Streamlit app, built from the vault (see app/README.md)
hermes/          skills for the Hermes agent; it writes drafts only to TAHANAN Vault/_drafts/hermes/
```

## Quick start

1. Open `TAHANAN Vault` in Obsidian (*Open folder as vault*).
2. Double-click `app/run_browser.bat` (or `sh app/run_browser.sh`). It rebuilds `app/data/` from the vault and opens the app.

Good first notes: `00 Start Here`, `study/Study Guides`, `connections/Connections`, `Station prompts`.

## Keep this repository private

This repository holds personal material: Rose, Belle and the `people/` notes, plus the
`rehiyon/` and `_media/` folders, whose words and pictures come from other people's posts.
Before any public copy, leave those out. Book material is summarised in our own words only.

Nothing in the Tagalog is teacher-checked yet: notes carry `verified: "no"`, and uncertain
lines are marked with a warning sign.

## How changes arrive

Every change is pushed as soon as it is made, in small commits on a `claude/...` branch with a pull request.
Each push runs the **Health check** (`.github/workflows/health.yml`):

- `tools/vault_health.py` counts notes and links, stations filled, steps to Rose, weak notes,
  broken links and unverified Tagalog, and lists what to link up next;
- the app must build from the vault (`app/build_data.py`, Rose check);
- every Python and JavaScript file must compile.

The report appears on the pull request and in the Actions tab. It fails only for things that would
break the app or Obsidian; everything else is friendly feedback. Run it yourself any time:
`python tools/vault_health.py`.
