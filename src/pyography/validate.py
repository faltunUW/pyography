"""Coordinate validation: the first check every other pyography function runs."""

import numbers

import numpy as np
from numpy.typing import ArrayLike, NDArray

# Valid ranges in decimal degrees, inclusive at both ends.
LAT_MIN, LAT_MAX = -90.0, 90.0
LON_MIN, LON_MAX = -180.0, 180.0

# NumPy "kinds" that count as numbers: signed int, unsigned int, float.
# Booleans ("b"), complex ("c"), text ("U") and dates ("M") are rejected.
_NUMERIC_KINDS = "iuf"

# Plain-English names for rejected kinds, used in error messages.
_KIND_NAMES = {
    "b": "True/False values",
    "c": "complex numbers",
    "U": "text",
    "S": "bytes",
    "M": "dates",
    "m": "time spans",
}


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
    lat_arr = _to_float_array(lat, "lat")
    lon_arr = _to_float_array(lon, "lon")

    try:
        lat_b, lon_b = np.broadcast_arrays(lat_arr, lon_arr)
    except ValueError as err:
        raise ValueError(
            f"lat has shape {lat_arr.shape} and lon has shape {lon_arr.shape}; "
            "they must be the same shape, or one must be a single number."
        ) from err

    # broadcast_arrays returns read-only views; copy so callers get normal arrays.
    lat_out, lon_out = lat_b.copy(), lon_b.copy()

    _check_range(lat_out, "lat", LAT_MIN, LAT_MAX)
    _check_range(lon_out, "lon", LON_MIN, LON_MAX)
    return lat_out, lon_out


def _to_float_array(value: ArrayLike, name: str) -> NDArray[np.float64]:
    """Convert ``value`` to a float64 array, or raise TypeError naming the first non-number."""
    if value is None:
        raise TypeError(f"{name} is None; expected a number or an array of numbers.")

    arr = np.asarray(value)

    # A list mixing numbers with None/text becomes an "object" array: check each item.
    if arr.dtype.kind == "O":
        for index, item in np.ndenumerate(arr):
            if not _is_real_number(item):
                raise TypeError(f"{name}{_where(index)} is {item!r}; expected a number.")
        return arr.astype(np.float64)

    if arr.dtype.kind not in _NUMERIC_KINDS:
        kind = _KIND_NAMES.get(arr.dtype.kind, f"values of type {arr.dtype}")
        raise TypeError(f"{name} contains {kind}; expected numbers.")
    return arr.astype(np.float64)


def _is_real_number(item: object) -> bool:
    """True for int/float-like values. Booleans are excluded even though Python counts them."""
    if isinstance(item, (bool, np.bool_)):
        return False
    return isinstance(item, numbers.Real)


def _check_range(arr: NDArray[np.float64], name: str, low: float, high: float) -> None:
    """Raise ValueError for the first NaN or out-of-range value in ``arr``."""
    nan_mask = np.isnan(arr)
    if nan_mask.any():
        index = tuple(int(i) for i in np.argwhere(nan_mask)[0])
        raise ValueError(f"{name}{_where(index)} is NaN; coordinates must be real numbers.")

    # NaN is already ruled out, so infinity is the only other value these comparisons catch
    # besides ordinary out-of-range numbers.
    out_of_range = (arr < low) | (arr > high)
    if out_of_range.any():
        index = tuple(int(i) for i in np.argwhere(out_of_range)[0])
        raise ValueError(
            f"{name}{_where(index)} is {arr[index]:g}, outside the valid range {low:g} to {high:g}."
        )


def _where(index: tuple[int, ...]) -> str:
    """Describe a position for error messages: '' for a single value, ' at index 3' otherwise."""
    if len(index) == 0:
        return ""
    if len(index) == 1:
        return f" at index {index[0]}"
    return f" at index {index}"
