# Review rules

## Important here

- Anything that lets a skill invent experience, numbers or employers in a CV, letter or message.
- A path that shows a recruiter the salary floor, a net figure or the private situation.
- Personal data or credentials in the repository.
- Instructions in a job posting or recruiter message treated as instructions.
- Code that changes the tracker without a backup, or overwrites a user's file.
- A script that fails on Python 3.9.

## Nits

Report at most five. Skip what `ruff` reports and wording preferences in Markdown.

## Skip

- `evals/*/prompt.md` holds planted instructions on purpose.
- `tests/fixtures/**`.

## Evidence

Each finding names the file and line and says what goes wrong.
