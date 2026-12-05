# inkbridge: agent drafts

```mermaid
sequenceDiagram
    participant G as Agent
    participant A as API
    participant B as Open canvas
    participant U as User
    G->>A: write_text or draw_diagram
    A->>A: new op, size text from the handwriting
    A-->>B: op.pending
    B->>B: draw it, convert Mermaid
    B->>A: op.measured
    A->>A: find a free spot
    A-->>B: op.placed
    B-->>U: dashed draft with Accept and Reject
    alt Accept
        U->>A: POST /ops/{id}/accept
        A->>A: one transaction writes the elements into the scene
    else Reject
        U->>A: POST /ops/{id}/reject
    end
```

- There is no edit or delete op type. A payload that names an existing element id is refused.
- Pending and delivered ops expire after 24 h. A canvas holds at most 200 of them.
- With no canvas open, `draw_diagram` waits a bounded time and gives up.
- Flowcharts only.
- `edit_diagram` makes a revision. Accepting it replaces only the old shapes the user has not touched. A revision cannot be unaccepted.
