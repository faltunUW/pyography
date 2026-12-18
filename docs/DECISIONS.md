# Decisions

A record of each design decision: what we chose, why, and what we rejected. Newest decisions go at the bottom.
Questions Q17–Q32 refer to the planning rounds in [`PLAN.md`](PLAN.md).

---

### D-01 · Wrap proven libraries; don't reimplement the math (2026-11-23)
- **Decision:** Every function delegates the real computation to PyProj, Shapely or GeoPandas.
- **Why:** Geodesy is full of subtle edge cases (antimeridian, poles, nearly antipodal points). PyProj wraps PROJ
  and GeographicLib, which are tested far more thoroughly than anything we could write in a week. Our value is a
  consistent API, clear errors and tests.
- **Rejected:** Haversine by hand. It assumes a spherical Earth and is off by up to ~0.5% compared with the
  WGS84 ellipsoid.

### D-02 · A bounded API of 6 public functions (2026-11-23)
- **Decision:** `validate_coords`, `to_crs`, `geodesic_distance`, `utm_crs_for`, `trajectory_stats`, plus
  `initial_bearing`, which the user writes.
- **Why:** A small, finished, tested library is a stronger portfolio piece than a large, half-done one. It fits
  the 10–15 hour budget.

### D-03 · Always `lat, lon`, as separate arguments (Q26, 2026-11-23)
- **Decision:** Every function takes `lat, lon` (or `lat1, lon1, lat2, lon2`) as separate scalar-or-array
  arguments. There are no point tuples. The package swaps to `lon, lat` in one place before calling PyProj.
- **Why:** The first draft mixed `validate_coords(lat, lon)` with `utm_crs_for(lon, lat)`, which invites the
  most common GIS bug of all. A tuple like `(47.6, -122.3)` doesn't say which order it's in. Separate arguments
  also vectorize with NumPy for free.
- **Rejected:** `(lon, lat)` order to match GeoJSON and Shapely. That's correct for x/y geometry, but GPS data
  and people say "lat, lon".

### D-04 · SI units everywhere (2026-11-23)
- **Decision:** Meters, seconds and m/s, with the unit written in field names (`total_distance_m`). Bearings are
  in degrees.
- **Why:** One unit system removes a whole class of conversion bugs. Unit suffixes make results
  self-documenting.

### D-05 · Accepted input types (2026-11-23)
- **Decision:** Floats, NumPy arrays and pandas objects. GeoDataFrames are accepted only by `to_crs`.

### D-06 · Messy GPS data in `trajectory_stats` (Q22, 2026-11-23)
- **Decision:** Sort by time. Drop exact duplicates (same time and place) with a warning. Raise on the same time
  at a different place. Raise on missing time or coordinates.
- **Why:** Same time at a different place means infinite speed, so the data is wrong and must not be averaged
  away. Silently dropping missing values hides data problems from the user.

### D-07 · `initial_bearing` returns 0–360°, and NaN for identical points (Q27–Q28, 2026-11-23)
- **Why:** 0–360° clockwise from north matches a compass. Identical points have no direction. NaN keeps a
  million-point array calculation running, where raising would stop it because of one stationary point.

### D-08 · `trajectory_stats` returns a frozen dataclass (Q29–Q30, 2026-11-23)
- **Decision:** `TrajectoryStats(total_distance_m, duration_s, mean_speed_mps, max_speed_mps, n_points)` plus
  `.to_dict()`. Input columns default to `lat`/`lon`/`time` and can be overridden.
- **Rejected:** A plain dict. A typo in a key fails silently or late, and there's no autocomplete.

### D-09 · Prove correctness against external references (2026-11-23)
- **Decision:** `geodesic_distance` is checked against GeographicLib's published test set (≤ 1 mm). `to_crs` is
  checked against direct PyProj calls (≤ 1e-6 m).
- **Why:** Tests that compare our code with our own expectations can share our misunderstanding. An external
  reference can't.

