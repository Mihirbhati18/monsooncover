"""Scores ERA5 and IMD rainfall on the same years and floods.

    python -m scripts.fetch_imd_rainfall   # once, needs internet access
    python -m scripts.run_gauge_backtest

Writes data/backtest/gauge_results.json.
"""

import json

from app.modules.backtest.engine import DATA_ROOT, ERA5, IMD, comparison_config, load_events, load_observations, run_backtest
from scripts.run_backtest import SENSITIVITY


def main() -> None:
    config, events = comparison_config(), load_events()
    results = {}
    for source in (ERA5, IMD):
        observations = {city: load_observations(city, config, source) for city in config["cities"]}
        results[source.key] = run_backtest(config, events, observations)
        results[source.key]["sensitivity"] = [
            {**change, **run_backtest({**config, **change}, events, observations)["test"]} for change in SENSITIVITY
        ]

    path = DATA_ROOT / "backtest" / "gauge_results.json"
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n")

    for key, result in results.items():
        print(f"== {key}")
        for city in result["cities"]:
            for event in city["events"]:
                print(f"  {event['event_id']:<15} {event['period']:<11} {event['event_peak_mm']:>6} / {event['strike_mm']:>6} mm  {'CAUGHT' if event['caught'] else 'missed'}  season paid: {event['season_paid']}")
        print("  test       ", result["test"])
        print("  calibration", result["calibration"])
        for row in result["sensitivity"]:
            print("  sensitivity", row)


if __name__ == "__main__":
    main()
