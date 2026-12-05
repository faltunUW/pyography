import dataclasses

import pytest

import pyography
from pyography import TrajectoryStats

PUBLIC_OBJECTS = [name for name in pyography.__all__ if name != "__version__"]


def test_public_names_exist_and_are_callable() -> None:
    for name in pyography.__all__:
        assert hasattr(pyography, name), f"{name} is in __all__ but missing"
    for name in PUBLIC_OBJECTS:
        assert callable(getattr(pyography, name)), f"{name} is not callable"


def test_public_names_have_docstrings() -> None:
    for name in PUBLIC_OBJECTS:
        doc = getattr(pyography, name).__doc__
        assert doc and doc.strip(), f"{name} has no docstring"


def test_trajectory_stats_is_read_only() -> None:
    stats = TrajectoryStats(1.0, 2.0, 0.5, 0.9, 3)
    with pytest.raises(dataclasses.FrozenInstanceError):
        stats.n_points = 5  # type: ignore[misc]


def test_to_dict_has_the_five_fields() -> None:
    stats = TrajectoryStats(1.0, 2.0, 0.5, 0.9, 3)
    assert set(stats.to_dict()) == {
        "total_distance_m",
        "duration_s",
        "mean_speed_mps",
        "max_speed_mps",
        "n_points",
    }
