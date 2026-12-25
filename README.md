# MonsoonCover

[![CI](https://github.com/Mihirbhati18/monsooncover/actions/workflows/ci.yml/badge.svg)](https://github.com/Mihirbhati18/monsooncover/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)

Climate-risk infrastructure for MSME lending. Built for the Innovation Unbound Hackathon.

**[Try the live demo](https://monsooncover-demo.onrender.com)**: click a demo account, no sign-up. It runs on a free host, so the first visit can take a minute to wake up.

![Demo: rain crosses the threshold, the insurer decides, the payout is matched, and the pricing page shows the trade-off](./docs/images/demo.gif)

Small businesses in India often take working-capital loans right before the monsoon, and a bad rainfall season can wipe out their ability to repay. MonsoonCover links a loan to a **parametric climate policy**: if a measured rainfall event crosses a contractual threshold, the platform raises a trigger, sends an evidence packet to the insurer for review, and reconciles the payout against the loan.

The core idea is **evidence-gated**: nothing is auto-paid. Every number shown in the UI traces back to a registered dataset and a calculation trace, and every decision is recorded against the person who made it.

## What it does

- **Climate risk assessment**: computes a borrower's exposure from a registered rainfall dataset and shows the methodology beside the result. Policy eligibility runs in a separate engine that never reads exposure.
- **Trigger detection**: replays a historical rainfall event and checks it against the policy strike (for example 184 mm against a 160 mm strike) with a full calculation trace.
- **Insurer review**: role-based sandbox where only the insurer can approve or reject a trigger. The server refuses the action for any other role.
- **Reconciliation**: three ordered steps that the server enforces even if the UI is bypassed, ending with lender and insurer amounts matched.
- **Pricing estimate**: a slider shows how the payout threshold changes the estimated premium, floods caught and payouts with no listed flood. It uses the backtest below and is [not a quote](./docs/PRICING.md).
- **Audit trail**: every action is linked by a correlation ID, with idempotent replays so a repeated request can't double-post.

## Does the trigger work? Backtest on real rainfall history

I ran the trigger engine on daily rainfall for five Indian cities, using two data sources. Payout thresholds were set from 2000 to 2012, then tested on 2013 to 2024. For each source, the rules were committed before its full dataset was downloaded.

| Test years, 2013 to 2024 | Weather model (ERA5) | Rain gauges (IMD grid) |
|---|---|---|
| Documented floods caught | 5 of 10 | **7 of 10** |
| Seasons that paid, of 60 | 21 | **14** |
| Paid seasons with no listed flood | 13 | **6** |

**What I learned:** the choice of rainfall data mattered more than tuning the rule. On 26 July 2005 a Mumbai gauge recorded 944 mm while the weather model shows 69.6 mm. Even with gauges, the trigger missed three floods. This gap between the index and the real loss is called **basis risk**, and it is the main problem with this kind of insurance. Ten floods is a small sample. Method, every miss and limits: [`docs/BACKTEST.md`](./docs/BACKTEST.md).

![Pricing page: a slider sets the payout threshold and shows the estimated premium, floods caught and payouts with no listed flood](./docs/images/pricing.jpg)

## Tech stack

| Layer | Tech |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, Alembic, Pydantic, JWT auth |
| Database | SQLite for local runs, PostgreSQL 17 verified |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Recharts, Leaflet |
| Tests | pytest (199 backend tests, run on SQLite and PostgreSQL), Vitest + Testing Library (77 frontend tests), GitHub Actions CI |

## Run it with Docker

```bash
docker compose up --build     # http://localhost:8080
```

Click a demo account to sign in. Hosting notes: [`docs/DEPLOY.md`](./docs/DEPLOY.md).

![Events page: a rainfall event crosses the threshold and is sent for insurer review](./docs/images/trigger.jpg)

## Run it without Docker

Full walkthrough with demo accounts: [`RUN_DEMO.md`](./RUN_DEMO.md).

```bash
# backend
cd backend
python -m venv .venv
.venv/Scripts/activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
python -m scripts.seed_demo --reset
uvicorn app.main:app --port 8000
```

```bash
# frontend
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

## Honest limits

- The rainfall in the **demo app** is synthetic, generated for this project, and the UI labels it `SIMULATED`. The backtest and the Pricing page use real-world rainfall data.
- 10 of 13 settlement-critical fields are simulated because no real insurer term sheet was available. [`evidence/sources.md`](./evidence/sources.md) records which ones and why.
- MonsoonCover is a prototype. It is not a lender, insurer or payment service, and no lender or insurer named in the demo is a partner.

## Docs

- [`MONSOONCOVER_SPEC.md`](./MONSOONCOVER_SPEC.md): product scope, roles, evidence rules and architecture
- [`RUN_DEMO.md`](./RUN_DEMO.md): step-by-step demo path
- [`CONTRIBUTING.md`](./CONTRIBUTING.md): branch and PR workflow

## Author

Built by **Mihir Bhati** ([@Mihirbhati18](https://github.com/Mihirbhati18)).

## License

[MIT](./LICENSE) for the code. Rainfall data keeps its own terms: ERA5 via Open-Meteo is CC BY 4.0, and IMD data is not included in this repo.
