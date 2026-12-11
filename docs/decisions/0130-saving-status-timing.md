# 0130 "Saving" shows only for a slow save, and stays long enough to read

Status: accepted (INK-190), approved by the owner on 11 Dec 2026. Revises the quiet bar of [0068](0068-port-drafts-chunks-status.md) (INK-113), which is otherwise kept.

## Problem

With the save request held for 2.5 s, the badge stayed "Saved" for the whole save. A stuck save looked like a quick one, so the owner could not tell a slow network from a stalled sync.

## Decision

- A save still unacknowledged after 1 s shows "Saving". The constant is `SLOW_SAVE_MS` in `web/src/sync/sceneSync.ts`.
- "Saving" stays on screen for at least 800 ms before "Saved". The constant is `MIN_SAVING_MS` in `web/src/lib/status.ts`.
- A new save cancels a held "Saved".
- A failed or offline save keeps its own alarm.

| Save | Before | After |
|---|---|---|
| Quick, acknowledged before 1 s | Saved | Saved (quiet, as before) |
| Held 2.5 s, sampled at 1.8 s | Saved | Saving |
| Held 2.5 s, acknowledged after the sample | Saved | Saved |

## Why

- A quick save stays quiet, which is what 0068 chose. Only a save that runs past a second is said aloud.
- The 800 ms hold stops a brief "Saving" from flashing and reading as a glitch.

## ASSUMED

- The 1 s and 800 ms values were chosen without a tablet run. Change the two constants if the tablet shows otherwise.
