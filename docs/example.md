# Example: Seattle neighborhoods

The notebook [`examples/seattle_demo.ipynb`](https://github.com/faltunUW/pyography/blob/main-qzsxwy/examples/seattle_demo.ipynb)
uses all six functions on the City of Seattle's *Neighborhood Map Atlas* (94 neighborhoods, public domain).
GitHub shows it with all its outputs.

![Seattle neighborhoods in UTM zone 10N, with a walk from Broadway to Pike-Market](images/seattle_map.png)

## Results

| Question | Answer | Function |
|---|---|---|
| Which projection suits Seattle? | UTM zone 10N, EPSG:32610 | `utm_crs_for` |
| Do our areas match the city's? | 216.4 km² vs the city's official 216.6 km²; at most 0.07% apart per neighborhood | `to_crs` |
| Are the centroids valid coordinates? | All 94 | `validate_coords` |
| Broadway (Capitol Hill) to Pike-Market? | 2,335 m, heading 225° (SW) | `geodesic_distance`, `initial_bearing` |
| A shuffled walk with a duplicate fix? | 1.7 km in 20 min at 5.0 km/h, identical to the clean track | `trajectory_stats` |

The city measured its areas in a different projection (Washington State Plane) and in square feet, so the
0.07% agreement is an independent check on the reprojection.

## Run it yourself

```bash
git clone https://github.com/faltunUW/pyography.git
cd pyography
uv sync --group notebook
uv run python scripts/download_sample.py   # ~2 MB, not stored in the repo
```

Then open the notebook in VS Code or Jupyter and choose **Run All**.
