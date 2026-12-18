"""Tests for to_crs: GeoPandas objects, plain Shapely geometries, axis order and CRS errors."""

import geopandas as gpd
import pytest
from pyproj import Transformer
from pyproj.exceptions import CRSError
from shapely.geometry import LineString, Point, Polygon

from pyography import to_crs

SEATTLE_LON, SEATTLE_LAT = -122.3321, 47.6062


def pyproj_direct(lon: float, lat: float, dst: str) -> tuple[float, float]:
    """The reference answer: PyProj called directly, with no pyography code in between."""
    return Transformer.from_crs("EPSG:4326", dst, always_xy=True).transform(lon, lat)


@pytest.fixture
def seattle_gdf() -> gpd.GeoDataFrame:
    return gpd.GeoDataFrame(
        {"name": ["Seattle"]}, geometry=[Point(SEATTLE_LON, SEATTLE_LAT)], crs="EPSG:4326"
    )


# ---------------------------------------------------------------- matches PyProj


def test_point_matches_pyproj_to_a_micrometer() -> None:
    got = to_crs(Point(SEATTLE_LON, SEATTLE_LAT), "EPSG:32610", src="EPSG:4326")
    x, y = pyproj_direct(SEATTLE_LON, SEATTLE_LAT, "EPSG:32610")
    assert got.x == pytest.approx(x, abs=1e-6)
    assert got.y == pytest.approx(y, abs=1e-6)


def test_geodataframe_matches_pyproj(seattle_gdf: gpd.GeoDataFrame) -> None:
    out = to_crs(seattle_gdf, 32610)
    x, y = pyproj_direct(SEATTLE_LON, SEATTLE_LAT, "EPSG:32610")
    assert out.geometry.iloc[0].x == pytest.approx(x, abs=1e-6)
    assert out.geometry.iloc[0].y == pytest.approx(y, abs=1e-6)


def test_seattle_lands_in_the_expected_utm_square() -> None:
    # In UTM 10N, Seattle is ~550 km east of the false origin and ~5,273 km north of the equator.
    got = to_crs(Point(SEATTLE_LON, SEATTLE_LAT), 32610, src=4326)
    assert got.x == pytest.approx(550_200, abs=1)
    assert got.y == pytest.approx(5_272_749, abs=1)


# ---------------------------------------------------------------- types and copies


def test_returns_the_same_type_it_was_given(seattle_gdf: gpd.GeoDataFrame) -> None:
    assert isinstance(to_crs(seattle_gdf, 32610), gpd.GeoDataFrame)
    assert isinstance(to_crs(seattle_gdf.geometry, 32610), gpd.GeoSeries)
    line = LineString([(SEATTLE_LON, SEATTLE_LAT), (-122.6784, 45.5152)])
    assert isinstance(to_crs(line, 32610, src=4326), LineString)


def test_output_has_the_new_crs_and_keeps_other_columns(seattle_gdf: gpd.GeoDataFrame) -> None:
    out = to_crs(seattle_gdf, "EPSG:32610")
    assert out.crs.to_epsg() == 32610
    assert out["name"].tolist() == ["Seattle"]


def test_input_is_not_modified(seattle_gdf: gpd.GeoDataFrame) -> None:
    before = seattle_gdf.geometry.iloc[0]
    to_crs(seattle_gdf, 32610)
    assert seattle_gdf.crs.to_epsg() == 4326
    assert seattle_gdf.geometry.iloc[0].equals(before)


def test_polygon_keeps_all_its_corners() -> None:
    square = Polygon([(-122.4, 47.5), (-122.3, 47.5), (-122.3, 47.6), (-122.4, 47.6)])
    out = to_crs(square, 32610, src=4326)
    assert len(out.exterior.coords) == len(square.exterior.coords)
    assert 80_000_000 < out.area < 87_000_000  # about 7.5 km x 11.1 km = 83 km², in m²


def test_round_trip_returns_the_original_point() -> None:
    there = to_crs(Point(SEATTLE_LON, SEATTLE_LAT), 32610, src=4326)
    back = to_crs(there, 4326, src=32610)
    assert back.x == pytest.approx(SEATTLE_LON, abs=1e-9)
    assert back.y == pytest.approx(SEATTLE_LAT, abs=1e-9)


# ---------------------------------------------------------------- axis order


def test_x_is_always_longitude_even_for_epsg_4326() -> None:
    # EPSG:4326 officially lists latitude first. If to_crs followed that, Seattle's
    # x = -122 would be read as a latitude (impossible) and the result would be inf.
    got = to_crs(Point(SEATTLE_LON, SEATTLE_LAT), 32610, src="EPSG:4326")
    assert got.x == pytest.approx(550_200, abs=1)


# ---------------------------------------------------------------- source CRS rules


def test_geometry_without_src_raises_value_error() -> None:
    with pytest.raises(ValueError, match="src is required"):
        to_crs(Point(SEATTLE_LON, SEATTLE_LAT), 32610)


def test_geodataframe_without_crs_raises_value_error() -> None:
    no_crs = gpd.GeoDataFrame(geometry=[Point(SEATTLE_LON, SEATTLE_LAT)])
    with pytest.raises(ValueError, match="has no CRS and src was not given"):
        to_crs(no_crs, 32610)


def test_geodataframe_without_crs_uses_src() -> None:
    no_crs = gpd.GeoDataFrame(geometry=[Point(SEATTLE_LON, SEATTLE_LAT)])
    out = to_crs(no_crs, 32610, src=4326)
    assert out.geometry.iloc[0].x == pytest.approx(550_200, abs=1)
    assert no_crs.crs is None  # the caller's object is untouched


def test_src_that_disagrees_with_the_data_raises_value_error(
    seattle_gdf: gpd.GeoDataFrame,
) -> None:
    with pytest.raises(ValueError, match=r"src is EPSG:3857 but geoms\.crs is EPSG:4326"):
        to_crs(seattle_gdf, 32610, src="EPSG:3857")


def test_src_that_agrees_with_the_data_is_fine(seattle_gdf: gpd.GeoDataFrame) -> None:
    out = to_crs(seattle_gdf, 32610, src=4326)
    assert out.crs.to_epsg() == 32610


# ---------------------------------------------------------------- bad input


def test_invalid_crs_raises_crs_error() -> None:
    with pytest.raises(CRSError):
        to_crs(Point(0, 0), "EPSG:999999", src=4326)


def test_wrong_input_type_raises_type_error() -> None:
    with pytest.raises(TypeError, match="geoms is a list"):
        to_crs([SEATTLE_LON, SEATTLE_LAT], 32610, src=4326)


# ---------------------------------------------------------------- user's step 5 tests


def test_web_mercator_matches_pyproj() -> None:
    got = to_crs(Point(SEATTLE_LON, SEATTLE_LAT), "EPSG:3857", src="EPSG:4326")
    x, y = pyproj_direct(SEATTLE_LON, SEATTLE_LAT, "EPSG:3857")
    assert got.x == pytest.approx(x, abs=1e-6)
    assert got.y == pytest.approx(y, abs=1e-6)


def test_linestring_keeps_its_3_points() -> None:
    line = LineString([(-122.33, 47.61), (-122.32, 47.62), (-122.31, 47.63)])
    out = to_crs(line, 32610, src=4326)
    assert len(out.coords) == 3


def test_none_raises_type_error() -> None:
    with pytest.raises(TypeError):
        to_crs(None, 32610, src=4326)
