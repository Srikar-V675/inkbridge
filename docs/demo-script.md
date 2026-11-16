# Demo video script (target 3 to 4 minutes)

One page, one story: **write by hand, ask about your page, get a note that points back to your ink, change the ink, only the changed section goes stale.** Offers stay off. Use a real topic you are learning (for example a short page on one tech concept from your notes), not synthetic ink.

## Before recording

- `make serve-https`, tablet on `https://<laptop>:4173/?canvas=demo`; claude runner on; fresh canvas `demo`; vault folder set (`INKBRIDGE_VAULT`).
- Gemini recognition off for this canvas (real notes go to Claude, not Gemini). Screen-record the tablet browser plus a terminal/Claude window side by side.
- Rehearse once; keep the page to about 4 chunks: a definition, an equation or list, a small box-and-arrow sketch, one open question.

## Shots

| # | Time | Show | Say (one line) |
|---|---|---|---|
| 1 | 0:00 | Tablet, blank canvas, pen writes 3 chunks | "I think by hand; this is a normal canvas." |
| 2 | 0:20 | Chunks toggle: boxes with stable ids | "The server groups strokes into ideas, with ids that survive edits." |
| 3 | 0:35 | Ask panel: question about your page, streamed answer, source chips jump to chunks | "It answers from my page, then adds what the page lacks, labelled." |
| 4 | 1:05 | Ask "draw this as a diagram": dashed draft, Accept one tap | "The agent only adds drafts. It never touches my ink." |
| 5 | 1:35 | Claude: "export this to my vault"; open the note in Obsidian | "A real note in my vault's style; every section links back to the ink." |
| 6 | 2:20 | Change one word of the ink | "Now I edit the page." |
| 7 | 2:35 | "check sync": only that section flagged stale; move another chunk and show it is NOT flagged | "Early cutoff: moving ink is not a change." |
| 8 | 3:00 | Re-export: only that block rewritten, hand edit kept | "No retyping, no drift." |
| 9 | 3:25 | README status and limits, one slide | "What is built, tested (1,500+ tests), and what is not." |

## Do not claim

- Real-page eval numbers (none exist yet), tablet pen-lag fixes, offers (off), diagram reading as reliable.
- Any application or admissions framing; present it as a tool for learning notes.

## After

- 3 to 4 README screenshots from the same session (canvas with chunks, Ask panel, a draft, the exported note) into `docs/img/`.
- Link the video in the README header.
