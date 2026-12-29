# Local data and commands

Run from the starter root. Use UTF-8. Commands below omit the `python3 gig.py` prefix. Follow the examples produced by `schema`. Empty values are placeholders. Do not create real records from the documentation or tests.

## Intake

- `init` creates missing folders and blank files. `intake` inventories documents and extracts plain text from DOCX into the private evidence folder. Both preserve existing candidate records.
- `evidence-bank/candidate.json` holds a name, one contact line, an optional shareable portfolio URL and a list of claims. Each claim needs a unique ID such as `C01`, a kind, usable text, precise source locator, status and boolean share permission. Source can be a file and page, dated public URL or dated candidate confirmation. Keep time periods and owners clear.
- Kinds are `summary`, `skill`, `experience`, `project`, `education` and `language`. Use `group` for role, organisation and dates, project name, or qualification. Include an optional public URL. Use `pending`, `approved` or `rejected`. Only approved claims enter scoring. Only approved claims with `share` true may enter documents.
- `search-preferences/search.json` holds arrays of approved titles, working languages, levels, sectors, exclusions and engagements (`employee` or `contractor`). Record role-specific language levels, ordering and other details in notes. Work country is NL and sponsorship is required. Routes are `unknown`, `hsm`, `blue_card` or `other`.
- `check` validates these files. `approve --confirmed` binds their current content to the candidate's review. Any substantive change invalidates that review. The flag records a decision the candidate has made. It does not replace asking them.

## Job form

Use `form short-slug` for a fresh blank inbox file. Fill the form via file editing, keeping any non-public correspondence local. Supply a primary HTTPS URL, a requisition when known, the full substantive job text in `jd`, the ISO date checked (YYYY-MM-DD) and `live` true only after checking the role. Use `notes` for provenance, unresolved issues and salary.

| Field | Accepted values and evidence |
| --- | --- |
| `mode`, `area` | onsite, hybrid, remote or unknown. Area is amsterdam (includes Amstelveen), randstad, outside or unknown. Add a verbatim location_quote. |
| `engagement`, `language_ok` | employee, contractor or unknown. Language match is yes, no or unknown. Verify against the profile. |
| `sponsorship` | offered, no or unknown. For offered or no, include a verbatim sponsor_quote about this role. |
| `nl_remote` | yes, no or unknown. Supply a remote_quote for yes or no. This concerns hiring in the Netherlands, separately from immigration. |
| `employer_evidence` | Additional employer text specific to this role. Give a dated URL or private correspondence reference in employer_reference. Every quote must occur in this text or the job description. |
| `register` | listed, missing or unknown. Record entity, register_checked date and eight-digit KVK as text for listed. Use only the IND work register. |
| `route`, `income` | Use the same route values as in preferences. Income is met, below or unknown. For a conclusion supply income_evidence and the applicable official IND income_source URL. |
| `requirements` | List of objects with quote, coverage, claims and why. Use an exact JD quote, coverage direct or partial with one or more approved IDs, gap for a confirmed shortfall or unknown for unverified skills with no IDs. |

`record job-tracker/inbox/short-slug.json` validates and saves the role. The helper validates field types and excerpt presence. Claude must check meaning, the actual web pages, work eligibility, role scope and evidence quality. Fit uses equal weights, full credit for direct evidence, half for partial, zero for gaps and unknowns. No mapped requirements means no percentage. Screening is separate. Refresh after profile changes and check every listing live again before relying on it. The helper flags checks older than seven days and register checks older than 31 days as an extra precaution.

## History and outputs

- `list` shows new leads. `list --scope remote` and `list --scope sponsors` restrict the view. `list --all` includes excluded and previously actioned jobs. Use `job-tracker/jobs.json` to read role details and dated events. Only the helper edits this ledger.
- `track J0001 selected --confirmed` records a specific choice. Other stages are drafted, applied, interview, offer, rejected, withdrawn, declined, dismissed and closed. Use `--note` only with short, safely quoted text. Logging records the date of the update. Preserve a different actual event date in the note. Reconcile earlier events before changing a stage.
- `draft J0001 cv C01 C03` creates a printable HTML CV using reviewed wording. `draft J0001 letter C03` takes the role-specific letter input in the applications folder. Both produce versioned private source files. The helper checks IDs and permissions. Review all prose separately.
- `interview J0001` and `weekly` produce versioned Markdown notes. No action sends data or modifies a remote repository.

If a command reports an error, resolve it before continuing. Never alter the helper, confirmation flags, dates or evidence to force an outcome. Keep private backups and avoid concurrent writes to the same working folder.
