"""Tests for geodesic_distance: known values, tricky geography, GeographicLib reference data."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pyography import geodesic_distance

REFERENCE = Path(__file__).parent / "data" / "geodtest_subset.csv"

# ---------------------------------------------------------------- reference data


def test_matches_geographiclib_reference_to_1_mm() -> None:
    ref = pd.read_csv(REFERENCE, comment="#")
    got = geodesic_distance(ref["lat1"], ref["lon1"], ref["lat2"], ref["lon2"])
    # atol is an absolute tolerance in meters: 0.001 m = 1 mm.
    np.testing.assert_allclose(got, ref["s12"], rtol=0, atol=0.001)


# ---------------------------------------------------------------- known values


def test_seattle_to_portland_is_about_234_km() -> None:
    distance = geodesic_distance(47.6062, -122.3321, 45.5152, -122.6784)
    assert distance == pytest.approx(233_951, abs=1)


def test_one_degree_of_longitude_on_the_equator() -> None:
    # The WGS84 equatorial radius is 6,378,137 m, so 1° along the equator is 2πr/360.
    expected = 2 * np.pi * 6_378_137 / 360
    assert geodesic_distance(0, 0, 0, 1) == pytest.approx(expected, abs=0.001)


# ---------------------------------------------------------------- tricky geography


def test_identical_points_give_zero() -> None:
    assert geodesic_distance(47.6, -122.3, 47.6, -122.3) == 0.0


def test_crossing_the_antimeridian_takes_the_short_way() -> None:
    # 179.9° and -179.9° are 0.2° apart across the date line, not 359.8° apart.
    distance = geodesic_distance(0, 179.9, 0, -179.9)
    assert distance == pytest.approx(geodesic_distance(0, 0, 0, 0.2), abs=0.001)
    assert distance < 25_000


def test_pole_to_pole_is_twice_the_quarter_meridian() -> None:
    quarter_meridian = 10_001_965.729  # WGS84 equator-to-pole distance, in meters
    assert geodesic_distance(90, 0, -90, 0) == pytest.approx(2 * quarter_meridian, abs=0.01)


def test_longitude_does_not_matter_at_a_pole() -> None:
    # Every longitude meets at the North Pole, so these are the same point.
    assert geodesic_distance(90, 0, 90, 123) == pytest.approx(0, abs=1e-6)


def test_distance_is_the_same_in_both_directions() -> None:
    there = geodesic_distance(47.6, -122.3, -33.9, 151.2)
    back = geodesic_distance(-33.9, 151.2, 47.6, -122.3)
    assert there == pytest.approx(back, abs=0.001)


# ---------------------------------------------------------------- input and output types


def test_single_points_return_a_plain_float() -> None:
    assert type(geodesic_distance(0, 0, 0, 1)) is float


def test_one_start_point_and_many_end_points() -> None:
    distances = geodesic_distance(47.6, -122.3, [45.5, 40.7, 47.6], [-122.7, -74.0, -122.3])
    assert isinstance(distances, np.ndarray)
    assert distances.shape == (3,)
    assert distances[2] == 0.0


def test_mismatched_point_shapes_raise_value_error() -> None:
    with pytest.raises(ValueError, match="point 1 has shape"):
        geodesic_distance([1, 2, 3], [1, 2, 3], [1, 2], [1, 2])


def test_bad_coordinates_are_rejected() -> None:
    with pytest.raises(ValueError, match="lat is 95"):
        geodesic_distance(95, 0, 0, 0)
    with pytest.raises(TypeError, match="lon is None"):
        geodesic_distance(0, 0, 0, None)


# ---------------------------------------------------------------- user's step 4 tests


def test_equator_to_north_pole_is_about_10_001_966_m() -> None:
    assert geodesic_distance(0, 0, 90, 0) == pytest.approx(10_001_966, abs=1)


def test_two_start_points_and_two_end_points_give_two_distances() -> None:
    distances = geodesic_distance([47.6, 40.7], [-122.3, -74.0], [45.5, 34.1], [-122.7, -118.2])
    assert distances.shape == (2,)
