"""The rainfall backtest (docs/BACKTEST.md)."""

import csv
import json
from decimal import Decimal

import pytest

from app.modules.backtest.engine import (
    DATA_ROOT,
    FloodEvent,
    load_config,
    load_events,
    load_observations,
    overlaps,
    quantile,
    run_backtest,
    strike_for,
)

EVENT = FloodEvent("X", "Mumbai", "2017-08-29", "2017-08-30", "LOCAL_RAIN", "", "")


@pytest.fixture(scope="module")
def config():
    return load_config()


@pytest.fixture(scope="module")
def observations(config):
    return {city: load_observations(city, config) for city in config["cities"]}


@pytest.fixture(scope="module")
def committed():
    return json.loads((DATA_ROOT / "backtest" / "results.json").read_text(encoding="utf-8"))


def test_quantile_interpolates():
    assert quantile([Decimal(value) for value in (40, 10, 30, 20)], Decimal("0.5")) == Decimal("25")


def test_strike_is_exceeded_about_once_per_return_period():
    assert strike_for([Decimal(value) for value in range(1, 12)], 5) == Decimal("9.0")


@pytest.mark.parametrize(
    ("window", "expected"),
    [
        (("2017-08-27", "2017-08-28"), True),
        (("2017-08-26", "2017-08-27"), False),
        (("2017-08-31", "2017-09-01"), True),
        (("2017-09-01", "2017-09-02"), False),
    ],
)
def test_a_flood_matches_within_one_day_either_side(window, expected):
    assert overlaps(*window, EVENT, 1) is expected


def test_every_listed_flood_is_sourced_and_inside_its_cover_period(config):
    for event in load_events():
        start, end = config["cities"][event.city]["season"]
        assert start <= event.start_local[5:] <= event.end_local[5:] <= end
        assert event.source_url.startswith("https://")


def test_committed_results_can_be_reproduced(config, observations, committed):
    results = run_backtest(config, load_events(), observations)

    assert results == {key: value for key, value in committed.items() if key != "sensitivity"}


def test_strikes_do_not_depend_on_the_test_years_or_the_flood_list(config, observations, committed):
    calibration_only = {
        city: {year: items for year, items in years.items() if year <= config["calibration_years"][1]}
        for city, years in observations.items()
    }
    results = run_backtest(config, [], calibration_only)

    assert [city["strike_mm"] for city in results["cities"]] == [city["strike_mm"] for city in committed["cities"]]


def test_the_result_matches_a_calculation_that_bypasses_the_engine(config, committed):
    """Plain sums over the CSV, so an engine bug cannot confirm itself."""
    first, last = config["calibration_years"]
    for city in committed["cities"]:
        name = f"era5_{city['city'].lower()}_{first}_{config['test_years'][1]}.csv"
        rain: dict[int, list[Decimal]] = {}
        with (DATA_ROOT / "historical" / "raw" / name).open(encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                rain.setdefault(int(row["date_local"][:4]), []).append(Decimal(row["value"]))
        peaks = {year: max(a + b for a, b in zip(days, days[1:])) for year, days in rain.items()}
        ranked = sorted(peaks[year] for year in range(first, last + 1))
        # 13 calibration years: the 80th percentile sits 0.6 of the way from rank 9 to rank 10.
        strike = (ranked[9] + (ranked[10] - ranked[9]) * Decimal("0.6")).quantize(Decimal("0.1"))

        assert Decimal(city["strike_mm"]) == strike
        for season in city["seasons"]:
            assert Decimal(season["peak_mm"]) == peaks[season["year"]]
            assert season["paid"] is (peaks[season["year"]] >= strike)
