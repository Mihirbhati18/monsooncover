import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { signInForTests, signOutForTests, stubApi } from './test/apiStub'

function renderApp() {
  return render(
    <MemoryRouter initialEntries={['/borrower']}>
      <App />
    </MemoryRouter>,
  )
}

function restartCalls() {
  return vi.mocked(fetch).mock.calls.filter(([url]) => String(url).endsWith('/demo/restart'))
}

describe('public demo', () => {
  beforeEach(signInForTests)
  afterEach(() => vi.restoreAllMocks())

  it('signs a visitor in with one click', async () => {
    signOutForTests()
    stubApi({ '/api/v1/auth/login': { access_token: 'token' } })
    renderApp()
    await userEvent.click(screen.getByRole('button', { name: 'Sign in as lender@demo.monsooncover.local' }))

    expect(await screen.findByRole('button', { name: 'Sign out' })).toBeVisible()
  })

  it('hides the restart button outside the public demo', async () => {
    stubApi({ '/api/v1/demo': { public_demo: false } })
    renderApp()
    await screen.findByText('Signed in as lender')

    expect(screen.queryByRole('button', { name: 'Restart demo' })).not.toBeInTheDocument()
  })

  it('does nothing when the visitor cancels a restart', async () => {
    stubApi({ '/api/v1/demo': { public_demo: true } })
    vi.spyOn(window, 'confirm').mockReturnValue(false)
    renderApp()
    await userEvent.click(await screen.findByRole('button', { name: 'Restart demo' }))

    expect(restartCalls()).toHaveLength(0)
  })

  it('says so when a restart fails', async () => {
    stubApi({
      '/api/v1/demo': { public_demo: true },
      '/api/v1/demo/restart': new Response('{}', { status: 500 }),
    })
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    renderApp()
    await userEvent.click(await screen.findByRole('button', { name: 'Restart demo' }))

    expect(await screen.findByRole('button', { name: 'Failed, try again' })).toBeVisible()
    expect(restartCalls()).toHaveLength(1)
  })
})
