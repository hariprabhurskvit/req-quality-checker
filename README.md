# req-quality-checker

Catch weak requirements before they reach the right side of the V-model.
A small Python tool that checks requirement sets against common INCOSE writing
rules and basic traceability hygiene — built as a learning and portfolio project
by a systems engineer (MBSE, automotive E/E, ASPICE).

## What it checks

| Type    | Rule            | Flags                                           |
|---------|-----------------|-------------------------------------------------|
| TEXT    | vague words     | ambiguous terms such as "fast", "appropriate"  |
| TEXT    | shall           | missing "shall" and weak modals (should, may)   |
| TEXT    | passive voice   | "shall be selected" — hides the responsible actor |
| ROW     | ASIL            | missing or invalid ASIL (allowed: QM, A–D)      |
| DATASET | orphan          | parent_id pointing to a non-existent requirement |
| DATASET | duplicate ID    | the same ID used more than once                 |
| TEXT    | EARS            | "when" / "while" / "if … then" conditions not in EARS form |
| TEXT    | timing          | vague timing ("cyclically") and limits without a unit ("within 100") |


## Quickstart

```bash
git clone https://github.com/<your-user>/req-quality-checker.git
cd req-quality-checker
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install pytest
python3 check.py data/sample_requirements.csv
python3 -m pytest -q
```

## Sample output

```text
SYS-1  check_passive      passive voice 'is detected'
SYS-3  check_vague_words  appropriate
SYS-3  check_shall        missing 'shall'
SYS-3  check_shall        weak modal 'should'
SW-2   check_passive      passive voice 'be selected'
SW-3   check_asil         ASIL missing
SW-4   check_ears         trigger 'when' not in EARS form: use 'When <trigger>, the <system> shall <response>'
SW-5   check_vague_words  fast
SW-5   check_shall        missing 'shall'
SW-5   check_asil         ASIL missing
SW-12  check_ears         trigger 'when' not in EARS form: use 'When <trigger>, the <system> shall <response>'
SW-14  check_ears         state 'while' not in EARS form: use 'While <state>, the <system> shall <response>'
SW-17  check_ears         unwanted condition 'if' not in EARS form: use 'If <unwanted condition>, then the <system> shall <response>'
SW-18  check_timing       timing 'cyclically' is not measurable: give number + unit
SW-19  check_timing       'within 100' has no time unit
SW-4   check_orphans      parent 'SYS-9' not found
SYS-3  check_duplicates   ID used 2 times

Rule               Findings
check_ears                4
check_shall               3
check_passive             2
check_vague_words         2
check_asil                2
check_timing              2
check_orphans             1
check_duplicates          1

20 requirements, 11 with findings, 17 findings in total
```

The sample CSV contains 20 synthetic SYS/SW requirements with planted defects.

## Design

Rules come in three types, chosen by what a rule needs to see:

- **TEXT** — one requirement sentence (e.g. passive voice)
- **ROW** — one CSV row with all its attributes (e.g. ASIL)
- **DATASET** — the whole set at once (e.g. orphans, duplicates)

Every rule returns findings as `(id, rule, message)` tuples, so adding a rule
means writing one function and registering it in `check.py`.

## Limits

- Regex heuristics, not language understanding — expect some false positives/negatives.
- English requirements only.
- Passive-voice detection covers regular and common irregular participles only.
- Complex EARS (While + When) gives false positives; conditions after "shall" can trigger the passive rule.
- "within 5 km/h" is flagged as a missing time unit; "check if" is flagged as a condition (write "whether").

## Roadmap

- [ ] EARS pattern classification (event-driven, state-driven, unwanted behaviour, …)
- [ ] Severity levels (error / info) to avoid alarm fatigue
- [x] Shared test data via pytest fixtures
- [ ] HTML / Excel report
- [ ] Requirement ↔ test traceability check
- [ ] GitHub Actions CI with a tests-passing badge