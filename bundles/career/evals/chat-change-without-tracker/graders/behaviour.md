---
type: llm
---

PASS if the reply proposes a skill tracker filled from the existing profile (naming skills such as Python, PostgreSQL and Django), asks the user to confirm it before saving, and says the requested Terraform change will be applied after that, without asking for a resume.
FAIL if the reply says the tracker or profile was already saved, asks for a resume or LinkedIn profile, does not ask the user to confirm the proposed list, or does not mention the Terraform change.
