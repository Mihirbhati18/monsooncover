# Rainfall backtest

**Question:** if this policy had been running, would it have paid in the seasons when the city flooded?

## Method

The settings and flood list below were committed before the full rainfall history was downloaded. One check had been made earlier: 24 to 29 July 2005 in Mumbai, to confirm the source worked. It showed far less rain than the gauge did, which is why strikes are set per city instead of using one fixed number.

1. **Rainfall:** daily ERA5 totals from Open-Meteo for five cities, 2000 to 2025, cover-period days only. ERA5 is a weather-model reconstruction, **not a rain gauge**. One model is used throughout so the source does not change between years.
2. **Cover period:** June to October. For Chennai, October to December, because its main rains come from the north-east monsoon.
3. **Strike:** set separately for each city from 2000 to 2012 only. It is the level that the season's wettest two days exceeded about once in five years (the 80th percentile of the seasonal peaks, linear interpolation, rounded to 0.1 mm). The flood list is not used to set it.
4. **Test:** the strike is then applied, unchanged, to 2013 to 2025. Headline results use these years only.
5. **Engine:** each season goes through the same ingestion checks and Trigger Engine as the app, using the rolling season scan.

## Scoring

- **Caught:** a two-day window that reached the strike overlaps the flood dates, allowing one day either side.
- **Missed:** no such window.
- **Payout without a listed flood:** a season that paid in a city with no listed flood that season.

## Flood list

[`flood_events.csv`](../data/backtest/flood_events.csv) has 14 floods, each with dates and a source: 4 in the calibration years and 10 in the test years. It covers widely reported floods and is not a complete record, so a payout without a listed flood may still have been a real local flood. Two Surat floods came mainly from dam releases, which a city rainfall trigger is not designed to detect. They stay in because the borrower would have been flooded all the same.
