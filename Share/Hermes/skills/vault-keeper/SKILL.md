---
name: vault-keeper
description: Find, summarise and draft notes in a personal Markdown vault without changing existing notes. Use for any task that reads or adds notes.
version: 1.0.0
---

# Vault keeper

Vault folder: `/path/to/your/vault` (change this).

## Rules
1. **Draft first.** Never edit or delete an existing note. Write new or changed notes to `_drafts/hermes/` with `draft: hermes` in the frontmatter. The owner merges them.
2. **Private is off limits.** Never read, quote or summarise anything in `private/`.
3. **Mark doubt.** Use `verified: no` and ⚠️ for anything unchecked. Never invent a source.
4. **Own words.** Summarise; do not copy book text.
5. **Link on purpose.** Each new note links to at least three existing notes; confirm the targets exist by searching file names.

## Note shape
Frontmatter `type`, `verified`, `source`; one idea; an example; where it breaks; `## Relations` with `key:: [[note]]` lines.

## Weekly report
List notes with two links or fewer, hubs with no recent notes, and unanswered `question` notes. Do not fix them; report them.
