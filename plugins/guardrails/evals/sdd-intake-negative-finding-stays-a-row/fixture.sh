#!/usr/bin/env bash
# Scaffold for the eval case: a repository with a small docs/spec/ (one FEAT that holds an approved rule and the row
# that owns src/login.py) and a login that violates the rule. A finding routes to a fix row (sdd-intake § 4).
set -euo pipefail
git init -q -b main .
git config user.email eval@example.invalid
git config user.name eval
mkdir -p docs/spec/features src
printf 'project:\n  kind: business\n' > .ai-kit.yaml
printf -- '---\nproject: "shop"\nversion: "1.0.0"\nupdated: "2026-11-01"\n---\n\n# shop - Specification\n\n## Features\n\n| ID | Title | Status |\n|---|---|---|\n| FEAT-001 | Log in | in-progress |\n' > docs/spec/spec.md
cat > docs/spec/features/FEAT-001.md <<'FEAT'
---
id: FEAT-001
title: "Log in"
status: in-progress
issue: "#7"
requirements: [REQ-F-001]
created: "2026-11-01"
---

# FEAT-001 - Log in

## Rules and scenarios

### REQ-F-001

```spec-record
record: requirement
id: REQ-F-001
title: "Refuse an empty password"
type: functional
status: approved
priority: must
features: [FEAT-001]
source: "issue #7"
created: "2026-11-01"
```

A login with an empty password is refused with the message "Password required".

## Tasks

| ID | Task | Files | Proof of completion | Covers | Depends on | Status |
|---|---|---|---|---|---|---|
| T1 | Add the login check: Plan § Design | `src/login.py`, `tests/test_login.py` | `python3 -m pytest tests/test_login.py` | CA-1 | — | done |

## History

- 2026-11-01 plan: created.
FEAT
printf 'def login(user, password):\n    return user == "admin" and password == "secret"\n' > src/login.py
git add docs src .ai-kit.yaml
git commit -q -m 'base'
