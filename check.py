"""Run all requirement checks on one requirement text.

Usage:  python3 check.py "The ECU shall store the fault code."
        python3 check.py data/sample_requirements.csv
"""
import csv
import sys
from collections import Counter

from reqcheck.rules import check_duplicates, check_shall, check_vague_words, check_passive, check_ears, check_asil, check_orphans, check_timing

TEXT_RULES = [check_vague_words, check_shall, check_passive, check_ears, check_timing]   # get one text
ROW_RULES = [check_asil]                                         # get one row
DATASET_RULES = [check_orphans, check_duplicates]                                  # get all rows


def check_text(text):
    """Return (rule, message) pairs for one requirement test"""
    findings = []
    for rule in TEXT_RULES:
        for message in rule(text):
            findings.append((rule.__name__, message))           # tuple: two slots
    return findings

def check_rows(rows):
    """Return (req_id, rule, message) tuples for all rows."""
    findings = []
    for row in rows:
        for rule_name, message in check_text(row["text"]):
            findings.append((row["id"], rule_name, message))
        for rule in ROW_RULES:
            for message in rule(row):
                findings.append((row["id"], rule.__name__, message))
    for rule in DATASET_RULES:
        for req_id, message in rule(rows):
            findings.append((req_id, rule.__name__, message))
    return findings

def print_report(rows, findings):
    for req_id, rule, message in findings:
        print(f"{req_id:<7}{rule:<19}{message}")

    counts = Counter(rule for _, rule, _ in findings)
    print(f"\n{'Rule':<19}{'Findings':>8}")
    for rule, n in counts.most_common():
        print(f"{rule:<19}{n:>8}")

    flagged = {req_id for req_id, _, _ in findings}
    print(f"\n{len(rows)} requirements, {len(flagged)} with findings, "
          f"{len(findings)} findings in total")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2

    if sys.argv[1].endswith(".csv"):
        with open(sys.argv[1], newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))      # list, because we loop twice
        findings = check_rows(rows)
        print_report(rows, findings)
    else:
        findings = check_text(" ".join(sys.argv[1:]))
        for rule_name, message in findings:
            print(f"[{rule_name}] {message}")
        if not findings:
            print("OK - no findings")

    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())