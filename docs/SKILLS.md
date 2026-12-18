# Tools, techniques and skills

What this project used, what each thing means, how it helped here, and which skills it demonstrates. Every
row points to evidence in the repo: a decision (`D-…`), an error-log entry (`E-…`) or a build step.

---

## 1. Tools

### Geospatial libraries

| Tool | What it is | How it was used here | How it helped |
|---|---|---|---|
| **PyProj** | Python interface to PROJ, the standard library for coordinate systems | `Geod.inv` for distances and bearings; `Transformer` for reprojection; `CRS` for EPSG codes | Millimeter-accurate WGS84 math without writing any geodesy ourselves (D-01) |
| **Shapely 2** | Geometry objects (points, lines, polygons) and operations | Input and output of `to_crs`; `shapely.transform` to reproject any shape | One code path for points, lines and polygons with holes |
| **GeoPandas** | pandas DataFrames with a geometry column and a CRS | `to_crs` accepts GeoDataFrames; the Seattle notebook reads GeoJSON with it | Real GIS data (94 polygons) handled in a few lines |
| **NumPy** | Fast arrays and vectorized math | Every function accepts arrays; masks find bad values; broadcasting pairs one point with many | One call handles one point or a million (Step 3, Concepts 3–4) |
| **pandas** | Tables (DataFrames) and time series | GPS tracks in `trajectory_stats`: sorting, de-duplicating, time gaps | Messy-data rules written as clear table operations (D-06) |
| **GeographicLib test data** | Official reference geodesics published by the algorithm's author | 100 rows in `tests/data/` checked to 1 mm | Correctness proven against an outside source, not assumed (D-27) |

### Python tooling

| Tool | What it is | How it was used here | How it helped |
|---|---|---|---|
| **uv** | Fast Python package and project manager (Astral) | `uv sync`, `uv run`, `uv add --group`, `uv build`, `uv.lock` | Same exact versions locally and in CI; Python installed on demand (D-10, D-14) |
| **pytest** | Python's standard test framework | 123 tests: parametrize, fixtures, `raises`, `warns`, `approx` | Every rule and edge case is checked on every push |
| **ruff** | Linter and formatter (Rust, very fast) | `ruff check` + `ruff format`, also on notebooks and Markdown code blocks | Caught real problems before tests ran (E-005, E-008, E-010) |
| **Jupyter + nbconvert** | Notebooks, run headless from the command line | `examples/seattle_demo.ipynb`, executed top to bottom with `nbconvert --execute` | Proof the demo works from a clean start; GitHub shows its outputs |
| **matplotlib** | Plotting | The Seattle map in UTM meters | A visual result for the README and docs |
| **twine** | PyPI's package checker | `twine check --strict` on the built files | The PyPI page renders correctly before anything is uploaded |

### Documentation

| Tool | What it is | How it was used here | How it helped |
|---|---|---|---|
| **MkDocs + Material** | Static site generator and theme | `mkdocs.yml`, 5 sections, light and dark mode | A professional docs site from Markdown files |
| **mkdocstrings (griffe)** | Generates API pages by reading docstrings | `::: pyography.geodesic_distance` lines in `api.md` | Docs can't drift from the code; it also found a docstring bug (Step 10) |
| **pymdownx** | Markdown extensions | GitHub-style heading anchors, code highlighting, note boxes | The same links work on GitHub and on the site (D-30) |

### Automation and hosting

| Tool | What it is | How it was used here | How it helped |
|---|---|---|---|
| **Git** | Version control | Small commits with clear messages; branches; tags | A full, readable history of how the project was built |
| **GitHub** | Code hosting, pull requests, releases | PRs #1 and #2, release `v0.1.0` | Review-then-merge workflow; a public portfolio |
| **GitHub Actions** | CI/CD on cloud machines, defined in YAML | `ci.yml`, `docs.yml`, `release.yml` | Lint and tests on 4 Python versions per push; docs and releases automated |
| **actionlint** | Checker for GitHub workflow files | Run on every workflow before pushing | Workflow mistakes caught before they ran |
| **GitHub Pages** | Free static website hosting | Docs published from `main` | Live docs at faltunuw.github.io/pyography |
| **PyPI / TestPyPI** | The Python Package Index, and its practice copy | Trusted publishing from `release.yml` | `pip install pyography` works anywhere (D-31) |

