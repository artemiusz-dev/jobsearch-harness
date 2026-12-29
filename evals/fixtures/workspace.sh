# A small fictional workspace: a profile, a knowledge base and the plugin's own rule files, no tracker and no
# scripts (the cases run without Bash, so the skills read profile.yaml directly). Every value is invented.
PLUGIN="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
mkdir -p docs cv_base
cp "$PLUGIN/template/CLAUDE.md" CLAUDE.md
cp "$PLUGIN"/template/docs/*.md docs/
cp "$PLUGIN/docs/adapters.md" docs/adapters.md
cp "$PLUGIN/presets/markets/generic.md" docs/salary-rules.md
cat > profile.yaml <<'Y'
schema_version: 1
paths: { base_cv: cv_base/base_cv.docx, knowledge_base: knowledge-base.md, tracker: applications-tracker.xlsx, docs_dir: docs }
identity: { full_name: Alex Example, email: alex@example.com }
targets:
  roles: [Senior Backend Engineer]
  seniority: [senior, staff]
  stacks: { primary: [Go, PostgreSQL, Kubernetes], secondary: [Python, Kafka], avoid: [PHP] }
  search_keywords: [golang, backend]
  avoid_company_types: [staffing agency]
locations:
  accepted:
    - { place: remote, modes: [remote] }
    - { place: Warsaw, modes: [hybrid, onsite] }
    - { place: Amsterdam, modes: [hybrid], relocation: open }
compensation:
  currency: EUR
  period: year
  floor_gross: 83500
  floor_net: 54300
  ask_gross: 100000
  net_rule: generic_flat
  never_quote_net: true
market_params: { generic_flat: { effective_deduction_rate: 0.35 } }
languages:
  spoken:
    - { language: English, level: C1 }
    - { language: Polish, level: B2 }
work_authorization:
  authorized_in: [Poland]
  target_countries: [PL, NL]
  hard_stop_phrases: ["EU citizenship required"]
scoring:
  rubric_version: v2
  weights: { technical: 0.30, experience: 0.20, culture: 0.10, career: 0.25, compensation: 0.15 }
  thresholds: { strong: 75, good: 60, moderate: 45, weak: 30, apply_this_week_from: 68 }
  technical_floor: 45
boards:
  - { id: board_one, adapter: board_one_mcp, max_results: 30 }
  - { id: board_two, adapter: board_two_mcp, max_results: 30, tools: { search: b2_search_jobs, details: b2_get_offer } }
  - { id: board_off, adapter: board_off_mcp, enabled: false }
tracker: { sheet: Pipeline }
situation:
  available_from: immediately
  reason_to_give_recruiters: "My previous fixed-term project has ended."
Y
cat > knowledge-base.md <<'M'
# Knowledge base (fictional)

## Logistics
Lives in Warsaw. Not an EU citizen: holds a Polish residence card with the right to work in Poland.

## Career
- 2021-2026: Senior Backend Engineer, Example Corp (fictional). Go services on PostgreSQL and Kubernetes, on-call lead.
- 2017-2021: Backend Engineer, Sample Systems (fictional). Python, Kafka, billing.

## Achievements
- Cut checkout latency from 900 ms to 240 ms by moving a hot path to Go.
- Led the split of a billing monolith into four services.

## Gaps
- No production experience with Rust.
M
