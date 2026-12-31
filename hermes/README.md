# Hermes for TAHANAN

Three skills that teach Hermes Agent (Nous Research) how this vault works, so it can tutor you and turn screenshots into draft notes without breaking anything.

| Skill | What it does |
|---|---|
| `tahanan-vault` | the vault's folders, note shapes, privacy and peace rules; drafts only |
| `tahanan-tutor` | palace walk, phrase quiz, a short chat in Tagalog, word of the day |
| `tahanan-inbox` | screenshots or links → draft phrase sets, word notes and sentences |

## Set up (Windows, once)

1. Install **Hermes Desktop** for Windows from the Hermes Agent website, or in PowerShell: `iex (irm https://hermes-agent.nousresearch.com/install.ps1)`.
2. Run `hermes setup` and choose a model. Use a strong model for Tagalog; small local models make many mistakes.
3. Open `~/.hermes/config.yaml` and add this folder's skills:

   ```yaml
   skills:
     external_dirs:
       - C:/Users/morri/Desktop/tahanan_vault/hermes/skills
     write_approval: true
   ```

4. Optional: `hermes plugins install obsidian` adds the official Obsidian skills (Markdown, Canvas, the Obsidian CLI).
5. Optional, for your phone: connect Telegram in Hermes's messaging gateway, then send screenshots straight to it.

## Try it

- `/tahanan-tutor walk` → walk the next palace locus
- `/tahanan-tutor quiz Love language` → five-item quiz
- `/tahanan-tutor chat` → a short Tagalog conversation
- `/tahanan-inbox` + attach screenshots → draft notes in `TAHANAN Vault/_drafts/hermes/`

## A gentle daily rhythm

```
hermes cron create "0 8 * * *" "Word of the day from the TAHANAN vault" --skill tahanan-vault --skill tahanan-tutor --name "Salita ng araw" --deliver telegram
hermes cron create "0 18 * * 0" "Walk the next palace locus and quiz me on last week's hard items" --skill tahanan-vault --skill tahanan-tutor --name "Lingguhang lakad"
```

The schedules are cron times: every day at 8:00, and Sundays at 18:00. Leave out `--deliver telegram` if you haven't set up Telegram.

## Where Hermes writes

Only `TAHANAN Vault/_drafts/hermes/`. The study app ignores folders starting with `_`, and nothing in the real folders changes until a draft is merged. Ask Claude in the project to "merge the Hermes drafts", or move them yourself.

## Knowledge from Claude and ChatGPT

**(Claude + ChatGPT) → you check it → Hermes**

The three do not share a memory, and nothing moves between them by itself.

1. Ask Claude or ChatGPT for a short note: what was decided, where each fact comes from, and what is still unsure.
2. Read it. Take out private names, tokens and anything you don't trust.
3. Give the note to Hermes, in its window or its own Telegram bot, and ask it to save a draft. It lands in `_drafts/hermes/` like everything else.

The Telegram bot for Claude and the one for Hermes are two different programs. Give each its own bot and token. If two programs use one token, messages get lost.

## Privacy

Whatever Hermes reads goes to the model you chose in `hermes setup`. Rose, Belle, `people/`, `rehiyon/` and `_media/` are private: don't point Hermes at a public channel, and keep its memory on your own machine.
