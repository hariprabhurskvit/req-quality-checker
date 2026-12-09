import pytest
from reqcheck.rules import check_passive, check_vague_words, check_shall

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

@pytest.mark.parametrize(
    "text, expected",
    [
        ("The WiperCtrl component shall select the wiper speed.", []),
        ("The wiper speed shall be selected from the rain level.", ["passive voice 'be selected'"]),
        ("The fault code shall be automatically stored.",          ["passive voice 'be automatically stored'"]),
        ("The CAN message shall be sent every 10 ms.",             ["passive voice 'be sent'"]),
        ("The ECU shall store the code when the ignition is switched off.", ["passive voice 'is switched'"]),
        ("The bed is ready.",                                       []),
        ("The ECU shall enter sleep mode when the bus is idle.",   []),
    ],
    ids=["active", "passive-ed", "adverb", "irregular-sent", "in-condition", "no-participle", "is-idle"],
)
def test_passive(text, expected):
    assert check_passive(text) == expected