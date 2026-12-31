# Hermes guide: the third brain

## What "third brain" means here

The words come from this project, not from Hermes itself. **First brain:** your head. **Second brain:** your Obsidian vault, notes you understand and trust. **Third brain:** an AI agent that works *on* the vault for you, under rules you set. The agent is a helper, not an authority: it drafts, you decide.

## What Hermes is

[Hermes Agent](https://hermes-agent.nousresearch.com) (Nous Research) is an agent you run on your own computer. From how Diwa ng Tahanan uses it, the pieces that matter are:

| Piece | What it does | Used here for |
|---|---|---|
| **Model** | the AI you choose in `hermes setup` | thinking and writing (pick a strong model; small local ones make many mistakes in less common languages) |
| **Skills** | folders with a `SKILL.md` of instructions | teaching it how your vault works |
| **Memory** | what it remembers between chats | keep it on your own machine |
| **Cron** | scheduled tasks | a morning brief, a weekly review |
| **Messaging gateway** | e.g. Telegram | send screenshots from your phone |
| **Write approval** | asks before writing | keeps it from changing notes by itself |

Features and commands change. Check Hermes's own docs before you rely on a command shown here.

## Three jobs, three skills

| Job | Skill (in `skills/`) | What it does | What it must never do |
|---|---|---|---|
| **Organise** | `vault-keeper` | finds notes, drafts new ones in your shapes, reports weak links | edit an existing note, touch `private/` |
| **Troubleshoot** | `troubleshooter` | helps find the cause of a problem step by step and writes a short case note | guess a fix without saying it is a guess, run destructive commands |
| **Create** | `creative-studio` | brainstorms, outlines and drafts for projects, then asks which ideas you want | present its ideas as facts or finished work |

### Troubleshooting method (the skill follows it)

1. State the symptom in one sentence, and what changed just before.
2. List three possible causes, most likely first, and how each could be tested cheaply.
3. Test one at a time. Record the result.
4. Fix the smallest thing. Say plainly if a fix is a guess.
5. Write a case note: symptom, cause, fix, how to avoid it. Link it to the area's hub.

### Creative ventures method

1. Collect: related notes, sources, constraints (time, tools, audience).
2. Diverge: ten rough ideas, none rejected yet.
3. Pick: you choose two. The agent never chooses for you.
4. Build small: one outline or prototype, then check it against your sources.
5. Record: what you chose and why, in a decision note.

## Bringing in what other assistants know

**(Claude + ChatGPT) -> you check it -> Hermes**

Hermes does not see your chats with Claude or ChatGPT. To pass something on, ask that assistant for a short note with its sources, read it, remove private details, then give it to Hermes to save as a draft. Treat the note as a claim to check, not as a fact.

If you also run a Claude bot in Telegram, give each program its own bot and token.

## Set up (once)

1. Install Hermes from its website and run `hermes setup`.
2. Copy the folders in `skills/` somewhere safe and point Hermes at them. In `~/.hermes/config.yaml`:

   ```yaml
   skills:
     external_dirs:
       - /path/to/your/copy/of/skills
     write_approval: true
   ```
3. In each `SKILL.md`, change the vault path to yours.
4. Run the skill on a copy of your vault first. Look at what it writes.

## Honest limits

- It can be confidently wrong, especially on small languages and recent facts. Mark everything unchecked.
- Whatever it reads goes to the model you chose. Do not point it at private notes if that model is online.
- A skill is instructions in a text file. Read it before you install it, including ones you download.
