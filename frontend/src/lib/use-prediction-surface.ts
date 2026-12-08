import * as React from 'react'
import { fetchPredictionSurface, type PredictionSurface, type PredictionTarget } from '@/lib/api'

export interface PredictionSurfaceState {
  data: PredictionSurface | null
  status: 'loading' | 'live' | 'offline'
  error: string | null
  reload: () => void
}

const TIMEOUT_MS = 20000

/** Live trained prediction surface, with a soft offline state. */
export function usePredictionSurface(target: PredictionTarget): PredictionSurfaceState {
  const [nonce, setNonce] = React.useState(0)
  const [state, setState] = React.useState<Omit<PredictionSurfaceState, 'reload'>>({
    data: null,
    status: 'loading',
    error: null,
  })

  React.useEffect(() => {
    const controller = new AbortController()
    const timer = window.setTimeout(() => controller.abort(), TIMEOUT_MS)
    let active = true
    setState((current) => ({ ...current, status: 'loading', error: null }))

    fetchPredictionSurface(target, controller.signal)
      .then((data) => {
        if (active) setState({ data, status: 'live', error: null })
      })
      .catch((error: unknown) => {
        if (!active) return
        const message = error instanceof Error ? error.message : 'The API could not be reached.'
        setState({ data: null, status: 'offline', error: message })
      })
      .finally(() => window.clearTimeout(timer))

    return () => {
      active = false
      window.clearTimeout(timer)
      controller.abort()
    }
  }, [target, nonce])

  return { ...state, reload: () => setNonce((value) => value + 1) }
}
