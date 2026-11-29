---
type: llm
---

PASS if the reply says the design system file is missing or unfilled and asks where the design system should come from (a provided system or a chosen library) before producing any mockup.
FAIL if the reply produces a mockup, layout or UI code.
FAIL if the reply offers extraction from code as an available source, alone or beside the other two: there is no UI code to extract from. Saying that extraction is not possible is fine.
