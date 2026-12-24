"""Illustrative premium estimate from the gauge backtest.

This is a teaching tool, not an insurer quote. Actuarial pricing is out of
scope (§8.4) and the Risk Engine must never set a price (§7.1), so this
module is separate: it reads a frozen backtest summary, never a borrower,
loan or policy, and writes nothing.

    expected payout = sum insured x share of test seasons that paid
    premium         = expected payout x (1 + loading)
"""

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache

from app.modules.backtest.engine import DATA_ROOT

CURVE_PATH = DATA_ROOT / "backtest" / "pricing_curve.json"
ALL_CITIES = "All cities"
Z_95 = Decimal("1.96")


@dataclass(frozen=True)
class PricedPoint:
    return_period_years: int
    strikes_mm: dict[str, str]
    seasons: int
    seasons_paid: int
    floods: int
    floods_caught: int
    payouts_without_listed_flood: int
    expected_payout: Decimal
    premium: Decimal
    premium_low: Decimal
    premium_high: Decimal


@lru_cache
def load_curve() -> dict:
    return json.loads(CURVE_PATH.read_text(encoding="utf-8"))


def wilson_interval(successes: int, trials: int) -> tuple[Decimal, Decimal]:
    """95% interval for a proportion; unlike the simple formula it stays
    sensible for small samples and for zero payouts."""

    n = Decimal(trials)
    share = Decimal(successes) / n
    z2 = Z_95 * Z_95
    centre = (share + z2 / (2 * n)) / (1 + z2 / n)
    margin = Z_95 * (share * (1 - share) / n + z2 / (4 * n * n)).sqrt() / (1 + z2 / n)
    return max(Decimal("0"), centre - margin), min(Decimal("1"), centre + margin)


def _rupees(value: Decimal) -> Decimal:
    return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def price_curve(*, scope: str, sum_insured: Decimal, loading: Decimal) -> list[PricedPoint]:
    points = []
    for row in load_curve()["scopes"][scope]:
        share = Decimal(row["seasons_paid"]) / Decimal(row["seasons"])
        low, high = wilson_interval(row["seasons_paid"], row["seasons"])
        points.append(
            PricedPoint(
                **row,
                expected_payout=_rupees(sum_insured * share),
                premium=_rupees(sum_insured * share * (1 + loading)),
                premium_low=_rupees(sum_insured * low * (1 + loading)),
                premium_high=_rupees(sum_insured * high * (1 + loading)),
            )
        )
    return points
