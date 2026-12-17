# Troubleshooting

Every error we've hit in this project: what it looked like, what caused it, and how we fixed it.
**Before debugging anything, search this file** (`Ctrl+F`) for a few words of the error message.

---

## First, a quick checklist

Most errors are found faster by asking these questions, in order:

1. **Which folder am I in?** Read the terminal prompt. It must end in `01-pyography>`. If it doesn't, `uv`
   can't find the project (see [E-002](#e-002--failed-to-spawn-pytest--program-not-found)).
2. **Which layer is complaining?** The error's wording tells you who raised it:
   | Wording looks like | Layer | Usually means |
   |---|---|---|
   | `is not recognized as the name of a cmdlet`, `CommandNotFoundException` | **PowerShell** | Typo in a command, or the program isn't installed |
   | `error: Failed to spawn`, `No pyproject.toml found` | **uv** | Wrong folder, or the tool isn't in the environment |
   | `Traceback (most recent call last)`, `...Error:` | **Python** | A problem in the code being run |
   | `ERROR collecting`, `FAILED`, `assert` | **pytest** | A test couldn't load, or a check failed |
   | A rule code like `E501`, `I001`, `F401` | **ruff** | Style or lint rule broken; look the code up at [docs.astral.sh/ruff/rules](https://docs.astral.sh/ruff/rules/) |
   | `fatal:`, `rejected`, `LF will be replaced` | **git** | Version control |
   | `Application Control policy has blocked this file`, `os error 4551` | **Windows security** | Smart App Control blocked an unsigned `.exe` (see E-007) |
3. **Read Python tracebacks from the bottom up.** The last line is the exception. Then find the lowest frame
   in *our* files (`src\` or `tests\`), skipping standard-library paths like `...\Python313\Lib\...`.
4. **Did it work before?** If yes, ask what changed since then: `git diff` shows it.

---

## Index

| ID | Error text (search for this) | Layer | Step |
|---|---|---|---|
| [E-001](#e-001--uw-is-not-recognized) | `'uw' is not recognized` · `CommandNotFoundException` | PowerShell | 1 |
| [E-002](#e-002--failed-to-spawn-pytest--program-not-found) | `Failed to spawn: pytest` · `program not found` | uv | 1 |
| [E-003](#e-003--vs-code--run-button-fails-on-a-package-file) | `NativeCommandFailed` · `ApplicationFailedException` | VS Code | 1 |
| [E-004](#e-004--packagenotfounderror-during-test-collection) | `PackageNotFoundError` · `collected 0 items / 1 error` | Python / pytest | 1 |
| [E-005](#e-005--ruff-e501-line-too-long) | `E501 Line too long` | ruff | 1 |
| [E-006](#e-006--ruff-format-flags-a-markdown-file) | `ruff format --check` · `.md` · `would be reformatted` | ruff | 1 |
| [E-007](#e-007--an-application-control-policy-has-blocked-this-file) | `Application Control policy has blocked this file` · `os error 4551` | Windows security | 1 |
| [E-008](#e-008--a-comment-turned-into-code-f821-f842) | `F821 Undefined name` · `F842 ... annotated but never used` | ruff | 2 |
| [E-009](#e-009--numpy-turns-a-list-of-numbers-and-text-into-all-text) | `Regex pattern did not match` · `<U32` | NumPy / pytest | 3 |
| [E-010](#e-010--ruff-ruf003-ambiguous--and-ruf043-regex-metacharacters-in-match) | `RUF003 ambiguous` · `RUF043 metacharacters` | ruff | 5 |
| [E-011](#e-011--a-tests-expected-number-was-wrong-not-the-code) | `AssertionError` · wrong expected value | pytest | 5 |
| [E-012](#e-012--bearings-disagree-with-reference-data-for-nearly-antipodal-points) | `test_matches_geographiclib_reference_azimuths` · antipodal | geometry / pytest | 7 |
| [E-013](#e-013--tests-pass-locally-but-fail-in-ci-filenotfounderror-for-testsdata) | `FileNotFoundError` · `tests/data` · works locally, fails in CI | git / CI | 8 |
| [E-014](#e-014--connect-tunnel-failed-response-403-when-downloading-the-seattle-data) | `CONNECT tunnel failed, response 403` · `services.arcgis.com` | network (cloud session) | 9 |
| [E-015](#e-015--modulenotfounderror-no-module-named-pyography-on-a-mac-after-uv-sync-succeeded) | `ModuleNotFoundError: No module named 'pyography'` · Mac · `hidden` `.pth` | macOS / Python 3.13 | 9 |
| [N-001](#n-001--lf-will-be-replaced-by-crlf) | `LF will be replaced by CRLF` | git | 1 |
| [N-002](#n-002--resolved-19-packages--checked-17-packages) | `Resolved 19 packages` · `Checked 17 packages` | uv | 1 |
| [N-003](#n-003--first-test-run-takes-20-seconds) | slow first `pytest` run · `passed in 20` | Python / Windows | 2 |
| [N-004](#n-004--build_systemrequires--does-not-contain-the-current-uv-version) | `build_system.requires` · `does not contain the current uv version` | uv / CI | 8 |

**E-** entries are real errors. **N-** entries are messages that look alarming but aren't problems.

---

## Errors

### E-001 · `uw` is not recognized
- **Date / who:** 2026-11-24 · user · Step 1, Task A
- **Symptom:**
  ```
  uw : The term 'uw' is not recognized as the name of a cmdlet, function, script file, or operable program.
      + FullyQualifiedErrorId : CommandNotFoundException
  ```
- **Layer:** PowerShell. Python never ran.
- **Cause:** a typo, `uw` instead of `uv`. PowerShell looked for a program called `uw` and found none.
- **Fix:** retype the command correctly.
- **Prevent:** press `↑` to recall the last command and edit it instead of retyping. Press `Tab` to
  autocomplete program and file names.

### E-002 · `Failed to spawn: pytest` / `program not found`
- **Date / who:** 2026-11-24 · user · Step 1, Task B
- **Symptom:**
  ```
  PS C:\Users\Gamer Faruk\AppData\Local\Programs\Microsoft VS Code> uv run pytest
  error: Failed to spawn: `pytest`
    Caused by: program not found
  ```
- **Layer:** uv. Our code never ran.
- **Cause:** the VS Code terminal was open in **VS Code's install folder**, not the project. `uv run` looks for
  `pyproject.toml` in the current folder and the folders above it. It found none, so there was no project
  environment, and therefore no pytest.
- **Fix:** open the project folder in VS Code (**File → Open Folder… → `01-pyography`**) and open a new
  terminal. As a quick alternative, run
  `cd "C:\Users\Gamer Faruk\Desktop\Claude\Projects\01-pyography"`.
- **Prevent:** always check that the prompt ends in `01-pyography>` before running `uv` commands.

### E-003 · VS Code ▷ Run button fails on a package file
- **Date / who:** 2026-11-24 · user · Step 1, Task B
- **Symptom:** clicking ▷ in VS Code on `src/pyography/__init__.py` printed:
  ```
  & 'C:\Users\Gamer Faruk\.local\bin\python3.14.exe' 'c:/.../src/pyography/__init__.py'
      + CategoryInfo          : ResourceUnavailable: (:) [], ApplicationFailedException
      + FullyQualifiedErrorId : NativeCommandFailed
  ```
- **Layer:** VS Code / PowerShell.
- **Cause:** the Run button runs the open file as a standalone script, and it used a **different Python**
  (3.14 from `~\.local\bin`), not the project's `.venv`. Package files like `__init__.py` aren't meant to be
  run on their own. **Root cause, found 2026-12-03:** Windows Smart App Control blocked that Python launcher
  (`~\.local\bin\python3.14.exe`, an unsigned shim). The Code Integrity log shows the block at the same time.
  Same root cause as [E-007](#e-007--an-application-control-policy-has-blocked-this-file).
- **Fix:** don't use ▷ for this project. Run things through `uv run …` in a terminal opened in the project
  folder.
- **Prevent:** with the project folder open, press `Ctrl+Shift+P` → **Python: Select Interpreter** → pick the
  one in `.venv`. VS Code then uses the same Python as `uv run`.
- **Confirmed 2026-12-03:** with the `.venv` interpreter selected, ▷ starts correctly. VS Code activates the
  venv (`(pyography)` appears in the prompt) and runs `.venv\Scripts\python.exe`. Still prefer
  `uv run pytest` for checks: ▷ runs one file as a script, not the tests.

### E-004 · `PackageNotFoundError` during test collection
- **Date / who:** 2026-11-24 · user · Step 1, Task B1 (a bug planted on purpose)
- **Symptom:**
  ```
  collected 0 items / 1 error
  ImportError while importing test module '...\tests\test_package.py'.
  src\pyography\__init__.py:10: in <module>
      __version__ = version("pyograpy")
  ...
      raise PackageNotFoundError(name)
  ```
- **Layer:** Python's standard library (`importlib.metadata`) raised it; pytest reported it.
- **Cause:** `version("pyograpy")` asked for the metadata of a package named `pyograpy`, which isn't
  installed. The real name is `pyography`.
- **How to read it:** the bottom line gives the exception (`PackageNotFoundError`). The lowest frame in our
  code is `src\pyography\__init__.py:10`, so that's where the bug is. `collected 0 items` means the crash
  happened while pytest was *loading* the test file, before any test ran. The `StopIteration` above it is a
  chained exception from inside the library; the last exception is the meaningful one.
- **Same error, plain-Python version** (2026-12-03, running the file with ▷ instead of pytest): no pytest
  wrapper, just Python's own traceback, ending in
  `importlib.metadata.PackageNotFoundError: No package metadata was found for pyograpy`. It's read the same
  way: last line = exception, lowest frame in our files = `__init__.py`, line 10.
- **Fix:** correct the name to `version("pyography")`.

### E-005 · ruff `E501 Line too long`
- **Date / who:** 2026-11-23 · Claude · Step 1, scaffold
- **Symptom:** `E501 Line too long (102 > 100)` at `src\pyography\__init__.py:1:101`
- **Layer:** ruff.
- **Cause:** the docstring's first line was 102 characters long. We set the limit to 100 in `pyproject.toml`
  (`line-length = 100`).
- **Fix:** shorten or wrap the line. `ruff format` wraps code automatically, but it never rewrites the text
  inside strings or docstrings, so those you shorten by hand.
- **Seen again:** 2026-12-03, step 2 (a docstring summary in `trajectory.py`). Long one-line summaries are the
  usual cause.

### E-006 · `ruff format` flags a Markdown file
- **Date / who:** 2026-11-23 · Claude · Step 1, scaffold
- **Symptom:** `uv run ruff format --check .` reported `docs\WALKTHROUGH.md` *would be reformatted*.
- **Layer:** ruff.
- **Cause:** this version of ruff also formats **Python code blocks inside Markdown files**. A code example was
  missing the blank line that's expected after imports.
- **Fix:** add the blank line, or run `uv run ruff format .` to fix it automatically.
- **Prevent:** write code examples in docs the same way as real code. For *annotated* examples (with notes
  that aren't real code), tag the block ` ```text ` instead of ` ```python `, so ruff leaves it alone.
- **Seen again:** 2026-12-03, step 2 (`WALKTHROUGH.md`: an annotated example, plus a missing blank line after
  an import).

### E-007 · `An Application Control policy has blocked this file`
- **Date / who:** 2026-12-03 · user (reproduced by Claude) · Step 1, Task B1
- **Symptom:**
  ```
  uv run pytest
  error: Failed to spawn: `pytest`
    Caused by: An Application Control policy has blocked this file. (os error 4551)
  ```
- **Layer:** Windows security (**Smart App Control**). Python and uv are fine.
- **Cause:** Smart App Control is **on** on this PC. It blocks programs that aren't digitally signed and that
  Microsoft doesn't recognize. `uv run pytest` starts `.venv\Scripts\pytest.exe`, a small launcher that uv
  generated on this machine, so it has no signature and gets blocked. The block shows up in
  **Event Viewer → Applications and Services Logs → Microsoft → Windows → CodeIntegrity → Operational**
  (event 3033: *"did not meet the Enterprise signing level requirements"*). It worked on 2026-11-24 and was
  blocked from 2026-12-03, so these checks can change over time.
- **Fix:** start pytest through Python itself, which **is** signed:
  ```powershell
  uv run python -m pytest
  ```
  `python -m pytest` means "Python, run the pytest module". It runs the same tests with the same output.
- **Prevent:** for every Python tool in this project, use the `python -m <tool>` form instead of the tool's
  `.exe`, for example `uv run python -m pytest` now and `uv run python -m mkdocs` in step 10. `uv run ruff`
  still worked on 2026-12-03. If it's ever blocked, use `uv run python -m ruff check .`.
- **Don't** turn Smart App Control off to fix this. It protects the whole PC, and on many Windows 11 versions
  it can't be turned back on without resetting Windows.
- **CI is unaffected:** GitHub Actions runs on Linux, which has no Smart App Control.

### E-008 · A comment turned into code (`F821`, `F842`)
- **Date / who:** 2026-12-04 · user · Step 2, Task C
- **Symptom:** `git diff` showed an unexpected change in `tests/test_api.py`:
  ```
  -        stats.n_points = 5  # type: ignore[misc]
  +        stats.n_points = 5
  +        float: ignore[misc]
  ```
  and ruff reported `F842 Local variable float is annotated but never used` and `F821 Undefined name ignore`.
- **Layer:** an accidental edit, caught by git and ruff.
- **Cause:** while editing, the comment `# type: ignore[misc]` lost its `#` and moved to its own line, so Python
  read it as code. (It even happens to be valid syntax, a *type annotation*, so pytest still passed. Only ruff
  noticed.)
- **Fix:** `git restore tests/test_api.py` puts back the committed version of the file.
- **Prevent:** run `git diff` before every commit and check that only the lines you meant to change are listed.
  Passing tests don't prove a file is clean; ruff and `git diff` catch what tests miss.

### E-009 · NumPy turns a list of numbers and text into all text
- **Date / who:** 2026-12-04 · Claude · Step 3, writing tests
- **Symptom:** a test expected `lat at index 1 is 'x'` for `validate_coords([47.6, "x"], 0)`, but got:
  ```
  AssertionError: Regex pattern did not match.
  ```
  The actual message was `lat contains text; expected numbers.`
- **Layer:** NumPy (the test's expectation was wrong; the code was fine).
- **Cause:** `np.asarray([47.6, "x"])` doesn't keep a mix. It converts **every** item to text, giving dtype
  `<U32` (Unicode text up to 32 characters). Only lists containing `None` or other non-convertible objects
  become `object` arrays, where each item can be checked one by one.
- **Fix:** changed the test to expect `lat contains text`.
- **Prevent:** check what `np.asarray(x).dtype` really is before assuming how NumPy stores mixed input.
  `pytest.raises(match=...)` failures mean the error *type* was right but the *message* differed. Print
  the real message to compare.

---

### E-010 · ruff `RUF003` (ambiguous `×`) and `RUF043` (regex metacharacters in `match=`)
- **Date / who:** 2026-12-17 · Claude · Step 5, writing tests
- **Symptom:**
  ```
  RUF003 Comment contains ambiguous `×` (MULTIPLICATION SIGN). Did you mean `x`?
  RUF043 Pattern passed to `match=` contains metacharacters but is neither escaped nor raw
  ```
- **Layer:** ruff (the tests ran fine).
- **Cause:** `RUF003`: a look-alike Unicode character in a comment, which ruff flags because such characters
  can hide bugs in code. `RUF043`: `match="... geoms.crs ..."` is a regular expression, where `.` means
  "any character", so the pattern was looser than intended.
- **Fix:** wrote `x` instead of `×`, and used a raw string with an escaped dot: `match=r"geoms\.crs"`.
- **Prevent:** stick to plain ASCII in code and comments; in `match=`, escape `. ( ) [ ] ? * +` with `\`
  inside an `r"..."` string, or wrap the text in `re.escape(...)`.

### E-011 · A test's expected number was wrong, not the code
- **Date / who:** 2026-12-17 · Claude · Step 5, writing tests
- **Symptom:** `FAILED tests/test_to_crs.py::test_polygon_keeps_all_its_corners - assert 8362...`
- **Layer:** the test (arithmetic in the expectation).
- **Cause:** a 0.1° × 0.1° square near Seattle is about 7.5 km × 11.1 km = **83 million** m². The test
  expected 7–9 million: a factor-of-10 slip when converting km² to m² (1 km² = 1,000,000 m²).
- **Fix:** changed the expected range to 80–87 million m².
- **Prevent:** when a test fails, check the expected value before touching the code. Work the unit
  conversion out on paper, or compute it once in Python and look at the result.

---

### E-012 · Bearings disagree with reference data for nearly antipodal points
- **Date / who:** 2026-12-17 · Claude · Step 7, writing tests
- **Symptom:** `FAILED tests/test_bearing.py::test_matches_geographiclib_reference_azimuths`. 16 of 100 rows
  differed from GeographicLib's `azi1` by up to 0.00004°, while the median difference was 3e-14°.
- **Layer:** geometry (the test's expectation, not the code).
- **Cause:** all 16 rows are **nearly antipodal**: 19,970+ km apart, close to the opposite side of the
  Earth (half the circumference is ~20,004 km). Near the antipode, many directions lead to almost the same
  end point, so the bearing is *ill-conditioned*: the tiny rounding in the file's inputs (lat1 has 12
  decimals) shifts the bearing slightly without changing where you arrive. Following our bearing for the
  reference distance still lands within 6 nanometers of the reference end point.
- **Fix:** the exact-angle test now skips pairs over 19,900 km, and a new test checks the physical meaning
  on every row: set off in our direction, travel `s12`, and arrive within 1 mm of point 2 (`Geod.fwd`).
- **Prevent:** when a numeric test fails on a few rows only, look at what those rows share before changing
  code. Test what a number *means* (where it takes you), not only its digits.

---

### E-013 · Tests pass locally but fail in CI: `FileNotFoundError` for `tests/data/`
- **Date / who:** 2026-12-17 · Claude · Step 8, first CI run
- **Symptom:** lint passed, but all 4 test jobs failed on GitHub with:
  ```
  FileNotFoundError: [Errno 2] No such file or directory: '/home/runner/work/pyography/pyography/tests/data/geodtest_subset.csv'
  ```
- **Layer:** git (`.gitignore`), revealed by CI.
- **Cause:** `.gitignore` has `data/` to keep downloaded datasets out of the repo (plan Q24). The pattern has
  no leading `/`, so it matches a `data` folder **anywhere**, including `tests/data/`. The reference file
  from step 4 was never committed; it existed only on the machine that created it. The classic "works on
  my machine" bug.
- **Fix:** added the exception `!tests/data/` to `.gitignore` and committed the file.
- **Prevent:** after adding a new file, check `git status` shows it (or `git check-ignore -v <file>` to see
  which rule hides it). CI runs on a fresh copy of the repo, so it catches this every time.

---

### E-014 · `CONNECT tunnel failed, response 403` when downloading the Seattle data
- **Date / who:** 2026-12-17 · Claude · Step 9, in the cloud session
- **Symptom:** `curl: (56) CONNECT tunnel failed, response 403` for `services.arcgis.com`, with a proxy note
  that the session's network settings don't allow this host.
- **Layer:** network (the Claude Code cloud environment's allowlist), not the script.
- **Cause:** cloud sessions only reach approved hosts (package registries, GitHub, and so on). The city's
  ArcGIS server wasn't on the list.
- **Fix:** created a personal cloud environment named **pyography** that also allows `services.arcgis.com`
  (approved by the user). On your own computer there is no such restriction: the script just works.
- **Prevent:** when a project needs a new data host in the cloud, add it to the project's environment once.

---

### E-015 · `ModuleNotFoundError: No module named 'pyography'` on a Mac, after `uv sync` succeeded
- **Date / who:** 2026-12-17 · user · Step 9, setting up a second laptop (macOS, Python 3.13)
- **Symptom:** `uv sync` reports success, but every test file fails at `import pyography`:
  ```
  E   ModuleNotFoundError: No module named 'pyography'
  ```
- **Layer:** macOS file flags + Python 3.13's `site` module (not our code, not uv).
- **Cause:** uv installs pyography in *editable* mode through a small link file,
  `.venv/lib/python3.13/site-packages/pyography.pth`, which tells Python "also look in `src/`". The project
  was in `~/Documents`, which macOS syncs to iCloud, and that file had the macOS **`hidden`** flag set.
  Since Python 3.13, Python **skips hidden `.pth` files** on purpose (a security measure), so it never
  learned where pyography lives. Diagnosed with:
  ```
  ls -lO .venv/lib/python3.13/site-packages/ | grep pth
  -rw-r--r--@ 1 ... staff  hidden  46 Dec 17 12:27 pyography.pth
  ```
- **Fix:** move the project out of the iCloud-synced folder and rebuild `.venv`:
  `mv ~/Documents/pyography ~/Projects/` → `cd ~/Projects/pyography` → `rm -rf .venv` →
  `uv sync --group notebook`. One-off alternative: `chflags nohidden .venv/lib/python3.13/site-packages/*.pth`
  (it can come back after the next sync).
- **Prevent:** keep code projects outside iCloud-synced folders (Desktop, Documents) on a Mac, e.g. in
  `~/Projects`. Git and GitHub already back the code up.

---

## Not actually errors

### N-001 · `LF will be replaced by CRLF`
- **Seen:** on every `git add` / `git commit` on Windows.
- **Meaning:** Windows and Linux end lines differently (`CRLF` vs `LF`). Your git is set to convert line
  endings automatically (`core.autocrlf`). Files are stored with `LF` in the repo, so CI on Linux is fine.
- **Action:** none needed. It could be silenced later with a `.gitattributes` file.

### N-002 · `Resolved 19 packages` / `Checked 17 packages`
- **Seen:** `uv sync`, Step 1, Task A.
- **Meaning:** the lockfile has **two versions** each of NumPy and PyProj, one set for Python 3.11
  (`numpy 2.4.6`, `pyproj 3.7.2`) and one for 3.12 and newer (`numpy 2.5.5`, `pyproj 3.8.0`), because their
  newest releases dropped 3.11. uv planned for every supported Python (19) but installed only the 17 your
  Python 3.13 needs.
- **Action:** none. This is uv working as intended (see DECISIONS D-12 and D-14).

### N-003 · First test run takes ~20 seconds
- **Seen:** 2026-12-03, step 2, right after `__init__.py` started importing GeoPandas (`2 passed in 20.52s`).
  The next run took 1.7 s.
- **Meaning:** the first import of new code is slow, because Python compiles it to `.pyc` cache files and Windows
  security scans the newly loaded libraries. Later runs reuse both. Importing GeoPandas still costs about 1.7 s
  on every run (measure it with `uv run python -X importtime -c "import pyography"`).
- **Action:** none. If imports ever feel too slow, the fix is a "lazy import" (see WALKTHROUGH step 2,
  Concept 7).

---

### N-004 · `build_system.requires ... does not contain the current uv version`
- **Seen:** 2026-12-17, in the CI log (step 8):
  `warning: build_system.requires = ["uv-build>=0.11.7,<0.12.0"] does not contain the current uv version 0.13.17`
- **Meaning:** CI installs the newest uv (0.13), while `pyproject.toml` asks for the `uv_build` backend from
  the 0.11 series, the version used locally. uv just downloads that backend, so the build still works.
- **Action:** none needed. When you upgrade uv locally (`uv self update`), also raise the `uv_build` range.

## Template for new entries

Copy this, give it the next number, and add a row to the index.

```markdown
### E-0XX · <short name, ideally the key error words>
- **Date / who:** YYYY-MM-DD · user or Claude · Step N
- **Symptom:** (paste the key lines of the error, exactly)
- **Layer:** PowerShell / uv / Python / pytest / ruff / git / VS Code / GitHub
- **Cause:** (why it happened)
- **Fix:** (what made it go away)
- **Prevent:** (how to avoid it next time, if there's a way)
```
