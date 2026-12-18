# pyography

[![CI](https://github.com/faltunUW/pyography/actions/workflows/ci.yml/badge.svg)](https://github.com/faltunUW/pyography/actions/workflows/ci.yml)
[![Docs](https://github.com/faltunUW/pyography/actions/workflows/docs.yml/badge.svg)](https://faltunuw.github.io/pyography/)
[![PyPI](https://img.shields.io/pypi/v/pyography)](https://pypi.org/project/pyography/)
[![Python](https://img.shields.io/pypi/pyversions/pyography)](https://pypi.org/project/pyography/)

**Documentation:** <https://faltunuw.github.io/pyography/>

Small, well-tested Python helpers for coordinates, coordinate reference systems (CRS), geodesic distance
and GPS trajectories.

pyography wraps proven libraries (PyProj, Shapely, GeoPandas) behind one consistent API: coordinates
are always passed as `lat, lon`, results are always in SI units (meters, seconds, m/s), and bad input
fails with a clear message. It doesn't invent any new geometry or projection math.

> **Status:** v0.1.0 released on [PyPI](https://pypi.org/project/pyography/) (alpha). Install with `pip install pyography`.

## Build progress

```
████████████████████  100%  (12 of 12 steps done: v0.1.0 released)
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
| 8 | CI on GitHub Actions | ✅ Done |
| 9 | Seattle example notebook | ✅ Done |
| 10 | Docs website | ✅ Done: live at [faltunuw.github.io/pyography](https://faltunuw.github.io/pyography/) |
| 11 | Release v0.1.0 to PyPI | ✅ Done: [pypi.org/project/pyography](https://pypi.org/project/pyography/) |
| 12 | Wrap-up and interview notes | ✅ Done |

## API (v0.1.0)

| Function | What it does |
|---|---|
| `validate_coords(lat, lon)` | Reject NaN, None and out-of-range coordinates with clear messages |
| `to_crs(geoms, dst, src=None)` | Reproject a GeoDataFrame, GeoSeries or Shapely geometry |
| `geodesic_distance(lat1, lon1, lat2, lon2)` | True distance on the WGS84 ellipsoid, in meters |
| `utm_crs_for(lat, lon)` | The correct UTM zone (EPSG code) for a location |
| `trajectory_stats(df)` | Distance, duration, mean and max speed of a GPS track |
| `initial_bearing(lat1, lon1, lat2, lon2)` | Compass direction from A to B, 0–360° |

## Example: Seattle neighborhoods

[`examples/seattle_demo.ipynb`](https://github.com/faltunUW/pyography/blob/main/examples/seattle_demo.ipynb) runs all six functions on the City of Seattle's
94 neighborhoods: it picks UTM zone 10N, measures areas that match the city's official values to within
0.07%, finds distances and directions from Capitol Hill, and summarizes a messy GPS walk to Pike Place Market.

![Seattle neighborhoods in UTM zone 10N, with a walk from Broadway to Pike-Market](https://raw.githubusercontent.com/faltunUW/pyography/main/docs/images/seattle_map.png)

To run it yourself:

```bash
uv sync --group notebook
uv run python scripts/download_sample.py   # ~2 MB, public domain; not stored in the repo
```

Then open the notebook in VS Code or Jupyter and choose **Run All**.

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11 or newer.

```bash
uv sync                 # create .venv and install the package plus dev tools
uv run python -m pytest # run the tests
uv run ruff check .     # lint
uv run ruff format .    # format
uv run --group docs mkdocs serve   # preview the docs site at http://127.0.0.1:8000
```

## How this was built

Developed with AI pair-programming (Claude Code); design decisions documented in [`docs/`](https://github.com/faltunUW/pyography/tree/main/docs).
Tools, techniques and skills used: [`docs/SKILLS.md`](https://github.com/faltunUW/pyography/blob/main/docs/SKILLS.md).
See [`docs/DECISIONS.md`](https://github.com/faltunUW/pyography/blob/main/docs/DECISIONS.md) for the reasoning behind each choice and
[`docs/PLAN.md`](https://github.com/faltunUW/pyography/blob/main/docs/PLAN.md) for the full project plan.

## License

[MIT](https://github.com/faltunUW/pyography/blob/main/LICENSE)
