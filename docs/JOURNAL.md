# Journal

A log of the build, step by step: what happened, what I learned, and my quiz answers. The end of this file
collects interview material (STAR stories and likely Q&As).

---

## 2026-11-23 · Planning

- Settled every open question (Q17–Q30) in four short rounds. The full answers are in [`PLAN.md`](PLAN.md) §2–§3.
- **Catch during planning:** the draft API mixed `validate_coords(lat, lon)` with `utm_crs_for(lon, lat)`.
  We standardized on `lat, lon` everywhere (DECISIONS D-03). This is exactly the kind of inconsistency that
  causes the most common GIS bug.
- Logged in to GitHub with `gh auth login`.

## 2026-11-23 · Step 1: Scaffold

**What was built:** `uv init --lib` skeleton, a hand-written `pyproject.toml` (metadata, dependencies, ruff,
pytest), MIT license, `.gitignore`, a smoke test, and the four docs files. `PLAN.md` moved into `docs/`.

**Decisions made during this step:**
- Q31 → Python **3.11–3.14**, because 3.10 reached end of life in Oct 2026 (D-12).
- Q32 → GeoPandas is **required**, not optional (D-13).
- Dependencies use lower bounds only; `uv.lock` is committed (D-14).
- Commits use the GitHub noreply email, so no personal email is exposed in public history (D-18).

