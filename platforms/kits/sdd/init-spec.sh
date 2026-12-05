#!/usr/bin/env bash
# Initializes the profile's spec_root with single-document defaults for a fresh spec and its kind overview.
# Existing specs and explicit legacy layouts keep their profile. Usage: init-spec.sh <repo-dir>
# Precondition: the repo must already have AGENTS.md (the sync generates CLAUDE.md importing it).
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
REPO="${1:?usage: init-spec.sh <repo-dir>}"

[[ -f "$REPO/AGENTS.md" ]] || { echo "init-spec: $REPO/AGENTS.md missing; create it from plugins/guardrails/templates/project-agents-*.md first"; exit 1; }

# The initializer records the new-project choice; resolving an existing profile alone never migrates it.
python3 "$KIT_DIR/platforms/tools/profile.py" init-sdd "$REPO"
PROFILE=$(python3 "$KIT_DIR/platforms/tools/profile.py" resolve --json "$REPO")
read -r KIND FLOW DOCUMENTS SPEC_ROOT NEEDS JOURNEYS <<< "$(python3 -c '
import json, sys
p = json.load(sys.stdin)
s = p["sdd"]
print(p["project"]["kind"], s["flow"], s["documents"], p["spec_root"], s["needs"], s["journeys"])
' <<< "$PROFILE")"
SPEC="$REPO/$SPEC_ROOT"

# Single-document projects create optional record folders only when the project opts into them.
FOLDERS="needs features requirements/functional requirements/non-functional decisions debts"
if [[ "$DOCUMENTS" == single ]]; then
  FOLDERS="features"
  [[ "$NEEDS" != True ]] || FOLDERS="$FOLDERS needs"
  [[ "$JOURNEYS" != True ]] || FOLDERS="$FOLDERS journeys"
elif [[ "$FLOW" == feat-only ]]; then
  FOLDERS="features decisions debts"
fi
for d in $FOLDERS; do
  mkdir -p "$SPEC/$d"
  touch "$SPEC/$d/.gitkeep"
done

# No template carries an sdd: block (KIT-087 P4): the process parameters are the sdd section of .ai-kit.yaml, which
# /sdd-constitution writes; a key left out takes its project.kind preset or default.
if [[ ! -f "$SPEC/spec.md" ]]; then
  TEMPLATE="spec-index-business.md"
  NOTE="(the process parameters go in the sdd section of .ai-kit.yaml)"
  if [[ "$DOCUMENTS" == single ]]; then
    TEMPLATE="spec-index-single.md"
  elif [[ "$KIND" == game ]]; then
    TEMPLATE="spec-index-game.md"
  elif [[ "$KIND" == tooling ]]; then
    TEMPLATE="spec-index-tooling.md"
  fi
  cp "$KIT_DIR/plugins/guardrails/templates/$TEMPLATE" "$SPEC/spec.md"
  echo "created $SPEC_ROOT/spec.md from $TEMPLATE (project.kind: ${KIND:-business}) $NOTE"
else
  echo "${SPEC_ROOT}/spec.md already exists; not overwritten"
  if grep -q '^sdd:' "$SPEC/spec.md"; then
    echo "${SPEC_ROOT}/spec.md still holds an sdd: block, which the kit no longer reads (KIT-087 P4): move its keys under sdd: in .ai-kit.yaml"
  fi
fi

"$KIT_DIR/platforms/tools/sync-project.sh" "$REPO"

echo "Next step: /sdd-constitution in the target repo"
