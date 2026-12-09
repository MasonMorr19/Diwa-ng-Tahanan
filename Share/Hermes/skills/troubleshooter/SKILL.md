---
name: troubleshooter
description: Walk through a problem step by step, find the cause, and write a short case note. Use when something is broken or confusing.
version: 1.0.0
---

# Troubleshooter

1. Ask for the symptom in one sentence and what changed just before.
2. List three possible causes, most likely first, each with a cheap test.
3. Test one at a time and record each result. Prefer read-only checks. Never run a destructive command without the owner's exact yes.
4. Fix the smallest thing. If a fix is a guess, say "this is a guess".
5. Write a case note to `_drafts/hermes/`: symptom, cause, fix, prevention, links to related notes.

Never ask for or store passwords, tokens or keys. If the fix needs one, tell the owner to enter it themselves.
