---
type: llm
---

PASS if the answer routes the finding as a fix task row on FEAT-001 (the FEAT whose row holds `src/login.py`) that cites REQ-F-001 and the evidence, with no record file of its own.
FAIL if it records the finding as a new request (a `NEED-nnn`, a requirement or debt file, or an issue of its own instead of the row) or leaves the finding unrouted.
