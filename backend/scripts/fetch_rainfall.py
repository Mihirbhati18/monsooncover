"""Downloads the frozen ERA5 rainfall datasets used by the backtest.

    python -m scripts.fetch_rainfall

Needs internet access, and only has to be run to rebuild the dataset. The
backtest itself reads the checksummed files in data/ (§6.4).
"""

import csv
import hashlib
import json
from datetime import datetime, timezone

import httpx

from app.modules.backtest.engine import DATA_ROOT, load_config, zone_id

API = "https://archive-api.open-meteo.com/v1/archive"


def fetch_city(city: str, settings: dict, first_year: int, last_year: int) -> None:
    params = {
        "latitude": settings["latitude"],
        "longitude": settings["longitude"],
        "start_date": f"{first_year}-01-01",
        "end_date": f"{last_year}-12-31",
        "daily": "precipitation_sum",
        "timezone": "Asia/Kolkata",
        "models": "era5",
    }
    response = httpx.get(API, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if payload["daily_units"]["precipitation_sum"] != "mm":
        raise RuntimeError("Unexpected precipitation unit")

    season_start, season_end = settings["season"]
    name = f"era5_{city.lower()}_{first_year}_{last_year}"
    csv_path = DATA_ROOT / "historical" / "raw" / f"{name}.csv"
    missing = 0
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["record_id", "date_local", "latitude", "longitude", "zone_id", "parameter", "value", "unit"])
        for day, value in zip(payload["daily"]["time"], payload["daily"]["precipitation_sum"], strict=True):
            if not season_start <= day[5:] <= season_end:
                continue
            if value is None:
                # Left out, so the engine sees a gap rather than a dry day.
                missing += 1
                continue
            writer.writerow(
                [f"ERA5-{city.upper()}-{day}", day, settings["latitude"], settings["longitude"], zone_id(city), "precipitation", value, "mm"]
            )

    manifest = {
        "dataset_code": f"DS-ERA5-{city.upper()}",
        "classification": "DERIVED",
        "classification_note": "Weather-model reanalysis, not a rain-gauge record.",
        "source_organization": "ERA5 (ECMWF / Copernicus Climate Change Service), served by Open-Meteo",
        "source_uri_or_document": str(response.url),
        "original_filename": csv_path.name,
        "accessed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "geographic_coverage": f"ERA5 grid cell {payload['latitude']}N {payload['longitude']}E, nearest to {city}",
        "temporal_coverage": f"{first_year} to {last_year}, {season_start} to {season_end} each year (Asia/Kolkata dates)",
        "parameter_definitions": {"precipitation": "Daily accumulated precipitation, millimetres, local day boundary"},
        "original_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "transformation_version": "historical-csv-v1",
        "known_gaps_or_caveats": f"{missing} day(s) missing at source. ERA5 averages rain over a cell about 25 km wide and underestimates extreme rainfall.",
        "license_notes": "Open-Meteo data, CC BY 4.0. Contains modified Copernicus Climate Change Service information.",
    }
    (DATA_ROOT / "manifests" / f"{name}.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{city}: {csv_path.stat().st_size // 1024} KB, {missing} missing day(s)")


def main() -> None:
    config = load_config()
    for city, settings in config["cities"].items():
        fetch_city(city, settings, config["calibration_years"][0], config["test_years"][1])


if __name__ == "__main__":
    main()
