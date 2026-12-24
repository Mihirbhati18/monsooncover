import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import App from '../App'
import { signInForTests, stubApi, stubApiFailure } from '../test/apiStub'

const point = (years: number, paid: number, caught: number, unlisted: number, premium: string) => ({
  return_period_years: years,
  strikes_mm: { Mumbai: '407.9' },
  seasons: 60,
  seasons_paid: paid,
  floods: 10,
  floods_caught: caught,
  payouts_without_listed_flood: unlisted,
  expected_payout: '9333',
  premium,
  premium_low: '7500',
  premium_high: '18500',
})

const CURVE = {
  scope: 'All cities',
  available_scopes: ['All cities', 'Mumbai'],
  test_years: [2013, 2024],
  designed_return_period_years: 5,
  sum_insured: '40000',
  loading: '0.3',
  points: [point(2, 27, 9, 18, '23400'), point(5, 14, 7, 6, '12133'), point(12, 7, 5, 1, '6067')],
}

function renderPage() {
  return render(
    <MemoryRouter initialEntries={['/pricing']}>
      <App />
    </MemoryRouter>,
  )
}

describe('pricing page', () => {
  beforeEach(() => {
    signInForTests()
    stubApi({ '/api/v1/pricing/curve': CURVE })
  })

  it('opens on the threshold the backtest was designed around', async () => {
    renderPage()
    const estimate = await screen.findByRole('region', { name: 'Estimate' })

    expect(estimate).toHaveTextContent('₹12,133')
    expect(estimate).toHaveTextContent('7 of 10')
  })

  it('says it is not a quote', () => {
    renderPage()

    expect(screen.getByText(/not an insurance quote/)).toBeVisible()
  })

  it('updates the estimate when the threshold moves', async () => {
    renderPage()
    const estimate = await screen.findByRole('region', { name: 'Estimate' })
    fireEvent.change(screen.getByRole('slider', { name: /Payout threshold/ }), { target: { value: '2' } })

    expect(estimate).toHaveTextContent('₹23,400')
    expect(estimate).toHaveTextContent('9 of 10')
  })

  it('asks the server to reprice when the city changes', async () => {
    renderPage()
    await screen.findByRole('region', { name: 'Estimate' })
    fireEvent.change(screen.getByRole('combobox', { name: 'City' }), { target: { value: 'Mumbai' } })

    await waitFor(() =>
      expect(vi.mocked(fetch).mock.calls.some(([url]) => String(url).includes('scope=Mumbai'))).toBe(true),
    )
  })

  it('rejects an amount outside the allowed range without calling the server', async () => {
    renderPage()
    await screen.findByRole('region', { name: 'Estimate' })
    const calls = vi.mocked(fetch).mock.calls.length
    fireEvent.change(screen.getByRole('spinbutton', { name: /Payout amount/ }), { target: { value: '5' } })

    expect(screen.getByRole('alert')).toHaveTextContent('Enter an amount')
    await new Promise((resolve) => setTimeout(resolve, 300))
    expect(vi.mocked(fetch).mock.calls).toHaveLength(calls)
  })

  it('shows an error when the estimate cannot load', async () => {
    renderPage()
    await screen.findByRole('region', { name: 'Estimate' })
    stubApiFailure(500, 'Backend unavailable')
    fireEvent.change(screen.getByRole('combobox', { name: 'City' }), { target: { value: 'Mumbai' } })

    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable')
  })
})
