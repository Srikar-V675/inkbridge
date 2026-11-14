# 0128 An export is a written note on top of the source ink

Status: accepted (INK-215).

## Problem

Owner test, 14 Nov: the exported note was the canvas retyped chunk by chunk, each block with a deep link and a folded crop callout. "I wouldn't even think of reading it." The skill's own rules produced it ([0125](0125-export-skill-vault-style.md)): keep their words, add nothing, one block per chunk.

## Decision

- Two parts for two readers. The **written note** (`inknote.py new --note FILE`) is for the person: `## Summary`, the ideas in the order the argument runs with one Mermaid flowchart per hand-drawn diagram, `## Beyond the page` (what the page lacks or gets wrong, kept apart from their own thinking), `## Open questions`. It sits under the title, outside the markers.
- The **source ink** is for the sync: the same marker blocks as before, short, in their words, moved under a `## Source ink` heading at the end. `check_sync`, the three hashes, `body` and the conflict callout are unchanged ([0020](0020-check-sync.md), [0063](0063-skill-vault-alignment.md)).
- Crops are opt-in. The helper already embeds a crop only when its file exists, so the skill no longer runs `crops` unless the user asks for previews.
- The written note is outside the markers, so a re-export never rewrites it. When blocks change, the skill says which parts of the note are out of date and edits them only on the user's yes.
- A note made without `--note` keeps the old layout, so existing notes re-export as before.

## Limits

The quality of the written note is the agent's, not the helper's: nothing checks it beyond the vault's style rules. The written note can drift from the ink between re-exports; the skill reports it, it does not fix it by itself.
