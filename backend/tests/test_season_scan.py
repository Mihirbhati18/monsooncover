"""Missing-data handling (§6.5) and the rolling season scan."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.models.trigger import TriggerOutcome
from app.modules.trigger_engine.engine import ObservationDataError, TriggerRuleError, evaluate
from app.modules.trigger_engine.season import scan_season
from tests.test_trigger_engine import RULE, make_observation

DAILY_RULE = {
    **RULE,
    "event_window_start_local": "2026-08-27",
    "event_window_end_local": "2026-08-28",
    "observation_frequency": "DAILY",
}
SEASON_RULE = {**RULE, "risk_period_start_local": "2026-08-01", "risk_period_end_local": "2026-08-31"}


def run(observations, rule=DAILY_RULE):
    return evaluate(snapshot_reference="MC-PS-1", trigger_rule=rule, observations=observations)


def season(rain: dict[str, str], *, skip: tuple[str, ...] = ()):
    """One observation for every day of August 2026, dry unless given."""
    days = [(date(2026, 8, 1) + timedelta(days=offset)).isoformat() for offset in range(31)]
    return [make_observation(value=rain.get(day, "0"), local_date=day) for day in days if day not in skip]


def scan(observations, window_days=2, rule=SEASON_RULE):
    return scan_season(
        snapshot_reference="MC-PS-1", trigger_rule=rule, observations=observations, window_days=window_days
    )


class TestMissingDays:
    def test_a_missing_day_below_the_strike_goes_to_manual_review(self):
        with pytest.raises(ObservationDataError, match="2026-08-28"):
            run([make_observation(value="120.0", local_date="2026-08-27")])

    def test_no_data_at_all_is_not_reported_as_dry(self):
        with pytest.raises(ObservationDataError):
            run([])

    def test_a_missing_day_cannot_undo_a_strike_already_reached(self):
        result = run([make_observation(value="170.0", local_date="2026-08-27")])

        assert result.outcome is TriggerOutcome.TRIGGER_CANDIDATE
        step = next(step for step in result.steps if step["step"] == "completeness_checked")
        assert step["value"]["missing_days"] == ["2026-08-28"]

    def test_a_recorded_dry_day_is_not_a_missing_day(self):
        result = run([make_observation(value="0", local_date="2026-08-27"), make_observation(value="5", local_date="2026-08-28")])

        assert result.outcome is TriggerOutcome.NO_TRIGGER

    def test_an_ineligible_record_does_not_fill_a_gap(self):
        with pytest.raises(ObservationDataError):
            run(
                [
                    make_observation(value="10", local_date="2026-08-27"),
                    make_observation(value="10", local_date="2026-08-28", provider="OtherProvider"),
                ]
            )

    def test_two_records_for_one_day_are_not_added_together(self):
        with pytest.raises(ObservationDataError, match="More than one"):
            run(
                [
                    make_observation(value="90", local_date="2026-08-27", record_id="a"),
                    make_observation(value="90", local_date="2026-08-27", record_id="b"),
                    make_observation(value="0", local_date="2026-08-28"),
                ]
            )

    def test_an_unknown_frequency_is_refused(self):
        with pytest.raises(TriggerRuleError, match="observation_frequency"):
            run([], rule={**DAILY_RULE, "observation_frequency": "HOURLY"})


class TestSeasonScan:
    def test_it_finds_an_event_nobody_pointed_it_at(self):
        result = scan(season({"2026-08-12": "100", "2026-08-13": "70"}))

        assert result.first_trigger.window_start_local == "2026-08-12"
        assert result.first_trigger.observed_value == Decimal("170")
        assert result.trigger_spans == [("2026-08-12", "2026-08-13")]
        assert result.windows_scanned == 30

    def test_rain_spread_across_the_season_does_not_add_up_to_a_trigger(self):
        result = scan(season({f"2026-08-{day:02d}": "20" for day in range(1, 32)}))

        assert result.first_trigger is None
        assert result.peak.observed_value == Decimal("40")

    def test_the_first_and_last_days_are_covered(self):
        assert scan(season({"2026-08-01": "160"})).first_trigger.window_start_local == "2026-08-01"
        assert scan(season({"2026-08-31": "160"})).first_trigger.window_end_local == "2026-08-31"

    def test_the_first_trigger_is_the_earliest_not_the_wettest(self):
        result = scan(season({"2026-08-05": "165", "2026-08-20": "300"}))

        assert result.first_trigger.window_start_local == "2026-08-04"
        assert result.peak.observed_value == Decimal("300")

    def test_a_gap_is_reported_for_every_window_it_touches(self):
        result = scan(season({}, skip=("2026-08-15",)))

        assert [window.window_start_local for window in result.needs_review] == ["2026-08-14", "2026-08-15"]
        assert result.windows_scanned == 30

    def test_the_window_length_changes_the_answer(self):
        rain = season({"2026-08-10": "60", "2026-08-11": "60", "2026-08-12": "60"})

        assert scan(rain, window_days=2).first_trigger is None
        assert scan(rain, window_days=3).first_trigger is not None

    @pytest.mark.parametrize("window_days", [0, 32])
    def test_an_impossible_window_is_refused(self, window_days):
        with pytest.raises(TriggerRuleError):
            scan(season({}), window_days=window_days)
