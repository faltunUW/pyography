# User guide

## Conventions

!!! note "Always `lat, lon`"
    Every function takes latitude first, then longitude, as separate arguments:
    `geodesic_distance(lat1, lon1, lat2, lon2)`. The one exception is geometry: Shapely points store
    **x = longitude, y = latitude**, as every GIS tool does.

- **Units:** meters, seconds, meters per second, degrees.
- **Inputs:** a single number, a list, a NumPy array or a pandas Series. A single point can be paired with
  many (broadcasting), e.g. one start point and 1,000 end points.
- **Errors:** `TypeError` for the wrong kind of value (`None`, text); `ValueError` for a bad value (NaN,
  latitude 95, a missing CRS). Messages name the first bad value and its position.

## Check coordinates

```python
from pyography import validate_coords

lat, lon = validate_coords([47.6, 45.5], [-122.3, -122.7])  # float64 arrays
validate_coords(95, 0)
# ValueError: lat is 95, outside the valid range -90 to 90.
```

## Distance and direction

```python
from pyography import geodesic_distance, initial_bearing

geodesic_distance(0, 179.9, 0, -179.9)  # 22263.9: across the date line, the short way
initial_bearing(0, 0, 0, -1)  # 270.0: due west
initial_bearing(47.6, -122.3, 47.6, -122.3)  # nan: identical points have no direction
```

Distances are computed on the WGS84 ellipsoid (the Earth model GPS uses) and match GeographicLib's
reference data to within 1 mm.

## Pick a projection and reproject

To measure areas or buffers in meters, project the data first:

```python
import geopandas as gpd
from shapely.geometry import Point
from pyography import to_crs, utm_crs_for

utm = utm_crs_for(47.6062, -122.3321)  # 32610
to_crs(Point(-122.3321, 47.6062), utm, src="EPSG:4326")  # POINT (550200.2 5272748.6)

gdf = gpd.read_file("neighborhoods.geojson")  # has its own CRS
areas_m2 = to_crs(gdf, utm).area
```

!!! warning "pyography never guesses a missing CRS"
    A GeoDataFrame without a CRS, or a bare Shapely geometry without `src=`, raises `ValueError`. A wrong
    guess would give believable but wrong coordinates.

## Summarize a GPS track

```python
import pandas as pd
from pyography import trajectory_stats

track = pd.DataFrame(
    {
        "time": pd.to_datetime(["2026-01-01 10:00", "2026-01-01 10:01", "2026-01-01 10:02"]),
        "lat": [47.600, 47.601, 47.603],
        "lon": [-122.3, -122.3, -122.3],
    }
)
stats = trajectory_stats(track)
stats.total_distance_m, stats.duration_s, stats.mean_speed_mps
stats.to_dict()  # one row for a DataFrame
```

Cleaning rules, applied in order: rows are sorted by time; exact duplicates are dropped with a warning;
two rows with the same time but different places raise `ValueError` (that would mean infinite speed).
Column names can be changed with `lat_col=`, `lon_col=` and `time_col=`.
