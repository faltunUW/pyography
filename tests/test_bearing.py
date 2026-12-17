"""Tests for initial_bearing: compass directions, reference data, range and identical points."""

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pyproj import Geod

from pyography import initial_bearing

REFERENCE = Path(__file__).parent / "data" / "geodtest_subset.csv"


def angle_gap(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Smallest difference between two angles, so 359.9° and 0.1° count as 0.2° apart."""
    return np.abs((np.asarray(a) - np.asarray(b) + 180) % 360 - 180)


# ---------------------------------------------------------------- reference data


def test_matches_geographiclib_reference_azimuths() -> None:
    ref = pd.read_csv(REFERENCE, comment="#")
    got = initial_bearing(ref["lat1"], ref["lon1"], ref["lat2"], ref["lon2"])
    # Nearly antipodal pairs (almost opposite sides of the Earth) are left out here: there,
    # many directions reach almost the same point, so the bearing is extremely sensitive
    # to rounding in the inputs (TROUBLESHOOTING E-012). The next test covers them.
    regular = ref["s12"] < 19_900_000
    assert angle_gap(got[regular], ref["azi1"][regular]).max() < 1e-8  # degrees


def test_following_the_bearing_reaches_the_reference_end_point() -> None:
    # The physical check, valid for every row: set off from point 1 in our direction,
    # travel the reference distance, and you must arrive at point 2 (within 1 mm).
    ref = pd.read_csv(REFERENCE, comment="#")
    got = initial_bearing(ref["lat1"], ref["lon1"], ref["lat2"], ref["lon2"])
    geod = Geod(ellps="WGS84")
    end_lon, end_lat, _ = geod.fwd(ref["lon1"], ref["lat1"], got, ref["s12"])
    _, _, miss_m = geod.inv(end_lon, end_lat, ref["lon2"], ref["lat2"])
    assert np.max(miss_m) < 0.001


# ---------------------------------------------------------------- compass points


@pytest.mark.parametrize(
    ("lat2", "lon2", "expected"),
    [
        (1.0, 0.0, 0.0),  # north
        (0.0, 1.0, 90.0),  # east
        (-1.0, 0.0, 180.0),  # south
        (0.0, -1.0, 270.0),  # west: PyProj says -90, the compass says 270
    ],
)
def test_four_compass_directions(lat2: float, lon2: float, expected: float) -> None:
    assert initial_bearing(0.0, 0.0, lat2, lon2) == pytest.approx(expected, abs=1e-9)


def test_seattle_to_portland_heads_south_southwest() -> None:
    assert initial_bearing(47.6062, -122.3321, 45.5152, -122.6784) == pytest.approx(
        186.643, abs=1e-3
    )


def test_due_east_at_seattle_starts_slightly_north_of_east() -> None:
    # The shortest path between two points on the same latitude bows toward the pole,
    # so it sets off a little north of 90°. A flat map would say exactly 90°.
    bearing = initial_bearing(47.6, -122.3, 47.6, -122.0)
    assert 89.8 < bearing < 90.0


def test_crossing_the_antimeridian_heads_east() -> None:
    # From 179.9° to -179.9° the short way is east, across the date line.
    assert initial_bearing(0.0, 179.9, 0.0, -179.9) == pytest.approx(90.0, abs=1e-9)


# ---------------------------------------------------------------- range and special cases


def test_result_is_always_from_0_up_to_360() -> None:
    rng = np.random.default_rng(seed=7)
    lat1, lat2 = rng.uniform(-89, 89, 2000), rng.uniform(-89, 89, 2000)
    lon1, lon2 = rng.uniform(-180, 180, 2000), rng.uniform(-180, 180, 2000)
    bearings = initial_bearing(lat1, lon1, lat2, lon2)
    assert np.all((bearings >= 0) & (bearings < 360))


def test_identical_points_give_nan() -> None:
    assert math.isnan(initial_bearing(47.6, -122.3, 47.6, -122.3))


def test_nan_only_where_points_are_identical() -> None:
    bearings = initial_bearing(47.6, -122.3, [48.0, 47.6], [-122.3, -122.3])
    assert bearings[0] == pytest.approx(0.0, abs=1e-9)
    assert math.isnan(bearings[1])


# ---------------------------------------------------------------- input and output types


def test_single_points_return_a_plain_float() -> None:
    assert type(initial_bearing(0, 0, 1, 1)) is float


def test_bad_coordinates_are_rejected() -> None:
    with pytest.raises(ValueError, match="lat is 91"):
        initial_bearing(91, 0, 0, 0)
    with pytest.raises(TypeError, match="lon is None"):
        initial_bearing(0, None, 0, 0)


# ---------------------------------------------------------------- user's step 7 tests


def test_seattle_to_due_north_is_zero() -> None:
    assert initial_bearing(47.6, -122.3, 48.6, -122.3) == pytest.approx(0.0, abs=1e-9)


def test_southwest_is_between_180_and_270() -> None:
    assert 180 < initial_bearing(0, 0, -1, -1) < 270


def test_two_pairs_give_two_bearings() -> None:
    bearings = initial_bearing([47.6, 0.0], [-122.3, 0.0], [48.6, 1.0], [-122.3, 1.0])
    assert bearings.shape == (2,)
