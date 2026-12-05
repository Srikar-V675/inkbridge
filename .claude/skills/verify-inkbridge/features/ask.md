# Ask and tasks

**What:** a question from the page, answered by an agent.
**Reach:** Ask button; MCP `list_questions`, `claim_task`, `answer_question`.
**State:** verified: question, claim and answer over HTTP, panel shows the history. `list_questions`, `list_tasks`, `claim_task`, `answer_question` and `complete_task` were called once over MCP, outside the block below. Runner (`INKBRIDGE_RUNNER=claude`): unverified: starts a real model. Asking from the panel, streaming, lasso focus: unverified: not driven.

## Drive
```bash
curl -s -X POST $A/documents/$D/questions -H 'content-type: application/json' -d '{"text":"what animal is on the page?"}' > $IB/q.json; head -c 150 $IB/q.json; echo
Q=$($PY -c "import json;print(json.load(open('$IB/q.json'))['id'])")
T=$(curl -s $A/documents/$D/tasks | $PY -c 'import json,sys;print(json.load(sys.stdin)["tasks"][-1]["id"])')
j() { curl -s -X POST "$A$1" -H 'content-type: application/json' -d "$2" | head -c 160; echo; }
j /tasks/$T/claim '{"claimed_by":"verify"}'
j /tasks/$T/complete '{"status":"done"}'
j /questions/$Q/answer '{"answer_md":"Zebras."}'
curl -s $A/documents/$D/tasks | head -c 300; echo
curl -s "$A/retrieve?q=animal&document_id=$D" | head -c 200; echo
$PY $K/browser.py nav "$A/?canvas=$D"; $PY $K/browser.py click 1333 32; $PY $K/browser.py eval 'document.body.innerText'
```

## Expect
- Completing before the answer is refused (`answer the question first`).
- After the answer the task is `done` on its own.
- `retrieve` returns the answer; the panel lists the question and `Zebras.`
