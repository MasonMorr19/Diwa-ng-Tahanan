# Using Obsidian and Hermes side by side

**One picture:** Obsidian is where *you* think and link. Hermes is the helper at the next desk who fetches, drafts, checks and reminds. The notes are plain files, so both can use the same folder without a special connection.

| Layer | Name here | Who owns it | Job |
|---|---|---|---|
| 1 | Your head | you | understanding, taste, the final yes |
| 2 | Second brain (Obsidian vault) | you | notes you wrote or approved, linked |
| 3 | Third brain (Hermes agent) | you, with permission limits | drafts, searches, quizzes, reminders, first-aid |

## A daily rhythm (15 minutes)

1. **Morning, Hermes:** a short brief from your vault (one old note to revisit, one open question, one thing to try).
2. **Day, Obsidian:** write notes by hand. Link each new note to at least three others.
3. **Evening, Hermes:** drop in screenshots, links or rough text. It writes *drafts* into `_drafts/hermes/`.
4. **Evening, you:** read each draft, fix it in your own words, move it into the real folders. Delete what you do not want.
5. **Weekly:** ask Hermes for a weak-link report (notes with few links) and a "what changed" summary.

## Safety rules that keep the peace

- **Drafts first.** The agent never edits an existing note. Turn on write approval in its config.
- **Private stays private.** Keep a `private/` folder, list it in the agent's skill as off limits, and strip it before you publish a copy.
- **Mark doubt.** Anything unchecked gets a ⚠️ and `verified: no` until a person checks it.
- **Say where it came from.** Every claim gets a source line (book, video title, your own guess).
- **Back up.** Put the vault in a Git repo or a synced folder before you let any agent near it.
- **Read what a skill does** before you install it, and never paste passwords or tokens into a note or a prompt.

*Kapwa* in practice: share the method, keep the people private, credit the sources.
