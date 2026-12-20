export const PAGES = Object.freeze([
  { id: 'wellness-coach', label: 'Wellness Coach' },
  { id: 'overview', label: 'My Wellness' },
  { id: 'patterns', label: 'Wellness Patterns' },
  { id: 'daily-log', label: 'Daily Log' },
  { id: 'unusual-day', label: 'Daily Insights' },
])

export function pageFromHash(hash) {
  const id = String(hash || '').replace(/^#\/?/, '')
  return PAGES.some(page => page.id === id) ? id : 'overview'
}

export function pageHref(id) {
  return `#/${pageFromHash(id)}`
}
