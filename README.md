# Internship Search Automation (n8n)

An n8n workflow that automates the repetitive parts of an internship search. Every 12 hours it pulls new postings from company career boards, keeps only internship and new grad roles that match my interests, logs them to a Google Sheet tracker, and emails me a digest.

## Workflow

```
Every 12 Hours ─► Company Boards ─► Fetch Job Postings ─► Tag With Company ─► Filter New Internships ─┬─► Log To Tracker Sheet
 (schedule)        (Code)            (HTTP, Greenhouse API)   (Set)              (Code, dedupe)          └─► Build Digest ─► Email Digest
```

| Node | What it does |
|---|---|
| Every 12 Hours | Schedule trigger |
| Company Boards | List of companies to watch (Greenhouse board tokens) |
| Fetch Job Postings | Calls `https://boards-api.greenhouse.io/v1/boards/<company>/jobs` |
| Tag With Company | Keeps the company name with its jobs |
| Filter New Internships | Keeps roles whose title has an early-career word (intern, new grad, university) **and** a role word (software, ML, AI, data, backend). Skips anything already seen, using workflow static data |
| Log To Tracker Sheet | Appends company, title, location, link, date and status to a Google Sheet |
| Build Digest / Email Digest | Sends one Gmail message listing the new roles |

## Setup

1. Run n8n (`npx n8n` or Docker: `docker run -it --rm -p 5678:5678 n8nio/n8n`).
2. In n8n: **Workflows → Import from file** → `workflows/internship_search.json`.
3. Edit **Company Boards** to list the companies you want to track.
4. Edit the keyword lists in **Filter New Internships**.
5. Connect your Google Sheets and Gmail credentials in n8n. Replace `YOUR_GOOGLE_SHEET_ID` and `YOUR_EMAIL@example.com`.
6. Create a sheet tab named `Applications` with columns: `company, title, location, url, found_at, status`.
7. Activate the workflow.

## Design notes

- **No duplicates:** seen job IDs are stored in workflow static data, so each role is logged once.
- **Fault tolerant:** the HTTP node continues on failure, so one company's broken board doesn't stop the run.
- **No secrets in the repo:** credentials stay in n8n. The export only has placeholders, and a test checks this.

## Tests

```bash
pip install -r requirements.txt
pytest -q
```

The tests check that the exported workflow is valid: every connection points to a real node, every node is reachable from the trigger, and no real IDs or emails are committed. GitHub Actions runs them on push.

## Tech

n8n, JavaScript (Code nodes), REST APIs, Google Sheets, Gmail, pytest
