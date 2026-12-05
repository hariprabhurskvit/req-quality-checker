from reqcheck.rules import check_vague_words, check_shall

def test_finds_vague_word():
    assert check_vague_words("The system shall respond fast.") == ["fast"]

def test_clean_requirement():
    assert check_vague_words("The system shall respond within 200ms.") == []

def test_multiple_vague_words():
    req = "The HMI shall be user-friendly and/or flexible."
    assert check_vague_words(req) == ["user-friendly", "flexible", "and/or"]

def test_shall_clean():
    assert check_shall("The ECU shall store the fault code.") == []

def test_shall_missing():
    assert "missing 'shall'" in check_shall("The ECU stores the fault code.")

def test_weak_modal_should():
    findings = check_shall("The ECU should store the fault code.")
    assert "weak modal 'should'" in findings
    assert "missing 'shall'" in findings