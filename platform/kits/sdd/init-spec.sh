#!/usr/bin/env bash
# Creates the profile's spec_root for a project: spec.md from its one template, and features/. Existing files stay.
# Usage: init-spec.sh <repo-dir>
# Precondition: the repo must already have AGENTS.md (the sync generates CLAUDE.md importing it).
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
REPO="${1:?usage: init-spec.sh <repo-dir>}"

[[ -f "$REPO/AGENTS.md" ]] || { echo "init-spec: $REPO/AGENTS.md missing; create it from plugins/guardrails/templates/project-agents-*.md first"; exit 1; }

# A fresh spec refuses the retired record folders (sdd.needs: false, KIT-122); an existing one keeps its profile.
python3 "$KIT_DIR/platform/tools/profile.py" init-sdd "$REPO"
PROFILE=$(python3 "$KIT_DIR/platform/tools/profile.py" resolve --json "$REPO")
SPEC_ROOT=$(python3 -c 'import json, sys; print(json.load(sys.stdin)["spec_root"])' <<< "$PROFILE")
SPEC="$REPO/$SPEC_ROOT"

mkdir -p "$SPEC/features"
touch "$SPEC/features/.gitkeep"

if [[ ! -f "$SPEC/spec.md" ]]; then
  cp "$KIT_DIR/plugins/guardrails/templates/spec-index.md" "$SPEC/spec.md"
  echo "created $SPEC_ROOT/spec.md from spec-index.md (the process parameters go in the sdd section of .ai-kit.yaml)"
else
  echo "${SPEC_ROOT}/spec.md already exists; not overwritten"
  if grep -q '^sdd:' "$SPEC/spec.md"; then
    echo "${SPEC_ROOT}/spec.md still holds an sdd: block, which the kit no longer reads (KIT-087 P4): move its keys under sdd: in .ai-kit.yaml"
  fi
fi

"$KIT_DIR/platform/tools/sync-project.sh" "$REPO"

echo "Next step: /sdd-constitution in the target repo"
