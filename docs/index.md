# pyography

**Small, well-tested Python helpers for coordinates, coordinate reference systems (CRS), geodesic distance
and GPS trajectories.**

pyography wraps proven libraries (PyProj, Shapely, GeoPandas) behind one consistent API:

- coordinates are always passed as **`lat, lon`**, as separate arguments;
- results are always in **SI units**: meters, seconds, m/s;
- bad input **fails loudly** with a message that says what is wrong and where.

It doesn't invent new geometry or projection math. Its value is in the conventions, the checks and the
tests: 123 tests, including GeographicLib's official reference data, run on Python 3.11–3.14 on every push.

## Quick start

```python
from pyography import geodesic_distance, initial_bearing, utm_crs_for

# Seattle to Portland
geodesic_distance(47.6062, -122.3321, 45.5152, -122.6784)  # 233951.33 m
initial_bearing(47.6062, -122.3321, 45.5152, -122.6784)  # 186.64°, SSW
utm_crs_for(47.6062, -122.3321)  # 32610: UTM zone 10N
```

## The six functions

| Function | What it does |
|---|---|
| [`validate_coords`](api.md#pyography.validate_coords) | Reject NaN, None and out-of-range coordinates with clear messages |
| [`geodesic_distance`](api.md#pyography.geodesic_distance) | True distance on the WGS84 ellipsoid, in meters |
| [`initial_bearing`](api.md#pyography.initial_bearing) | Compass direction from A to B, 0–360° |
| [`utm_crs_for`](api.md#pyography.utm_crs_for) | The correct UTM zone (EPSG code) for a location |
| [`to_crs`](api.md#pyography.to_crs) | Reproject a GeoDataFrame, GeoSeries or Shapely geometry |
| [`trajectory_stats`](api.md#pyography.trajectory_stats) | Distance, duration, mean and max speed of a GPS track |

## Install

pyography isn't on PyPI yet (planned for v0.1.0). Until then, install it from GitHub:

```bash
pip install git+https://github.com/faltunUW/pyography.git
```

Requires Python 3.11 or newer.

## How this project was built

Developed with AI pair-programming (Claude Code). Every design decision is recorded under
**Project notes**: why each choice was made, what each step taught, and every error met along the way.
