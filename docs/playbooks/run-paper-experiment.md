# Playbook: run a paper experiment

Goal: reproduce one experiment table (E1, E4 or E5, or another in `eval/`) with one command and record it in `eval/results.md`.

> Status: draft, written 2026-12-11 from `eval/run.py` and `eval/evalkit/`, on the synthetic dataset only. Not yet used on real pages (INK-51 is open). Update it after the first real E1 run.

## Trigger

- A paper table needs a new or refreshed number.
- A dataset page or reader changed and the table must be rerun.

## Inputs

| Input | Where it comes from |
|---|---|
| Dataset | `eval/data/<name>/` (format in `eval/data/FORMAT.md`). Real pages are the owner's 12 to 15 test pages (REQ-007) |
| Experiment | `transcribe`, `chunks`, `stale`, `diagram` or `input_repr` (keys of `EXPERIMENTS` in `eval/evalkit/experiments.py`) |
| Reader | `oracle` (no model), `noisy:RATE` (self-test), or `gemini` (paid, and needs his yes) |
| Models | named in the paper protocol, not chosen here |

## Flow

```mermaid
flowchart TD
  D[dataset in FORMAT] --> G{reader}
  G -->|oracle or noisy| R[run.py]
  G -->|gemini| Y{his yes and personal-free?}
  Y -->|no| S[stop, ask him]
  Y -->|yes| R
  R --> T[section in eval/results.md]
  T --> C[check the numbers by hand on two pages]
```

## Steps

| # | Do | Tool | Check |
|---|---|---|---|
| 1 | Confirm the dataset has the pages the paper protocol names, and no personal content | `ls eval/data/<name>` | page count matches the protocol |
| 2 | Run the self-test first with the free reader | `cd server && uv run python ../eval/run.py <experiment> --reader noisy:0.1 --data eval/data/<name> --label <label>` | exit 0, a section appears in `eval/results.md` |
| 3 | Run the real arm with the oracle reader, if the experiment needs no model | same command with `--reader oracle` | row values, no exception |
| 4 | Only for a model arm: ask him for a yes first, then add `--reader gemini --allow-model` | same command | exit 2 means the privacy gate refused: stop and report, do not bypass |
| 5 | Check two rows by hand against the page | the dataset files | scores match the truth |
| 6 | Write the command and the result into the paper note, one command per table | the results file | a clean clone reproduces the same table |
| 7 | Record a decision if a setting was chosen (for example the input format) | `docs/decisions/NNNN-title.md` | one file, with a row in the decisions index |

## Done when

- The table is reproduced by one command (REQ-009).
- No personal page went to a hosted model or into git.
- No paid call was made without his yes.
- This playbook was updated with anything the run showed was missing.

## Keep out

- Why each metric was chosen (see the paper protocol).
- Raw model output or personal page text in this file or in git.
