import re
from collections import Counter

#INCOSE GtWR: avoid vague, unverifiable terms
VAGUE_WORDS = [
    "appropriate", "adequate", "fast", "user-friendly", "easy", "flexible", 
    "as soon as possible", "etc", "and/or", "approximately", "sufficient", "robust"
]

#INCOSE: right use of the word "shall" in requirements
SHALL = re.compile(r"\bshall\b", re.IGNORECASE)
WEAK_MODALS = re.compile(r"\b(can|may|might|should|could)\b")    

# INCOSE GtWR: use active voice -- name the actor that does the action.
BE_VERBS = r"(?:be|is|are|was|were|been|being)"
IRREGULAR = r"(?:sent|set|shown|given|done|made|written|kept|held|sold|built|read)"
PASSIVE = re.compile(
    rf"\b{BE_VERBS}\s+(?:\w+ly\s+)?(\w+ed|{IRREGULAR})\b",
    re.IGNORECASE,
)
# EARS: keyword -> what it introduces. The keyword must lead the sentence.
EARS_KEYWORDS = {
    "when":  ("trigger", ""),
    "while": ("state", ""),
    "if":    ("unwanted condition", "then "),
}

# ISO 26262 hygiene: every requirement carries a valid ASIL (QM = not safety-relevant).
ALLOWED_ASIL = {"QM", "A", "B", "C", "D"}

# Timing must be measurable: number + unit.
TIME_UNITS = {"us", "µs", "ms", "s", "min", "h"}
TIME_VALUE = re.compile(r"\d\s*(?:us|µs|ms|s|min|h)\b")
TIME_LIMIT = re.compile(r"\bwithin\s+(\d+(?:\.\d+)?)\s*(\w*)")
VAGUE_TIMING = re.compile(
    r"\b(immediately|quickly|promptly|periodically|cyclically|in time|in real time|without delay)\b",
    re.IGNORECASE,
)

def check_shall(requirement: str) -> list[str]:
    """INCOSE R2-style check: binding requirements use 'shall' and not weak modals."""
    findings = []
    if not SHALL.search(requirement):
        findings.append("missing 'shall'")
    for word in WEAK_MODALS.findall(requirement):
        findings.append(f"weak modal '{word}'")
    return findings
        

def check_vague_words(requirement: str) -> list[str]:
    """Return the vague words found in one requirement."""
    text = requirement.lower()
    found = []
    for word in VAGUE_WORDS:
        if re.search(r"\b" + re.escape(word) + r"\b", text):
            found.append(word)
    return found


def check_passive(requirement: str) -> list[str]:
    """INCOSE R2-style check: flag passive voice (be-verb + past participle)."""
    _, _, after = requirement.partition("shall")   # NEW
    scope = after or requirement                   # NEW
    findings = []
    for match in PASSIVE.finditer(scope):          # CHANGED: was requirement
        findings.append(f"passive voice '{match.group(0)}'")
    return findings


def check_ears(requirement: str) -> list[str]:
    """EARS check: 'when' (event), 'while' (state) and 'if ... then' (unwanted) must lead the sentence."""
    text = requirement.strip()
    findings = []
    for keyword, (part, link) in EARS_KEYWORDS.items():
        present = re.search(rf"\b{keyword}\b", text, re.IGNORECASE)
        leads = re.match(rf"{keyword}\b[^,]+,\s*{link}the\b.*\bshall\b", text, re.IGNORECASE)
        if present and not leads:
            findings.append(f"{part} '{keyword}' not in EARS form: use '{keyword.capitalize()} <{part}>, {link}the <system> shall <response>'")
    return findings

def check_asil(row: dict) -> list[str]:
    """Row rule: ASIL must be filled and one of QM, A, B, C, D."""
    asil = (row.get("asil") or "").strip().upper()
    if not asil:
        return ["ASIL missing"]
    if asil not in ALLOWED_ASIL:
        return [f"ASIL '{asil}' invalid"]
    return []

def check_orphans(rows: list[dict]) -> list[tuple[str, str]]:
    """Dataset rule: every parent_id must point to an existing requirement id."""
    ids = {row["id"].strip() for row in rows}          # pass 1
    findings = []
    for row in rows:                                    # pass 2
        parent = (row.get("parent_id") or "").strip()
        if parent and parent not in ids:
            findings.append((row["id"], f"parent '{parent}' not found"))
    return findings

def check_duplicates(rows: list[dict]) -> list[tuple[str, str]]:
    """Dataset rule: flag any requirement ID used more than once."""
    counts = Counter(row["id"].strip() for row in rows)
    return [
        (req_id, f"ID used {n} times")
        for req_id, n in counts.items()
        if n > 1
    ]

def check_timing(requirement: str) -> list[str]:
    """Timing must be measurable: number + unit."""
    findings = []
    if not TIME_VALUE.search(requirement):                             # 1: no measured time in the text
        for word in VAGUE_TIMING.findall(requirement):
            findings.append(f"timing '{word}' is not measurable: give number + unit")
    for number, unit in TIME_LIMIT.findall(requirement):
        if unit not in TIME_UNITS:                                     # 2: the next word is not a time unit
            findings.append(f"'within {number}' has no time unit")
    return findings