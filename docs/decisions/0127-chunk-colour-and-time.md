# 0127 A next line in another pen, written later, is not the same chunk

Status: accepted (INK-214).

## Problem

Owner test, 14 Nov, canvas `df4730c05e00`: the blue word "Ink", the output of an arrow from "Region", was part of the black paragraph above it. The v2 next-line join ([0081](0081-chunker-v2.md)) looks only at geometry: "Ink" sits 125 units under the paragraph (inside `next_line * T`) and 330 from "Region" (outside `k * T`). It was written 12 s after the paragraph, in another colour. The chunker ignored both facts.

## Decision

- `ChunkerConfig.colour_gap_s` (v2 default 8 s, `None` = off; v1 never uses it). In `cluster_lines` a join that is not a same-line join is refused when the two elements differ in `strokeColor` and their `updated` times are more than the gap apart.
- Same-line joins, bound text, container loops and scribbles are untouched. An element with no colour or no time never triggers the rule.
- A lone element the rule cut off (a bullet or a tick in another pen) is joined back to the neighbour it touched, so the rule never makes one-stroke chunks.
- Measured on the four real canvases (14 Nov): 13 -> 15 chunks on `df4730c05e00` ("> Ink" and "exposed over MCP to an agent" stand alone), 56 -> 57 on one other, no change on two, no new one-element chunks.

## Limits

A heuristic, tuned on one page. `updated` moves when an element is moved or restyled, so dragging one word of a two-colour note can split it. A hand-drawn diagram is still several chunks; grouping by meaning needs a model pass (INK-216). An existing canvas is re-chunked on its next save.
