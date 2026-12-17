"""Tests for trajectory_stats: correct numbers, the messy-data rules, and input errors."""

import math

import pandas as pd
import pytest

from pyography import TrajectoryStats, geodesic_distance, trajectory_stats


def make_track(times: list[str], lats: list[float], lons: list[float]) -> pd.DataFrame:
    """Build a GPS track DataFrame with the default column names."""
    return pd.DataFrame({"time": pd.to_datetime(times), "lat": lats, "lon": lons})


@pytest.fixture
def walk() -> pd.DataFrame:
    """Three points walking north along a meridian, one minute apart."""
    return make_track(
        ["2026-01-01 10:00:00", "2026-01-01 10:01:00", "2026-01-01 10:02:00"],
        [47.600, 47.601, 47.603],
        [-122.3, -122.3, -122.3],
    )


# ---------------------------------------------------------------- correct numbers


def test_returns_trajectory_stats(walk: pd.DataFrame) -> None:
    assert isinstance(trajectory_stats(walk), TrajectoryStats)


def test_total_distance_is_the_sum_of_segments(walk: pd.DataFrame) -> None:
    leg1 = geodesic_distance(47.600, -122.3, 47.601, -122.3)
    leg2 = geodesic_distance(47.601, -122.3, 47.603, -122.3)
    assert trajectory_stats(walk).total_distance_m == pytest.approx(leg1 + leg2)


def test_duration_is_first_to_last_point_in_seconds(walk: pd.DataFrame) -> None:
    assert trajectory_stats(walk).duration_s == 120.0


def test_mean_speed_is_total_distance_over_total_time(walk: pd.DataFrame) -> None:
    stats = trajectory_stats(walk)
    assert stats.mean_speed_mps == pytest.approx(stats.total_distance_m / 120)


def test_max_speed_is_the_fastest_segment(walk: pd.DataFrame) -> None:
    # The second leg covers twice the distance in the same 60 s, so it's the fastest.
    leg2 = geodesic_distance(47.601, -122.3, 47.603, -122.3)
    assert trajectory_stats(walk).max_speed_mps == pytest.approx(leg2 / 60)


def test_n_points(walk: pd.DataFrame) -> None:
    assert trajectory_stats(walk).n_points == 3


def test_to_dict_can_build_a_dataframe_row(walk: pd.DataFrame) -> None:
    row = pd.DataFrame([trajectory_stats(walk).to_dict()])
    assert list(row.columns) == [
        "total_distance_m",
        "duration_s",
        "mean_speed_mps",
        "max_speed_mps",
        "n_points",
    ]


def test_single_point_has_zero_distance_and_nan_speeds() -> None:
    stats = trajectory_stats(make_track(["2026-01-01 10:00"], [47.6], [-122.3]))
    assert stats.total_distance_m == 0.0
    assert stats.duration_s == 0.0
    assert math.isnan(stats.mean_speed_mps)
    assert math.isnan(stats.max_speed_mps)
    assert stats.n_points == 1


def test_custom_column_names() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-01-01 10:00", "2026-01-01 10:01"]),
            "latitude": [47.600, 47.601],
            "longitude": [-122.3, -122.3],
        }
    )
    stats = trajectory_stats(df, lat_col="latitude", lon_col="longitude", time_col="timestamp")
    assert stats.n_points == 2


def test_timezone_aware_times_work(walk: pd.DataFrame) -> None:
    walk["time"] = walk["time"].dt.tz_localize("America/Los_Angeles")
    assert trajectory_stats(walk).duration_s == 120.0


# ---------------------------------------------------------------- messy-data rules


def test_unsorted_rows_give_the_same_result(walk: pd.DataFrame) -> None:
    shuffled = walk.iloc[[2, 0, 1]]
    assert trajectory_stats(shuffled) == trajectory_stats(walk)


def test_exact_duplicates_are_dropped_with_a_warning(walk: pd.DataFrame) -> None:
    doubled = pd.concat([walk, walk.iloc[[1]]])
    with pytest.warns(UserWarning, match="Dropped 1 exact duplicate"):
        stats = trajectory_stats(doubled)
    assert stats == trajectory_stats(walk)


def test_same_time_different_place_raises_value_error() -> None:
    clash = make_track(["2026-01-01 10:00", "2026-01-01 10:00"], [47.6, 47.7], [-122.3, -122.3])
    with pytest.raises(ValueError, match="can't be in two places at once"):
        trajectory_stats(clash)


def test_the_input_dataframe_is_not_modified(walk: pd.DataFrame) -> None:
    shuffled = walk.iloc[[2, 0, 1]].copy()
    before = shuffled.copy()
    trajectory_stats(shuffled)
    pd.testing.assert_frame_equal(shuffled, before)


# ---------------------------------------------------------------- input errors


def test_empty_dataframe_raises_value_error() -> None:
    with pytest.raises(ValueError, match="df is empty"):
        trajectory_stats(pd.DataFrame({"time": [], "lat": [], "lon": []}))


def test_missing_column_raises_value_error(walk: pd.DataFrame) -> None:
    with pytest.raises(ValueError, match=r"no column\(s\) \['lon'\]"):
        trajectory_stats(walk.drop(columns="lon"))


def test_text_times_raise_type_error(walk: pd.DataFrame) -> None:
    walk["time"] = walk["time"].astype(str)
    with pytest.raises(TypeError, match="expected datetimes"):
        trajectory_stats(walk)


def test_missing_time_raises_value_error(walk: pd.DataFrame) -> None:
    walk.loc[1, "time"] = pd.NaT
    with pytest.raises(ValueError, match="time at row 1 is missing"):
        trajectory_stats(walk)


def test_missing_coordinate_raises_value_error(walk: pd.DataFrame) -> None:
    walk.loc[2, "lat"] = float("nan")
    with pytest.raises(ValueError, match="lat at index 2 is NaN"):
        trajectory_stats(walk)


def test_out_of_range_coordinate_raises_value_error(walk: pd.DataFrame) -> None:
    walk.loc[0, "lon"] = 200.0
    with pytest.raises(ValueError, match="lon at index 0 is 200"):
        trajectory_stats(walk)


def test_not_a_dataframe_raises_type_error() -> None:
    with pytest.raises(TypeError, match="expected a pandas DataFrame"):
        trajectory_stats([[47.6, -122.3]])


# ---------------------------------------------------------------- user's step 6 tests


def test_standing_still_gives_zero_distance_and_zero_max_speed() -> None:
    still = make_track(
        ["2026-01-01 10:00", "2026-01-01 10:01", "2026-01-01 10:02"],
        [47.6, 47.6, 47.6],
        [-122.3, -122.3, -122.3],
    )
    stats = trajectory_stats(still)
    assert stats.total_distance_m == 0.0
    assert stats.max_speed_mps == 0.0


def test_three_identical_rows_warn_and_leave_one_point() -> None:
    triple = make_track(["2026-01-01 10:00"] * 3, [47.6] * 3, [-122.3] * 3)
    with pytest.warns(UserWarning, match="Dropped 2"):
        stats = trajectory_stats(triple)
    assert stats.n_points == 1


def test_numeric_time_column_raises_type_error() -> None:
    numeric = pd.DataFrame({"time": [0, 60, 120], "lat": [47.6] * 3, "lon": [-122.3] * 3})
    with pytest.raises(TypeError):
        trajectory_stats(numeric)
