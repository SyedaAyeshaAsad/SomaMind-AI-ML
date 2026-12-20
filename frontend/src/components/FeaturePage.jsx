import { pageHref } from '../navigation.js'

export default function FeaturePage({ title, description, children, back = false }) {
  return <>
    <section className="sm2-hero"><h1>{title}</h1><p>{description}</p></section>
    <section className="sm2-card sm2-empty" aria-label="Feature status">
      {children}
      {back && <a className="sm2-button" href={pageHref('overview')}>Back to overview</a>}
    </section>
  </>
}
