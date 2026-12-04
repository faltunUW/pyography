"""pyography: well-tested helpers for coordinates, CRS, geodesic distance and GPS tracks.

Everything public is imported here, so users write ``from pyography import geodesic_distance``
and never need to know which file a function lives in.
"""

from importlib.metadata import version

from pyography.crs import to_crs, utm_crs_for
from pyography.distance import geodesic_distance, initial_bearing
from pyography.trajectory import TrajectoryStats, trajectory_stats
from pyography.validate import validate_coords

# Read the version from the installed package metadata, so pyproject.toml stays
# the single place where the version number is written.
__version__ = version("pyography")

# The public API: what `from pyography import *` exports, and what we promise to keep stable.
__all__ = [
    "TrajectoryStats",
    "__version__",
    "geodesic_distance",
    "initial_bearing",
    "to_crs",
    "trajectory_stats",
    "utm_crs_for",
    "validate_coords",
]
