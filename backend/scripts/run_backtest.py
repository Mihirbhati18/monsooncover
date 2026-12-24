"""Runs the rainfall backtest offline and writes data/backtest/results.json.

    python -m scripts.run_backtest
"""

import json

from app.modules.backtest.engine import DATA_ROOT, load_config, load_events, load_observations, run_backtest

# Reported beside the headline to show how much it depends on the settings.
SENSITIVITY = [
    {"return_period_years": 3},
    {"return_period_years": 10},
    {"window_days": 1},
    {"window_days": 3},
    {"window_days": 5},
]


def main() -> None:
    config, events = load_config(), load_events()
    observations = {city: load_observations(city, config) for city in config["cities"]}

    results = run_backtest(config, events, observations)
    results["sensitivity"] = [
        {**change, **run_backtest({**config, **change}, events, observations)["test"]} for change in SENSITIVITY
    ]
    path = DATA_ROOT / "backtest" / "results.json"
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n")

    for city in results["cities"]:
        print(f"{city['city']}: strike {city['strike_mm']} mm")
        for event in city["events"]:
            print(f"  {event['event_id']:<15} {event['period']:<11} {event['event_peak_mm']:>6} mm  {'CAUGHT' if event['caught'] else 'missed'}  season paid: {event['season_paid']}")
    print("test       ", results["test"])
    print("calibration", results["calibration"])
    for row in results["sensitivity"]:
        print("sensitivity", row)


if __name__ == "__main__":
    main()
