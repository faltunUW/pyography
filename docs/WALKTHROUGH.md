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