### D-10 · Tooling: uv, ruff, pytest, GitHub Actions (2026-11-23)
- **Why:** These are the current standard Python tools. `uv` replaces pip, venv and pip-tools in one fast tool.
  `ruff` replaces flake8, isort and pyupgrade.

### D-11 · `src/` layout with the `uv_build` backend (step 1, 2026-11-23)
- **Decision:** The code lives in `src/pyography/`, built by `uv_build`, which is uv's default backend.
- **Why:** With a `src/` layout, tests can't accidentally import the local folder instead of the installed
  package. That catches packaging mistakes (a missing file, wrong metadata) before users hit them.
- **Rejected:** `hatchling` or `setuptools`. Both are fine, but `uv_build` needs no extra configuration for a
  pure-Python package.

### D-12 · Support Python 3.11–3.14 (Q31, 2026-11-23)
- **Decision:** `requires-python = ">=3.11"`, and CI tests 3.11, 3.12, 3.13 and 3.14.
- **Why:** Python 3.10 reached end of life in October 2026, and new NumPy releases already require 3.11 or
  newer. 3.14 is the current release.
- **Changed from:** the original plan of 3.10–3.13.

### D-13 · GeoPandas is a required dependency (Q32, 2026-11-23)
- **Why:** It's simpler to install and to explain. Every later portfolio project uses GeoPandas anyway, and it
  installs from prebuilt wheels on Windows.
- **Rejected:** An optional `pyography[geo]` extra. It's lighter, but it adds an import-guard code path that
  needs its own tests.

### D-14 · Lower-bound dependencies, with an exact lockfile committed (step 1, 2026-11-23)
- **Decision:** `pyproject.toml` lists minimums only (`numpy>=1.26`). `uv.lock` pins the exact versions we test
  with, and it's committed.
- **Why:** A library is installed alongside other packages. Upper caps or exact pins would block users'
  environments. The lockfile gives us, and CI, a reproducible development environment.

### D-15 · Releases through TestPyPI, then PyPI with trusted publishing (2026-11-23)
- **Why:** A rehearsal on TestPyPI catches metadata mistakes. Trusted publishing (OIDC from GitHub Actions)
  means no long-lived API token exists that could leak.

### D-16 · A public repo from the first commit, with data never committed (2026-11-23)
- **Decision:** MIT license. Small commits as we go. `data/` is in `.gitignore`, and download scripts fetch the
  data instead.
- **Why:** Commit history shows how the work progressed. Data files bloat git history permanently.

### D-17 · Disclose AI pair-programming (Q20, 2026-11-23)
- **Decision:** The README says the project was developed with Claude Code, and `docs/` documents the
  reasoning.
- **Why:** Being honest up front, plus showing understanding through this file and `JOURNAL.md`, comes across
  better than being asked about it later.

### D-18 · Commit with the GitHub noreply email (step 1, 2026-11-23)
- **Decision:** This repo's git config uses `<id>+faltunUW@users.noreply.github.com`. The first commit was
  re-authored before the first push.
- **Why:** Commit metadata is public forever, and scrapers collect emails from it. GitHub still credits
  noreply commits to the profile.

### D-19 · A hands-on learning loop for every step (Q33, 2026-11-23)
- **Decision:** Besides studying and quizzes, each step now has the user predict the approach first, write
  some of the tests, run the commands themselves, find a planted bug, and explain one key line in their own
  words.
- **Why:** Reading good code builds understanding, but not the ability to write it. Writing tests and fixing
  a real failing test build that skill at low risk, and they fit the 10–15 hour budget.
- **Changed from:** the original loop, where Claude builds and the user studies and takes a quiz.

### D-20 · Keep an error log in `docs/TROUBLESHOOTING.md` (2026-12-03)
- **Decision:** Every error, whether the user's or Claude's, is logged with its exact symptom, the layer that
  raised it, the cause, the fix and how to prevent it. A quick debugging checklist sits at the top.
