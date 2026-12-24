# Pricing estimate

The Pricing page shows what a payout threshold might cost and what it would have caught. **It is a learning tool, not an insurance quote.** The spec puts actuarial pricing out of scope, so this module reads a frozen backtest summary, never touches a borrower, loan or policy, and writes nothing.

## Formula

```text
expected payout = payout amount x (test seasons that paid / all test seasons)
premium         = expected payout x (1 + loading)
```

At the threshold chosen before the backtest (once in 5 years), 14 of 60 seasons paid. For a Rs 40,000 payout: 40,000 x 14/60 = 9,333, plus 30% = **Rs 12,133**.

- **Threshold:** each city's strike is set from 2000 to 2012 rainfall, then tested on 2013 to 2024. See [BACKTEST.md](BACKTEST.md).
- **Loading:** covers an insurer's costs and risk. The 30% default is an assumption, not an industry figure.
- **Range:** a 95% Wilson interval on the share of seasons that paid. It treats seasons as independent. One wet year can hit several cities, so the real range is wider.

## Rebuild the data

```bash
cd backend
python -m scripts.fetch_imd_rainfall
python -m scripts.build_pricing_curve
```

The committed `pricing_curve.json` holds summary counts and thresholds, not IMD rainfall records.
