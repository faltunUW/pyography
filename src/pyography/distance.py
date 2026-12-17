"""Distances and directions measured on the WGS84 ellipsoid (the shape GPS uses for the Earth)."""

import numpy as np
from numpy.typing import ArrayLike, NDArray
from pyproj import Geod

from pyography._types import FloatOrArray
from pyography.validate import validate_coords

# One shared calculator for the WGS84 ellipsoid. Creating it once at import time is cheaper
# than creating it on every call, and Geod objects are safe to reuse.
_WGS84 = Geod(ellps="WGS84")


def geodesic_distance(
    lat1: ArrayLike, lon1: ArrayLike, lat2: ArrayLike, lon2: ArrayLike
) -> FloatOrArray:
    """Return the shortest distance over the Earth's surface between two points, in meters.

    Uses the WGS84 ellipsoid, not a sphere, so results match GPS and survey tools to
    within a millimeter. Works across the antimeridian (179.9° to -179.9°) and at the
    poles.

    Args:
        lat1: Latitude(s) of the start point, in decimal degrees.
        lon1: Longitude(s) of the start point, in decimal degrees.
        lat2: Latitude(s) of the end point, in decimal degrees.
        lon2: Longitude(s) of the end point, in decimal degrees.

    Returns:
        Distance in meters: a float for single points, or an array with one distance
        per pair of points. Identical points give ``0.0``.

    Raises:
        TypeError: If a coordinate is ``None`` or not a number.
        ValueError: If a coordinate is NaN or out of range (see ``validate_coords``).
    """
    lat1_a, lon1_a, lat2_a, lon2_a = _validate_two_points(lat1, lon1, lat2, lon2)

    # Careful: PyProj's Geod takes LONGITUDE first. pyography always takes lat first (D-03),
    # so this one line is where the order is swapped. inv() returns forward azimuth,
    # back azimuth and distance; only the distance (meters) is needed here.
    _, _, distance_m = _WGS84.inv(lon1_a, lat1_a, lon2_a, lat2_a)
    return _float_or_array(distance_m)


def initial_bearing(
    lat1: ArrayLike, lon1: ArrayLike, lat2: ArrayLike, lon2: ArrayLike
) -> FloatOrArray:
    """Return the compass direction to face when setting off from point 1 toward point 2.

    Measured clockwise from true north: 0 = north, 90 = east, 180 = south, 270 = west.
    On an ellipsoid the direction changes along the way, so this is the direction at
    the start only.

    Args:
        lat1: Latitude(s) of the start point, in decimal degrees.
        lon1: Longitude(s) of the start point, in decimal degrees.
        lat2: Latitude(s) of the end point, in decimal degrees.
        lon2: Longitude(s) of the end point, in decimal degrees.

    Returns:
        Bearing in degrees, from 0 up to (not including) 360: a float for single
        points, or an array. Identical points have no direction and give ``nan``.

    Raises:
        TypeError: If a coordinate is ``None`` or not a number.
        ValueError: If a coordinate is NaN or out of range (see ``validate_coords``).
    """
    raise NotImplementedError("initial_bearing is written by the user in step 7.")


# ---------------------------------------------------------------- shared helpers


def _validate_two_points(
    lat1: ArrayLike, lon1: ArrayLike, lat2: ArrayLike, lon2: ArrayLike
) -> tuple[NDArray[np.float64], ...]:
    """Validate both points and stretch all four inputs to one common shape.

    ``validate_coords`` checks each point's lat/lon pair. ``np.broadcast_arrays`` then lets
    one start point be paired with many end points (or the other way round).
    """
    lat1_a, lon1_a = validate_coords(lat1, lon1)
    lat2_a, lon2_a = validate_coords(lat2, lon2)
    try:
        return tuple(np.broadcast_arrays(lat1_a, lon1_a, lat2_a, lon2_a))
    except ValueError as err:
        raise ValueError(
            f"point 1 has shape {lat1_a.shape} and point 2 has shape {lat2_a.shape}; "
            "they must be the same shape, or one must be a single point."
        ) from err


def _float_or_array(values: ArrayLike) -> FloatOrArray:
    """Return a plain float for a single result, or a float64 array for many."""
    arr = np.asarray(values, dtype=np.float64)
    return float(arr) if arr.ndim == 0 else arr
