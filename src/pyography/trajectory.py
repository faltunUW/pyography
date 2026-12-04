"""Summary statistics for a GPS track (a series of timestamped points)."""

from dataclasses import asdict, dataclass

import pandas as pd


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
        TypeError: If ``time_col`` is not a datetime column.

    Warns:
        UserWarning: When exact duplicate rows are dropped, saying how many.
    """
    raise NotImplementedError("trajectory_stats is built in step 6.")
