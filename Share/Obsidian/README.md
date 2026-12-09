# Obsidian guide: a second brain you can share

## What it is, in plain words

Obsidian is a free note app that reads a folder of plain Markdown files. A note that mentions `[[another note]]` links to it, so ideas connect like a map. The folder is called a **vault**. You can copy it, back it up and open it in any text editor.

## Zettelkasten in four rules

1. **One idea per note.** If a note needs "and", split it.
2. **Your own words.** Copying is not understanding. Summarise, then add an example.
3. **Link on purpose.** Every new note links to at least three older ones, and says *why* (`explains:: [[other]]`).
4. **Look for the break.** Add a "where this fails" line. The sentence that breaks the rule teaches the most.

## Set up in ten minutes

1. Install Obsidian from [obsidian.md](https://obsidian.md).
2. Copy the folder [`starter-vault/`](starter-vault/) somewhere on your computer.
3. In Obsidian choose *Open folder as vault* and pick the copy.
4. Read `00 Start Here`, then make your first note from the `Idea` template (Settings → Core plugins → Templates, set the folder to `_templates`).
5. Open the graph view (left bar). Notes with no lines are your weak spots.

## Note shape

```
---
type: idea        # idea | source | question | project | person
verified: no      # change to yes only after you checked
source: where it came from
---
# Title (one idea)

Explain it simply, as you would to a friend.

**Example:** one real case first, then the pattern.
**Where it breaks:** the case that does not fit.

## Relations
- explains:: [[note]]
- source:: [[note]]
- question:: [[note]]
```

## Keeping it healthy

- Make an **index note** per area (a hub), and link every note to a hub.
- Weekly: open the graph, find notes with two links or fewer, and link them.
- Put private material in a `private/` folder and never publish that folder.
- Do not hand-edit anything a script generates; edit the source and run the script again.

## What Diwa ng Tahanan adds on top

A real example of the method: one note per word, colour squares per word job, a memory palace of 182 stations, every note within three steps of one central person, and a health script (`tools/vault_health.py`) that counts notes, links and weak spots. Copy the ideas, not the content.
