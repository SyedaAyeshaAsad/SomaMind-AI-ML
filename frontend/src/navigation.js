export const PAGES = Object.freeze([
  { id: 'overview', label: 'Personal Overview' },
  { id: 'patterns', label: 'Discover Patterns' },
  { id: 'daily-log', label: 'Daily Log' },
  { id: 'unusual-day', label: 'Unusual Day Check' },
])

export function pageFromHash(hash) {
  const id = String(hash || '').replace(/^#\/?/, '')
  return PAGES.some(page => page.id === id) ? id : 'overview'
}

export function pageHref(id) {
  return `#/${pageFromHash(id)}`
}