- **Why:** The same mistakes come back (wrong folder, typos, a confusing traceback). A searchable log turns
  each one into a reusable fix. It also gives concrete debugging stories for interviews.

### D-21 · `to_crs(geoms, dst, src=None)` takes geometries, not raw coordinates (step 2, 2026-12-03)
- **Decision:** It accepts a GeoDataFrame, a GeoSeries or a single Shapely geometry, and returns the same type.
  `src` comes last and is optional, because GeoPandas objects already carry their CRS. A plain geometry has
  none, so it needs `src`, and a missing source CRS raises `ValueError`. Geometry coordinates are always
  x = longitude, y = latitude.
- **Why:** The plan said "coordinates or a GeoDataFrame" but never said what shape the coordinates take.
  Passing x/y arrays would clash with the lat/lon rule (D-03), because projected coordinates are
  easting/northing, not lat/lon. Shapely geometries make the x/y meaning explicit.
- **Changed from:** the planned order `to_crs(geoms, src, dst)`.
- **Made by:** Claude, while the user chose to skip the step 2 prediction. Open to change.

### D-22 · `validate_coords` returns the cleaned arrays (step 2, 2026-12-03)
- **Decision:** It returns `(lat, lon)` as float64 NumPy arrays of the same shape, instead of returning nothing.
- **Why:** "Parse, don't validate": the other functions call it once and receive input that is guaranteed
  clean and in the right type, so none of them repeat the conversion. (Returning a tuple is fine; D-03 is
  about inputs.)

### D-23 · Exact edge-case rules written into the contracts (step 2, 2026-12-03)
- `utm_crs_for` returns an **EPSG integer** (Seattle → `32610`) and raises outside latitudes −80 to 84,
  where UTM isn't defined (the poles use a different system, UPS).
- `trajectory_stats`: mean speed = total distance ÷ total duration, not the average of segment speeds. A
  single point gives 0 m, 0 s and `nan` speeds. An empty DataFrame or a missing column raises `ValueError`;
  a non-datetime time column raises `TypeError`.
- Errors follow Python's convention: `TypeError` for the wrong kind of value (`None`, text), and `ValueError`
  for the right kind but a bad value (NaN, out of range).

### D-24 · Unbuilt functions raise `NotImplementedError` (step 2, 2026-12-03)
- **Why:** A placeholder that returns `0` would give wrong answers silently. An empty body returns `None`,
  which also fails silently. Raising makes any early use fail loudly, with a message saying which step
  builds it.

### D-25 · Quizzes become reference notes; the user isn't asked them (2026-12-04)
- **Decision:** From step 2 on, Claude writes each step's quiz questions *with key-point answers* into
  `JOURNAL.md`. The user reads them when needed, for review or interview prep, and isn't asked to answer.
- **Why:** The user asked to move faster. The hands-on parts (writing tests, running them, finding the planted
  bug) build the practical skill; the quiz now serves as a study sheet.
- **Changed from:** D-19, where the user answered the quiz and Claude gave feedback.

### D-26 · `utm_crs_for` computes the zone with the standard formula (step 4, 2026-12-17)
- **Decision:** The zone number comes from the 6-degree formula plus the two published exceptions (southwest
  Norway, Svalbard), written out in `_utm_zone`, instead of searching PyProj's CRS database.
- **Why:** The database search (`pyproj.database.query_utm_crs_info`) returns *every* zone whose area touches
  the point, so a point on a zone edge gets two answers, and it doesn't apply the Norway/Svalbard exceptions.
  The formula always gives exactly one answer, and each rule is readable and testable. A test still checks
  every returned code against PyProj, so a typo can't produce a code that doesn't exist.
- **Changed from:** the plan's "PyProj CRS database" approach (PLAN §4).
- **Points on a zone edge** go to the zone to the east (lon = -120 → zone 11), except lon = 180, which stays
  in zone 60.

