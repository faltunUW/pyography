"""Smoke test: the package installs, imports, and reports the version from pyproject.toml."""

from importlib.metadata import version

import pyography


def test_version_matches_metadata() -> None:
    assert pyography.__version__ == version("pyography")


def test_version_format() -> None:
    # The version number should be a string of the form "X.Y.Z" where X, Y, and Z are integers.
    assert isinstance(pyography.__version__, str)
    parts = pyography.__version__.split(".")
    assert len(parts) == 3
    assert all(part.isdigit() for part in parts)
