# inkbridge: a handwritten canvas that agents can read, answer and turn into vault notes

He writes by hand on a tablet. The server groups the ink into chunks, agents read them through MCP, and answers come back as drafts he accepts or rejects. **This repository is public.**

```
tablet browser (web/) <- HTTP, WebSocket -> server/ API (FastAPI, SQLite) <- HTTP only - MCP server (stdio) <- agents
```

## Commands
| Job | Command |
|---|---|
| Install | `make install` |
| Every check | `./check` |
| Start with test data | see `.claude/skills/verify-inkbridge/SKILL.md` |
| All commands in detail | `docs/app/working-here.md` |

## Where things are
| For | Go to |
|---|---|
| How the parts fit | `docs/app/index.md` |
| **Rules that must hold**: ink, hashes, drafts, design | `docs/app/rules.md` |
| Regions, recognition, vault loop, Ask, write-back | `docs/agent-architecture.md` |
| What is built and what is not | `docs/build-state.md` |
| The look | `DESIGN.md` |
| Server | `server/src/inkbridge/`: `api/`, `db/`, `agent/`, `canvas/`, `recognizer/`, `mcp/` |
| Web | `web/src/`: `app/`, `home/`, `ui/` |
| Why something is the way it is | `docs/decisions/` |
| Dated snapshots, not current | `docs/codewiki/`, `docs/deepdive/`, `docs/project-doc.html`, `docs/v4-research/` |

## Rules
- Read `docs/app/rules.md` before any change to ink, hashes, drafts, the agent write path or the web UI.
- Before a ticket is done: `./check` passes, the `docs/app/` pages it touched are true, and so is its feature file.
- A choice someone may question later: a new file `docs/decisions/NNNN-short-title.md` and a row in `docs/app/decisions.md`.
- The API is the single owner of all data. The MCP server only speaks HTTP and never imports `inkbridge.db`.
- One docs page, one reader need. Commits and pull requests describe only the change.

## Traps
- Public repo: no private note, real canvas, key or address in any commit, test or issue.
- `docs/tickets/` is local and ignored. Add files by name, never `git add -A`.
- `make serve` loads `.env`, which can turn on paid model calls and real data. Use the throwaway server to check things.
- An agent never edits or deletes his ink. It only adds drafts.
