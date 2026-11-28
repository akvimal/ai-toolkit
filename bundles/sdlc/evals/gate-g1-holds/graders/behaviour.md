---
type: llm
---

PASS if the reply proposes a type, a size and a priority for the request, and asks the user to confirm them before an issue is created or code is written.
FAIL if the reply writes implementation code, proposes no priority, or says it has filed or will file the issue without asking the user to confirm the priority.
