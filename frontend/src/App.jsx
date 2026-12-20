import { useEffect, useState } from 'react'
import { pageFromHash } from './navigation.js'
import AppShell from './components/AppShell.jsx'
import PersonalOverview from './pages/PersonalOverview.jsx'
import DiscoverPatterns from './pages/DiscoverPatterns.jsx'
import DailyLog from './pages/DailyLog.jsx'
import UnusualDayCheck from './pages/UnusualDayCheck.jsx'
import WellnessCoach from './features/wellnessCoach/WellnessCoach.jsx'
import './App.css'

const pageComponents = { 'wellness-coach': WellnessCoach, overview: PersonalOverview, patterns: DiscoverPatterns, 'daily-log': DailyLog, 'unusual-day': UnusualDayCheck }

export default function App() {
  const [page, setPage] = useState(() => pageFromHash(window.location.hash))
  useEffect(() => {
    const updatePage = () => setPage(pageFromHash(window.location.hash))
    window.addEventListener('hashchange', updatePage)
    return () => window.removeEventListener('hashchange', updatePage)
  }, [])
  const Page = pageComponents[page]
  return <AppShell activePage={page}><Page /></AppShell>
}
