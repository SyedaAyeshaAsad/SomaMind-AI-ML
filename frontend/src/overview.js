export const METRICS = [
  { key: 'daily_steps', label: 'Daily steps', unit: 'steps', digits: 0, color: '#347b60' },
  { key: 'sleep_score', label: 'Sleep score', unit: 'points', digits: 1, color: '#5579a8' },
  { key: 'stress_score', label: 'Stress score', unit: 'points', digits: 1, color: '#ad692e' },
]
const MS_PER_DAY = 86400000
export function dayNumber(date) { return Date.parse(`${date}T00:00:00Z`) / MS_PER_DAY }
export function dateLabel(date, full = false) {
  return new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', ...(full ? { year: 'numeric' } : {}), timeZone: 'UTC' }).format(new Date(`${date}T00:00:00Z`))
}
export function metricNumber(value, digits = 0) {
  return value == null ? '—' : new Intl.NumberFormat('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value)
}
export function signedDifference(current, previous, digits) {
  if (current == null || previous == null) return null
  const n = Math.round((current - previous) * 10 ** digits) / 10 ** digits
  return `${n > 0 ? '+' : n < 0 ? '−' : ''}${metricNumber(Math.abs(n), digits)}`
}
// Calendar gaps are deliberately not connected or interpreted as zeros.
export function splitSeries(observations, key) {
  const sorted = [...observations].sort((a,b) => a.date.localeCompare(b.date))
  const segments = []
  let segment = []
  for (const row of sorted) {
    const day = dayNumber(row.date)
    if (!Number.isFinite(day) || !Number.isFinite(row[key])) { if (segment.length) segments.push(segment); segment=[]; continue }
    if (segment.length && day - segment.at(-1).day !== 1) { segments.push(segment); segment = [] }
    segment.push({date:row.date,day,value:row[key]})
  }
  if (segment.length) segments.push(segment)
  return segments
}
export function yMaximum(observations, key) {
  if (key !== 'daily_steps') return 100
  return Math.max(1000, Math.ceil(Math.max(0,...observations.map(r => r[key])) / 1000) * 1000)
}
