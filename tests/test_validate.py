"""Tests for validate_coords: valid input passes through, bad input fails with a clear message."""

import numpy as np
import pandas as pd
import pytest

from pyography import validate_coords

# ---------------------------------------------------------------- valid input


def test_single_numbers_become_float_arrays() -> None:
    lat, lon = validate_coords(47.6, -122.3)
    assert lat.dtype == np.float64
    assert lon.dtype == np.float64
    assert lat.shape == ()  # a 0-dimensional array holds one value
    assert float(lat) == 47.6
    assert float(lon) == -122.3


@pytest.mark.parametrize(
    ("lat", "lon"),
    [
        (90.0, 180.0),  # the edges are valid: ranges are inclusive
        (-90.0, -180.0),
        (0, 0),  # integers are fine
    ],
)
def test_boundary_and_integer_values_are_accepted(lat: float, lon: float) -> None:
    out_lat, out_lon = validate_coords(lat, lon)
    assert float(out_lat) == lat
    assert float(out_lon) == lon


def test_lists_arrays_and_series_are_accepted() -> None:
    expected = np.array([47.6, 45.5])
    for lat in ([47.6, 45.5], np.array([47.6, 45.5]), pd.Series([47.6, 45.5])):
        out_lat, _ = validate_coords(lat, [-122.3, -122.7])
        np.testing.assert_array_equal(out_lat, expected)


def test_returned_arrays_can_be_modified() -> None:
    lat, _ = validate_coords([1.0, 2.0], 3.0)
    lat[0] = 5.0  # would raise if we returned NumPy's read-only broadcast views
    assert lat[0] == 5.0


def test_empty_input_gives_empty_arrays() -> None:
    lat, lon = validate_coords([], [])
    assert lat.size == 0
    assert lon.size == 0


# ---------------------------------------------------------------- TypeError: wrong kind of value


@pytest.mark.parametrize(
    ("lat", "message"),
    [
        (None, "lat is None"),
        ("47.6", "lat contains text"),
        (True, "lat contains True/False values"),
        ([47.6, None], "lat at index 1 is None"),
        ([47.6, "x"], "lat contains text"),  # NumPy turns the whole list into text (E-009)
    ],
)
def test_non_numbers_raise_type_error(lat: object, message: str) -> None:
    with pytest.raises(TypeError, match=message):
        validate_coords(lat, 0.0)  # type: ignore[arg-type]


def test_lon_errors_name_lon() -> None:
    with pytest.raises(TypeError, match="lon is None"):
        validate_coords(0.0, None)  # type: ignore[arg-type]


# ---------------------------------------------------------------- ValueError: bad value


def test_nan_raises_value_error() -> None:
    with pytest.raises(ValueError, match="lat at index 1 is NaN"):
        validate_coords([0.0, np.nan], [0.0, 0.0])


@pytest.mark.parametrize("bad_lat", [np.inf, -np.inf])
def test_infinity_is_out_of_range(bad_lat: float) -> None:
    with pytest.raises(ValueError, match="outside the valid range"):
        validate_coords(bad_lat, 0.0)


def test_error_message_points_to_the_first_bad_value() -> None:
    expected = r"lat at index 2 is 95, outside the valid range -90 to 90"
    with pytest.raises(ValueError, match=expected):
        validate_coords([10.0, 20.0, 95.0, 99.0], 0.0)


def test_mismatched_shapes_raise_value_error() -> None:
    with pytest.raises(ValueError, match=r"lat has shape \(3,\) and lon has shape \(2,\)"):
        validate_coords([1.0, 2.0, 3.0], [1.0, 2.0])


# ---------------------------------------------------------------- edge cases


def test_latitude_just_above_90_raises_value_error() -> None:
    with pytest.raises(ValueError, match="outside the valid range -90 to 90"):
        validate_coords(90.0001, 0.0)


def test_longitude_above_180_raises_value_error() -> None:
    with pytest.raises(ValueError, match="outside the valid range -180 to 180"):
        validate_coords(0.0, 180.5)


def test_single_latitude_is_repeated_to_match_longitudes() -> None:
    lat, lon = validate_coords(47.6, [-122.3, -122.4, -122.5])
    assert lat.shape == (3,)
    assert lon.shape == (3,)
    np.testing.assert_array_equal(lat, [47.6, 47.6, 47.6])
