"""Season scan: applies one trigger rule to every rolling window in a season.

A single evaluation needs its event window named in advance, which is only
possible once a flood has happened. Monitoring and backtesting have to ask
the question for every window, so this module slides an N-day window across
the risk period and calls the ordinary Trigger Engine for each position. It
adds no trigger logic of its own (§6.7).
"""

from dataclasses import dataclass
from datetime import date, timedelta

from app.models.climate import ClimateObservation
from app.models.trigger import TriggerOutcome
from app.modules.trigger_engine.engine import ObservationDataError, TriggerResult, TriggerRuleError, evaluate


@dataclass(frozen=True)
class ReviewWindow:
    window_start_local: str
    window_end_local: str
    reason: str


@dataclass(frozen=True)
class SeasonScan:
    window_days: int
    windows_scanned: int
    # The earliest window to reach the strike; a season pays at most once.
    first_trigger: TriggerResult | None
    # The wettest window that could be evaluated, for near-miss analysis.
    peak: TriggerResult | None
    near_trigger_windows: int
    # Start and end dates of every window that reached the strike.
    trigger_spans: list[tuple[str, str]]
    needs_review: list[ReviewWindow]


def scan_season(
    *,
    snapshot_reference: str,
    trigger_rule: dict,
    observations: list[ClimateObservation],
    window_days: int,
) -> SeasonScan:
    """Evaluates every window_days-long window inside the risk period.

    Daily completeness is always enforced: a window that cannot be decided is
    reported in needs_review, never counted as dry."""

    if window_days < 1:
        raise TriggerRuleError("window_days must be at least 1.")

    start = date.fromisoformat(trigger_rule["risk_period_start_local"])
    end = date.fromisoformat(trigger_rule["risk_period_end_local"])
    span = timedelta(days=window_days - 1)
    if start + span > end:
        raise TriggerRuleError(f"A {window_days}-day window does not fit in the risk period {start}..{end}.")

    by_day: dict[str, list[ClimateObservation]] = {}
    for observation in observations:
        by_day.setdefault(observation.policy_local_date, []).append(observation)

    results: list[TriggerResult] = []
    needs_review: list[ReviewWindow] = []
    day = start
    while day + span <= end:
        window = [(day + timedelta(days=offset)).isoformat() for offset in range(window_days)]
        rule = {
            **trigger_rule,
            "event_window_start_local": window[0],
            "event_window_end_local": window[-1],
            "observation_frequency": "DAILY",
        }
        try:
            results.append(
                evaluate(
                    snapshot_reference=snapshot_reference,
                    trigger_rule=rule,
                    observations=[item for local_date in window for item in by_day.get(local_date, [])],
                )
            )
        except ObservationDataError as error:
            needs_review.append(ReviewWindow(window[0], window[-1], str(error)))
        day += timedelta(days=1)

    triggered = [result for result in results if result.outcome is TriggerOutcome.TRIGGER_CANDIDATE]
    return SeasonScan(
        window_days=window_days,
        windows_scanned=len(results) + len(needs_review),
        first_trigger=triggered[0] if triggered else None,
        peak=max(results, key=lambda result: result.observed_value, default=None),
        near_trigger_windows=sum(result.outcome is TriggerOutcome.NEAR_TRIGGER for result in results),
        trigger_spans=[(result.window_start_local, result.window_end_local) for result in triggered],
        needs_review=needs_review,
    )
