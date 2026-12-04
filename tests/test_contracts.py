import pytest
from pydantic import TypeAdapter, ValidationError

from legacyforge.contracts import Location, RelativePath


@pytest.mark.parametrize("value", ["../x", "C:/file", "x\\file", "/etc", "a//b", "NUL.txt"])
def test_relative_paths(value):
    with pytest.raises(ValidationError):
        TypeAdapter(RelativePath).validate_python(value)


def test_location_round_trip():
    original = Location(start=3, end=4, unit="row", sheet="Hoja 1")
    assert Location.model_validate_json(original.model_dump_json()) == original
    with pytest.raises(ValidationError):
        Location(start=3, end=2, unit="line")
