"""Type aliases shared by pyography's modules.

The leading underscore in the file name marks this module as private: users import
from ``pyography`` itself, never from here, so these names can change freely.
"""

from typing import TypeAlias

import numpy as np
from numpy.typing import NDArray
from pyproj import CRS

# What the numeric functions return: a plain float for single-value input,
# or a NumPy array of floats when the input was an array.
FloatOrArray: TypeAlias = float | NDArray[np.float64]

# Anything PyProj accepts as a coordinate reference system:
# a CRS object, a string like "EPSG:32610", or an EPSG code like 32610.
CRSLike: TypeAlias = CRS | str | int
