import pytest
from reqcheck.rules import check_duplicates, check_ears, check_passive, check_vague_words, check_shall, check_asil, check_orphans, check_timing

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
        ("The ECU shall send the CAN frame.",            []),
        ("The ECU shall send the frame and can log it.", ["weak modal 'can'"]),
    ],
    ids=["clean", "uppercase", "missing", "should", "shall+may", "shallow-boundary", "CAN-acronym", "can-modal"],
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
        ("When the switch is pressed, the ECU shall activate the indicators.", []),
        ("When the switch is pressed, the lamp shall be activated.", ["passive voice 'be activated'"]),
        ("The fault code is stored by the ECU.", ["passive voice 'is stored'"]),
    ],
    ids=["active", "passive-ed", "adverb", "irregular-sent", "in-condition", "no-participle", "is-idle", "trigger-clause", "trigger-and-passive", "no-shall-fallback"],
)
def test_passive(text, expected):
    assert check_passive(text) == expected


@pytest.mark.parametrize(
    "asil, expected",
    [
        ("B",   []),
        (" b ", []),
        ("QM",  []),
        ("",    ["ASIL missing"]),
        (" ",   ["ASIL missing"]),
        ("E",   ["ASIL 'E' invalid"]),
    ],
    ids=["valid", "spaces-lowercase", "qm", "empty", "blank-space", "invalid"],
)
def test_asil(asil, expected):
    assert check_asil({"id": "SW-1", "asil": asil}) == expected


def test_orphan_found():
    rows = [
        {"id": "SYS-1", "parent_id": ""},
        {"id": "SW-4",  "parent_id": "SYS-9"},
    ]
    assert check_orphans(rows) == [("SW-4", "parent 'SYS-9' not found")]


def test_parent_later_in_list_is_not_orphan():
    rows = [
        {"id": "SW-1",  "parent_id": "SYS-1"},   # child first
        {"id": "SYS-1", "parent_id": ""},        # parent later
    ]
    assert check_orphans(rows) == []

@pytest.mark.parametrize("ids, expected", [
    (["SYS-1", "SYS-2"], []),
    (["SYS-3", "SYS-3"], [("SYS-3", "ID used 2 times")]),
    (["SYS-3"] * 3,      [("SYS-3", "ID used 3 times")]),
    (["SYS-3", "SYS-3 "], [("SYS-3", "ID used 2 times")]),
])
def test_check_duplicates(ids, expected):
    rows = [{"id": i} for i in ids]
    assert check_duplicates(rows) == expected

@pytest.mark.parametrize("text, expected", [
    ("When the hazard switch is pressed, the BodyCtrl ECU shall activate all turn indicators within 100 ms.", 0),
    ("When a CAN wake-up frame is received, the BodyCtrl ECU shall enter normal mode within 50 ms.", 0),
    ("The LightCtrl SWC shall toggle the LED when the button interrupt occurs.", 1),   # hidden trigger
    ("The BodyCtrl ECU shall store the last wiper setting.", 0),                        # ubiquitous
    ("The BodyCtrl ECU shall log a fault whenever the voltage drops.", 0),              # boundary: "whenever" is not "when"
    ("If the button is pressed, the LED shall toggle.", 1),                             # "then" missing
    ("If the CAN timeout occurs, then the WiperCtrl component shall enter fail-safe mode.", 0),
    ("The LightCtrl SWC shall switch on the low beam if the sensor signal is invalid.", 1),  # hidden condition
    ("The BodyCtrl ECU shall verify the signature of the new software.", 0),            # boundary: "verify" contains "if"
    ("While the ECU is in sleep mode, the BodyCtrl ECU shall keep the CAN transceiver in standby.", 0),
    ("The LightCtrl SWC shall keep the low beam on while the ignition is on.", 1),   # hidden state
    ("The BodyCtrl ECU shall log the fault; meanwhile the LED stays on.", 0),        # boundary
    pytest.param("While the ignition is on, when the button is pressed, the BodyCtrl ECU shall toggle the LED.", 0,
                 marks=pytest.mark.xfail(reason="complex EARS pattern (While + When) not supported yet")),   # known limit, kit #7                                                       # known limit, kit #7
])
def test_check_ears(text, expected):
    assert len(check_ears(text)) == expected

@pytest.mark.parametrize("text, expected", [
    ("The ECU shall send the frame within 100 ms.",       []),
    ("The ECU shall send the frame within 100ms.",        []),
    ("The ECU shall send the frame within 1.5 s.",        []),
    ("The ECU shall send the frame within 100.",          ["'within 100' has no time unit"]),
    ("The ECU shall send the frame within 100 after wake-up.", ["'within 100' has no time unit"]),
    ("The ECU shall react immediately.",                  ["timing 'immediately' is not measurable: give number + unit"]),
    ("The ECU shall send the frame cyclically every 10 ms.", []),
    ("The ECU shall store the fault code.",               []),
], ids=["ok", "no-space", "decimal", "no-unit", "word-not-unit", "vague", "vague-but-measured", "no-timing"])
def test_timing(text, expected):
    assert check_timing(text) == expected