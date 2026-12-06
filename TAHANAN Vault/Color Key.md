---
type: "index"
cat: "rule"
tags:
  - g/rule
cssclasses:
  - g-rule
verified: "no"
---

# Color Key

One color per job a word does. The same code works in Obsidian, Notion, and the app.

| Square | Category | Examples | Notion color | Tag |
|---|---|---|---|---|
| 🟨 | Marker | ang, ng, sa, mga, nasa, may | yellow | `#g/marker` |
| 🟩 | Pronoun / question word | ako, ko, akin, ano, saan | green | `#g/pronoun` |
| 🟦 | Verb | kain, kumain, gusto | blue | `#g/verb` |
| 🟪 | Affix / pattern | -um-, mag-, -in, -an | purple | `#g/affix` |
| 🟥 | Particle | na, pa, din, ba, po | red | `#g/particle` |
| 🟧 | Linker / connector | -ng, na, kasi, pero | orange | `#g/linker` |
| 🟫 | Noun / place | isda, tubig, Pasig | brown | `#g/noun` |
| ⬛ | Descriptor | lamig, tahimik, maganda | gray | `#g/descriptor` |
| ⬜ | Rule / concept | focus, aspect, word order | default | `#g/rule` |

## How the color travels

- **Notes** carry the square in sentences, the `cat:` property, and a `g/` tag.
- **Obsidian** colors callouts, titles, tags, and graph nodes from the CSS snippet and graph settings.
- **Notion** shows the category as a colored Select property. Markdown cannot reliably carry colored text, so the square emoji does the coloring there.
