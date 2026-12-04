"""Coordinate validation: the first check every other pyography function runs."""

import numpy as np
from numpy.typing import ArrayLike, NDArray

# Valid ranges in decimal degrees, inclusive at both ends.
LAT_MIN, LAT_MAX = -90.0, 90.0
LON_MIN, LON_MAX = -180.0, 180.0


def validate_coords(
    lat: ArrayLike, lon: ArrayLike
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Check latitude and longitude values and return them as float arrays.

    Accepts single numbers, lists, NumPy arrays or pandas Series. A single number
    can be mixed with an array; it is repeated to match the array's shape.

    Args:
        lat: Latitude(s) in decimal degrees, from -90 to 90 inclusive.
        lon: Longitude(s) in decimal degrees, from -180 to 180 inclusive.

    Returns:
        ``(lat, lon)`` as two float64 NumPy arrays with the same shape, ready for the
        other pyography functions to use.

    Raises:
        TypeError: If a value is ``None`` or not a number.
        ValueError: If a value is NaN, is outside its valid range, or if ``lat`` and
            ``lon`` have shapes that can't be matched. The message names the first
            bad value and where it is.
    """
    raise NotImplementedError("validate_coords is built in step 3.")
