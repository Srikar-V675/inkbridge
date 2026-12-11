# inkbridge: canvas to note

```mermaid
sequenceDiagram
    participant U as User
    participant S as Agent with inkbridge-export
    participant H as inknote.py
    participant A as API
    participant N as Note in the vault
    U->>S: export this canvas
    S->>H: canvas
    H->>A: read chunks
    S->>S: write a summary and a short source record per chunk
    S->>H: new, then validate --strict
    H->>N: written note above a Source ink section of marker blocks
    U->>S: update the note
    S->>H: sync
    H->>A: POST /documents/{id}/check_sync with stored hashes
    A-->>H: fresh, fresh_after_reread, changed, replaced, removed, new
    S->>H: plan, then apply
    H->>N: rewrite only the blocks that changed
```

| `check_sync` result | Meaning |
|---|---|
| `fresh` | same ink |
| `fresh_after_reread` | ink changed, reading did not |
| `changed` | reading differs or is missing |
| `replaced` | chunk id gave way to a successor |
| `removed`, `new` | gone, or not yet in the note |

Each exported block carries one folded `> [!ink]- Source ink` callout with its deep link and, when saved, its crop (INK-193, layout in `docs/vault-note-format.md`).

- Text outside marker blocks is never touched. A block the user edited is protected: a change to its ink gets a conflict callout, not a rewrite.
- `inknote.py learn` records hand edits and proposes style rules. Only approved rules are applied.
- Crop images are opt in.
