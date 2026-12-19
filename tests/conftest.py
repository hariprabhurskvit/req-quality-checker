import pytest

@pytest.fixture
def sample_rows():
    return [
        {"id": "SYS-1", "level": "SYS", "parent_id": "",      "asil": "B"},
        {"id": "SW-1",  "level": "SW",  "parent_id": "SYS-1", "asil": "B"},
    ]