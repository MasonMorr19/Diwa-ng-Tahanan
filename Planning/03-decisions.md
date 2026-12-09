# 03 · Decisions and why

*Each line: what was decided, when, and the reason. Where the reason is my reading rather than the user's words, it says so. The user's current request always wins over anything here.*

## The shape of the project

| Date | Decision | Why |
|---|---|---|
| 2026-12-06 | Vault first, code second; the app only reads the vault | One source of truth. The app, Notion and GitHub are copies made by scripts. |
| 2026-12-06 | Rose is the hub; every note within 3 steps of her | "This is my hearth and this is what I think about." The health check measures it. |
| 2026-12-06 | Peace is the subject; war and Chinita only as a small side wing, every bridge ending on a peace word | Keep the app about *kapayapaan* while still using the War-Studies links. |
| 2026-12-06 | Rose's home station is Pasig; Bulacan = hearth, Marilao = hospital, Caloocan = inner light; the second person is Belle | User corrections. |
| 2026-12-06 | Other people only under codenames; Rose needs none | Kapwa and do no harm. |
| 2026-12-06 | Private GitHub repo holds everything, personal notes included | User's choice; a public copy would strip `people/`, `rehiyon/`, `_media/`. |
| 2026-12-06 | Commit and push every change right away, many small commits; threads open and merge their own PRs once checks are green (merge commits) | User rule; small reversible steps. |
| 2026-12-06 | Streamlit stays private and local, never hosted | User's choice. |
| 2026-12-06 | Fully offline app (local Leaflet, local fonts, no CDN) | The user is behind a VPN where CDNs and tiles fail. |
| 2026-12-06 | Major System shown side by side, English and a Tagalog-sound code (Rose = 40) | Modelled on the user's Bashkir and Tatar palaces. |
| 2026-12-06 | Book uploads: own-words summaries only, no book text in the repo | Copyright. |

## Look and feel

| Date | Decision | Why |
|---|---|---|
| 2026-12-07 | Lanterns lit instead of streaks, due counts or "tied to Rose" counters | Gentle, cumulative progress over pressure. |
| 2026-12-07 | Bigger text (A−/A+), Tagalog and Baybayin larger than English; English later 2 pt smaller | The user was squinting at small Tagalog. |
| 2026-12-07 | No "not yet verified" labels in the app; such notes go in Notion comments | User: editorial notes are not app text. |
| 2026-12-07 | No Ufa/Bizhbulyak in the app; Pugad title "From the wide world to the hearth" in a neutral tone | User found the earlier wording uncomfortable. |
| 2026-12-07 | No OpenStreetMap; offline map with optional Esri backgrounds | User's choice. |
| 2026-12-07 | Every screen fits at any size; later, no text on text anywhere | User: "make sure it always fits the page on whichever device". |
| 2026-12-08 | Old spellings hidden behind a switch | User didn't want to see them all the time. |
| 2026-12-08 | Six (now seven) classic modules stay a separate page | User chose "Keep them separate". |
| 2026-12-08 | Puno room without leaf progress tracking or the Pitas drill | User: progress tracking is optional; maybe later. |
| 2026-12-08 | Voice: Edge **Blessica** everywhere, Angelo for duets | Blind ear contest (Whisper also scored Blessica highest, 75%). Google TTS rejected earlier because it merged *ala/aala*. |

## Sources and honesty

| Date | Decision | Why |
|---|---|---|
| 2026-12-06 | Everything `verified: "no"`; uncertain Tagalog marked ⚠️; no teacher pass for now | Don't fool yourself. The user said no teacher pass. |
| 2026-12-07 | A cultural or language fact needs two independent sources; single-source items wait on a list | Triangulate. |
| 2026-12-07 | Vlog transcripts are facts only, cited by title, never vault notes of their own | Respect the creators. |
| 2026-12-07 | Party documents enter as history from outside, attributed, both sides, unproven accusations left out, ending on peace | User chose "history from outside". |
| 2026-12-07 | Disagreeing sources are shown side by side (dates, counts, outcomes) | Reflexivity: say where a claim comes from. |
| 2026-12-07 | Example sentences never invent facts about Rose's life | Respect; use praise, plans and questions instead. |
| 2026-12-08 | Local Qwen only for English-side jobs, never Tagalog facts | Tested: it said *ng* means "my". |
| 2026-12-08 | The Anthropology dataset is an exhibit of the outsider's gaze, not a fact bank; it and the cousin translation sets stay private | ~1,000 rows say "savage/primitive"; three sets have no licence. |

## Phone, Notion and places

| Date | Decision | Why |
|---|---|---|
| 2026-12-07 | Phone app = two artifacts (public without person notes, private full), republished after every app-affecting PR with a version bump (V_1 → V_2.47) | The user shares the public one. |
| 2026-12-07 | All Notion notes go under *Tagalog Language Hub*; keep the original *Start Here* tree, with the six databases inside it | User: Notion is the note-taking home, Obsidian is for studying. |
| 2026-12-07 | Sub-loci (pook) with three rooms + new loci Laguna, Maynila, Pampanga, Cebu; Bisaya wing | User picked from the options card. |
| 2026-12-07 | Whole US on the map; St. Louis 1904 a history note, not a locus | User's choice. |
| 2026-12-08 | Larawan pictures: made once, chunks of 5, pushed every 10, Rose drawn as a rose (never a face), no real people's likenesses | User's pace and privacy. |
| 2026-12-08 | Audio and pictures live in GitHub too | User asked for them there. |

Every decision above ends where the project does: on *kapayapaan*.
