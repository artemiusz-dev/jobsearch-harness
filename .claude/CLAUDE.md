# jobsearch-harness

A Claude Code plugin: a job-search pipeline configured through `profile.yaml` and presets. `template/CLAUDE.md` is
what a user's workspace gets; this file is for working on the plugin, and lives in `.claude/` because the validator
rejects a `CLAUDE.md` at a plugin root.

- No personal data, ever: fictional fixtures only (CONTRIBUTING.md). `scripts/privacy_audit.py` checks the tracked files and
  the commit identities.
- `.venv/bin/python -m pytest` and `.venv/bin/ruff check scripts tests` must pass, on Python 3.9 as well.
- A change under a `shipped` path in `release.json` needs a version bump and a CHANGELOG section.
- `claude plugin eval .` costs model calls; run the cases a change can affect.
- A CI job or matrix version that is renamed also needs the repository ruleset on `main` updated, or pull requests
  wait for a check that never arrives.
- A skill reads roles, stacks, countries and names from the profile and never hardcodes them.
