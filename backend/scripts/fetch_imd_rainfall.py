"""Downloads IMD gauge-based rainfall for the backtest cities.

    python -m scripts.fetch_imd_rainfall

IMD does not allow commercial reproduction without permission, so the output
goes to the git-ignored data/local/ folder. Only checksums are committed. Each
yearly file covers all of India (about 25 MB); it is read in memory and only
the city cells are kept.
"""

import calendar
import csv
import hashlib
import json
import struct
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import httpx

from app.modules.backtest.engine import IMD, load_config, load_gauge_settings

URL = "https://imdpune.gov.in/cmpg/Griddata/rainfall.php"
PAGE = "https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_Bin.html"
COLUMNS, ROWS = 135, 129
FIRST_LATITUDE, FIRST_LONGITUDE, STEP = Decimal("6.5"), Decimal("66.5"), Decimal("0.25")


def download_year(year: int) -> bytes:
    expected = COLUMNS * ROWS * 4 * (366 if calendar.isleap(year) else 365)
    for attempt in range(3):
        try:
            response = httpx.post(URL, data={"rain": str(year)}, timeout=120)
            response.raise_for_status()
            if len(response.content) != expected:
                raise RuntimeError(f"{year}: expected {expected} bytes, received {len(response.content)}")
            return response.content
        except (httpx.HTTPError, RuntimeError):
            if attempt == 2:
                raise
            time.sleep(5)
    raise AssertionError("unreachable")


def read_cell(grid: bytes, year: int, latitude: str, longitude: str) -> list[tuple[str, float]]:
    row = int((Decimal(latitude) - FIRST_LATITUDE) / STEP)
    column = int((Decimal(longitude) - FIRST_LONGITUDE) / STEP)
    days = len(grid) // (COLUMNS * ROWS * 4)
    values = []
    for day in range(days):
        offset = ((day * ROWS + row) * COLUMNS + column) * 4
        local_date = (date(year, 1, 1) + timedelta(days=day)).isoformat()
        values.append((local_date, struct.unpack_from("<f", grid, offset)[0]))
    return values


def main() -> None:
    cities = load_config()["cities"]
    cells = load_gauge_settings()["imd_grid_cells"]

    def fetch(year: int) -> dict[str, list[tuple[str, float]]]:
        grid = download_year(year)
        return {city: read_cell(grid, year, *cells[city]) for city in cities}

    with ThreadPoolExecutor(max_workers=3) as pool:
        years = list(pool.map(fetch, range(IMD.first_year, IMD.last_year + 1)))

    IMD.csv_dir.mkdir(parents=True, exist_ok=True)
    for city, settings in cities.items():
        latitude, longitude = cells[city]
        season_start, season_end = settings["season"]
        missing = 0
        with IMD.csv_path(city).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["record_id", "date_local", "latitude", "longitude", "zone_id", "parameter", "value", "unit"])
            for day, value in (item for year in years for item in year[city]):
                if not season_start <= day[5:] <= season_end:
                    continue
                if value < 0:  # IMD marks missing data as -999.
                    missing += 1
                    continue
                writer.writerow(
                    [f"IMD-{city.upper()}-{day}", day, latitude, longitude, IMD.zone_id(city), "precipitation", f"{value:.1f}", "mm"]
                )
        manifest = {
            "dataset_code": f"DS-IMD-{city.upper()}",
            "classification": "DERIVED",
            "classification_note": "Gridded from rain-gauge records by IMD.",
            "source_organization": "India Meteorological Department, Pune",
            "source_uri_or_document": PAGE,
            "original_filename": IMD.csv_path(city).name,
            "accessed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "geographic_coverage": f"IMD 0.25 degree cell {latitude}N {longitude}E, nearest to {city}",
            "temporal_coverage": f"{IMD.first_year} to {IMD.last_year}, {season_start} to {season_end} each year",
            "parameter_definitions": {"precipitation": "Rain in the 24 hours to 8:30 am IST on the stated date, millimetres"},
            "original_sha256": hashlib.sha256(IMD.csv_path(city).read_bytes()).hexdigest(),
            "transformation_version": "historical-csv-v1",
            "known_gaps_or_caveats": f"{missing} day(s) missing at source.",
            "license_notes": "Not redistributed here. IMD requires permission for commercial reproduction. Cite Pai et al. (2014), MAUSAM 65(1).",
        }
        IMD.manifest_path(city).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"{city}: {missing} missing day(s)")


if __name__ == "__main__":
    main()
