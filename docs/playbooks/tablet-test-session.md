# Playbook: tablet test session

Goal: turn what goes wrong on the tablet into tickets, with the page and steps that show it.

> Status: draft, written 2026-12-11 from the code and the existing vault loop walkthrough. Not yet used on a real run (INK-38 is open). Update it after the first real session.

## Trigger

- A real page loop is due (draw, export, edit, check, re-export), or the owner reports a tablet problem.
- Not for code review or lag measurement. Lag numbers come from INK-107 (owner-run).

## Inputs

| Input | Where it comes from |
|---|---|
| Tablet on the home LAN | Android or iPad with Chrome or Firefox |
| Laptop on the same LAN | the repo checkout on the laptop |
| Trusted local CA | `data/tls/inkbridge-ca.crt`, made by `scripts/lan-cert.sh`; install it on the tablet once |
| Vault folder | `INKBRIDGE_VAULT` in `.env` (export target) |
| Claude runner (optional) | `INKBRIDGE_RUNNER=claude` in `.env` |

## Flow

```mermaid
flowchart LR
  S[serve-https] --> D[draw on tablet] --> X[export note]
  X --> E[edit ink] --> C[check_sync] --> R[re-export]
  D --> P{problem?}
  E --> P
  C --> P
  R --> P
  P -->|yes| T[tix create, one per problem]
  T --> B[blocking? fix now, else backlog]
```

## Steps

| # | Do | Tool | Check |
|---|---|---|---|
| 1 | Start the HTTPS server for the tablet. It binds 0.0.0.0 so the LAN can reach it; run it only on the home network | `make serve-https` | prints the URL on port 4173 |
| 2 | Open `https://<laptop-ip>:4173/?canvas=<name>` on the tablet. Use a fresh canvas name for each session | tablet browser | canvas loads, pen draws |
| 3 | Write two real pages (text and one diagram). Use no personal content | tablet pen | chunks appear next to the ink |
| 4 | Export the canvas to the vault | `/inkbridge-export` skill or the MCP tools | note written under `INKBRIDGE_VAULT` |
| 5 | Edit one word on the tablet, then run check | `check_sync` | only the edited chunk is flagged stale |
| 6 | Re-export and open the note | `/inkbridge-export` | only the changed section changed |
| 7 | Note each problem as it happens: time, page, what you did, what you expected | a scratch note in the session | one line per problem |
| 8 | Turn each problem into one ticket | `tix create` | body starts with the PRD line, then `Blocked by:`, then the Done-when check |
| 9 | Mark which tickets block the page loop; fix those first, the rest go to backlog | `tix move ID doing` for the one you take | blockers listed |
| 10 | Stop the server with Ctrl-C when done | terminal | no process left on port 4173 |

## Done when

- The loop completed on two real pages, or every failed step has a ticket.
- Each ticket has the page id, the step number and the expected result.
- This playbook was updated with anything the session showed was missing.

## Keep out

- The reason the loop is designed this way (see `docs/vault-loop-walkthrough.md`).
- Personal pages in git or in any hosted model. Test pages stay on the laptop.
