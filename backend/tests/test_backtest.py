"""The rainfall backtest (docs/BACKTEST.md)."""

import csv
import json
import struct
from decimal import Decimal

import pytest

from app.modules.backtest.engine import (
    DATA_ROOT,
    ERA5,
    IMD,
    FloodEvent,
    comparison_config,
    load_config,
    load_events,
    load_observations,
    overlaps,
    quantile,
    run_backtest,
    strike_for,
)
from scripts.fetch_imd_rainfall import COLUMNS, ROWS, read_cell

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


def check_against_plain_sums(source, cities, config):
    """Plain sums over the CSV, so an engine bug cannot confirm itself."""
    first, last = config["calibration_years"]
    for city in cities:
        rain: dict[int, list[Decimal]] = {}
        with source.csv_path(city["city"]).open(encoding="utf-8") as handle:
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


def test_the_result_matches_a_calculation_that_bypasses_the_engine(config, committed):
    check_against_plain_sums(ERA5, committed["cities"], config)


class TestGaugeComparison:
    @pytest.fixture(scope="class")
    def gauge(self):
        return json.loads((DATA_ROOT / "backtest" / "gauge_results.json").read_text(encoding="utf-8"))

    def reproduce(self, source, gauge):
        config = comparison_config()
        observations = {city: load_observations(city, config, source) for city in config["cities"]}
        expected = {key: value for key, value in gauge[source.key].items() if key != "sensitivity"}
        assert run_backtest(config, load_events(), observations) == expected

    def test_era5_side_can_be_reproduced(self, gauge):
        self.reproduce(ERA5, gauge)

    @pytest.mark.skipif(not IMD.csv_path("Mumbai").exists(), reason="IMD data is not redistributed; run scripts.fetch_imd_rainfall")
    def test_imd_side_can_be_reproduced_and_matches_plain_sums(self, gauge):
        self.reproduce(IMD, gauge)
        check_against_plain_sums(IMD, gauge["imd"]["cities"], comparison_config())

    def test_a_grid_cell_is_read_from_the_right_place(self):
        """Day 2, row 1 (6.75N), column 2 (67.0E) of an otherwise empty year."""
        grid = bytearray(COLUMNS * ROWS * 4 * 365)
        struct.pack_into("<f", grid, ((1 * ROWS + 1) * COLUMNS + 2) * 4, 12.5)

        values = dict(read_cell(bytes(grid), 2005, "6.75", "67.00"))

        assert len(values) == 365
        assert values["2005-01-02"] == 12.5
        assert sum(values.values()) == 12.5