**Published:** [github.com/faltunUW/pyography](https://github.com/faltunUW/pyography) and the hub
[github.com/faltunUW/geoai-portfolio](https://github.com/faltunUW/geoai-portfolio), both public.

**Study:** [`WALKTHROUGH.md` → Step 1](WALKTHROUGH.md#step-1--scaffold)

### Hands-on: Step 1

Step 1 was built before the hands-on loop existed, so there's no prediction for it. Do these in your own
terminal, from the `01-pyography` folder.

**A. Run the commands.** Run each one and note what it prints.

```powershell
uv sync
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

> I found one error thast happened by the version 3.11 becuase NumPy and PyProj is not supporting it. I hvae also run into a "CommandNotFoundException" that came from powershell not python.

**B. Break it, read the error, fix it.** Make each change, run the command, read the error, then undo the change.

1. In `src/pyography/__init__.py`, change `version("pyography")` to `version("pyograpy")` (a typo). Run
   `uv run pytest`. Which exception do you get, and on which line?
2. In `tests/test_package.py`, swap the order of the two `import` lines. Run `uv run ruff check .`. Which rule
   code complains? Then run `uv run ruff check . --fix` and see what it does.

> **B1/B2:** I broke the package name (`"pyograpy"`), and pytest failed with `PackageNotFoundError` at `src/pyography/__init__.py` line 10, before any test ran. I found it by reading the traceback bottom-up, then fixed the name. Then I swapped the import order, and ruff flagged `I001` (unsorted imports, auto-fixable `[*]`). `ruff check . --fix` restored the standard-library-first order. The code worked either way; ruff enforces the order for consistency.

**C. Write a test.** Add a second test to `tests/test_package.py`:

> `pyography.__version__` should look like a release number: three whole numbers separated by dots, like `0.1.0`.

Hint: `"0.1.0".split(".")` gives `["0", "1", "0"]`, and `"7".isdigit()` is `True`. Run `uv run pytest` until
both tests pass. Then commit it yourself:

```powershell
git add tests/test_package.py
git commit -m "test: check version format"
git push
```

### Quiz: Step 1

Key-point answers, written with Claude after a guided walkthrough (Q1–Q2 started as fill-in-the-blank answers).

1. Why does pyography put its code in `src/pyography/` instead of `pyography/` at the top level? Describe the
   bug this prevents.

   - With `src/`, the package can't be imported straight from the project folder. It must be **installed** first.
   - So tests run against the installed package, which is the same thing **users** get.
   - **Bug it prevents:** with a top-level `pyography/`, Python imports the local folder instead. A packaging
     mistake (like a file missing from the build) passes the tests locally and only breaks for users.

2. `pyproject.toml` says `numpy>=1.26`, but `uv.lock` pins `numpy==2.5.5`. Why have both, and who uses each one?

   - `pyproject.toml` → `numpy>=1.26`: a **range**, for **users**, so pyography fits alongside their other packages.
   - `uv.lock` → `numpy==2.5.5`: the **exact** versions we tested with, for **us and CI** (`uv sync`), so the setup
     is **reproducible**.
   - The lockfile isn't shipped to users; it only controls our development environment.

3. Where is the version number `0.1.0` written, and how does `pyography.__version__` get it? Why not just
   write `__version__ = "0.1.0"` in `__init__.py`?

   - Written in **one place only**: `pyproject.toml`.
   - Installing the package stores it in the package's **metadata**. `__init__.py` reads it with
     `importlib.metadata.version("pyography")`.
   - Typing it in `__init__.py` too would create two copies that can **disagree** after an update.
   - Principle: **single source of truth**. The first test checks that `__version__` matches the metadata.

4. What's the difference between `dependencies` and the `dev` dependency group? What would go wrong if
   `pytest` were listed under `dependencies`?

   - `dependencies`: what pyography needs to **run** (NumPy, pandas, PyProj, Shapely, GeoPandas). Every user
     gets them with `pip install pyography`.
   - `dev` group: tools needed only to **develop** it (pytest, ruff). `uv sync` installs them for us; users never
     get them.
   - **If pytest were in `dependencies`:** every user would be forced to download a test tool they don't need
     (a bigger install), and it could clash with the pytest version in their own project.

5. Someone on Python 3.10 runs `pip install pyography`. What happens, and which line causes it?

   - **The line:** `requires-python = ">=3.11"` in `pyproject.toml`.
   - pip checks it **before** installing and refuses with an error (no compatible version found). If an older
     pyography release supported 3.10, pip would pick that one instead.
   - Better to get a clear error at install time than a confusing crash later.

6. **Explain this line in your own words**, as you would to an interviewer. What does each of the three
   options do, and why would a project want them?

   ```toml
   addopts = ["-ra", "--strict-markers", "--strict-config"]
   ```

   - `addopts` = options added **automatically** to every `pytest` run.
   - `-ra`: at the end, print a short summary of every test that didn't pass (failed, skipped, and so on).
   - `--strict-markers`: a misspelled test marker (like `@pytest.mark.slwo`) becomes an **error** instead of
     being silently ignored.
   - `--strict-config`: a typo in pytest's settings becomes an **error** instead of being ignored.
   - **Why:** fail loudly on typos, so mistakes are caught early rather than hidden.

**Status:** Step 1 complete (2026-12-03). Hands-on tasks A, B and C done; first own commit `dcf280e`.

## 2026-12-03 · Step 2: Contracts

**What was built:** signatures, type hints and Google-style docstrings for all six public functions plus the
`TrajectoryStats` dataclass, in four topic files (`validate.py`, `distance.py`, `crs.py`, `trajectory.py`) and
a private `_types.py`. Every body raises `NotImplementedError`, naming the step that builds it.
`__init__.py` re-exports the public API and lists it in `__all__`.

**Decisions made during this step:** D-21 (`to_crs(geoms, dst, src=None)`), D-22 (`validate_coords` returns
the cleaned arrays), D-23 (exact edge-case rules), D-24 (`NotImplementedError` placeholders). The prediction
was skipped at the user's request.

**Study:** [`WALKTHROUGH.md` → Step 2](WALKTHROUGH.md#step-2--contracts)

### Hands-on: Step 2

**A. Write tests.** Create `tests/test_api.py` and turn each sentence into one test function:

1. Every name in `pyography.__all__` exists on the package. Every one except `__version__` is callable.
2. Every public name except `__version__` has a docstring (its `__doc__` isn't empty).
3. `TrajectoryStats` is read-only: changing a field on an instance raises `dataclasses.FrozenInstanceError`.
4. `TrajectoryStats(...).to_dict()` returns a dict whose keys are exactly the five field names.

**B. Run them:** `uv run python -m pytest` (expect `6 passed`), then `uv run ruff check .`. Commit with
`git add tests/test_api.py`, then `git commit -m "test: check the public API contracts"`, then `git push`.

**C. Find the bug.** Claude plants one after your tests pass.

> **Bug (Task C):** pytest failed `test_trajectory_stats_is_read_only` with `DID NOT RAISE FrozenInstanceError`, meaning `TrajectoryStats` could be changed. The test was right; the code was wrong. I opened `src/pyography/trajectory.py`, where the class is defined, and found line 8 said `@dataclass` instead of `@dataclass(frozen=True)`. Restoring `frozen=True` made it read-only again → `6 passed`.
>
> **Also caught:** `git diff` showed I had accidentally turned the comment `# type: ignore[misc]` into code. Tests still passed, but ruff flagged it (E-008). Fixed with `git restore tests/test_api.py`. Lesson: check `git diff` before committing.

### Quiz: Step 2

Key-point answers, written by Claude for reference (from step 2 on, quizzes are answered for the user; see D-25).

1. **Why write the contracts (signatures and docstrings) before any logic?**
   - It fixes the target first: inputs, output, units and errors are agreed before any code depends on them.
   - Tests can be written against the contract straight away, even before the logic exists.
   - Design problems surface while they're cheap to fix (step 2 changed `to_crs`'s argument order; D-21).
   - The docstrings become the documentation website in step 10.

2. **`validate_coords(None, 10)` vs `validate_coords(95, 10)`: which error, and why the difference?**
   - `None` → **`TypeError`**: the wrong *kind* of value (not a number at all).
   - `95` → **`ValueError`**: the right kind (a number) but an impossible *value* (latitude > 90).
   - This follows Python's own convention, so callers can catch exactly the failure they care about.

3. **Why `raise NotImplementedError` instead of `return 0`?**
   - `return 0` gives a silently **wrong answer** that could flow into results unnoticed.
   - Raising fails **immediately and loudly**, and the message says which step builds the function.

4. **Why does `__init__.py` import every public function, and what is `__all__` for?**
   - Users write `from pyography import geodesic_distance` and never need to know which file it lives in, so
     we can reorganize files without breaking their code.
   - `__all__` is the list of **public names**: what `from pyography import *` exports, and what we promise
     to keep stable. Private pieces (like `_types.py`) stay out.

5. **Explain this line:** `@dataclass(frozen=True)`
   - `@dataclass` is a decorator that writes the boring parts of the class from its fields (`__init__`,
     a readable `repr`, `==`).
   - `frozen=True` makes instances **read-only**: assigning a field raises `FrozenInstanceError`, so a
     computed result can't be changed by accident. (Our test catches it if this is removed, as in Task C.)

**Status:** Step 2 complete (2026-12-04).

## 2026-12-04 · Step 3: `validate_coords`

**What was built:** the first real logic. `validate_coords` converts numbers, lists, arrays and Series to
float64 arrays, matches their shapes (broadcasting), and rejects `None`, text, booleans, NaN, infinity and
out-of-range values, naming the first bad value and its index. There are 18 tests in `tests/test_validate.py`,
written by Claude.

**Found while building:** my own test assumed `[47.6, "x"]` stays mixed, but NumPy makes it all text. Logged
as TROUBLESHOOTING E-009.

**Study:** [`WALKTHROUGH.md` → Step 3](WALKTHROUGH.md#step-3--validate_coords)

### Hands-on: Step 3

**A. Add 3 tests** at the bottom of `tests/test_validate.py`, one per sentence:

1. A latitude of `90.0001` raises `ValueError`.
2. A longitude of `180.5` raises `ValueError`.
3. A single latitude with a list of 3 longitudes returns two arrays, both of shape `(3,)`.

**B. Run** `uv run python -m pytest` (expect `27 passed`) and `uv run ruff check .`, then commit and push
`tests/test_validate.py`.

**C. Find the bug** Claude plants after that.

> *Notes (2026-12-17):* At the user's request, Claude did A–C in the chat with the output shown. 27 tests
> pass. Planted bug: `arr > high` became `arr >= high` in `_check_range`, so 90 and 180 were rejected.
> `test_boundary_and_integer_values_are_accepted[90.0-180.0]` caught it with a self-contradicting message
> ("lat is 90, outside the valid range -90 to 90"). None of the 3 new tests caught it: they test values
> *past* the edge, and the bug sat *on* the edge, so both kinds of test are needed. Fixed by reverting to `>`.

### Quiz: Step 3 (reference)

1. **Why is NaN checked before the range check?**
   - Every comparison with NaN is `False` (`nan > 90` and `nan < -90` are both False), so NaN would slip
     through the range check unnoticed.
2. **Why does `_is_real_number` reject `bool` explicitly?**
   - In Python, `True` counts as the number 1 (`bool` is a subclass of `int`), so `numbers.Real` accepts it.
     A boolean latitude is almost certainly a bug, so it's rejected first.
3. **What is broadcasting, and where is it used here?**
   - NumPy stretching a single value to match an array's shape. It lets `validate_coords(many_lats, one_lon)`
     work; arrays of incompatible lengths (3 vs 2) raise `ValueError`.
4. **Why use a boolean mask and `np.argwhere` instead of a `for` loop?**
   - It's *vectorized*: NumPy checks all values in fast compiled code, which matters at a million points.
     `argwhere(mask)[0]` gives the position of the first bad value for the error message.
5. **Explain this line:** `raise ValueError("...") from err`
   - It raises our clearer error while keeping NumPy's original error attached as the *cause*, so the
     traceback shows both, and no debugging information is lost.

---

## 2026-12-17 · Step 4: `geodesic_distance` + `utm_crs_for`

**What was built:** `geodesic_distance` measures the true distance on the WGS84 ellipsoid with
`pyproj.Geod.inv` (lat/lon swapped to PyProj's lon/lat in one commented line), for single points or arrays.
`utm_crs_for` returns the UTM EPSG code, including the Norway and Svalbard exceptions, and rejects latitudes
outside -80 to 84. Claude wrote 33 tests in `tests/test_distance.py` and `tests/test_crs.py`, including 100
rows of GeographicLib's official reference data (all within 1 mm). 60 tests pass.

**Decisions:** D-26 (zone formula instead of a database search), D-27 (GeographicLib reference subset).

**Found while building:** a test docstring was too long for ruff (E501, already TROUBLESHOOTING E-005).

**Study:** [`WALKTHROUGH.md` → Step 4](WALKTHROUGH.md#step-4--geodesic_distance--utm_crs_for)

### Hands-on: Step 4

**A. Add 3 tests**, one per sentence:

1. *(test_distance.py)* The distance from the equator (0, 0) to the North Pole (90, 0) is about 10,001,966 m
   (within 1 m).
2. *(test_distance.py)* Passing a list of 2 start points and a list of 2 end points returns an array of 2
   distances.
3. *(test_crs.py)* Oslo (59.9, 10.75) is in zone 32 north, so it returns `32632`.

**B. Run** `uv run python -m pytest` (expect `63 passed`) and `uv run ruff check .`, then commit and push.

**C. Find the bug** Claude plants after that.

> *Notes (2026-12-17):* At the user's request, Claude did A–C in the chat with the output shown. 63 tests
> pass. Planted bug: `_WGS84.inv(lat1, lon1, lat2, lon2)`, lat first instead of PyProj's lon first. 9 tests
> failed. Seattle → Portland became `nan` (a longitude of -122 read as a latitude is impossible), but
> 1° along the equator gave 110,574 m instead of 111,319 m, a **silent wrong answer** (it measured 1° of
> latitude instead). Lesson: swapped coordinates don't always crash, which is why the reference-data test
> and the known-value tests exist. Fixed by restoring the lon-first order.

### Quiz: Step 4 (reference)

1. **Why use the WGS84 ellipsoid instead of the haversine formula?**
   - Haversine assumes a perfect sphere; the Earth is flattened (≈21 km). Errors reach ~0.5%. WGS84 is what
     GPS uses, so results match GPS and survey tools.
2. **What does `Geod.inv` return, and why do we ignore two of the values?**
   - Forward azimuth, back azimuth, distance. Only distance is needed here; the forward azimuth comes back in
     step 7 (`initial_bearing`).
3. **Why is the antimeridian a classic bug source?**
   - Subtracting longitudes across ±180° gives ~360° instead of a small gap. A proper geodesic solver handles
     the wrap-around; naive math goes the long way round the planet.
4. **Why does `utm_crs_for` reject arrays but `geodesic_distance` accepts them?**
   - It returns one EPSG integer; many points could fall in different zones, so one answer would be wrong for
     some. Distance has one answer per pair, so arrays map naturally to arrays.
5. **Explain this line:** `zone = min(math.floor((lon + 180) / 6) + 1, 60)`
   - Shift longitude to 0..360, count 6° strips, round down (edge points go east), add 1 since zones start at
     1, and cap at 60 because lon = 180 would otherwise give a nonexistent zone 61.

---

## 2026-12-17 · Step 5: `to_crs`

**What was built:** `to_crs(geoms, dst, src=None)` reprojects a GeoDataFrame, GeoSeries or single Shapely
geometry and returns the same type. GeoPandas objects use their own CRS (checked against `src` if both are
given); bare geometries require `src`. Axis order is forced to x = longitude (`always_xy=True`). Missing,
conflicting or invalid CRSs raise clear errors, and the input is never modified. Claude wrote 16 tests in
`tests/test_to_crs.py`, including the PLAN's check against PyProj called directly (within 1e-6 m). 79 tests pass.

**Found while building:** TROUBLESHOOTING E-010 (ruff `RUF003`/`RUF043`) and E-011 (a test expected 8 million
m² instead of 83 million: the test was wrong, not the code). Also added `TypeError` for unsupported input to
the docstring.

**Study:** [`WALKTHROUGH.md` → Step 5](WALKTHROUGH.md#step-5--to_crs)

### Hands-on: Step 5

**A. Add 3 tests** to `tests/test_to_crs.py`, one per sentence:

1. Reprojecting Seattle to Web Mercator (`"EPSG:3857"`) matches `pyproj_direct` to within 1e-6 m.
2. A `LineString` with 3 points still has 3 points after reprojecting to 32610.
3. Passing `None` as `geoms` raises `TypeError`.

**B. Run** `uv run python -m pytest` (expect `82 passed`) and `uv run ruff check .`, then commit and push.

**C. Find the bug** Claude plants after that.

> *Notes (2026-12-17):* At the user's request, Claude did A–C in the chat with the output shown. 82 tests
> pass. Planted bug: `always_xy=False` in `_reproject_geometry`. 6 tests failed, and Seattle became
> `POINT (Infinity Infinity)`: PyProj read x = -122 as a latitude. The GeoDataFrame tests still passed,
> because GeoPandas sets the axis order itself, which shows why Shapely and GeoPandas inputs each need
> their own tests. Fixed by restoring `always_xy=True`. Also: `ruff format` flagged a code example in
> WALKTHROUGH.md (already TROUBLESHOOTING E-006); fixed with `uv run ruff format docs/WALKTHROUGH.md`.

### Quiz: Step 5 (reference)

1. **What is a CRS, and why does mixing two of them cause errors?**
   - It defines what coordinate numbers mean (degrees on an ellipsoid, meters in a projection). Treating
     numbers from one CRS as another puts data in the wrong place, often silently.
2. **What does `always_xy=True` protect against?**
   - EPSG:4326 officially lists latitude first, but geometries store x = longitude first. Without the flag,
     PyProj swaps the meaning and the results are wrong or infinite.
3. **Why does `to_crs` refuse to guess a missing CRS?**
   - A wrong guess gives believable but wrong coordinates with no error. Failing loudly makes the user state
     the CRS once, correctly.
4. **Why does a Shapely geometry need `src` but a GeoDataFrame doesn't?**
   - GeoPandas objects carry a `.crs`; a Shapely geometry is just numbers with no CRS attached.
5. **Explain this line:** `geoms = geoms.set_crs(src)`
   - It labels data that has no CRS with the one the caller gave. `set_crs` doesn't change coordinates and
     returns a copy, so the caller's object stays untouched; reassigning `geoms` only changes the local name.

---

## 2026-12-17 · Step 6: `trajectory_stats`

**What was built:** `trajectory_stats` checks the DataFrame (type, emptiness, columns, coordinates, datetime
type, missing times), then applies the D-06 cleaning rules in order: sort by time, drop exact duplicates
with a warning, and raise when two rows share a time but not a place. It sums `geodesic_distance` over
consecutive segments in one vectorized call. Claude wrote 21 tests in `tests/test_trajectory.py`; all 103
pass. Coordinates are validated *before* sorting, so an error names the row's original position. `TypeError`
for a non-DataFrame was added to the docstring.

**Study:** [`WALKTHROUGH.md` → Step 6](WALKTHROUGH.md#step-6--trajectory_stats)

### Hands-on: Step 6

**A. Add 3 tests** to `tests/test_trajectory.py`, one per sentence:

1. A track whose points are all at the same place gives a total distance of 0 and a max speed of 0.
2. Three identical copies of one row warn "Dropped 2" and leave `n_points == 1`.
3. A time column of plain numbers (`[0, 60, 120]`) raises `TypeError`.

**B. Run** `uv run python -m pytest` (expect `106 passed`) and `uv run ruff check .`, then commit and push.

**C. Find the bug** Claude plants after that.

> *Notes (2026-12-17):* At the user's request, Claude did A–C in the chat with the output shown. 106 tests
> pass. Planted bug: Rule 1 (sort by time) deleted from `_clean`. Only **1** test failed
> (`test_unsorted_rows_give_the_same_result`); every other test uses already-sorted data. On a shuffled
> track the result was nonsense: 445 m instead of 333 m, a duration of **-60 s** and a mean speed of
> **-7.4 m/s**. Lesson: one well-aimed test can be the only guard on a rule, and impossible outputs
> (negative time) are a sign a cleaning step is missing. Fixed by restoring the sort. (reference)

1. **Why is mean speed total distance ÷ total time, not the average of segment speeds?**
   - Segments last different amounts of time; a simple average over-weights short, fast segments. Total ÷
     total is the true average over the whole trip.
2. **Why drop exact duplicates with a warning, but raise on same time / different place?**
   - A duplicate is harmless repetition, so dropping it keeps the answer correct (the warning keeps it
     visible). A clash means infinite speed; no fix is safe, so the user must decide.
3. **Why does a single point give `nan` speeds instead of 0?**
   - Speed needs movement over time; with one point it's undefined. 0 would falsely claim "stood still".
4. **Why are coordinates validated before sorting?**
   - So an error message names the row's position in the user's original table, not in the sorted copy.
5. **Explain this line:** `segment_m = geodesic_distance(lat[:-1], lon[:-1], lat[1:], lon[1:])`
   - `[:-1]` = every point but the last (segment starts); `[1:]` = every point but the first (segment ends).
     Paired up, they give all n−1 consecutive legs in one vectorized call.

---

## 2026-12-17 · Step 7: `initial_bearing`

**What was built:** at the user's request, Claude wrote `initial_bearing` in the chat instead of the user
(D-28, changing Q21). It reuses `geodesic_distance`'s validation helper and `Geod.inv` call, keeps the
forward azimuth, maps it to 0–360 with `% 360` (guarding the 360.0 rounding case), and returns `nan` for
identical points. Claude wrote 14 tests in `tests/test_bearing.py`, including GeographicLib's reference
azimuths and 2,000 seeded random pairs. 120 tests pass. With this, all six functions are built.

**Found while building:** 16 nearly antipodal reference rows disagreed by up to 0.00004° (TROUBLESHOOTING
E-012), because the bearing is ill-conditioned there. The test now checks the physical meaning instead:
following our bearing reaches the reference end point within 1 mm (it's within 6 nm). Also E-005 again
(line too long, fixed by `ruff format`).

**Study:** [`WALKTHROUGH.md` → Step 7](WALKTHROUGH.md#step-7--initial_bearing)

### Hands-on: Step 7

**A. Add 3 tests** to `tests/test_bearing.py`, one per sentence:

1. From Seattle (47.6, -122.3) to a point due north (48.6, -122.3), the bearing is 0.
2. The bearing from (0, 0) to (-1, -1) is between 180 and 270 (southwest).
3. Two start points and two end points give an array of 2 bearings.

**B. Run** `uv run python -m pytest` (expect `123 passed`) and `uv run ruff check .`, then commit and push.

**C. Find the bug** Claude plants after that.

> *Notes (2026-12-17):* At the user's request, Claude did A–C in the chat with the output shown. 123 tests
> pass. Planted bug: the `% 360` line removed, so PyProj's raw -180..180 azimuths leaked out (west = -90,
> Seattle → Portland = -173.4 instead of 186.6). 4 tests failed, including the user's southwest test.
> The reference-data tests did **not** fail: `angle_gap` treats -90 and 270 as the same angle, which is
> right for comparing directions but blind to the output *range*. Lesson: the range test
> (`test_result_is_always_from_0_up_to_360`) guards the contract separately. Fixed by restoring `% 360`. (reference)

1. **Why does `initial_bearing` return `nan` for identical points instead of 0?**
   - 0 means "north", a real direction. Identical points have no direction, and `nan` says so (D-07).
2. **Why "initial" bearing?**
   - On an ellipsoid the shortest path curves relative to compass directions, so the heading changes along
     the way. The function gives the direction at the start only.
3. **What does `% 360` do to PyProj's -180..180 azimuth, and what's the rounding trap?**
   - It maps negatives to the compass range (-90 → 270). A tiny negative like -1e-15 rounds to 360.0, which
     must become 0.
4. **Why did the reference test fail for nearly antipodal points, and how was it fixed?**
   - Near the antipode many directions reach the same place, so the bearing is extremely sensitive to input
     rounding. The fix tests the meaning: travelling our bearing for the reference distance arrives at the
     reference point within 1 mm.
5. **Explain this line:** `bearing = np.where(np.asarray(distance_m) == 0, np.nan, bearing)`
   - Element by element: where the distance is 0 (identical points) put `nan`, elsewhere keep the bearing.
     Vectorized, so it works for one value or millions.

---

## 2026-12-17 · Step 8: CI on GitHub Actions

**What was built:** `.github/workflows/ci.yml` runs on every push, pull request, or manual click. A `lint` job
runs `ruff check` and `ruff format --check`; a `test` job runs pytest on Python 3.11, 3.12, 3.13 and 3.14 in
parallel (a matrix), installing exact versions with `uv sync --locked`. Read-only permissions, concurrency
cancelling and caching are set. Checked first with `actionlint` and by running the tests locally on 3.11
and 3.14. A CI badge was added to the README.

**Found while building:** the first CI run **failed**: all 4 test jobs hit `FileNotFoundError` for
`tests/data/geodtest_subset.csv`. `.gitignore`'s `data/` rule had hidden it since step 4, so it existed only
locally (TROUBLESHOOTING E-013). Fixed with a `!tests/data/` exception, checked on a fresh clone, and the
second run was all green (5 jobs, ~10 s each). Also N-004 (a harmless uv version warning).

**Study:** [`WALKTHROUGH.md` → Step 8](WALKTHROUGH.md#step-8--ci-on-github-actions)

### Hands-on: Step 8

**A. See CI work:** open the repo's **Actions** tab on GitHub, open the latest "CI" run, and find the 5 green
jobs. Then click **Run workflow** (choose branch `main-qzsxwy`) to start one by hand.

**B. Find the bug** Claude plants: a commit that turns CI red. Read the failing job's log to find it.

> *Notes (2026-12-17):* The user opened the Actions page and read the run history (#1 red, #2–#3 green).
> "Run workflow" isn't shown yet: GitHub only offers it for workflows on the default branch (`main`).
> Planted bug (run #4, commit "refactor: use modern type alias syntax"): `type FloatOrArray = ...` in
> `_types.py`. The user asked for the answer. **Lint ❌ and Python 3.11 ❌, while 3.12–3.14 ✅.** The `type`
> statement only exists from Python 3.12, but `pyproject.toml` promises 3.11+. The 3.11 log:
> `SyntaxError: invalid syntax` at `_types.py` line 15; ruff: `Cannot use type alias statement on Python 3.11
> (syntax was added in Python 3.12)`, because `target-version = "py311"`. Lesson: testing only on your own
> Python (3.13) would have shipped a package that crashes on import for 3.11 users; the matrix caught it.
> Fixed by restoring `FloatOrArray: TypeAlias = ...`.

### Quiz: Step 8 (reference)

1. **What is CI, and why run it on every push?**
   - Continuous integration: automatic lint and tests on a clean machine for every change, so breakage is
     caught within minutes and never reaches users or the main branch unnoticed.
2. **What does the matrix give us?**
   - One job definition run on each supported Python version in parallel, proving the `requires-python`
     claim (3.11+) instead of assuming it.
3. **Why did CI fail when local tests passed?**
   - CI starts from a fresh clone. The reference CSV was ignored by `.gitignore`, so it existed only locally.
4. **Why `uv sync --locked` instead of `uv sync`?**
   - It installs exactly what `uv.lock` records and fails if the lock is stale, so CI tests the same versions
     as local development.
5. **Explain this line:** `permissions: contents: read`
   - The workflow's token can only read the repo. CI doesn't need to write, so least privilege limits damage
     if a step or a third-party action misbehaves.

---

## 2026-12-17 · Step 9: Seattle example notebook

**What was built:** `scripts/download_sample.py` fetches the city's 94 neighborhoods (1.7 MB, kept out of git);
`examples/seattle_demo.ipynb` uses all six functions: UTM 10N pick, areas via `to_crs` (216.4 km² vs the
city's official 216.6 km², at most 0.07% apart per neighborhood), centroids through `validate_coords`,
distances and bearings from Broadway (Broadway → Pike-Market: 2,335 m, heading SW), a shuffled and
duplicated walk along Pine St through `trajectory_stats` (1.7 km, 20 min, 5.0 km/h, identical to the clean
track), and a map in UTM meters. Run headless with nbconvert; committed with outputs; the map is also in the
README. A `notebook` dependency group holds Jupyter, matplotlib and nbconvert.

**Found while building:** the data host was blocked in the cloud session (TROUBLESHOOTING E-014; fixed with a
"pyography" environment the user approved). In the first run, Claude's own note wrongly said the total
included water (it matches Seattle's ~217 km² land area), the timestamps showed nanoseconds, and the walk
line covered the Pike-Market label; all fixed. Ruff flagged 7 long lines and unsorted imports in the
notebook (E-005 again; fixed by `ruff format` plus one rewrite).

**Study:** [`WALKTHROUGH.md` → Step 9](WALKTHROUGH.md#step-9--seattle-example-notebook)

### Hands-on: Step 9

**A. Run it yourself** on your computer: `uv sync --group notebook`, then
`uv run python scripts/download_sample.py`, then open `examples/seattle_demo.ipynb` in VS Code and **Run All**.

**B. Find the bug** Claude plants in the notebook.

> *Notes (2026-12-17):* **A:** the user cloned the repo on a Mac and installed uv and the `code` command.
> `pytest` failed with `ModuleNotFoundError: No module named 'pyography'`: the project was in iCloud-synced
> Documents, the `pyography.pth` link file carried the macOS `hidden` flag, and Python 3.13 skips hidden
> `.pth` files (TROUBLESHOOTING E-015, a real finding). The user chose to skip the local run for now; the
> notebook already runs cleanly in the cloud with `nbconvert --execute`, and CI covers the code.
> **B (in chat):** planted `validate_coords(centroids.x, centroids.y)`, lat/lon swapped, in a scratch copy.
> The notebook stopped immediately with `ValueError: lat at index 0 is -122.385, outside the valid range -90
> to 90`. Lesson: x = longitude, y = latitude; and because every function validates first, the swap fails
> **loudly at the first cell that uses it** instead of producing a map of the wrong place.

### Quiz: Step 9 (reference)

1. **Why commit the download script but not the data?**
   - The data is public and reproducible with one command; committing it bloats the repo and can go stale.
     Only tiny files the tests need are committed (`tests/data/`).
2. **How does the notebook prove the areas are right without trusting pyography?**
   - It compares them with the city's own areas, measured in a different projection (State Plane, ft²).
     Agreement within 0.07% is independent evidence.
3. **Why compute centroids in UTM and not in EPSG:4326?**
   - Degrees of longitude and latitude have different lengths, so a centroid in degrees is distorted. In
     meters it's correct; then it's converted back to lat/lon.
4. **Why run the notebook with `nbconvert --execute` instead of clicking through it?**
   - It runs every cell in order in a fresh kernel, proving the notebook works from a clean start.
5. **Explain this line:** `hoods["city_area_km2"] = hoods["Shape__Area"] * SQ_FT_TO_M2 / 1e6`
   - Converts the city's areas from square feet to square meters (× 0.3048²) and then to km² (÷ 1,000,000),
     for the whole column at once.

---

## 2026-12-17 · Step 10: Docs website

**What was built:** `mkdocs.yml` plus five pages (home, user guide, Seattle example, API reference, and the
existing project notes). The API reference is generated from docstrings with mkdocstrings. GitHub-style
anchors and `validation: anchors: warn` make `mkdocs build --strict` fail on any broken link.
`.github/workflows/docs.yml` builds on every push and publishes to GitHub Pages from `main` only (D-30).
README: docs badge, site link, and a `mkdocs serve` line. Checked with screenshots of the built site.

**Found while building:** (1) all six `Returns:` sections rendered as two rows because continuation lines
weren't indented, a real docstring bug only the site revealed; fixed in 4 files. (2) The home page's code
example was cut off on the right; comments shortened. (3) Links to headings didn't resolve because mkdocs
and GitHub make anchors differently; switched to GitHub-style slugs. (4) Material for MkDocs announced its end
of life (May 2027); kept as planned and recorded as D-29. (5) `ruff format` reformatted the docs' code
examples (E-006 again).

**Study:** [`WALKTHROUGH.md` → Step 10](WALKTHROUGH.md#step-10--docs-website)

### Hands-on: Step 10

**A. Publish:** merge `main-qzsxwy` into `main` (a pull request), turn on GitHub Pages (Settings → Pages →
Source: **GitHub Actions**), and open <https://faltunuw.github.io/pyography/>.

**B. Find the bug** Claude plants in the docs.

> *Notes (2026-12-18):* **A:** Claude opened PR #1 (`main-qzsxwy` → `main`, 18 commits, all checks green).
> Claude's access couldn't change the Pages setting, so the user set Settings → Pages → Source: GitHub
> Actions and merged the PR. On `main`, CI and Docs both passed and **Publish to GitHub Pages** succeeded:
> the site is live at <https://faltunuw.github.io/pyography/>. The working branch was restarted from the new
> `main`.
> **B (in chat):** planted a one-letter typo in a home-page link: `api.md#pyography.geodesic_distnace`. On a
> normal site that's a dead link nobody notices. `mkdocs build --strict` stopped with
> `contains a link 'api.md#pyography.geodesic_distnace', but the doc 'api.md' does not contain an anchor`
> and `Aborted with 1 warnings in strict mode!`, so the Docs workflow would have refused to publish.
> Lesson: `--strict` plus `validation: anchors: warn` (D-30) turns docs mistakes into build failures,
> the same way tests do for code. Fixed by restoring the link.

### Quiz: Step 10 (reference)

1. **Why generate the API reference from docstrings instead of writing it by hand?**
   - One source of truth: the docs change when the code's docstrings change, so they can't drift out of date.
2. **What did building the site reveal that tests and ruff couldn't?**
   - Unindented continuation lines in `Returns:` sections, which a docstring parser reads as extra return
     values. Valid Python, wrong documentation.
3. **What does `--strict` add, and why use it in CI?**
   - It fails the build on any warning, including broken links and anchors, so a broken site is never
     published.
4. **Why build on every branch but deploy only from `main`?**
   - Every change is checked early, but the public site only reflects merged, reviewed work.
5. **Explain this line:** `id-token: write`
   - It lets the deploy job request a short-lived OIDC token proving it's this repo's workflow, so GitHub Pages
     accepts the upload without any stored password.

---

## 2026-12-18 · Step 11: Release v0.1.0 to PyPI

**What was built:** `.github/workflows/release.yml` (D-31): on a published GitHub Release it checks the tag
against `pyproject.toml`, builds, runs `twine check --strict`, tests the built wheel on a clean Python 3.11,
publishes to TestPyPI, then PyPI (trusted publishing), and attaches the files to the release. README links
were made absolute so they work on PyPI; the docs site was added to `[project.urls]`. Checked locally: the name
`pyography` is free on both indexes; `uv build` gives a 14 KB wheel and a 12 KB sdist containing only the
library, `py.typed` and the license; `twine check --strict` passes; the wheel installed in an empty Python 3.11
environment passes all 123 tests; `actionlint` is clean.

**Study:** [`WALKTHROUGH.md` → Step 11](WALKTHROUGH.md#step-11--release-v010-to-pypi)

### Hands-on: Step 11

**A. One-time setup on PyPI (the user's accounts):** create accounts on pypi.org and test.pypi.org, turn on
two-factor authentication, and add a **pending trusted publisher** on each (owner `faltunUW`, repo
`pyography`, workflow `release.yml`, environment `pypi` / `testpypi`).

**B. Release:** merge this step into `main`, then GitHub → Releases → Draft a new release → tag `v0.1.0` on
`main` → Publish. Watch the Release workflow, then `pip install pyography`.

**C. Find the bug** Claude plants.

> *Notes (2026-12-18):* **A:** the user created accounts on pypi.org and test.pypi.org with 2FA and added a
> pending trusted publisher on each (`release.yml`, environments `pypi` / `testpypi`). Nothing was needed on
> GitHub: the environments are created on first use. **B:** Claude opened PR #2; the user merged it and
> published release **v0.1.0** from `main` (fixing a `##First` heading to `## First` first). The Release
> workflow passed all four jobs (build 12 s → TestPyPI 20 s → PyPI 19 s → attach 7 s). PyPI lists
> pyography 0.1.0 with both files and all four project links; installed from PyPI into an empty
> environment, it imports as 0.1.0 and returns Seattle → Portland = 233,951 m. README and docs now say
> `pip install pyography`, with PyPI badges.
> **C (in chat):** planted the classic release mistake: publishing release `v0.2.0` while `pyproject.toml`
> still says `0.1.0`. The exact script from `release.yml`'s first step, run with `TAG=v0.2.0`, printed
> `::error::Tag v0.2.0 does not match version v0.1.0 in pyproject.toml` and exited 1, so nothing would be
> built or uploaded. With `TAG=v0.1.0` it passed. Without this check, the workflow would build 0.1.0 again
> and PyPI would reject it ("File already exists"), but only after TestPyPI, leaving a GitHub release whose
> tag doesn't match its package. Lesson: check cheap things first, and fail before anything is public.

### Quiz: Step 11 (reference)

1. **What's the difference between a wheel and an sdist?**
   - A wheel is a ready-to-install archive (no build step); an sdist is the source plus build config. `pip`
     prefers wheels. `py3-none-any` means pure Python, so one wheel fits every platform.
2. **Why test the built wheel and not just the source?**
   - The package could be missing a file that exists in `src/`. Installing the wheel into an empty
     environment tests exactly what users will get.
3. **What is trusted publishing, and why is it safer than an API token?**
   - PyPI trusts a specific repo + workflow + environment; GitHub issues a short-lived signed token per run.
     No long-lived secret exists, so there's nothing to leak or rotate.
4. **Why publish to TestPyPI first?**
   - PyPI never allows a version number to be reused. TestPyPI is a dress rehearsal that catches problems
     before they burn a real version.
5. **Explain this line:** `if [ "$TAG" != "v$VERSION" ]; then ... exit 1; fi`
   - It stops the release if the GitHub tag and the version in `pyproject.toml` disagree, so the package's
     version always matches its tag.

---

## 2026-12-18 · Step 12: Wrap-up and interview notes

**What was built:** `docs/SKILLS.md` (public, also on the docs site): every tool, technique and term used,
what it means, how it was used here, how it helped, and the skills it demonstrates, each with evidence.
`private/interview_prep.md` and `.html` (git-ignored, the user's copy only, D-32): how to talk about the
AI-assisted build honestly, a 30-second pitch, résumé bullets, 9 STAR stories with skills, terms and
follow-ups, 20 technical and 6 behavioral questions with answers, and the key numbers. Facts were checked
against the repo before writing; one wrong figure ("84 rows" → 62) was caught and fixed. PLAN §6's
definition of done is fully ticked, with evidence.

**Project complete:** six functions, 123 tests, CI on Python 3.11–3.14, a Seattle notebook, a live docs site
and v0.1.0 on PyPI.

---

## Interview material

Kept privately in `private/interview_prep.html` (not on GitHub, D-32). The public summary of tools,
techniques and skills is [`SKILLS.md`](SKILLS.md).
