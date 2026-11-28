# Applications Tracker Schema

File: `paths.tracker` (default `applications-tracker.xlsx`), sheet `tracker.sheet` (default `Pipeline`). Every column, status name and color below can be overridden in `profile.yaml` under `tracker`.

## Columns (in order)
`#` | `Company` | `Role` | `Source` | `Status` | `Match %` | `Salary (<currency> gross)` | `Applied` | `Intro Call` | `Assignment` | `Tech Interview` | `Final Interview` | `Offer / Rejected` | `Next Action` | `Folder` | `Updated`

- The salary column name uses `compensation.currency` (for example `Salary (EUR gross)`), or `tracker.salary_column` if set.
- `Folder` - the company folder name (for example `acme-senior-backend-2026-03-28`) for cross-referencing `analysis.md` and docs.
- Stage columns (`Applied` -> `Offer / Rejected`) hold a date (YYYY-MM-DD) when the stage is completed and stay blank otherwise.
- Scripts never hardcode these names. `tracker.fields` maps each logical field (`number`, `company`, `role`, `source`, `status`, `match`, `applied`, `outcome`, `next_action`, `folder`, `updated`) to its header, and `tracker.stages` lists the stage columns with their role (`screen`, `assignment`, `interview`, `final`). Rename a header there and every script follows; `tracker.columns` only sets the order. `restyle_tracker.py` needs the `number`, `status` and `updated` columns.

## Valid status values (default)
| Status | Meaning | Row color |
|--------|---------|-----------|
| `BACKLOG` | Found, not yet analyzed | light grey |
| `To Apply` | Analyzed, ready to apply | light grey |
| `ANALYZING` | JD analysis in progress | blue |
| `SKIP` | Decided not to apply | red (dimmed) |
| `REFERRAL` | Applying via referral, pending submission | purple |
| `APPLYING` | CV tailoring / cover letter in progress | orange |
| `APPLIED` | Application submitted | orange |
| `CV SENT` | CV sent directly to a recruiter | orange |
| `SCREENING` | Recruiter / HR contact initiated | yellow |
| `INTERVIEW` | Technical or hiring-manager round | green |
| `OFFER` | Offer received | bright green |
| `REJECTED` | Rejected at any stage | red (dimmed) |
| `WITHDRAWN` | Withdrew or role filled | grey (dimmed) |

## Status roles
Scripts need to know which of your statuses mean "submitted, waiting", "got a reply", "reached interviews", "offer", "closed" and "in progress". The defaults match the table above; `tracker.default_new_status` (default `To Apply`) is the status of a new row. If you rename statuses (`tracker.statuses`), you must also map them in `profile.yaml`; the profile fails validation if a mapped name is missing from your statuses:

```yaml
tracker:
  status_roles:
    open_for_followup: [Submitted]
    replied: [Screening, Interviewing, Offer]
    interview: [Interviewing, Offer]
    offer: [Offer]
    closed: [Dropped]
    in_progress: [Preparing]
```

## Row sort order

Rows are sorted by `restyle_tracker.py` on every run.

**Primary sort:** status, most actionable first (the order of `tracker.statuses`; default):
`OFFER` -> `INTERVIEW` -> `SCREENING` -> `APPLYING` -> `REFERRAL` -> `APPLIED` -> `CV SENT` -> `ANALYZING` -> `To Apply` -> `BACKLOG` -> `SKIP` -> `REJECTED` -> `WITHDRAWN`

**Secondary sort:** `Updated` date descending.

The `#` column is renumbered after sorting.

## Row styling
- Header row: dark blue background (`#1F4E79`), white bold Calibri 10pt, height 32.
- Data rows: background and status text color from the status palette.
- Statuses marked `dimmed` (default `SKIP`, `REJECTED`, `WITHDRAWN`): all non-status cells dimmed to `#AAAAAA`.
- Status cell: bold, colored text matching the palette.
- All columns: Calibri 9pt, thin grey borders, frozen first row, autofilter on all columns.

## Column widths (approximate)
`#`=4 | Company=24 | Role=36 | Source=22 | Status=14 | Match%=10 | Salary=34 | stage columns=12-16 | Next Action=44 | Folder=28 | Updated=12

## Creating the file
`init-workspace` creates a tracker with the header row only (column names from `tracker.columns` or the defaults above); the first `restyle_tracker.py` run applies sorting, colors and widths. To rebuild from scratch, regenerate with openpyxl from the existing rows (never lose entries) and run `sh .jobsearch/run restyle_tracker`.
