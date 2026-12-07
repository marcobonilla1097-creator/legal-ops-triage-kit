"""Legal request triage.

Reads incoming legal requests from a CSV file, classifies each one with
transparent keyword rules, and assigns an owner, a priority, a response
deadline and an escalation flag.

The rules are deterministic on purpose: every routing decision can be
explained and audited. Anything ambiguous is flagged for human review
instead of being guessed.

Usage:
    python triage/triage.py data/sample_requests.csv
    python triage/triage.py data/sample_requests.csv --out triaged.csv
"""

import argparse
import csv
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

RULES_PATH = Path(__file__).with_name("rules.json")
PRIORITY_ORDER = ["P0", "P1", "P2", "P3"]


def load_rules(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _matches(text, keyword):
    """Whole-word / whole-phrase match, case-insensitive."""
    return re.search(r"\b" + re.escape(keyword.lower()) + r"\b", text) is not None


def bump_priority(priority):
    """Move one level up (P3 -> P2), never above P0."""
    i = PRIORITY_ORDER.index(priority)
    return PRIORITY_ORDER[max(i - 1, 0)]


def classify(subject, body, rules):
    """Return the triage decision for one request as a dict."""
    text = f"{subject} {body}".lower()

    hits = []
    for cat in rules["categories"]:
        matched = [k for k in cat["keywords"] if _matches(text, k)]
        if matched:
            hits.append((cat, matched))

    if hits:
        # Safety first: the most urgent category wins, then the most keyword hits.
        hits.sort(key=lambda h: (PRIORITY_ORDER.index(h[0]["priority"]), -len(h[1])))
        cat, matched = hits[0]
        reason = "matched: " + ", ".join(matched)
    else:
        cat, matched = rules["default"], []
        reason = "no rule matched"

    priority = cat["priority"]
    sla_hours = cat["sla_hours"]
    urgent = [k for k in rules["urgency_keywords"] if _matches(text, k)]
    if urgent and priority != "P0":
        priority = bump_priority(priority)
        # A higher priority also gets the shorter deadline of that level.
        sla_hours = min(sla_hours, rules["priority_sla_hours"][priority])
        reason += f"; urgency bump ({', '.join(urgent)})"

    # Human review when the rules cannot decide cleanly.
    needs_review = not hits or len({h[0]["name"] for h in hits}) > 1

    return {
        "category": cat["name"],
        "label": cat["label"],
        "owner": cat["owner"],
        "priority": priority,
        "sla_hours": sla_hours,
        "escalate": cat["escalate"],
        "needs_human_review": needs_review,
        "playbook": cat["playbook"],
        "reason": reason,
    }


def due_by(received_at, sla_hours):
    received = datetime.fromisoformat(received_at)
    return (received + timedelta(hours=sla_hours)).isoformat(timespec="minutes")


def triage_file(path, rules):
    results = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            decision = classify(row["subject"], row["body"], rules)
            decision["id"] = row["id"]
            decision["subject"] = row["subject"]
            decision["due_by"] = due_by(row["received_at"], decision["sla_hours"])
            results.append(decision)
    # Most urgent first, then earliest deadline.
    results.sort(key=lambda r: (PRIORITY_ORDER.index(r["priority"]), r["due_by"]))
    return results


COLUMNS = ["id", "priority", "label", "owner", "due_by", "escalate",
           "needs_human_review", "subject", "reason", "playbook"]


def print_table(results):
    for r in results:
        flags = []
        if r["escalate"]:
            flags.append("ESCALATE")
        if r["needs_human_review"]:
            flags.append("REVIEW")
        flag_text = f" [{' / '.join(flags)}]" if flags else ""
        print(f"{r['priority']} | {r['id']} | {r['owner']:<18} | due {r['due_by']} | "
              f"{r['subject']}{flag_text}")
        print(f"     -> {r['label']} ({r['reason']})")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Triage incoming legal requests.")
    parser.add_argument("csv_path", help="CSV with columns id, received_at, requester, subject, body")
    parser.add_argument("--out", help="Optional path to write the triaged queue as CSV")
    args = parser.parse_args(argv)

    results = triage_file(args.csv_path, load_rules())
    print_table(results)

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nWrote {len(results)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
