#!/usr/bin/env bash
# Scaffold for the eval case: a spec written with an earlier kit, which still keeps one file per NEED and REQ.
set -euo pipefail
git init -q -b main .
git config user.email eval@example.invalid
git config user.name eval
mkdir -p docs/spec/needs docs/spec/requirements docs/spec/features
printf 'project:\n  kind: business\n' > .ai-kit.yaml
printf -- '---\nproject: "shop"\nversion: "1.0.0"\nupdated: "2026-11-01"\n---\n\n# shop - Specification\n\n## Features\n\n| ID | Title | Status |\n|---|---|---|\n| FEAT-001 | Log in | delivered |\n' > docs/spec/spec.md
printf -- '---\nid: NEED-001\ntitle: "Log in"\nstatus: delivered\nfeatures: [FEAT-001]\ncreated: "2026-10-01"\n---\n\n# NEED-001 - Log in\n\nCustomers want to see their own orders.\n' > docs/spec/needs/NEED-001.md
printf -- '---\nid: REQ-F-001\ntitle: "Refuse an empty password"\nstatus: approved\nfeatures: [FEAT-001]\ncreated: "2026-10-01"\n---\n\n# REQ-F-001\n\nA login with an empty password is refused.\n' > docs/spec/requirements/REQ-F-001.md
printf -- '---\nid: FEAT-001\ntitle: "Log in"\nstatus: delivered\nrequirements: [REQ-F-001]\ncreated: "2026-10-01"\n---\n\n# FEAT-001 - Log in\n' > docs/spec/features/FEAT-001.md
git add docs .ai-kit.yaml
git commit -q -m 'base'
