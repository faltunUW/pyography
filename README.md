# pyography

[![CI](https://github.com/faltunUW/pyography/actions/workflows/ci.yml/badge.svg)](https://github.com/faltunUW/pyography/actions/workflows/ci.yml)

Small, well-tested Python helpers for coordinates, coordinate reference systems (CRS), geodesic distance
and GPS trajectories.

pyography wraps proven libraries (PyProj, Shapely, GeoPandas) behind one consistent API: coordinates
are always passed as `lat, lon`, results are always in SI units (meters, seconds, m/s), and bad input
fails with a clear message. It doesn't invent any new geometry or projection math.

> **Status:** early development (v0.1.0 in progress). All six functions below are built and tested; not yet released on PyPI.

## Build progress

```
████████████░░░░░░░░  63%   (step 8 of 12: CI built and green; your check and bug hunt left)
```

Each of the 12 steps counts equally (about 8.3%). A step counts as done when its code, tests and bug hunt are finished.

| # | Step | Status |
|---|---|---|
| 1 | Scaffold | ✅ Done |
| 2 | Contracts (signatures and docstrings) | ✅ Done |
| 3 | `validate_coords` | ✅ Done |
| 4 | `geodesic_distance` + `utm_crs_for` | ✅ Done |
| 5 | `to_crs` | ✅ Done |
| 6 | `trajectory_stats` | ✅ Done |
| 7 | `initial_bearing` | ✅ Done |
| 8 | CI on GitHub Actions | 🔄 60%: built and green; your check and bug hunt left |
| 9 | Seattle example notebook | ⬜ |
| 10 | Docs website | ⬜ |
| 11 | Release v0.1.0 to PyPI | ⬜ |
| 12 | Wrap-up and interview notes | ⬜ |

## Planned API (v0.1.0)

| Function | What it does |
|---|---|
| `validate_coords(lat, lon)` | Reject NaN, None and out-of-range coordinates with clear messages |
| `to_crs(geoms, dst, src=None)` | Reproject a GeoDataFrame, GeoSeries or Shapely geometry |
| `geodesic_distance(lat1, lon1, lat2, lon2)` | True distance on the WGS84 ellipsoid, in meters |
| `utm_crs_for(lat, lon)` | The correct UTM zone (EPSG code) for a location |
| `trajectory_stats(df)` | Distance, duration, mean and max speed of a GPS track |
| `initial_bearing(lat1, lon1, lat2, lon2)` | Compass direction from A to B, 0–360° |

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11 or newer.

```bash
uv sync                 # create .venv and install the package plus dev tools
uv run python -m pytest # run the tests
uv run ruff check .     # lint
uv run ruff format .    # format
```

## How this was built

Developed with AI pair-programming (Claude Code); design decisions documented in [`docs/`](docs/).
See [`docs/DECISIONS.md`](docs/DECISIONS.md) for the reasoning behind each choice and
[`docs/PLAN.md`](docs/PLAN.md) for the full project plan.

## License

[MIT](LICENSE)
