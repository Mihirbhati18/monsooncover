"""Backtest: would the policy have paid in the seasons a city flooded?

The method is fixed in docs/BACKTEST.md. This module reads the frozen
datasets, sets each city's strike from the calibration years, and runs the
ordinary season scan over every year. It has no trigger logic of its own.
"""

import csv
import json
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from app.adapters.climate.historical_csv import PROVIDER_NAME, ingest
from app.models.climate import ClimateObservation
from app.modules.trigger_engine.season import SeasonScan, scan_season

DATA_ROOT = Path(__file__).resolve().parents[4] / "data"


@dataclass(frozen=True)
class RainfallSource:
    key: str
    first_year: int
    last_year: int
    csv_dir: Path

    def dataset_name(self, city: str) -> str:
        return f"{self.key}_{city.lower()}_{self.first_year}_{self.last_year}"

    def csv_path(self, city: str) -> Path:
        return self.csv_dir / f"{self.dataset_name(city)}.csv"

    def manifest_path(self, city: str) -> Path:
        return DATA_ROOT / "manifests" / f"{self.dataset_name(city)}.json"

    def zone_id(self, city: str) -> str:
        return f"{city.upper()}-{self.key.upper()}"


ERA5 = RainfallSource("era5", 2000, 2025, DATA_ROOT / "historical" / "raw")
# IMD rainfall is not redistributed, so its files live in a git-ignored folder.
IMD = RainfallSource("imd", 2000, 2024, DATA_ROOT / "local")


@dataclass(frozen=True)
class FloodEvent:
    event_id: str
    city: str
    start_local: str
    end_local: str
    main_cause: str
    description: str
    source_url: str

    @property
    def year(self) -> int:
        return int(self.start_local[:4])


def load_config() -> dict:
    return json.loads((DATA_ROOT / "backtest" / "config.json").read_text(encoding="utf-8"))


def load_gauge_settings() -> dict:
    return json.loads((DATA_ROOT / "backtest" / "gauge_comparison.json").read_text(encoding="utf-8"))


def comparison_config() -> dict:
    """The main settings on the years both rainfall sources cover."""

    years = load_gauge_settings()
    return {**load_config(), "calibration_years": years["calibration_years"], "test_years": years["test_years"]}


def load_events() -> list[FloodEvent]:
    with (DATA_ROOT / "backtest" / "flood_events.csv").open(newline="", encoding="utf-8") as handle:
        return [FloodEvent(**row) for row in csv.DictReader(handle)]


def season_rule(zone_id: str, season: list[str], year: int, strike: Decimal, near_fraction: Decimal) -> dict:
    return {
        "peril": "EXTREME_RAINFALL",
        "parameter": "precipitation",
        "normalized_unit": "mm",
        "aggregation": "SUM",
        "strike_threshold": str(strike),
        "near_trigger_threshold": str(strike * near_fraction),
        "zone_id": zone_id,
        "risk_period_start_local": f"{year}-{season[0]}",
        "risk_period_end_local": f"{year}-{season[1]}",
        "policy_timezone": "Asia/Kolkata",
        "required_provider": PROVIDER_NAME,
    }


def load_observations(city: str, config: dict, source: RainfallSource = ERA5) -> dict[int, list[ClimateObservation]]:
    """One city's checksum-verified observations, grouped by year."""

    first, last = config["calibration_years"][0], config["test_years"][1]
    observations = ingest(
        csv_path=source.csv_path(city),
        manifest_path=source.manifest_path(city),
        dataset_id=source.dataset_name(city),
        trigger_rule=season_rule(
            source.zone_id(city), config["cities"][city]["season"], first, Decimal("1"), Decimal("1")
        ),
    )
    by_year: dict[int, list[ClimateObservation]] = {year: [] for year in range(first, last + 1)}
    for observation in observations:
        year = int(observation.policy_local_date[:4])
        if year in by_year:
            by_year[year].append(observation)
    return by_year


def quantile(values: list[Decimal], q: Decimal) -> Decimal:
    """Linear interpolation between order statistics."""

    ordered = sorted(values)
    position = q * (len(ordered) - 1)
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def strike_for(peaks: list[Decimal], return_period_years: int) -> Decimal:
    """The level a season's peak exceeds about once in return_period_years."""

    return quantile(peaks, 1 - Decimal(1) / Decimal(return_period_years)).quantize(Decimal("0.1"))


