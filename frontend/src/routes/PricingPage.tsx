import { useEffect, useState } from 'react'
import { SourceReference } from '../components/data-integrity/SourceReference'
import { LazyPricingTradeoffChart } from '../components/finance/lazyVisuals'
import { PageIntro } from '../components/foundation/PageIntro'
import { api } from '../services/api'
import type { PricingCurve } from '../services/types'

const INPUT_CLASS =
  'mt-1.5 h-10 w-full rounded-lg border border-white/10 bg-deep/65 px-3 text-sm text-slate-200 outline-none focus:border-cyan/50'

function rupees(value: string): string {
  return `₹${Number(value).toLocaleString('en-IN')}`
}

function plural(count: number, noun: string): string {
  return `${count} ${noun}${count === 1 ? '' : 's'}`
}

export function PricingPage() {
  const [scope, setScope] = useState('All cities')
  const [sumInsured, setSumInsured] = useState('40000')
  const [loading, setLoading] = useState(30)
  const [threshold, setThreshold] = useState(5)
  const [curve, setCurve] = useState<PricingCurve | null>(null)
  const [error, setError] = useState<string | null>(null)

  const amount = Number(sumInsured)
  const amountIsValid = sumInsured !== '' && amount >= 1000 && amount <= 10_000_000

  useEffect(() => {
    if (!amountIsValid) return
    let current = true
    // Waits for typing or dragging to settle, and ignores late replies.
    const timer = setTimeout(() => {
      api
        .getPricingCurve({ scope, sum_insured: sumInsured, loading: String(loading / 100) })
        .then((result) => {
          if (!current) return
          setCurve(result)
          setError(null)
        })
        .catch((caught: unknown) => {
          if (current) setError(caught instanceof Error ? caught.message : 'Could not load the estimate')
        })
    }, 200)
    return () => {
      current = false
      clearTimeout(timer)
    }
  }, [scope, sumInsured, loading, amountIsValid])

  const point = curve?.points.find((item) => item.return_period_years === threshold)

  return (
    <div className="space-y-6">
      <PageIntro
        eyebrow="Backtest-based estimate"
        title="Pricing"
        description="See how the payout threshold changes the premium, the floods it catches and how often it pays when no flood was listed."
        classification="DERIVED"
        timestamp="IMD rainfall to 2024"
      />

      <p className="rounded-xl border border-amber/25 bg-amber/8 p-4 text-sm leading-6 text-amber">
        This is an estimate for learning, not an insurance quote. Only a licensed insurer can set a
        price. Nothing here changes a policy, loan or claim.
      </p>

      <section className="surface-card p-5 sm:p-6" aria-labelledby="pricing-controls-heading">
        <h2 id="pricing-controls-heading" className="section-title">
          Choose the cover
        </h2>
        <div className="mt-5 grid gap-5 sm:grid-cols-3">
          <label className="block">
            <span className="text-xs font-semibold text-slate-400">City</span>
            <select value={scope} onChange={(event) => setScope(event.target.value)} className={INPUT_CLASS}>
              {(curve?.available_scopes ?? [scope]).map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-xs font-semibold text-slate-400">Payout amount (₹)</span>
            <input
              type="number"
              min={1000}
              max={10_000_000}
              step={1000}
              value={sumInsured}
              onChange={(event) => setSumInsured(event.target.value)}
              aria-invalid={!amountIsValid}
              className={INPUT_CLASS}
            />
          </label>
          <label className="block">
            <span className="text-xs font-semibold text-slate-400">Added for insurer costs and risk: {loading}%</span>
            <input
              type="range"
              min={0}
              max={100}
              step={5}
              value={loading}
              onChange={(event) => setLoading(Number(event.target.value))}
              className="mt-4 w-full accent-cyan"
            />
          </label>
        </div>
        {!amountIsValid ? (
          <p role="alert" className="mt-3 text-xs text-danger">
            Enter an amount from ₹1,000 to ₹1,00,00,000.
          </p>
        ) : null}

        <label className="mt-6 block">
          <span className="text-sm font-semibold text-slate-200">
            Payout threshold: rain this heavy about once in {threshold} years
          </span>
          <input
            type="range"
            min={2}
            max={12}
            value={threshold}
            onChange={(event) => setThreshold(Number(event.target.value))}
            aria-valuetext={`Once in ${threshold} years`}
            className="mt-3 w-full accent-cyan"
          />
          <span className="flex justify-between text-xs text-slate-500">
            <span>Pays more often</span>
            <span>Pays less often</span>
          </span>
        </label>
      </section>

      {error ? (
        <p role="alert" className="rounded-2xl border border-danger/25 bg-danger/7 p-5 text-sm text-danger">
          {error}
        </p>
      ) : null}

      {!curve && !error ? (
        <div role="status" aria-label="Loading pricing estimate" className="surface-card h-40 animate-pulse" />
      ) : null}

      {curve && point ? (
        <>
          <section aria-label="Estimate" className="grid gap-4 sm:grid-cols-3">
            {[
              [
                'Estimated premium per season',
                rupees(point.premium),
                `Likely between ${rupees(point.premium_low)} and ${rupees(point.premium_high)}`,
              ],
              [
                'Listed floods caught',
                `${point.floods_caught} of ${point.floods}`,
                `Tested on ${curve.test_years[0]} to ${curve.test_years[1]}`,
              ],
              [
                'Payouts with no listed flood',
                String(point.payouts_without_listed_flood),
                `Paid in ${point.seasons_paid} of ${plural(point.seasons, 'season')}`,
              ],
            ].map(([label, value, detail]) => (
              <div key={label} className="surface-card p-5">
                <p className="text-xs font-semibold text-slate-400">{label}</p>
                <p className="mt-2 text-3xl font-semibold text-white">{value}</p>
                <p className="mt-2 text-xs leading-5 text-slate-400">{detail}</p>
              </div>
            ))}
          </section>

          <section className="surface-card p-5 sm:p-6" aria-labelledby="tradeoff-heading">
            <h2 id="tradeoff-heading" className="section-title">
              The trade-off
            </h2>
            <p className="mb-5 mt-2 max-w-3xl text-sm leading-6 text-slate-400">
              A lower threshold catches more floods, but it also pays more often when no flood was
              listed, which raises the premium. The dashed line is your choice.
            </p>
            <LazyPricingTradeoffChart points={curve.points} selected={threshold} />

            <details className="mt-5">
              <summary className="cursor-pointer text-sm font-semibold text-cyan">Show the numbers as a table</summary>
              <div className="mt-3 overflow-x-auto">
                <table className="w-full min-w-lg text-left text-xs text-slate-300">
                  <thead className="text-slate-400">
                    <tr>
                      {['Once in', 'Premium', 'Floods caught', 'No listed flood', 'Seasons paid'].map((heading) => (
                        <th key={heading} scope="col" className="py-2 pr-4 font-semibold">
                          {heading}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="tabular-nums">
                    {curve.points.map((row) => (
                      <tr key={row.return_period_years} className="border-t border-white/6">
                        <th scope="row" className="py-2 pr-4 font-normal">{row.return_period_years} years</th>
                        <td className="py-2 pr-4">{rupees(row.premium)}</td>
                        <td className="py-2 pr-4">{row.floods_caught} of {row.floods}</td>
                        <td className="py-2 pr-4">{row.payouts_without_listed_flood}</td>
                        <td className="py-2 pr-4">{row.seasons_paid} of {row.seasons}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          </section>

          <div className="grid gap-6 lg:grid-cols-2">
            <section className="surface-card p-5 sm:p-6" aria-labelledby="working-heading">
              <h2 id="working-heading" className="section-title">
                How the premium is worked out
              </h2>
              <ol className="mt-4 space-y-2 text-sm leading-6 text-slate-400">
                <li>Paid in {point.seasons_paid} of {plural(point.seasons, 'test season')}.</li>
                <li>
                  {rupees(curve.sum_insured)} × {point.seasons_paid}/{point.seasons} = {rupees(point.expected_payout)} average payout per season.
                </li>
                <li>
                  Plus {Math.round(Number(curve.loading) * 100)}% for costs and risk = {rupees(point.premium)}.
                </li>
              </ol>
              <h3 className="mt-5 text-xs font-semibold text-slate-300">Rain needed in two days</h3>
              <ul className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-sm text-slate-400">
                {Object.entries(point.strikes_mm).map(([city, strike]) => (
                  <li key={city}>
                    {city}: {strike} mm
                  </li>
                ))}
              </ul>
            </section>

            <section className="surface-card p-5 sm:p-6" aria-labelledby="limits-heading">
              <h2 id="limits-heading" className="section-title">
                What to keep in mind
              </h2>
              <ul className="mt-4 list-disc space-y-2 pl-5 text-sm leading-6 text-slate-400">
                <li>
                  The price range is wide because there are only {plural(point.seasons, 'season')} and{' '}
                  {plural(point.floods, 'listed flood')} to learn from.
                </li>
                <li>A bad year can hit several cities at once, so the real range is wider still.</li>
                <li>The flood list is incomplete. A payout with no listed flood may still have been a real one.</li>
                <li>
                  The backtest was designed around once in {curve.designed_return_period_years} years. Picking
                  another threshold because it scores better here would be hindsight.
                </li>
              </ul>
            </section>
          </div>

          <SourceReference
            classification="DERIVED"
            label="India Meteorological Department daily gridded rainfall"
            detail="Built from rain-gauge records. Pai et al. (2014), MAUSAM 65(1). Thresholds were set on 2000 to 2012 and tested on later years."
          />
        </>
      ) : null}
    </div>
  )
}
