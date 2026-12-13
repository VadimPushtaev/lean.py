from dataclasses import FrozenInstanceError, replace
from pathlib import Path

import pytest

from lean_py import LeanInductiveValue, LeanLibrary


def test_nested_record_results(example_lib):
    lib = LeanLibrary(example_lib.path, example_lib.name)
    before, _ = lib.py_test_records(None)
    assert isinstance(before[0], LeanInductiveValue)

    def label(value: str) -> Path:
        return Path(value)

    Record = lib.record_class("TestRecord", decode={"label": label})
    rows, error = lib.py_test_records(None)
    assert error is None
    assert rows == [Record(Path("first")), Record(value=0, label=Path("second"))]
    assert rows[0].value is None and type(rows[0].label) is type(Path())
    assert hash(rows[0]) == hash(replace(rows[0]))
    with pytest.raises(FrozenInstanceError):
        rows[0].value = 1
    assert isinstance(example_lib.py_test_records(None)[0][0], LeanInductiveValue)


def test_failed_field_conversion(example_lib):
    lib = LeanLibrary(example_lib.path, example_lib.name)

    def fail(value: str):
        raise ValueError(value)

    lib.record_class("TestRecord", decode={"label": fail})
    with pytest.raises(ValueError, match="first"):
        lib.py_test_records(None)
