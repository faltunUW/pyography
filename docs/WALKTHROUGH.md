# Walkthrough

A study guide to the code, one section per build step. Each section explains **why** things are built the
way they are, which lines matter most, the concepts behind them, and where to read more.

---

## Step 1 · Scaffold

**Goal:** an empty but real Python package. It can be installed, imported, linted and tested, so every later
step only adds code and never fights setup problems.

### The files

```
01-pyography/
├── pyproject.toml        # the one config file: metadata, dependencies, build, ruff, pytest
├── uv.lock               # exact versions of every package we develop with (generated; committed)
├── .python-version       # tells uv which Python to use locally (3.13)
├── .gitignore            # what git must never track
├── LICENSE               # MIT
├── README.md             # the front page on GitHub and PyPI
├── src/pyography/
│   ├── __init__.py       # makes the folder a package; defines __version__
│   └── py.typed          # empty marker: "this package ships type hints"
├── tests/
│   └── test_package.py   # smoke test
└── docs/                 # PLAN, DECISIONS, JOURNAL, this file
```

### Concept 1: the `src/` layout

The package lives in `src/pyography/`, not in `pyography/` at the top level. Why?

When you run Python from the project folder, the current directory is on the import path. With a flat layout,
`import pyography` in a test would pick up the **local folder**, even if the installed package is broken, for
example because a file is missing from the build. Tests would pass on your machine and fail for users.

With `src/`, the only way to import `pyography` is to **install it**. `uv sync` installs it in editable mode,
so your edits show up immediately. Tests therefore always exercise the package the way users get it.

📖 [Python Packaging Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)

### Concept 2: `pyproject.toml`, section by section

| Section | What it controls |
|---|---|
| `[project]` | Package metadata: name, version, description, license, Python range, **runtime dependencies**. PyPI shows this. |
| `[project.urls]` | Links shown in the PyPI sidebar |
| `[dependency-groups]` | **Developer-only** tools (pytest, ruff). Users who `pip install pyography` never get these. |
| `[build-system]` | Which tool turns the source into a wheel (`uv_build`) |
| `[tool.ruff]`, `[tool.pytest.ini_options]` | Settings for each tool, kept in the same file |

Key lines to understand:

```toml
requires-python = ">=3.11"
```
pip and uv read this **before** installing. Someone on Python 3.10 gets a resolver error, or an older
compatible release of pyography if one exists, instead of a broken install. See DECISIONS D-12.

```toml
dependencies = ["numpy>=1.26", "pandas>=2.2", ...]
```
These are **lower bounds only**. A library shares an environment with the user's other packages. If we wrote
`numpy==2.5.5`, nobody could install pyography next to a package that needs a different NumPy. See D-14.

