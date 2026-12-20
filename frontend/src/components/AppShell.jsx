import { PAGES, pageHref } from '../navigation.js'
import ConnectionStatus from './ConnectionStatus.jsx'

export default function AppShell({ activePage, children }) {
  return <div className="sm2-app">
    <a className="sm2-skip" href="#sm2-main" onClick={event => {event.preventDefault(); document.getElementById('sm2-main')?.focus()}}>Skip to content</a>
    <header className="sm2-header">
      <div className="sm2-header-inner">
        <a className="sm2-brand" href={pageHref('overview')} aria-label="SomaMind home">
          <span className="sm2-brand-icon" aria-hidden="true">S</span>
          <span><strong>SomaMind</strong><small>Wellness insights</small></span>
        </a>
        <ConnectionStatus />
      </div>
      <nav className="sm2-nav" aria-label="Wellness insights navigation">
        {PAGES.map(page => <a key={page.id} href={pageHref(page.id)} aria-current={activePage === page.id ? 'page' : undefined}>{page.label}</a>)}
      </nav>
    </header>
    <main className="sm2-main" id="sm2-main" tabIndex={-1}>{children}</main>
    <footer className="sm2-footer">Wellness insights are descriptive, not a medical assessment. Academic prototype.</footer>
  </div>
}
