"""Download the Seattle neighborhoods sample used by examples/seattle_demo.ipynb.

Source: City of Seattle, "Neighborhood Map Atlas Neighborhoods" (public domain, ODC PDDL).
The file (~2 MB) is saved to data/, which .gitignore keeps out of the repository (plan §4).

Run from the project root:
    uv run python scripts/download_sample.py
"""

import json
import sys
import urllib.request
from pathlib import Path

URL = (
    "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/"
    "nma_nhoods_sub/FeatureServer/0/query?where=1%3D1&outFields=*&f=geojson"
)
OUT = Path(__file__).resolve().parent.parent / "data" / "seattle_neighborhoods.geojson"


def main() -> int:
    """Download the GeoJSON, check it looks right, and save it. Returns an exit code."""
    if OUT.exists():
        print(f"Already downloaded: {OUT}")
        return 0

    print(f"Downloading Seattle neighborhoods from\n  {URL}")
    with urllib.request.urlopen(URL, timeout=60) as response:
        raw = response.read()

    # Check before saving, so a bad download never leaves a broken file behind.
    data = json.loads(raw)
    features = data.get("features", [])
    if data.get("type") != "FeatureCollection" or not features:
        print(f"Unexpected response; nothing saved. Start of it: {raw[:200]!r}", file=sys.stderr)
        return 1

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(raw)
    print(f"Saved {len(features)} neighborhoods ({len(raw) / 1e6:.1f} MB) to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
