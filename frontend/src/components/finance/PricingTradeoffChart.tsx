import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { PricedPoint } from '../../services/types'

// Checked for colour-blind separation and contrast on the panel surface.
const CAUGHT_COLOR = '#159dd8'
const UNLISTED_COLOR = '#c98500'

function TradeoffTooltip({
  active,
  payload,
}: {
  active?: boolean
  payload?: Array<{ payload: PricedPoint }>
}) {
  if (!active || !payload?.length) return null
  const point = payload[0].payload

  return (
    <div className="rounded-lg border border-white/12 bg-panel px-3 py-2 text-xs shadow-lg shadow-black/40">
      <p className="font-semibold text-slate-200">1-in-{point.return_period_years}-year threshold</p>
      <p className="mt-1 text-slate-400">
        {point.floods_caught} of {point.floods} listed floods caught
      </p>
      <p className="text-slate-400">{point.payouts_without_listed_flood} payouts with no listed flood</p>
    </div>
  )
}

export function PricingTradeoffChart({ points, selected }: { points: PricedPoint[]; selected: number }) {
  return (
    <div>
      <ul className="flex flex-wrap gap-x-5 gap-y-1 text-xs text-slate-400">
        {[
          ['Listed floods caught', CAUGHT_COLOR],
          ['Payouts with no listed flood', UNLISTED_COLOR],
        ].map(([label, color]) => (
          <li key={label} className="flex items-center gap-2">
            <span aria-hidden="true" className="h-0.5 w-4 rounded" style={{ background: color }} />
            {label}
          </li>
        ))}
      </ul>
      <div aria-hidden="true" className="mt-3 h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 8, right: 12, bottom: 20, left: 0 }}>
            <CartesianGrid vertical={false} stroke="rgba(255,255,255,0.06)" />
            <XAxis
              dataKey="return_period_years"
              type="number"
              domain={['dataMin', 'dataMax']}
              ticks={points.map((point) => point.return_period_years)}
              tick={{ fill: '#94a3b8', fontSize: 11 }}
              axisLine={{ stroke: 'rgba(255,255,255,0.08)' }}
              tickLine={false}
              label={{ value: 'Payout threshold: once in … years', position: 'insideBottom', offset: -12, fill: '#94a3b8', fontSize: 11 }}
            />
            <YAxis
              width={32}
              allowDecimals={false}
              tick={{ fill: '#94a3b8', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip cursor={{ stroke: 'rgba(255,255,255,0.18)' }} content={<TradeoffTooltip />} />
            <ReferenceLine x={selected} stroke="rgba(255,255,255,0.45)" strokeDasharray="4 4" />
            <Line type="linear" dataKey="floods_caught" stroke={CAUGHT_COLOR} strokeWidth={2} dot={{ r: 4, fill: CAUGHT_COLOR, stroke: '#132436', strokeWidth: 2 }} activeDot={{ r: 6 }} isAnimationActive={false} />
            <Line type="linear" dataKey="payouts_without_listed_flood" stroke={UNLISTED_COLOR} strokeWidth={2} dot={{ r: 4, fill: UNLISTED_COLOR, stroke: '#132436', strokeWidth: 2 }} activeDot={{ r: 6 }} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
