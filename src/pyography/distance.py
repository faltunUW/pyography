"""Distances and directions measured on the WGS84 ellipsoid (the shape GPS uses for the Earth)."""

from numpy.typing import ArrayLike

from pyography._types import FloatOrArray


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
    raise NotImplementedError("geodesic_distance is built in step 4.")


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
