"""Coordinate reference systems (CRS): reprojecting data and picking a UTM zone."""

import geopandas as gpd
from shapely.geometry.base import BaseGeometry

from pyography._types import CRSLike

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
        ValueError: If no source CRS is known (``geoms`` has none and ``src`` is not
            given), or if ``src`` is given but disagrees with ``geoms.crs``.
        pyproj.exceptions.CRSError: If ``src`` or ``dst`` is not a valid CRS.
    """
    raise NotImplementedError("to_crs is built in step 5.")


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
    raise NotImplementedError("utm_crs_for is built in step 4.")
