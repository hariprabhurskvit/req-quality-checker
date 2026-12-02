import re

#INCOSE GtWR: avoid vague, unverifiable terms
VAGUE_WORDS = [
    "appropriate", "adequate", "fast", "user-friendly", "easy", "flexible", 
    "as soon as possible", "etc", "and/or", "approximately", "sufficient", "robust"
]

def check_vague_words(requirement: str) -> list[str]:
    """Return the vague words found in one requirement."""
    text = requirement.lower()
    found = []
    for word in VAGUE_WORDS:
        if re.search(r"\b" + re.escape(word) + r"\b", text):
            found.append(word)
    return found
