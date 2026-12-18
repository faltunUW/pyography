"""Tests for utm_crs_for: regular zones, hemispheres, edges and the Norway/Svalbard exceptions."""

import pytest
from pyproj import CRS

from pyography import utm_crs_for


@pytest.mark.parametrize(
    ("lat", "lon", "expected"),
    [
        (47.6, -122.3, 32610),  # Seattle, zone 10 north
        (40.7, -74.0, 32618),  # New York, zone 18 north
        (-33.9, 151.2, 32756),  # Sydney, zone 56 south
        (-23.5, -46.6, 32723),  # São Paulo, zone 23 south
        (0.0, 0.0, 32631),  # the equator counts as north
    ],
)
def test_regular_zones(lat: float, lon: float, expected: int) -> None:
    assert utm_crs_for(lat, lon) == expected


@pytest.mark.parametrize(
    ("lon", "zone"),
    [
        (-180.0, 1),  # the first zone starts at -180
        (-174.0, 2),  # a point exactly on an edge goes to the zone to the east
        (-120.0, 11),
        (179.999, 60),
        (180.0, 60),  # +180 is the same line as -180, but stays in the last zone
    ],
)
def test_zone_edges(lon: float, zone: int) -> None:
    assert utm_crs_for(10.0, lon) == 32600 + zone


def test_southwest_norway_uses_widened_zone_32() -> None:
    # Bergen (60.4, 5.3) would be zone 31 by the regular rule.
    assert utm_crs_for(60.4, 5.3) == 32632


@pytest.mark.parametrize(
    ("lon", "zone"),
    [(5.0, 31), (15.6, 33), (25.0, 35), (40.0, 37)],
)
def test_svalbard_uses_zones_31_33_35_37(lon: float, zone: int) -> None:
    assert utm_crs_for(78.0, lon) == 32600 + zone


def test_every_returned_code_is_a_real_utm_crs() -> None:
    # Check our formula against PyProj's database, so a typo can't invent a code.
    for lat, lon in [(47.6, -122.3), (-33.9, 151.2), (60.4, 5.3), (78.0, 15.6)]:
        crs = CRS.from_epsg(utm_crs_for(lat, lon))
        assert crs.utm_zone is not None
        assert crs.utm_zone.endswith("N" if lat >= 0 else "S")


@pytest.mark.parametrize("lat", [84.0001, -80.0001, 90.0])
def test_outside_utm_latitudes_raises_value_error(lat: float) -> None:
    with pytest.raises(ValueError, match="outside UTM's range"):
        utm_crs_for(lat, 0.0)


def test_arrays_are_rejected_with_type_error() -> None:
    with pytest.raises(TypeError, match="takes a single point"):
        utm_crs_for([47.6, 45.5], [-122.3, -122.7])


def test_bad_coordinates_are_rejected() -> None:
    with pytest.raises(ValueError, match="lon is 200"):
        utm_crs_for(0.0, 200.0)


def test_oslo_is_in_zone_32_north() -> None:
    assert utm_crs_for(59.9, 10.75) == 32632
