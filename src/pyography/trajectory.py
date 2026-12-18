"""Summary statistics for a GPS track (a series of timestamped points)."""

import math
import warnings
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from pyography.distance import geodesic_distance
from pyography.validate import validate_coords


@dataclass(frozen=True)
class TrajectoryStats:
    """The summary returned by ``trajectory_stats``. Read-only; each field name ends in its unit.

    Attributes:
        total_distance_m: Distance along the track, point to point, in meters.
        duration_s: Time from the first point to the last, in seconds.
        mean_speed_mps: ``total_distance_m / duration_s``, in meters per second.
        max_speed_mps: The fastest speed between two consecutive points, in m/s.
        n_points: Number of points used, after exact duplicates are dropped.
    """

    total_distance_m: float
    duration_s: float
    mean_speed_mps: float
    max_speed_mps: float
    n_points: int

    def to_dict(self) -> dict[str, float | int]:
        """Return the fields as a plain dictionary, e.g. to build a DataFrame row."""
        return asdict(self)


def trajectory_stats(
    df: pd.DataFrame,
    lat_col: str = "lat",
    lon_col: str = "lon",
    time_col: str = "time",
) -> TrajectoryStats:
    """Summarize a GPS track: total distance, duration, and mean and max speed.

    Cleaning rules, applied in this order:
        1. Rows are sorted by time.
        2. Exact duplicates (same time *and* same place) are dropped, with a warning.
        3. Two rows with the same time but different places raise an error, because
           moving a distance in zero seconds means infinite speed.

    Args:
        df: One row per GPS point.
        lat_col: Name of the latitude column, in decimal degrees.
        lon_col: Name of the longitude column, in decimal degrees.
        time_col: Name of the time column. Must already be a datetime type.

    Returns:
        A ``TrajectoryStats``. A single point gives zero distance and duration, and
            ``nan`` speeds, because speed is undefined without movement in time.

    Raises:
        ValueError: If ``df`` is empty, a named column is missing, a value is missing or
            out of range, or two rows share a time but not a place.
        TypeError: If ``df`` is not a DataFrame, or ``time_col`` is not a datetime column.

    Warns:
        UserWarning: When exact duplicate rows are dropped, saying how many.
    """
    _check_input(df, lat_col, lon_col, time_col)
    track = _clean(df[[time_col, lat_col, lon_col]], lat_col, lon_col, time_col)

    # Already checked in _check_input; this converts the cleaned columns to float arrays.
    lat, lon = validate_coords(track[lat_col], track[lon_col])
    n_points = len(track)
    if n_points == 1:
        return TrajectoryStats(0.0, 0.0, math.nan, math.nan, 1)

    # One distance and one time gap per pair of consecutive points ("segments").
    # lat[:-1] is every point except the last; lat[1:] every point except the first.
    segment_m = geodesic_distance(lat[:-1], lon[:-1], lat[1:], lon[1:])
    segment_s = track[time_col].diff().dt.total_seconds().to_numpy()[1:]

    total_distance_m = float(np.sum(segment_m))
    duration_s = float(segment_s.sum())
    return TrajectoryStats(
        total_distance_m=total_distance_m,
        duration_s=duration_s,
        mean_speed_mps=total_distance_m / duration_s,
        max_speed_mps=float(np.max(segment_m / segment_s)),
        n_points=n_points,
    )


def _check_input(df: pd.DataFrame, lat_col: str, lon_col: str, time_col: str) -> None:
    """Raise a clear error if the DataFrame can't be used, before any work is done."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"df is a {type(df).__name__}; expected a pandas DataFrame.")
    if df.empty:
        raise ValueError("df is empty; a track needs at least one point.")

    missing = [col for col in (lat_col, lon_col, time_col) if col not in df.columns]
    if missing:
        raise ValueError(
            f"df has no column(s) {missing}; its columns are {list(df.columns)}. "
            "Use lat_col=, lon_col= or time_col= to name yours."
        )

    if not pd.api.types.is_datetime64_any_dtype(df[time_col]):
        raise TypeError(
            f"column {time_col!r} has type {df[time_col].dtype}; expected datetimes. "
            f"Convert it first, e.g. df[{time_col!r}] = pd.to_datetime(df[{time_col!r}])."
        )

    # Check coordinates before sorting, so an error names the row's original position.
    validate_coords(df[lat_col], df[lon_col])

    missing_times = df[time_col].isna()
    if missing_times.any():
        position = int(np.argmax(missing_times.to_numpy()))
        raise ValueError(f"{time_col} at row {position} is missing (NaT).")


def _clean(track: pd.DataFrame, lat_col: str, lon_col: str, time_col: str) -> pd.DataFrame:
    """Apply the cleaning rules in order: sort, drop exact duplicates, reject time clashes."""
    # Rule 1: sort by time. "stable" keeps the original order of rows with equal times.
    track = track.sort_values(time_col, kind="stable").reset_index(drop=True)

    # Rule 2: exact duplicates (same time AND same place) are a logger repeating itself.
    n_before = len(track)
    track = track.drop_duplicates().reset_index(drop=True)
    n_dropped = n_before - len(track)
    if n_dropped:
        # stacklevel=3 points the warning at the caller's line, not at this helper.
        warnings.warn(
            f"Dropped {n_dropped} exact duplicate row(s) (same time and place).",
            UserWarning,
            stacklevel=3,
        )

    # Rule 3: same time, different place = moving in zero seconds = infinite speed.
    clashes = track[time_col].duplicated(keep=False)
    if clashes.any():
        when = track.loc[clashes, time_col].iloc[0]
        raise ValueError(
            f"{clashes.sum()} rows share the time {when} but have different positions; "
            "a track can't be in two places at once."
        )
    return track
