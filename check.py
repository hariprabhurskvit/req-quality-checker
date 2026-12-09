"""Run all requirement checks on one requirement text.

Usage:  python3 check.py "The ECU shall store the fault code."
"""
import sys

from reqcheck.rules import check_shall, check_vague_words, check_passive

RULES = [check_vague_words, check_shall, check_passive]


def main():
    if len(sys.argv) < 2:
        print('Usage: python3 check.py "<requirement text>"')
        return 2

    text = " ".join(sys.argv[1:])
    findings = []
    for rule in RULES:
        for finding in rule(text):
            findings.append(f"[{rule.__name__}] {finding}")

    if not findings:
        print("OK - no findings")
        return 0

    print(f"{len(findings)} finding(s):")
    for f in findings:
        print(f"  - {f}")
    return 1


if __name__ == "__main__":
    sys.exit(main())