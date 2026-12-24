"""Runs the gauge backtest at a range of payout thresholds.

    python -m scripts.fetch_imd_rainfall   # once, needs internet access
    python -m scripts.build_pricing_curve

Writes data/backtest/pricing_curve.json, which the pricing page reads. Only
summary counts are written, never IMD's rainfall records.
"""

import json

from app.modules.backtest.engine import IMD, comparison_config, load_events, load_observations, run_backtest, summarize
from app.modules.pricing.engine import ALL_CITIES, CURVE_PATH

RETURN_PERIODS = range(2, 13)
KEPT = ("seasons", "seasons_paid", "floods", "floods_caught", "payouts_without_listed_flood")


def build(observations: dict, return_periods=RETURN_PERIODS) -> dict:
    config, events = comparison_config(), load_events()
    scopes: dict[str, list[dict]] = {ALL_CITIES: [], **{city: [] for city in config["cities"]}}
    for years in return_periods:
        cities = run_backtest({**config, "return_period_years": years}, events, observations)["cities"]
        for scope, rows in scopes.items():
            selected = [city for city in cities if scope in (ALL_CITIES, city["city"])]
            summary = summarize(selected, "test")
            rows.append(
                {
                    "return_period_years": years,
                    "strikes_mm": {city["city"]: city["strike_mm"] for city in selected},
                    **{key: summary[key] for key in KEPT},
                }
            )
    return {
        "source": IMD.key,
        "test_years": config["test_years"],
        "designed_return_period_years": config["return_period_years"],
        "scopes": scopes,
    }


def main() -> None:
    config = comparison_config()
    curve = build({city: load_observations(city, config, IMD) for city in config["cities"]})
    CURVE_PATH.write_text(json.dumps(curve, indent=2) + "\n", encoding="utf-8", newline="\n")
    for row in curve["scopes"][ALL_CITIES]:
        print({key: row[key] for key in ("return_period_years", *KEPT)})


if __name__ == "__main__":
    main()