---

## 2. Techniques

| Technique | What it means | Where it was used | Why it helped |
|---|---|---|---|
| **Contract-first design** | Write signatures, docstrings and error rules before any logic | Step 2: all six functions raised `NotImplementedError` with full docstrings | Decisions were made once, up front; tests were written against the contract (D-23, D-24) |
| **Parse, don't validate** | Validation returns cleaned, typed data instead of just `True/False` | `validate_coords` returns float64 arrays (D-22) | No function repeats input checks; bad data never gets past the door |
| **Fail loudly** | Raise a clear error instead of guessing or returning a wrong number | Missing CRS, time clashes, out-of-range values | Silent wrong answers (the worst bugs in GIS) become visible errors |
| **Reference-data testing** | Compare against values computed independently by an authority | GeographicLib geodesics (1 mm); PyProj directly (1 µm); the city's own areas (0.07%) | Proof of correctness that doesn't depend on our own code |
| **Testing what a number means** | Check the physical meaning when exact digits are ill-conditioned | Following a bearing for the reference distance lands within 6 nm (E-012) | A stronger test instead of a loosened one |
| **Seeded random testing** | Many random inputs with a fixed seed | 2,000 random bearing pairs stay in 0–360 | Finds cases nobody thought to write; failures are reproducible |
| **Planted-bug drills** | Deliberately break code and check the tests catch it | One per step (lat/lon swaps, missing sort, missing `% 360`, …) | Proved each test guards something real; showed where coverage was thin |
| **Vectorization and broadcasting** | Operate on whole arrays without Python loops | All functions; segment slicing `lat[:-1]`, `lat[1:]` | Fast at scale; one point paired with many |
| **Matrix CI** | Run the same jobs on several versions in parallel | Python 3.11, 3.12, 3.13, 3.14 | Caught a 3.12-only syntax that would crash 3.11 users (Step 8) |
| **Lockfile reproducibility** | Commit exact versions; install with `--locked` | `uv.lock`, `uv sync --locked` in CI | "Works on my machine" becomes "works on every machine" |
| **Least privilege** | Give automation only the permissions it needs | `contents: read` by default; `pages:`/`id-token:` only on deploy jobs | Limits the damage if a step or action misbehaves |
| **Trusted publishing (OIDC)** | Short-lived signed tokens instead of stored passwords | PyPI and GitHub Pages deploys | No long-lived secret exists to leak |
| **Dress-rehearsal releases** | Publish to a test index first | TestPyPI before PyPI | A broken release fails where it costs nothing |
| **Docs as code** | Docs built, checked and deployed like code | `mkdocs build --strict` in CI | A broken link fails the build instead of reaching readers |
| **Error log** | Every error recorded: symptom, cause, fix, prevention | `docs/TROUBLESHOOTING.md`, 15 errors + 4 notes | Repeat problems solved in seconds; a record of real debugging |
| **Decision records (ADRs)** | Every design choice written down with its reason | `docs/DECISIONS.md`, D-01 to D-32 | Anyone can see why, not just what |

---

## 3. Terminology

