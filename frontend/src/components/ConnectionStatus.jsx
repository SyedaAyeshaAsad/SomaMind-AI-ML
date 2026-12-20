import { useEffect, useState } from 'react'
import { getCoachHealth } from '../services/wellnessCoachApi.js'
import { getHealth } from '../services/api.js'

export default function ConnectionStatus({service}) {
  const [attempt, setAttempt] = useState(0)
  const [result, setResult] = useState({ status: 'checking', attempt: 0 })
  const status = result.attempt === attempt ? result.status : 'checking'
  useEffect(() => {
    const controller = new AbortController()
    const healthCheck=service==='coach'?getCoachHealth:getHealth
    healthCheck({ signal: controller.signal })
      .then(() => { if (!controller.signal.aborted) setResult({ status: 'online', attempt }) })
      .catch(() => { if (!controller.signal.aborted) setResult({ status: 'offline', attempt }) })
    return () => controller.abort()
  }, [attempt,service])
  const name=service==='coach'?'Coach':'Insights'
  const labels = { checking: `${name}: connecting…`, online: `${name}: connected`, offline: `${name}: unavailable` }
  return <div className="sm2-connection">
    <span className={`sm2-status sm2-status--${status}`} role="status"><span aria-hidden="true" className="sm2-status-dot" />{labels[status]}</span>
    {status === 'offline' && <button className="sm2-retry" onClick={() => setAttempt(n => n + 1)}>Retry</button>}
  </div>
}
