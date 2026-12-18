"""Coordinate reference systems (CRS): reprojecting data and picking a UTM zone."""

import math

import geopandas as gpd
import numpy as np
import shapely
from numpy.typing import NDArray
from pyproj import CRS, Transformer
from shapely.geometry.base import BaseGeometry

from pyography._types import CRSLike
from pyography.validate import validate_coords

# UTM is only defined between these latitudes; the polar regions use a different system (UPS).
UTM_LAT_MIN, UTM_LAT_MAX = -80.0, 84.0

# Anything to_crs can reproject. Returned as the same type it was given.
Reprojectable = gpd.GeoDataFrame | gpd.GeoSeries | BaseGeometry


def to_crs(geoms: Reprojectable, dst: CRSLike, src: CRSLike | None = None) -> Reprojectable:
    """Reproject geometries from one coordinate reference system to another.

    For a GeoDataFrame or GeoSeries, the source CRS is read from its ``.crs``. A plain
    Shapely geometry (such as a ``Point``) carries no CRS, so ``src`` must be given.
    Geometry coordinates are always read as x = longitude, y = latitude, even for CRSs
    such as EPSG:4326 whose official axis order is latitude first.

    Args:
        geoms: A GeoDataFrame, a GeoSeries, or a single Shapely geometry.
        dst: The CRS to convert to, e.g. ``"EPSG:32610"`` or ``32610``.
        src: The CRS the data is in. Only needed when ``geoms`` has no CRS of its own.

    Returns:
        A new object of the same type as ``geoms``, in the ``dst`` CRS. The input is
            not modified.

    Raises:
        TypeError: If ``geoms`` is not a GeoDataFrame, GeoSeries or Shapely geometry.
        ValueError: If no source CRS is known (``geoms`` has none and ``src`` is not
            given), or if ``src`` is given but disagrees with ``geoms.crs``.
        pyproj.exceptions.CRSError: If ``src`` or ``dst`` is not a valid CRS.
    """
    dst_crs = CRS.from_user_input(dst)
    src_crs = CRS.from_user_input(src) if src is not None else None

    if isinstance(geoms, gpd.GeoDataFrame | gpd.GeoSeries):
        return _reproject_geopandas(geoms, dst_crs, src_crs)
    if isinstance(geoms, BaseGeometry):
        return _reproject_geometry(geoms, dst_crs, src_crs)
    raise TypeError(
        f"geoms is a {type(geoms).__name__}; "
        "expected a GeoDataFrame, GeoSeries or Shapely geometry."
    )


def _reproject_geopandas(
    geoms: gpd.GeoDataFrame | gpd.GeoSeries, dst: CRS, src: CRS | None
) -> gpd.GeoDataFrame | gpd.GeoSeries:
    """Reproject a GeoPandas object, using its own CRS and checking it against ``src``."""
    if geoms.crs is None:
        if src is None:
            raise ValueError(
                "geoms has no CRS and src was not given, so its coordinates can't be "
                "interpreted. Pass src=..., e.g. src='EPSG:4326' for lat/lon."
            )
        # set_crs returns a copy by default, so the caller's object is not modified.
        geoms = geoms.set_crs(src)
    elif src is not None and not src.equals(geoms.crs, ignore_axis_order=True):
        raise ValueError(
            f"src is {src.to_string()} but geoms.crs is {geoms.crs.to_string()}. "
            "Leave src out to use geoms.crs, or fix whichever one is wrong."
        )
    # GeoPandas' own to_crs already treats x as longitude and returns a new object.
    return geoms.to_crs(dst)


def _reproject_geometry(geom: BaseGeometry, dst: CRS, src: CRS | None) -> BaseGeometry:
    """Reproject a single Shapely geometry, which carries no CRS of its own."""
    if src is None:
        raise ValueError(
            "A Shapely geometry has no CRS, so src is required, e.g. src='EPSG:4326' for lat/lon."
        )
    # always_xy=True: read x as longitude and y as latitude, even for EPSG:4326, whose
    # official axis order is latitude first. Without it, coordinates silently swap.
    transformer = Transformer.from_crs(src, dst, always_xy=True)
    # shapely.transform hands all coordinates to the function as one (N, 2) array of x, y.
    return shapely.transform(geom, lambda xy: _transform_xy(transformer, xy))


def _transform_xy(transformer: Transformer, xy: NDArray[np.float64]) -> NDArray[np.float64]:
    """Transform an (N, 2) array of x, y coordinates and return the same shape."""
    x, y = transformer.transform(xy[:, 0], xy[:, 1])
    return np.column_stack([x, y])


def utm_crs_for(lat: float, lon: float) -> int:
    """Return the EPSG code of the UTM zone that contains a location.

    UTM splits the Earth into 60 north-south strips, each with its own flat map in
    meters. Includes the exceptions where the zones are widened over southwest Norway
    and Svalbard.

    Args:
        lat: Latitude in decimal degrees, from -80 to 84 inclusive.
        lon: Longitude in decimal degrees, from -180 to 180 inclusive.

    Returns:
        The EPSG code: 326xx in the northern hemisphere, 327xx in the southern, where xx
            is the zone number. Seattle (47.6, -122.3) gives 32610 (zone 10N).

    Raises:
        TypeError: If a coordinate is ``None`` or not a number.
        ValueError: If a coordinate is NaN or out of range, or the latitude is outside
            UTM's -80 to 84 band.
    """
    lat_a, lon_a = validate_coords(lat, lon)
    if lat_a.ndim != 0:
        raise TypeError(
            f"utm_crs_for takes a single point, but lat has shape {lat_a.shape}; "
            "call it once per point."
        )
    lat_f, lon_f = float(lat_a), float(lon_a)
    if not UTM_LAT_MIN <= lat_f <= UTM_LAT_MAX:
        raise ValueError(
            f"lat is {lat_f:g}, outside UTM's range {UTM_LAT_MIN:g} to {UTM_LAT_MAX:g}; "
            "polar areas use the UPS system instead."
        )

    zone = _utm_zone(lat_f, lon_f)
    # EPSG codes: 32601-32660 for the northern hemisphere, 32701-32760 for the southern.
    base = 32600 if lat_f >= 0 else 32700
    return base + zone


def _utm_zone(lat: float, lon: float) -> int:
    """Return the UTM zone number (1-60) for a point, including the Norway/Svalbard exceptions."""
    # Regular rule: 6-degree strips counted eastward from -180. Zone 1 is -180 to -174.
    # min(..., 60) puts lon = 180 exactly into zone 60 instead of a nonexistent zone 61.
    zone = min(math.floor((lon + 180) / 6) + 1, 60)

    # Exception 1, southwest Norway: zone 32 is widened west to cover the coast.
    if 56 <= lat < 64 and 3 <= lon < 12:
        return 32

    # Exception 2, Svalbard: zones 31, 33, 35 and 37 are widened; 32, 34 and 36 aren't used.
    if 72 <= lat <= 84 and 0 <= lon < 42:
        if lon < 9:
            return 31
        if lon < 21:
            return 33
        if lon < 33:
            return 35
        return 37

    return zone
