#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/../fixtures" && pwd)/workspace.sh"
cat > interview-kb-hard-skills.md <<'M'
# Interview KB - Hard Skills

## Known Gaps
| Topic | Priority | Status | Action |
|---|---|---|---|
| Kafka consumer rebalancing | Medium | Open | Reread the docs on cooperative rebalancing |

## Databases
M
printf '# Interview KB - Soft Skills\n\n## Standard HR questions\n' > interview-kb-soft-skills.md