📖 [Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

### Concept 3: `uv.lock` vs `pyproject.toml`

They answer two different questions:

- `pyproject.toml`: *which versions does pyography work with?* (a range, for users)
- `uv.lock`: *which exact versions did we test with?* (a snapshot, for us and CI)

`uv sync` reads the lockfile, so your laptop and CI get exactly the same environment. The lockfile is **not**
included when users install the package from PyPI.

📖 [uv: Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)

### Concept 4: one place for the version number

```python
from importlib.metadata import version

__version__ = version("pyography")
```

The version is written **only** in `pyproject.toml`. At import time, `importlib.metadata` reads it from the
installed package's metadata. If it were hard-coded in two places, the two copies would eventually disagree.
The smoke test in `tests/test_package.py` checks exactly this connection.

📖 [importlib.metadata](https://docs.python.org/3/library/importlib.metadata.html)

### Concept 5: `py.typed`

This is an empty file, but it matters. [PEP 561](https://peps.python.org/pep-0561/) says type checkers (mypy,
Pyright, your editor) should only trust a package's type hints if this marker exists. Because we write type
hints on every function, users get autocomplete and type checking for free.

### Concept 6: ruff and pytest configuration

**ruff** runs one linter with many rule sets. We enable:
- `E`/`W`/`F`: classic errors (unused imports, undefined names)
- `I`: sorted imports
- `B`: bugbear, which catches likely bugs
- `UP`: modern syntax for Python 3.11+
- `D` with the **Google docstring convention**: every public function must document its arguments, return
  value and errors. This fits step 2 (Contracts), where docstrings come before code.
- `NPY`: NumPy-specific pitfalls
- `RUF`: ruff's own rules

**pytest** options:
- `-ra`: print a summary of skipped and failed tests at the end
- `--strict-markers`: a typo like `@pytest.mark.slwo` fails instead of being silently ignored
- `--strict-config`: same idea for config typos

📖 [Ruff rules](https://docs.astral.sh/ruff/rules/) · [pytest configuration](https://docs.pytest.org/en/stable/reference/customize.html)

### Commands you'll use every step

```powershell
uv sync                  # install or refresh the environment from uv.lock
uv run python -m pytest  # run the tests inside that environment
uv run ruff check .      # lint
uv run ruff format .     # auto-format
```

`uv run` always uses the project's `.venv`, so you never need to "activate" anything.

**Why `python -m pytest` and not just `pytest`?** On this Windows PC, Smart App Control blocks the unsigned
`pytest.exe` launcher in `.venv\Scripts`. `python -m pytest` asks the signed `python.exe` to run the pytest
module instead, so it runs the same tests without the blocked launcher. See
[TROUBLESHOOTING E-007](TROUBLESHOOTING.md#e-007--an-application-control-policy-has-blocked-this-file).

---

## Step 2 · Contracts

**Goal:** write every public function's *contract* (its name, inputs, output, units and errors) before any
logic. Steps 3–7 then fill in the bodies, and the tests have a clear target to check against.

### The files

```
src/pyography/
├── __init__.py     # imports every public name, so users write `from pyography import X`
├── _types.py       # shared type aliases (private: note the underscore)
├── validate.py     # validate_coords
├── distance.py     # geodesic_distance, initial_bearing
├── crs.py          # to_crs, utm_crs_for
└── trajectory.py   # TrajectoryStats, trajectory_stats
```

Functions are grouped by **topic**, so each file stays small and has one job.

### Concept 1: anatomy of a contract

```text
def geodesic_distance(                                         # name says what it does
    lat1: ArrayLike, lon1: ArrayLike, lat2: ArrayLike, lon2: ArrayLike,   # inputs + type hints
) -> FloatOrArray:                                            # output type
    """Return the shortest distance ... in meters.           # one-line summary (with unit!)

    Args:      ...what each input means, with units and valid range
    Returns:   ...what comes back, with unit and special cases
    Raises:    ...which error, and when
    """
    raise NotImplementedError("geodesic_distance is built in step 4.")
```

The `Args` / `Returns` / `Raises` headings are the **Google docstring style** that ruff enforces (rule set
`D`). In step 10, mkdocstrings turns these docstrings into the documentation website, so the contract *is*
the documentation.

📖 [Google style docstrings](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)

### Concept 2: type hints

| Hint | Means |
|---|---|
| `lat: float` | a single number |
| `lat: ArrayLike` | anything NumPy can turn into an array: a number, list, array or pandas Series |
| `NDArray[np.float64]` | a NumPy array of 64-bit floats |
| `float \| NDArray[...]` | either one: `\|` means "or" (Python 3.10+) |
| `CRSLike \| None = None` | optional: may be left out, and defaults to `None` |
| `-> TrajectoryStats` | what the function returns |

Python **doesn't enforce** type hints at runtime. They're for humans, editors (autocomplete) and type
checkers. That's why the functions still validate their input themselves.

`_types.py` gives long hints short names with `TypeAlias`, for example
`FloatOrArray: TypeAlias = float | NDArray[np.float64]`.

📖 [typing: type hints](https://docs.python.org/3/library/typing.html) · [numpy.typing](https://numpy.org/doc/stable/reference/typing.html)

### Concept 3: `raise NotImplementedError(...)`

| Placeholder | What happens if someone calls it early |
|---|---|
| `return 0` | A **wrong answer**, silently. The worst option |
| `pass` (empty body) | Returns `None`, which fails silently or crashes later, somewhere confusing |
| `raise NotImplementedError("... step 4")` | Fails **immediately and loudly**, saying why ✅ |

See DECISIONS D-24.

### Concept 4: `TypeError` vs `ValueError`

Python's own convention, which our contracts follow:
- **`TypeError`**: the wrong *kind* of thing, e.g. `None` or `"hello"` where a number belongs.
- **`ValueError`**: the right kind but a bad *value*, e.g. latitude `95.0` or `NaN`.

Users can then catch exactly the failure they care about with `try` / `except ValueError:`.

### Concept 5: the public API lives in `__init__.py`

```python
from pyography.distance import geodesic_distance, initial_bearing

__all__ = ["TrajectoryStats", "__version__", "geodesic_distance", ...]
```

- **Re-exporting** names in `__init__.py` means users write `from pyography import geodesic_distance`. We can
  later move a function to another file without breaking anyone's code.
- **`__all__`** lists the public names: what `from pyography import *` gives you, and what we promise to keep
  stable. Ruff keeps it sorted (rule `RUF022`).
- **`_types.py`**: a leading underscore means "private, don't import this directly". It's a convention, not
  enforced, but everyone respects it.

### Concept 6: a frozen dataclass

```python
@dataclass(frozen=True)
class TrajectoryStats:
    total_distance_m: float
    ...
```

- **`@dataclass`** writes the boring parts of a class for you (`__init__`, a readable `repr`, `==`).
- **`frozen=True`** makes it read-only: `stats.n_points = 5` raises `FrozenInstanceError`. A result can't be
  changed by accident after it's computed.
- **Unit suffixes** (`_m`, `_s`, `_mps`) mean nobody has to guess the units.
- **`to_dict()`** uses `dataclasses.asdict` for when you need a plain dictionary, e.g. as a DataFrame row.

📖 [dataclasses](https://docs.python.org/3/library/dataclasses.html)

### Concept 7: importing has a cost

`import pyography` now also imports GeoPandas, which takes about 1.7 s on this PC (measured with
`python -X importtime`). The very first run after this change took ~20 s while Python compiled and Windows
scanned the new files. This is the trade-off of making GeoPandas required (D-13). A library can avoid it by
importing heavy packages inside the functions that need them ("lazy import"); we may do that later if it
matters.

---

## Step 3 · `validate_coords`

**Goal:** the first real logic. Turn any reasonable input (a number, list, array or Series) into clean float
arrays, or fail with a message that says *what* is wrong and *where*.

### The flow

```text
validate_coords(lat, lon)
 ├─ _to_float_array(lat, "lat")   None? text? True/False? → TypeError
 ├─ _to_float_array(lon, "lon")
 ├─ np.broadcast_arrays(...)      shapes can't match?     → ValueError
 ├─ _check_range(lat, -90, 90)    NaN? too big or small?  → ValueError
 ├─ _check_range(lon, -180, 180)
 └─ return lat, lon               (float64 arrays, same shape)
```

Functions starting with `_` are **private helpers**: they split the work into small, readable pieces, and
they aren't part of the public API.

### Concept 1: `np.asarray` and `dtype.kind`

`np.asarray(x)` turns almost anything into a NumPy array. Every array has a `dtype` (its data type), and
`dtype.kind` is a one-letter summary:

| kind | Means | Example input | Accepted? |
|---|---|---|---|
| `i` / `u` | integer / unsigned integer | `[1, 2]` | ✅ |
| `f` | float | `[47.6, 45.5]` | ✅ |
| `b` | boolean | `True` | ❌ (`True` as a latitude is a bug) |
| `U` | text | `"47.6"` or `[47.6, "x"]` | ❌ |
| `O` | object (mixed Python values) | `[47.6, None]` | checked item by item |

Gotcha: `[47.6, "x"]` becomes **all text**, not a mix (TROUBLESHOOTING E-009).

📖 [NumPy dtype.kind](https://numpy.org/doc/stable/reference/generated/numpy.dtype.kind.html)

### Concept 2: the boolean trap

In Python, `True` is technically the number 1 (`isinstance(True, numbers.Real)` is `True`!). That's why
`_is_real_number` rejects `bool` **before** checking `numbers.Real`. Order matters in checks like this.

### Concept 3: broadcasting

```python
lat, lon = np.broadcast_arrays(np.array([47.6, 45.5]), np.array(-122.3))
# lat → [47.6, 45.5]     lon → [-122.3, -122.3]
```

**Broadcasting** stretches a single value to match an array's shape, which is how `validate_coords(lats, 0.0)`
works. Two arrays of different lengths (3 and 2) can't be matched, so NumPy raises, and we re-raise with a
clearer message. `broadcast_arrays` returns *read-only views*, so we `.copy()` them.

📖 [NumPy broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html)

### Concept 4: masks find the first bad value

```python
out_of_range = (arr < low) | (arr > high)  # True where a value is bad
index = np.argwhere(out_of_range)[0]  # position of the first True
```

A **boolean mask** is an array of True/False, one per value. `|` means "or", element by element.
`np.argwhere` lists the positions of the `True`s. This checks a million values without a Python loop.
That's *vectorized* code, and it's why NumPy is fast.

NaN is checked **first**, because every comparison with NaN is `False`: `nan > 90` and `nan < -90` are both
False, so NaN would slip through the range check.

### Concept 5: `raise ... from err`

```python
except ValueError as err:
    raise ValueError("lat has shape (3,) and lon has shape (2,) ...") from err
```

We replace NumPy's technical message with our own, but `from err` **keeps the original attached**. A
traceback then shows both, with "The above exception was the direct cause of…". You saw the same chaining
(`StopIteration` → `PackageNotFoundError`) in step 1 (E-004).

### Concept 6: testing patterns used in `tests/test_validate.py`

- **`@pytest.mark.parametrize`** runs one test function with several inputs. Each input shows up as its own
  test, e.g. `test_non_numbers_raise_type_error[None-lat is None]`.
- **`pytest.raises(TypeError, match="lat is None")`** checks the error *type* **and** its *message*.
  `match` is a regular expression, so characters like `(` must be escaped as `\(`.
- **`np.testing.assert_array_equal`** compares whole arrays and prints the differing positions on failure.

---

## Step 4 · `geodesic_distance` + `utm_crs_for`

**Goal:** the first two functions that do real geography. Both start by calling `validate_coords`, so they
never repeat input checks.

### The flow

```text
geodesic_distance(lat1, lon1, lat2, lon2)          utm_crs_for(lat, lon)
 ├─ _validate_two_points(...)                       ├─ validate_coords(lat, lon)
 │   ├─ validate_coords(lat1, lon1)                 ├─ array? → TypeError (one point only)
 │   ├─ validate_coords(lat2, lon2)                 ├─ lat outside -80..84? → ValueError
 │   └─ np.broadcast_arrays(all four)               ├─ _utm_zone(lat, lon) → 1..60
 ├─ _WGS84.inv(lon1, lat1, lon2, lat2)  ← lon first!└─ 32600 + zone (north) / 32700 + zone (south)
 └─ _float_or_array(distance)
```

### Concept 1: why an ellipsoid, not a sphere

The Earth is slightly squashed: about 21 km wider at the equator than pole to pole. **WGS84** is the
ellipsoid GPS uses. The popular *haversine* formula assumes a sphere and can be off by up to ~0.5%
(5 km per 1,000 km). `pyproj.Geod` uses Karney's algorithm, accurate to a few nanometers.
Docs: <https://pyproj4.github.io/pyproj/stable/api/geod.html>

### Concept 2: the one place lat/lon order flips

```python
_, _, distance_m = _WGS84.inv(lon1_a, lat1_a, lon2_a, lat2_a)
```

PyProj's `Geod.inv` takes **longitude first** (x, y order). pyography always takes **lat first** (D-03).
Keeping the swap in one line, with a comment, is exactly how mixed-up coordinates are prevented.
`inv` ("inverse problem": two points → distance) returns three things: the forward azimuth, the back
azimuth and the distance. `_` is Python's name for "a value I don't need".

### Concept 3: the antimeridian

179.9° and -179.9° are 0.2° apart across the date line. Naive code subtracts (179.9 − (−179.9) = 359.8°)
and goes the long way round. A real geodesic solver doesn't, and the test
`test_crossing_the_antimeridian_takes_the_short_way` proves it (about 22 km, not 40,000 km).

### Concept 4: UTM zones

UTM cuts the Earth into **60 strips, each 6° wide**, numbered eastward from -180°. Each strip has its own
flat map in meters with little distortion. That's why you project to UTM before measuring areas or buffers.

```python
zone = min(math.floor((lon + 180) / 6) + 1, 60)
```

- `lon + 180` shifts -180..180 to 0..360; `/ 6` counts strips; `+ 1` because zones start at 1.
- `math.floor` rounds *down*, so a point exactly on an edge belongs to the zone to the east.
- `min(..., 60)`: lon = 180 would give 61, which doesn't exist.

Two historical exceptions widen zones so a country isn't split awkwardly: **southwest Norway** (zone 32)
and **Svalbard** (zones 31, 33, 35, 37). EPSG codes are `326xx` north and `327xx` south.
Why a formula and not PyProj's database search: see DECISIONS D-26.

### Concept 5: testing against reference data

`tests/data/geodtest_subset.csv` holds 100 geodesics published by GeographicLib's author (D-27).
`pd.read_csv(..., comment="#")` skips the header notes, and

```python
np.testing.assert_allclose(got, ref["s12"], rtol=0, atol=0.001)
```

checks all 100 distances at once to within 1 mm. `atol` = absolute tolerance (meters here), `rtol` =
relative tolerance (a fraction), set to 0 so only the 1 mm rule applies. `pytest.approx` does the same job
for single values.

---

## Step 5 · `to_crs`

**Goal:** move map data from one coordinate system to another, e.g. from lat/lon degrees (EPSG:4326) to
UTM meters (EPSG:32610), so lengths and areas can be measured. Same type in, same type out.

### The flow

```text
to_crs(geoms, dst, src=None)
 ├─ CRS.from_user_input(dst / src)     "EPSG:32610", 32610 or a CRS object → CRS (bad → CRSError)
 ├─ GeoDataFrame / GeoSeries?  → _reproject_geopandas
 │    ├─ no .crs and no src         → ValueError
 │    ├─ no .crs but src given      → set_crs(src)  (a copy)
 │    ├─ src disagrees with .crs    → ValueError
 │    └─ geoms.to_crs(dst)          (GeoPandas does the work, returns a new object)
 ├─ Shapely geometry?          → _reproject_geometry
 │    ├─ no src                     → ValueError (a bare geometry has no CRS)
 │    └─ Transformer(always_xy=True) + shapely.transform
 └─ anything else              → TypeError
```

### Concept 1: what a CRS is

A **coordinate reference system** says what the numbers in a coordinate *mean*. `(-122.33, 47.61)` in
EPSG:4326 is degrees on the WGS84 ellipsoid. `(550200, 5272749)` in EPSG:32610 is meters east and north
in UTM zone 10N. Same place, different numbers. Mixing two CRSs without converting is the most common
GIS error: the data lands in the ocean, or distances come out in degrees.

### Concept 2: `always_xy=True` and the axis-order trap

The official EPSG:4326 definition lists **latitude first**. Shapely geometries store **x first**, and by
GIS convention x = longitude. PyProj follows the official order unless told otherwise:

```python
Transformer.from_crs(src, dst, always_xy=True)
```

`always_xy=True` means "x is longitude, y is latitude, whatever the CRS definition says". Without it,
Seattle's x = -122 would be read as a latitude, which is impossible, and the result would be `inf`.
The test `test_x_is_always_longitude_even_for_epsg_4326` guards this.
Docs: <https://pyproj4.github.io/pyproj/stable/gotchas.html#axis-order-changes-in-proj-6>

### Concept 3: never guess a missing CRS

If a GeoDataFrame has no CRS and no `src` is given, `to_crs` **refuses** instead of assuming EPSG:4326.
A guess that's wrong produces believable but wrong coordinates, with no error. Refusing loudly is the
same idea as D-24 (fail loudly, never silently).

### Concept 4: don't modify the caller's data

`set_crs` and `to_crs` in GeoPandas return **new** objects by default. `test_input_is_not_modified`
proves the original keeps its CRS and coordinates. Functions that change their inputs cause bugs far from
where they happen.

### Concept 5: `shapely.transform` and a `lambda`

```python
shapely.transform(geom, lambda xy: _transform_xy(transformer, xy))
```

`shapely.transform` collects every coordinate of a geometry (a point, a line, a polygon with holes) into
one `(N, 2)` array, passes it to your function, and rebuilds the same shape with the new coordinates.
`lambda xy: ...` is a tiny unnamed function: here it just forwards the array along with the transformer.

### Concept 6: pytest fixtures

```python
@pytest.fixture
def seattle_gdf() -> gpd.GeoDataFrame: ...


def test_input_is_not_modified(seattle_gdf: gpd.GeoDataFrame) -> None: ...
```

A **fixture** builds test data. pytest sees the argument name `seattle_gdf`, calls the fixture and passes
in the result, a **fresh copy for every test**, so one test can't spoil another's data.

---

## Step 6 · `trajectory_stats`

**Goal:** turn a raw GPS track (a table of time, lat, lon) into a summary: total distance, duration, mean and
max speed. Real GPS logs are messy, so the cleaning rules (D-06) matter as much as the math.

### The flow

```text
trajectory_stats(df, lat_col="lat", lon_col="lon", time_col="time")
 ├─ _check_input
 │    ├─ not a DataFrame / empty / missing column     → TypeError / ValueError
 │    ├─ validate_coords(lat column, lon column)        NaN, out of range → ValueError (original row)
 │    ├─ time column not datetime                      → TypeError
 │    └─ a time is NaT                                 → ValueError
 ├─ _clean
 │    ├─ Rule 1: sort by time (stable)
 │    ├─ Rule 2: drop exact duplicates                 → UserWarning "Dropped N ..."
 │    └─ Rule 3: same time, different place            → ValueError
 ├─ 1 point left?                                      → 0 m, 0 s, nan, nan
 └─ segments: geodesic_distance between neighbors, time gaps in seconds → sums, ratios, max
```

### Concept 1: segments, with slicing

```python
segment_m = geodesic_distance(lat[:-1], lon[:-1], lat[1:], lon[1:])
```

For points A, B, C: `lat[:-1]` is `[A, B]` (all but the last) and `lat[1:]` is `[B, C]` (all but the first).
Pairing them gives the legs A→B and B→C in **one vectorized call**, with no loop. `n` points make `n - 1`
segments. The time gaps come from `track[time].diff()`, whose first value is `NaT` (nothing before it),
hence the `[1:]`.

### Concept 2: mean speed is NOT the average of segment speeds

`mean_speed = total distance / total time`. Averaging segment speeds gives the wrong answer when segments
take different times: 10 minutes at 1 m/s plus 1 minute at 10 m/s averages to 5.5 m/s, but the real
mean is 1,500 m / 660 s ≈ 2.3 m/s (D-23).

### Concept 3: why each cleaning rule exists

| Rule | Real-world cause | Why this response |
|---|---|---|
| Sort by time | logs merged from files, uploads out of order | order doesn't change the truth, so fix it silently |
| Drop exact duplicates, **warn** | a logger writing the same fix twice | harmless to drop, but the user should know data was removed |
| Same time, different place → **error** | clock bugs, two devices mixed together | 0 seconds between places = infinite speed; no safe fix exists |
| Missing time or coordinates → **error** | signal loss | guessing values would invent movement |

### Concept 4: warnings vs errors

`warnings.warn(..., UserWarning, stacklevel=3)` reports a problem **without stopping**. An exception stops
the program. Use a warning when the function can still give a correct answer. `stacklevel=3` makes the
warning point to the user's line of code instead of the helper inside pyography. In tests,
`pytest.warns(UserWarning, match=...)` checks that it fired.

### Concept 5: `nan` for a single point

One point has no movement in time, so speed is **undefined**, not zero. `0.0` would claim "stood still",
which is a different statement. `nan` ("not a number") means "no answer exists", and `math.isnan` tests
for it (`nan == nan` is `False`).

### Concept 6: `kind="stable"` sorting

A stable sort keeps rows with equal times in their original order. That makes the result repeatable, which
matters when Rule 3 reports *which* rows clash.

---

## Step 7 · `initial_bearing`

**Goal:** the compass direction to set off in, from point 1 toward point 2: 0 = north, 90 = east,
180 = south, 270 = west. Identical points have no direction, so they give `nan` (D-07).

### The flow

```text
initial_bearing(lat1, lon1, lat2, lon2)
 ├─ _validate_two_points(...)              same helper as geodesic_distance
 ├─ _WGS84.inv(lon1, lat1, lon2, lat2)     lon first! → forward azimuth, back azimuth, distance
 ├─ forward_az % 360                       -180..180 → 0..360
 ├─ 360.0 → 0.0                            rounding guard
 ├─ distance == 0 → nan                    identical points
 └─ _float_or_array(...)
```

### Concept 1: reusing what's built

`geodesic_distance` already validated, broadcast and called `Geod.inv`. `initial_bearing` reuses the same
helper and the **same call**, keeping a different return value: the forward azimuth instead of the
distance. Small shared helpers mean one fix covers both functions.

### Concept 2: from PyProj's range to a compass

PyProj returns azimuths from -180 to 180 (west is negative). A compass reads 0 to 360. Python's `%` always
returns a result with the sign of the divisor, so `-90 % 360 == 270` and `90 % 360 == 90`.

One trap: `-1e-15 % 360` is mathematically 359.999999999999999, which a float rounds to exactly `360.0`.
360° is north, which is 0°, so `np.where(bearing >= 360, 0.0, bearing)` fixes it. The test
`test_result_is_always_from_0_up_to_360` checks 2,000 random pairs.

### Concept 3: `np.where`, a vectorized if/else

```python
bearing = np.where(np.asarray(distance_m) == 0, np.nan, bearing)
```

`np.where(condition, if_true, if_false)` picks element by element: `nan` wherever the distance is 0, the
bearing everywhere else. It works for one value or a million, with no loop.

### Concept 4: bearings on an ellipsoid change along the way

Heading "due east" from Seattle along 47.6°N, the shortest path starts at **89.9°**, slightly north of east,
because the shortest route between two points on the same latitude bows toward the pole. That's why it's
called the *initial* bearing: the direction changes as you travel. On a flat map it would be exactly 90°.

### Concept 5: ill-conditioned problems (E-012)

For points on nearly opposite sides of the Earth, many directions lead to almost the same place, so a tiny
input change swings the bearing. The reference test therefore checks exact angles only below 19,900 km,
and a second test checks the **physical meaning** on every row: travel in our direction for the reference
distance (`Geod.fwd`, the "direct problem") and you must arrive within 1 mm of point 2.

### Concept 6: seeded random tests

```python
rng = np.random.default_rng(seed=7)
```

Random inputs explore cases nobody thought to write by hand. A fixed **seed** makes the "random" numbers
the same on every run, so a failure can be reproduced.

---

## Step 8 · CI on GitHub Actions

**Goal:** every push is checked automatically on GitHub's machines (lint + all tests on Python 3.11–3.14),
so a mistake shows up as a red ❌ within a minute instead of on a user's computer.

### The file: `.github/workflows/ci.yml`

GitHub runs any YAML file in `.github/workflows/`. YAML is an indentation-based settings format:
`key: value`, and `- item` for lists.

```text
CI (on: push, pull_request, manual button)
 ├─ job "lint"                           1 machine
 │    checkout → setup uv → uv sync --locked → ruff check → ruff format --check
 └─ job "test"   × 4 (matrix)            4 machines, in parallel
      Python 3.11 │ 3.12 │ 3.13 │ 3.14
      checkout → setup uv + Python → uv sync --locked → pytest
```

### Concept 1: the key words

| Key | Meaning |
|---|---|
| `on:` | which events start the workflow: `push`, `pull_request`, `workflow_dispatch` (a manual "Run workflow" button) |
| `jobs:` | independent tasks; each gets its **own fresh virtual machine** (`runs-on: ubuntu-latest`) |
| `steps:` | commands run in order on that machine; one failure stops the job |
| `uses:` | run a ready-made **action** from another repo: `actions/checkout` copies our code in, `astral-sh/setup-uv` installs uv |
| `run:` | run a shell command, exactly as you type it locally |
| `@v7` | the action's major version: pinned, so an upstream breaking change can't surprise us |

### Concept 2: the matrix

```yaml
strategy:
  fail-fast: false
  matrix:
    python-version: ["3.11", "3.12", "3.13", "3.14"]
```

One job definition becomes **4 jobs**, one per version, run in parallel. `${{ matrix.python-version }}`
inserts each value. `fail-fast: false` lets all four finish even if one fails, so you see whether a
problem is version-specific.

### Concept 3: `uv sync --locked`

Installs the **exact** versions in `uv.lock`, and fails if the lock file is out of date with
`pyproject.toml`. CI then tests precisely what you tested locally, not "whatever is newest today".

### Concept 4: security and speed settings

- `permissions: contents: read` gives the workflow read-only access. CI never needs to change the repo,
  so it shouldn't be able to (principle of least privilege).
- `concurrency: ... cancel-in-progress: true` cancels a run when a newer commit arrives on the same branch.
- `enable-cache: true` reuses downloaded packages between runs.

### Concept 5: why CI caught what local testing couldn't (E-013)

Your machine has files that were never committed. CI starts from an **empty machine** and a **fresh copy of
the repo**, exactly what a collaborator or user gets. On its first run it found that `.gitignore` had been
hiding `tests/data/`, so the reference data only existed locally. Locally all 123 tests passed; in CI they
couldn't find the file.

### Concept 6: the status badge

`![CI](.../actions/workflows/ci.yml/badge.svg)` at the top of the README shows the latest result on the
default branch (`main`): green "passing" or red "failing". Recruiters read it as "this project is tested".

Docs: <https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions> ·
<https://docs.astral.sh/uv/guides/integration/github/>

---

## Step 9 · Seattle example notebook

**Goal:** show all six functions working on real data, in a notebook that GitHub renders with its outputs,
so a reader sees the results without installing anything.

### The files

| File | Role |
|---|---|
| `scripts/download_sample.py` | downloads the city's GeoJSON (~2 MB) into `data/`, checks it before saving |
| `examples/seattle_demo.ipynb` | the notebook, committed **with outputs** so GitHub shows tables and the map |
| `docs/images/seattle_map.png` | the map, copied out for the README |
| `pyproject.toml` → `notebook` group | Jupyter kernel, matplotlib, nbconvert: only for running the notebook |

### Concept 1: data stays out of git

The data is public and downloadable, so the repo stores the **script**, not the file (plan §4). `data/` is
in `.gitignore`. Anyone can reproduce it with one command, and the repo stays small. Compare `tests/data/`
(E-013): tiny files the tests *need* are committed.

### Concept 2: an independent check on real data

The city's `Shape__Area` column was measured in **Washington State Plane North, in US survey feet²**: a
different projection and different units. Converting it (`× 0.3048²`) and comparing it with our UTM areas
gives a check that doesn't depend on our code: the largest difference over 94 neighborhoods is **0.07%**.
Meanwhile, the area computed in raw degrees (0.0259 "degrees²") is meaningless, which is the whole CRS lesson
in one line.

### Concept 3: centroids in a projected CRS

A centroid computed in degrees is slightly off, because degrees of longitude and latitude have different
lengths. So: project to UTM → `.centroid` → back to EPSG:4326 with `to_crs` → `validate_coords`.

### Concept 4: vectorized one-to-many measurements

```python
geodesic_distance(broadway.lat, broadway.lon, hoods["lat"], hoods["lon"])
```

One start point and 94 end points: broadcasting (step 3) pairs them in **one call**.

### Concept 5: simulating messy data on purpose

The walk is built clean, then shuffled and given a duplicate row. Running `trajectory_stats` on the messy
version and `assert`-ing it equals the clean result proves the cleaning rules on realistic input.
`np.random.default_rng(seed=17)` keeps the shuffle identical on every run.

### Concept 6: running a notebook from the command line

```bash
uv run jupyter nbconvert --to notebook --execute --inplace examples/seattle_demo.ipynb
```

Runs every cell top to bottom in a fresh kernel and saves the outputs. It's the proof that the notebook works
from a clean start, not only in the order someone happened to click cells. Ruff also lints notebooks.

---

## Step 10 · Docs website

**Goal:** a public documentation site whose API pages are generated from the docstrings, so the docs can't
drift away from the code, rebuilt and checked on every push and published to GitHub Pages from `main`.

### The files

| File | Role |
|---|---|
| `mkdocs.yml` | site settings: theme, menu (`nav`), plugins, Markdown extensions |
| `docs/index.md`, `guide.md`, `example.md` | hand-written pages: home, user guide, Seattle example |
| `docs/api.md` | four lines of `::: pyography.<name>` each; mkdocstrings fills in the rest |
| `docs/DECISIONS.md` … `PLAN.md` | the existing project notes, published as-is under "Project notes" |
| `.github/workflows/docs.yml` | build on every push; publish from `main` |
| `pyproject.toml` → `docs` group | mkdocs-material, mkdocstrings |

### Concept 1: docs generated from docstrings

```markdown
::: pyography.geodesic_distance
```

mkdocstrings imports nothing; it **reads the source code** (with the `griffe` library), finds the function,
and renders its signature, type hints and Google-style docstring as a page section with tables for
parameters, returns and raises. Change the docstring and the site changes on the next build.

### Concept 2: the website found a docstring bug

Google style needs **continuation lines indented** inside `Returns:`. Ours weren't, so every function's
return value showed up as **two** rows. Python and ruff were fine with it; only a tool that *parses*
docstrings noticed. Fixed by indenting 6 lines across 4 files, then checked by counting the table rows.

### Concept 3: `mkdocs build --strict`

Strict mode turns every warning into a build failure: a page missing from the menu, a broken link, or (with
`validation: anchors: warn`) a link to a heading that doesn't exist. In CI, that means a broken link can't be
published.

### Concept 4: heading anchors (slugs)

A link like `WALKTHROUGH.md#step-4--geodesic_distance--utm_crs_for` points at a heading by its **slug**: the
heading lowercased, with punctuation removed and spaces turned into `-`. GitHub and mkdocs make slugs
slightly differently, so `pymdownx.slugs.slugify` is set to match GitHub. One link format works in both.

### Concept 5: the two-job publish workflow

```text
build  (every push)  → uv sync --group docs → mkdocs build --strict → [main only] upload site/
deploy (main only)   → deploy-pages → https://faltunuw.github.io/pyography/
```

The deploy job alone gets `pages: write` and `id-token: write`; `id-token` lets GitHub Pages verify, with
a short-lived OIDC token instead of a stored password, that the upload really came from this repo's
workflow. Step 11's PyPI trusted publishing uses the same idea.

### Concept 6: previewing locally

```bash
uv run --group docs mkdocs serve
```

Starts a local web server at <http://127.0.0.1:8000> that rebuilds the site every time a file is saved.

---

## Step 11 · Release v0.1.0 to PyPI

**Goal:** `pip install pyography` works for anyone. A person decides *when* to release; a workflow does the
rest the same way every time.

### The flow

```text
You: GitHub → Releases → "Publish release" (tag v0.1.0)
 └─ release.yml
     ├─ build              tag == version? → uv build → twine check → test the wheel on a clean 3.11
     ├─ publish-testpypi   upload to test.pypi.org         (dress rehearsal)
     ├─ publish-pypi       upload to pypi.org               (the real thing)
     └─ attach-to-release  add the .whl and .tar.gz to the GitHub Release page
```

### Concept 1: sdist and wheel

`uv build` makes two files in `dist/`:

| File | What it is | Who uses it |
|---|---|---|
| `pyography-0.1.0-py3-none-any.whl` | a **wheel**: ready to unzip into `site-packages` | `pip install` (fast, nothing to build) |
| `pyography-0.1.0.tar.gz` | an **sdist** (source distribution): the source + `pyproject.toml` | tools that build from source |

`py3-none-any` in the wheel's name means: any Python 3, no compiled code, any operating system. It works
everywhere because pyography is pure Python.

### Concept 2: check the package, not just the code

Three checks run on the **built files**, not on our source folder:
1. List the contents: only the library, `py.typed` and the license, with no tests, data or notebooks.
2. `twine check --strict`: PyPI's own rules for the metadata and the README.
3. Install the wheel into an empty environment and run all 123 tests against it. This catches files that
   exist in `src/` but were left out of the package.

### Concept 3: why the README links had to change

PyPI displays `README.md` as the project page but has none of the repo's other files, so `docs/images/...`
or `LICENSE` would be broken links there. Absolute `https://github.com/...` URLs work everywhere.

### Concept 4: trusted publishing (OIDC)

The old way: create a PyPI API token and store it as a GitHub secret, a password that can leak. The new way:
you tell PyPI once, "trust the workflow `release.yml` in `faltunUW/pyography`, environment `pypi`". At
upload time, GitHub gives the job a short-lived signed token (`id-token: write`), PyPI checks it matches, and
the upload is accepted. Nothing secret is stored anywhere. Docs: <https://docs.pypi.org/trusted-publishers/>

### Concept 5: TestPyPI and version numbers

PyPI never lets a version number be reused, even after deleting it. A mistake in `0.1.0` would need a
`0.1.1`. TestPyPI is a separate practice index, so the workflow uploads there first and stops if that fails.

### Concept 6: the tag check

```bash
if [ "$TAG" != "v$VERSION" ]; then echo "::error::..."; exit 1; fi
```

The release tag (`v0.1.0`) and `pyproject.toml`'s version (`0.1.0`) must agree, or the job stops. It
prevents publishing "v0.2.0" that is really 0.1.0 inside.
