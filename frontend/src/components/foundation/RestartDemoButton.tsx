import { useEffect, useState } from 'react'
import { api } from '../../services/api'

/** Shown only on the shared live demo, where an earlier visitor may have finished the steps. */
export function RestartDemoButton() {
  const [available, setAvailable] = useState(false)
  const [state, setState] = useState<'idle' | 'working' | 'failed'>('idle')

  useEffect(() => {
    let current = true
    api
      .getDemoStatus()
      .then((status) => {
        if (current) setAvailable(status.public_demo)
      })
      .catch(() => {
        // Without a status the button simply stays hidden.
      })
    return () => {
      current = false
    }
  }, [])

  if (!available) return null

  async function restart() {
    if (!window.confirm('Restart the demo? This clears everyone’s progress in it.')) return
    setState('working')
    try {
      await api.restartDemo()
      window.location.assign('/')
    } catch {
      setState('failed')
    }
  }

  return (
    <button
      type="button"
      onClick={restart}
      disabled={state === 'working'}
      className="rounded-lg border border-cyan/30 px-3 py-1.5 text-xs font-semibold text-cyan transition-colors hover:border-cyan/60 disabled:opacity-40"
    >
      {state === 'working' ? 'Restarting…' : state === 'failed' ? 'Failed, try again' : 'Restart demo'}
    </button>
  )
}
