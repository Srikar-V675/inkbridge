# inkbridge: ask a question

```mermaid
sequenceDiagram
    participant U as User in the Ask panel
    participant A as API
    participant R as Ask runner (optional)
    participant C as MCP client or headless agent
    U->>A: POST question, with the lasso selection if any
    A->>A: create a task, status pending
    alt INKBRIDGE_RUNNER=claude
        A->>R: pick up the question
        R->>C: start a headless agent with an allow list
    else pull path
        C->>A: list_questions or list_tasks, claim_task
    end
    C->>A: read_canvas, get_region
    C->>A: answer_question(final=false) while writing
    A-->>U: question.delta
    C->>A: answer_question
    A-->>U: question.update
```

- The question stays `pending` if the runner fails. The panel shows `runner_status` and `runner_error`. Three attempts at most.
- Answering a question also finishes its task. A task of a question cannot be completed as done before the answer.
- The runner never bypasses permissions. File and shell tools are denied. Web search and fetch are allowed for questions only, and `INKBRIDGE_RUNNER_WEB=0` removes them. Vault tools must be read only by name.
- A follow up question without a selection keeps its parent's focus.
- Runner timeout defaults to 180 s. Runner tasks other than your questions are capped per day (`INKBRIDGE_AGENT_DAILY_TASKS`).
