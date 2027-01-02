# Build CV / cover letter from a spec (`build_application.py`)

One spec per application, one builder. No per-company scripts.

```
sh .jobsearch/run build_application <company-folder> [--cv] [--letter] [--verify] [--spec FILE] [--out-dir DIR] [--force]
```

- Reads `<company-folder>/spec.json`. Builds the sections present (`cv`, `letter`) unless `--cv` / `--letter` narrows it.
- Starts from the untouched base CV (`paths.base_cv`) and converts with LibreOffice (`soffice`, must be installed); prints the paragraphs it cut.
- Output names come from `identity.output_name_pattern` only (default `{first}-{last}-{kind}`: no company or role). Do not rename or copy the outputs; a `file_name` in a spec is ignored.
- A second role at the same company uses `--spec spec-<role>.json --out-dir <company-folder>/<role>`, so the same names do not clash.
- `--verify` runs `verify_pdf.py` (pages, ATS text layer, ASCII date hyphens, the profile email, `must_contain`), `verify_layout.py`, and a keyword coverage list.
- **Never overwrites existing output** (submitted materials are immutable): use `--out-dir DIR` for a test rebuild; `--force` only on purpose.
- Exit code 1 if the page count or layout fails.
- Wording edits = edit `spec.json` and rebuild. Do not clone scripts.
- Find your base CV's paragraph indices with `sh .jobsearch/run lib/cvbuild --map`.

## Workflow (spec first, build once)
1. Draft `spec.json` from the JD analysis and the knowledge base (the Factual Grounding Audit applies).
2. Show the user the grey-zone or stretch bullets (keep / soften / drop) and the `drop` order; get one approval.
3. Build once with `--verify`; run the Draft Review Pass; apply fixes by editing the spec; rebuild with `--out-dir` and replace, or delete the draft output first (`--force` only for unsubmitted drafts).
4. The spec stays in the folder as the record of exactly what was submitted (the Follow-up Rules need it: no new claims).

## spec.json
```json
{
  "cv": {
    "title": "Header job title line",
    "summary": "Professional summary paragraph",
    "skills": [["Label", "comma, separated, values"]],
    "edits": [
      {"p": 21, "text": "replace whole base paragraph 21"},
      {"p": 25, "replace": ["old substring", "new substring"]},
      {"p": 44, "append": " text appended"}
    ],
    "drop": [34, 54, 56],
    "keep_with_next": [20, 31],
    "keep_together": [32],
    "max_pages": 2,
    "must_contain": ["critical keyword"],
    "keywords": ["coverage list"]
  },
  "letter": {
    "headline": "defaults to cv.title",
    "date": "27 October 2026",
    "re": "Re: Role - Company",
    "salutation": "Dear Team,",
    "paragraphs": ["...", "..."],
    "closing": "Best regards,",
    "max_chars": 1000
  }
}
```

- **Section detection:** the builder finds the title, summary, skills block and experience by the headings configured in `cv_map` (defaults: "PROFESSIONAL SUMMARY", "SKILLS", "PROFESSIONAL EXPERIENCE"; a heading is a short paragraph containing the keyword). Override with `cv_map.*_heading` or explicit `cv_map.indices`. A missing heading stops the build with a clear message.
- `skills`: as many lines as the base CV's skills block has; unused lines are removed.
- `p` indices refer to base-CV paragraphs (print them with `--map`). The builder asserts that `replace` strings exist.
- `drop`: paragraph indices in priority order (lowest value first, per the CV Trimming Rule). The builder removes them one at a time until the CV fits `max_pages` with a clean layout.
- `keep_with_next`: defaults to every paragraph starting with a prefix in `cv_map.keep_with_next_prefixes`; when that list is empty the builder detects entry headers itself (a bold paragraph with a tab, i.e. role and dates, through the bold label line ending in `:`) so a header is never stranded at the bottom of a page.
- The letter's name and contact line come from the base CV; the signature uses `identity.full_name`; em dashes are rejected when `style.forbid_em_dash` is on.
- An ASCII hyphen in date ranges is enforced by `--verify`.


## Without LibreOffice

If `soffice` is not installed, `build_application.py` writes the `.docx` only (or pass `--docx-only`), runs text checks on it (email, `must_contain`, em dash, keyword coverage) and exits with code 2. Page count, the PDF text layer and layout are not checked in that mode and `drop` trimming is not applied. Install LibreOffice and rebuild with `--force` for the full check. Exit codes: 0 verified, 1 a check failed, 2 built DOCX only.