### D-27 · Distances are checked against GeographicLib's own test data (step 4, 2026-12-17)
- **Decision:** `tests/data/geodtest_subset.csv` holds 100 rows (every 100th) of `GeodTest-short.dat`, the
  published reference set from GeographicLib's author. Every distance must match to within 1 mm.
- **Why:** Comparing against values computed independently by the field's reference implementation is
  stronger proof than hand-picked examples, and it's what PLAN §2 promised. 100 rows keeps the repo small
  and the test fast.

### D-28 · Claude wrote `initial_bearing` at the user's request (step 7, 2026-12-17)
- **Decision:** Claude wrote `initial_bearing` and its tests in the chat, with every step shown, instead of
  the user writing it with guidance.
- **Why:** The user asked to move faster and chose "write it in chat". The user is in charge (CLAUDE.md).
- **Changed from:** Q21 / D-01, which set this function aside as the user's own code.
- **Honesty note:** for interviews, all six functions should be described as built with AI pair-programming,
  with design decisions and reviews by the user, as the README already says.

### D-29 · Keep Material for MkDocs for now, despite its end-of-life notice (step 10, 2026-12-17)
- **Decision:** Build the site with `mkdocs-material` + `mkdocstrings`, as planned (PLAN §2).
- **Context:** at build time, Material printed: *"Material for MkDocs reaches end of life on May 5, 2027…
  Zensical is its maintained successor, built by the same team."* Critical fixes and security updates
  continue until then, and Zensical reads the existing `mkdocs.yml`.
- **Why keep it:** it works today, it's what the plan settled, and the site is small, so a later move to
  Zensical is a short, low-risk job. The banner is hidden in CI with `NO_MKDOCS_2_WARNING=1`.
- **Revisit:** before May 2027, or if a Material release stops working.

### D-30 · The docs site is built on every push but published only from `main` (step 10, 2026-12-17)
- **Decision:** `.github/workflows/docs.yml` runs `mkdocs build --strict` on every push and pull request,
  and deploys to GitHub Pages only when the push is to `main`.
- **Why:** a broken link or a docstring that won't render fails the build on any branch, but the public
  site only changes when work is merged. GitHub's `github-pages` environment also only accepts deploys
  from the default branch by default.
- **Anchors:** headings use GitHub-style anchors (`pymdownx.slugs`), so the same `#step-4--…` links work on
  GitHub and on the site, and `validation: anchors: warn` makes a broken one fail the strict build.

### D-31 · Releases start from a published GitHub Release, go to TestPyPI first, then PyPI (step 11, 2026-12-18)
- **Decision:** `.github/workflows/release.yml` runs when the user **publishes a GitHub Release** (tag
  `vX.Y.Z`). It checks the tag matches `pyproject.toml`, builds with `uv build`, runs `twine check --strict`,
  tests the built wheel in a clean Python 3.11 environment, publishes to **TestPyPI**, then to **PyPI**, and
  attaches the files to the release. Uploads use **trusted publishing** (OIDC), with separate GitHub
  environments `testpypi` and `pypi`.
- **Why:** a release is a deliberate human act, so a person clicks "Publish release"; everything after it is
  automatic and repeatable. TestPyPI is a dress rehearsal: if anything is wrong, it fails there, before the
  real index, where a version number can never be reused. Trusted publishing means no long-lived token
  exists to leak.
- **README:** links were made absolute, because PyPI shows the README without the repo's other files, so
  relative links and the map image would break there.

### D-32 · Interview prep stays private; tools and skills are public (step 12, 2026-12-18)
- **Decision:** the STAR stories and interview Q&A live in `private/interview_prep.md` (and a rendered
  `.html`), in a folder `.gitignore` keeps off GitHub. The tools, techniques, terminology and skills are
  public in `docs/SKILLS.md`, also on the docs site.
- **Why:** the user asked to see the interview material "just for me". The skills summary is useful to
  anyone reading the portfolio.
- **Changed from:** PLAN §5 / JOURNAL, which planned the interview material inside `JOURNAL.md`.
