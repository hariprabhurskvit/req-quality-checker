import pytest
from reqcheck.rules import check_vague_words, check_shall

def test_finds_vague_word():
    assert check_vague_words("The system shall respond fast.") == ["fast"]

def test_clean_requirement():
    assert check_vague_words("The system shall respond within 200ms.") == []

def test_multiple_vague_words():
    req = "The HMI shall be user-friendly and/or flexible."
    assert check_vague_words(req) == ["user-friendly", "flexible", "and/or"]

@pytest.mark.parametrize(
    "text, expected",
    [
        ("The ECU shall store the fault code.",          []),
        ("The ECU SHALL store the fault code.",          []),
        ("The ECU stores the fault code.",               ["missing 'shall'"]),
        ("The ECU should store the fault code.",         ["missing 'shall'", "weak modal 'should'"]),
        ("The ECU shall store and may log the code.",    ["weak modal 'may'"]),
        ("The tank level stays shallow.",                ["missing 'shall'"]),
    ],
    ids=["clean", "uppercase", "missing", "should", "shall+may", "shallow-boundary"],
)
def test_shall(text, expected):
    assert check_shall(text) == expected