def overlaps(window_start: str, window_end: str, event: FloodEvent, tolerance_days: int) -> bool:
    slack = timedelta(days=tolerance_days)
    return (
        date.fromisoformat(window_start) <= date.fromisoformat(event.end_local) + slack
        and date.fromisoformat(window_end) >= date.fromisoformat(event.start_local) - slack
    )


def run_city(
    city: str,
    config: dict,
    events: list[FloodEvent],
    by_year: dict[int, list[ClimateObservation]],
) -> dict:
    settings = config["cities"][city]
    zone_id = next(items[0].zone_id for items in by_year.values() if items)
    near_fraction = Decimal(config["near_trigger_fraction"])

    def scan(year: int, strike: Decimal) -> SeasonScan:
        return scan_season(
            snapshot_reference=f"BACKTEST-{city.upper()}-{year}",
            trigger_rule=season_rule(zone_id, settings["season"], year, strike, near_fraction),
            observations=by_year[year],
            window_days=config["window_days"],
        )

    first, last = config["calibration_years"]
    # An unreachable strike makes this pass measure peaks without triggering.
    peaks = [scan(year, Decimal("100000")).peak.observed_value for year in range(first, last + 1)]
    strike = strike_for(peaks, config["return_period_years"])

    seasons = []
    event_results = []
    for year in sorted(by_year):
        result = scan(year, strike)
        season_events = [event for event in events if event.city == city and event.year == year]
        period = "calibration" if year <= last else "test"
        seasons.append(
            {
                "city": city,
                "year": year,
                "period": period,
                "peak_mm": str(result.peak.observed_value),
                "peak_window": [result.peak.window_start_local, result.peak.window_end_local],
                "paid": result.first_trigger is not None,
                "payout_window": (
                    [result.first_trigger.window_start_local, result.first_trigger.window_end_local]
                    if result.first_trigger
                    else None
                ),
                "windows_needing_review": len(result.needs_review),
                "listed_floods": [event.event_id for event in season_events],
            }
        )
        for event in season_events:
            event_results.append(
                {
                    "event_id": event.event_id,
                    "city": city,
                    "period": period,
                    "main_cause": event.main_cause,
                    "event_peak_mm": str(_event_peak(by_year[year], event, config)),
                    "strike_mm": str(strike),
                    "caught": any(
                        overlaps(start, end, event, config["match_tolerance_days"])
                        for start, end in result.trigger_spans
                    ),
                    "season_paid": result.first_trigger is not None,
                }
            )

    return {"city": city, "strike_mm": str(strike), "seasons": seasons, "events": event_results}


def _event_peak(observations: list[ClimateObservation], event: FloodEvent, config: dict) -> Decimal:
    """Wettest window overlapping the flood, for explaining a miss."""

    rain = {item.policy_local_date: item.normalized_value for item in observations}
    length = config["window_days"]
    totals = []
    for day in rain:
        window = [(date.fromisoformat(day) + timedelta(days=offset)).isoformat() for offset in range(length)]
        if all(item in rain for item in window) and overlaps(window[0], window[-1], event, config["match_tolerance_days"]):
            totals.append(sum((rain[item] for item in window), Decimal("0")))
    return max(totals)


def summarize(cities: list[dict], period: str) -> dict:
    seasons = [season for city in cities for season in city["seasons"] if season["period"] == period]
    events = [event for city in cities for event in city["events"] if event["period"] == period]
    paid = [season for season in seasons if season["paid"]]
    return {
        "seasons": len(seasons),
        "floods": len(events),
        "floods_caught": sum(event["caught"] for event in events),
        "seasons_paid": len(paid),
        "payouts_without_listed_flood": sum(not season["listed_floods"] for season in paid),
        "windows_needing_review": sum(season["windows_needing_review"] for season in seasons),
    }


def run_backtest(config: dict, events: list[FloodEvent], observations: dict[str, dict]) -> dict:
    cities = [run_city(city, config, events, observations[city]) for city in config["cities"]]
    return {
        "config": {key: value for key, value in config.items() if key != "cities"},
        "test": summarize(cities, "test"),
        "calibration": summarize(cities, "calibration"),
        "cities": cities,
    }
