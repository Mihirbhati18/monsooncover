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

## Results (2013 to 2025)

| Measure | Result |
|---|---|
| Listed floods caught | **5 of 10** |
| Seasons that paid | 22 of 65 |
| Paid seasons with no listed flood | 14 of 22 |

| Flood | Rain in dataset (2 days) | City strike | Result |
|---|---|---|---|
| Surat 2013 | 360.5 mm | 226.9 mm | Caught |
| Mumbai 2017 | 282.4 mm | 202.8 mm | Caught |
| Mumbai 2019 | 86.8 mm | 202.8 mm | Missed |
| Chennai 2015 | 106.7 mm | 147.6 mm | Missed |
| Chennai 2021 | 62.4 mm | 147.6 mm | Missed |
| Chennai 2023 | 258.2 mm | 147.6 mm | Caught |
| Hyderabad 2016 | 64.0 mm | 88.6 mm | Missed |
| Hyderabad 2020 | 139.8 mm | 88.6 mm | Caught |
| Kochi 2018 | 196.2 mm | 143.9 mm | Caught |
| Kochi 2019 | 97.0 mm | 143.9 mm | Missed |

Three of the five missed floods (Mumbai 2019, Chennai 2015, Chennai 2021) happened in seasons that did pay, but for different rain on different dates. They are still counted as missed.

In the calibration years it caught 1 of 4 floods.

## What this shows

- **The rainfall source is the main weakness.** On 26 July 2005 Mumbai's gauge recorded 944 mm; ERA5 shows 69.6 mm. For Mumbai 2019 the gauge recorded 375.2 mm in a day; the wettest two days in ERA5 around the flood total 86.8 mm. A model that averages rain over a cell about 25 km wide smooths out the short, local storms that flood cities.
- **It paid more often than designed.** A one-in-five-year strike should pay in about 13 of 65 seasons. It paid in 22. Thirteen calibration years are few, and the later years had higher peaks in this dataset. This backtest cannot say why.
- **Changing the settings does not fix it.** Every variation below still catches 5 of 10.

| Setting changed | Floods caught | Seasons paid | Paid with no listed flood |
|---|---|---|---|
| Main result (2 days, 1-in-5) | 5 of 10 | 22 | 14 |
| 1-in-3 strike | 5 of 10 | 35 | 26 |
| 1-in-10 strike | 5 of 10 | 18 | 10 |
| 1-day window | 5 of 10 | 24 | 16 |
| 3-day window | 5 of 10 | 22 | 14 |
| 5-day window | 5 of 10 | 28 | 19 |

**Conclusion:** ERA5 rainfall alone is not good enough to settle this kind of policy. The next step is to repeat the test with gauge-based rainfall.

## Limits

- Ten test floods is a small sample, so 5 of 10 is a rough figure.
- The flood list is incomplete, so "no listed flood" does not prove a payout was wrong.
- Each city is one grid cell, and gauge days (8:30 am to 8:30 am) do not line up exactly with calendar days.

## Reproduce

```bash
cd backend
python -m scripts.run_backtest      # offline, uses the checksummed data
```

`python -m scripts.fetch_rainfall` rebuilds the dataset from [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Contains modified Copernicus Climate Change Service information.

# Second test: gauge-based rainfall

These rules were committed before the gauge data was downloaded.

- **Data:** India Meteorological Department (IMD) daily gridded rainfall, 0.25 degree, built from rain-gauge records ([Pai et al., 2014](https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_Bin.html)). One grid cell per city, the one nearest the city's coordinates. If that cell has no data because it is over the sea, the nearest cell with data is used and named here.
- **Same method:** same flood list, cover periods, two-day window, one-in-five-year strike set from 2000 to 2012, and scoring as the first test.
- **Same years for both:** IMD data ends in 2024, so both sources are scored on 2013 to 2024.
- **Dates:** IMD's daily total covers the 24 hours to 8:30 am on the stated date, so rain can appear a day late. Dates are not shifted; the existing one-day tolerance covers it.
- **Data sharing:** IMD does not allow commercial reproduction without permission, so its rainfall files are not in this repo and are not covered by the MIT license. The repo has a download script and checksums instead.

**Chennai grid cell:** the nearest cell (13.00N, 80.25E) is over the sea and has no data, so the next nearest (13.25N, 80.25E) is used. It was chosen by checking for missing values only.

## Gauge results (2013 to 2024)

| Measure | Weather model (ERA5) | Gauge-based (IMD) |
|---|---|---|
| Listed floods caught | 5 of 10 | **7 of 10** |
| Seasons that paid (design: about 12 of 60) | 21 | **14** |
| Paid seasons with no listed flood | 13 | **6** |

| Flood | ERA5 rain / strike | ERA5 | IMD rain / strike | IMD |
|---|---|---|---|---|
| Surat 2013 | 360.5 / 226.9 | Caught | 358.5 / 247.3 | Caught |
| Mumbai 2017 | 282.4 / 202.8 | Caught | 219.9 / 407.9 | **Missed** |
| Mumbai 2019 | 86.8 / 202.8 | Missed | 437.8 / 407.9 | Caught |
| Chennai 2015 | 106.7 / 147.6 | Missed | 401.6 / 224.2 | Caught |
| Chennai 2021 | 62.4 / 147.6 | Missed | 191.3 / 224.2 | **Missed** |
| Chennai 2023 | 258.2 / 147.6 | Caught | 273.3 / 224.2 | Caught |
| Hyderabad 2016 | 64.0 / 88.6 | Missed | 125.9 / 138.5 | **Missed** |
| Hyderabad 2020 | 139.8 / 88.6 | Caught | 220.0 / 138.5 | Caught |
| Kochi 2018 | 196.2 / 143.9 | Caught | 290.6 / 215.2 | Caught |
| Kochi 2019 | 97.0 / 143.9 | Missed | 232.0 / 215.2 | Caught |

Rain is the wettest two days around the flood, in mm. In the calibration years IMD caught 3 of 4 floods and ERA5 caught 1 of 4.

**Effect of the settings, IMD data:**

| Setting changed | Floods caught | Seasons paid | Paid with no listed flood |
|---|---|---|---|
| Main result (2 days, 1-in-5) | 7 of 10 | 14 | 6 |
| 1-in-3 strike | 8 of 10 | 19 | 10 |
| 1-in-10 strike | 5 of 10 | 7 | 1 |
| 1-day window | 6 of 10 | 11 | 3 |
| 3-day window | 8 of 10 | 17 | 9 |
| 5-day window | 7 of 10 | 15 | 8 |

## What the second test shows

- **Better rainfall data helped more than any setting did.** With ERA5, every setting tried caught 5 of 10. With gauge data the settings matter: a lower strike catches more floods and pays more often without one.
- **The payout rate is close to the design** with IMD: 14 of 60 seasons, against about 12 expected.
- **Basis risk remains.** Two of the three misses came close to the strike (Hyderabad 2016 and Chennai 2021). Mumbai 2017 did not: the Santacruz gauge recorded 331.4 mm in a day, but the grid cell shows 219.9 mm over two days.
- **The sample is small.** Two more floods out of ten is encouraging, not proof. The main result stays at the settings chosen in advance, even though two variations scored 8 of 10.

To reproduce: `python -m scripts.fetch_imd_rainfall` (about 640 MB of downloads, keeps under 2 MB), then `python -m scripts.run_gauge_backtest`.

Reference: Pai D.S. et al. (2014), Development of a new high spatial resolution (0.25° × 0.25°) long period (1901-2010) daily gridded rainfall data set over India, MAUSAM 65(1), 1-18.
