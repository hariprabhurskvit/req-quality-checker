from reqcheck.rules import check_vague_words

def test_finds_vague_word():
    assert check_vague_words("The system shall respond fast.") == ["fast"]

def test_clean_requirement():
    assert check_vague_words("The system shall respond within 200ms.") == []

def test_multiple_vague_words():
    req = "The HMI shall be user-friendly and/or flexible."
    assert check_vague_words(req) == ["user-friendly", "flexible", "and/or"]