| Term | Meaning | In this project |
|---|---|---|
| **CRS** (coordinate reference system) | The rules that say what coordinate numbers mean: Earth model, units, axes | Every coordinate has one; `to_crs` converts between them |
| **EPSG code** | An ID number for a CRS in the EPSG registry | 4326 = WGS84 lat/lon; 32610 = UTM 10N; 3857 = Web Mercator |
| **WGS84** | The ellipsoid (flattened Earth model) GPS uses | All distances and bearings are computed on it |
| **Ellipsoid vs sphere** | The Earth is ~21 km wider at the equator than pole to pole | Haversine (sphere) can be off ~0.5%; WGS84 is accurate to mm |
| **Geodesic** | The shortest path between two points on the ellipsoid | `geodesic_distance` |
| **Geographic vs projected CRS** | Degrees on a curved surface vs meters on a flat map | Measure areas only in a projected CRS |
| **UTM** | 60 strips, 6° wide, each a flat map in meters | `utm_crs_for`; Seattle = zone 10N (EPSG:32610) |
| **Axis order** | Whether a CRS lists latitude or longitude first | EPSG:4326 is officially lat-first; geometries are x = lon. `always_xy=True` |
| **Antimeridian** | The ±180° line (date line) | 179.9° to −179.9° is 22 km, not 40,000 km |
| **Antipodal points** | Points on opposite sides of the Earth | Bearings there are ill-conditioned (E-012) |
| **Azimuth / bearing** | Direction clockwise from true north | `initial_bearing`, 0–360° |
| **Centroid** | The geometric center of a shape | Computed in UTM, then converted back to lat/lon |
| **Trajectory / GPS fix** | A time-ordered series of positions / one position | `trajectory_stats` |
| **Linter / formatter** | Tool that flags risky code / rewrites layout consistently | ruff |
| **Fixture** | A pytest function that builds fresh test data | `seattle_gdf`, `walk` |
| **CI / CD** | Continuous integration / delivery: automatic checks and releases | `ci.yml`; `docs.yml` and `release.yml` |
| **Workflow, job, step, matrix** | A GitHub Actions file; a machine's task; one command; one job run per value | All three workflows |
| **Pull request** | A reviewed proposal to merge a branch | PRs #1 and #2 |
| **Wheel / sdist** | Ready-to-install package / source archive | `pyography-0.1.0-py3-none-any.whl`, `.tar.gz` |
| **Editable install / `.pth` file** | Installing a package as a link to its source folder | Hidden `.pth` on macOS broke imports (E-015) |
| **OIDC** | A standard for short-lived signed identity tokens | Trusted publishing to PyPI and Pages |
| **Docstring (Google style)** | A function's built-in documentation, with Args/Returns/Raises | The source of the API reference |
| **Semantic version** | `MAJOR.MINOR.PATCH` | `0.1.0`; the tag must match it |

---

## 4. Skills demonstrated

| Skill | Evidence |
|---|---|
| **Geospatial fundamentals** | CRS choice and reprojection, ellipsoidal geodesics, UTM with its exceptions, axis order, antimeridian (Steps 3–7) |
| **Python library design** | Six-function public API, consistent conventions (D-02 to D-05), typed signatures, `py.typed`, frozen dataclass result |
| **Data quality and validation** | `validate_coords` used everywhere; explicit cleaning rules for messy GPS logs (D-06) |
| **Testing and verification** | 123 tests; reference data from GeographicLib, PyProj and the City of Seattle; planted-bug drills each step |
| **Numerical reasoning** | Mean speed as total ÷ total; recognizing an ill-conditioned problem and testing its meaning (E-012) |
| **Debugging** | 15 logged errors with root causes: CI-only failures, macOS file flags, regex escaping, unit slips |
| **Real-data analysis** | Seattle notebook: areas matching the city's survey to 0.07%, distances, bearings, a map in UTM meters |
| **CI/CD and DevOps** | Three GitHub Actions workflows; version matrix; caching; concurrency; least-privilege permissions |
| **Packaging and release engineering** | `uv build`, `twine check`, wheel tested in a clean environment, TestPyPI → PyPI, tag/version check |
| **Security practices** | Trusted publishing (no stored tokens), least privilege, noreply commit email, nothing secret in the repo |
| **Technical writing** | README, user guide, API reference, walkthrough, 32 decision records, error log |
| **Working with AI tools responsibly** | AI pair-programming disclosed (D-17); every result verified by tests and outside references; design decisions owned and recorded |
