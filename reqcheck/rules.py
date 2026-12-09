import re

#INCOSE GtWR: avoid vague, unverifiable terms
VAGUE_WORDS = [
    "appropriate", "adequate", "fast", "user-friendly", "easy", "flexible", 
    "as soon as possible", "etc", "and/or", "approximately", "sufficient", "robust"
]

#INCOSE: right use of the word "shall" in requirements
SHALL = re.compile(r"\bshall\b", re.IGNORECASE)
WEAK_MODALS = re.compile(r"\b(can|may|might|should|could)\b", re.IGNORECASE)    

# INCOSE GtWR: use active voice -- name the actor that does the action.
BE_VERBS = r"(?:be|is|are|was|were|been|being)"
IRREGULAR = r"(?:sent|set|shown|given|done|made|written|kept|held|sold|built|read)"
PASSIVE = re.compile(
    rf"\b{BE_VERBS}\s+(?:\w+ly\s+)?(\w+ed|{IRREGULAR})\b",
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
    findings = []
    for match in PASSIVE.finditer(requirement):
        findings.append(f"passive voice '{match.group(0)}'")
    return findings