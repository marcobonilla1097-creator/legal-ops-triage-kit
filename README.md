# Legal Ops Triage Kit

A small, practical toolkit for running the intake side of an in-house Legal team: **playbooks** for how requests are handled, **AI prompts** with human-review guardrails, and a **triage script** that routes each request to an owner with a priority and a deadline.

Built by Marco Bonilla, a Peruvian lawyer working in remote legal support for U.S. law firms, as a hands-on exercise in legal operations and AI-assisted workflows.

## Why

Legal teams lose time when requests arrive in many places, sit without an owner, or reach attorneys before anyone has sorted them. This kit shows one way to fix that:

1. **One intake process**, written down, that anyone can follow.
2. **Transparent rules** that route requests automatically and flag anything ambiguous for a person.
3. **AI where it helps** (drafting, summarizing, suggesting a route) and **never where it shouldn't** (legal notices, final legal decisions).

## What's inside

```
playbooks/
  legal-request-triage.md     How every request is classified, routed, acknowledged and closed
  legal-notice-handling.md    Subpoenas and law-enforcement requests: log, preserve, escalate
prompts/
  README.md                   Guardrails for using AI in legal operations
  triage-suggestion.md        Suggest category, owner and priority for a request
  document-summary.md         2-minute summary of a contract for counsel, with citations
  requester-acknowledgement.md  Same-day first reply to the requester
triage/
  triage.py                   Rule-based triage script (Python standard library only)
  rules.json                  Categories, owners, priorities and deadlines, editable without code
data/
  sample_requests.csv         Eight sample requests (fictional)
tests/
  test_triage.py              Unit tests
```

## Run the triage script

Requires Python 3.9 or newer. No packages to install.

```bash
python triage/triage.py data/sample_requests.csv
```

Example output:

```
P0 | REQ-002 | General Counsel    | due 2026-12-07T13:40 | Subpoena received by email [ESCALATE]
     -> Subpoena / law-enforcement / legal notice (matched: subpoena, served)
P1 | REQ-004 | Commercial Counsel | due 2026-12-08T10:30 | Vendor MSA redline
     -> Commercial contract review (matched: msa, redline, vendor; urgency bump (urgent, eod))
P3 | REQ-006 | Legal Operations   | due 2026-12-10T11:20 | Using a customer logo [REVIEW]
     -> General legal question (no rule matched)
```

Save the triaged queue as a CSV (for a spreadsheet or a ticketing tool):

```bash
python triage/triage.py data/sample_requests.csv --out triaged.csv
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## How the routing works

- Each category in `rules.json` has keywords, an owner, a priority (P0 to P3) and a response deadline.
- Matching is whole-word, so "contractor" is not read as "contract".
- **Safety first:** if a request matches several categories, the most urgent one wins (a request mentioning a subpoena always goes to the General Counsel).
- **Urgency:** words like "urgent" or "EOD" raise the priority one level and shorten the deadline to match.
- **Human review:** a request that matches no category, or more than one, is flagged `REVIEW` so a person decides. The script never guesses silently.
- Every decision includes the reason (the words that matched), so routing can be explained and audited.

Changing who owns what, or adding a category, only means editing `rules.json`.

## Design choices

- **Deterministic rules before AI.** Routing has to be explainable to the team and to auditors. AI prompts are used for the fuzzy cases flagged for review, and their output is checked by a person.
- **No external dependencies**, so it runs anywhere and is easy to read.
- **Fictional sample data only.** No real client or company information.

## Possible next steps

- Read requests straight from a shared inbox or a ticketing tool instead of a CSV.
- Post P0 items to a team chat channel automatically.
- Track response times against the deadlines to see where the queue slows down.

## License

MIT. See [LICENSE](LICENSE).
