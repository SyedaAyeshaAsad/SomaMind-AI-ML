import { useEffect, useState } from 'react'
import { pageHref } from '../navigation.js'
import { getOverview } from '../services/api.js'
import { METRICS, dateLabel, metricNumber } from '../overview.js'
import {comparisonText} from '../wellnessCopy.js'
import TrendChart from '../components/TrendChart.jsx'
import './PersonalOverview.css'

const features = [
  { id: 'patterns', title: 'Wellness Patterns', text: 'Explore daily patterns in activity, sleep and stress.' },
  { id: 'daily-log', title: 'Daily Log', text: 'Record daily measurements and review your history.' },
  { id: 'unusual-day', title: 'Daily Insights', text: 'See how a day compares with earlier records and common routines.' },
]
const windows = [{value:'7',label:'7 days'}, {value:'14',label:'14 days'}, {value:'30',label:'30 days'}, {value:'all',label:'All history'}]

export default function PersonalOverview() {
  const [source, setSource] = useState('local')
  const [range, setRange] = useState('14')
  const [attempt, setAttempt] = useState(0)
  const request = `${source}:${range}:${attempt}`
  const [loaded, setLoaded] = useState(null)
  const active = loaded?.request === request ? loaded : null
  useEffect(() => {
    const controller = new AbortController()
    getOverview(source, range, {signal:controller.signal})
      .then(data => {if (!controller.signal.aborted) setLoaded({request,data})})
      .catch(() => {if (!controller.signal.aborted) setLoaded({request,error:true})})
    return () => controller.abort()
  }, [source, range, request])
  const data = active?.data
  return <div className="sm2-overview">
    <section className="sm2-overview-header">
      <div><h1>My Wellness</h1><p>Review your activity, sleep and self-reported stress over time.</p></div>
      <label className="sm2-source-label">History<select value={source} onChange={event=>{setSource(event.target.value); setAttempt(a=>a+1)}}><option value="sample">Try sample data</option><option value="local">My daily log</option></select></label>
    </section>
    {source === 'sample' && <p className="sm2-sample-banner"><strong>Sample data</strong> · You are viewing fictional examples, not your own measurements.</p>}
    <section className="sm2-filter-bar" aria-label="History filters">
      <div className="sm2-window-buttons" role="group" aria-label="Date range">{windows.map(w=><button type="button" key={w.value} aria-pressed={range===w.value} onClick={()=>{if (range!==w.value) {setRange(w.value); setAttempt(a=>a+1)}}}>{w.label}</button>)}</div>
      {data?.current && <span className="sm2-period">{dateLabel(data.current.start,true)} – {dateLabel(data.current.end,true)}</span>}
    </section>
    {!active && <section className="sm2-card" role="status">Loading wellness history…</section>}
    {active?.error && <section className="sm2-card" role="alert"><h2>History unavailable</h2><p>Could not retrieve wellness history. Check your connection and try again.</p><button className="sm2-retry" onClick={()=>setAttempt(a=>a+1)}>Retry history</button></section>}
    {data && data.status !== 'ready' && <section className="sm2-card sm2-overview-empty"><h2>{data.status==='not_connected'?'Daily log not connected':'No daily records yet'}</h2><p>{data.status==='not_connected'?'Personal records will appear after the local daily log is connected.':'Add your first day in Daily Log, or choose Try sample data to explore the app.'}</p><a className="sm2-button" href={pageHref('daily-log')}>Open Daily Log</a> <button className="sm2-retry sm2-sample-action" onClick={()=>setSource('sample')}>Try sample data</button></section>}
    {data?.status === 'ready' && <>
      <div className="sm2-coverage"><strong>{data.current.recorded_days} of {data.current.calendar_days} days recorded</strong><span>Ends on the latest recorded date. Averages include only days with records.</span></div>
      <section className="sm2-metric-grid" aria-label="Average measurements">{METRICS.map(metric=>{
        const comparison=comparisonText(data.current[metric.key],data.previous?.[metric.key],metric)
        return <article className="sm2-card sm2-metric" key={metric.key} style={{'--metric-color':metric.color}}>
          <h2>Average {metric.label.toLowerCase()}</h2><div className="sm2-metric-value">{metricNumber(data.current[metric.key],metric.digits)} <span>{metric.key==='daily_steps'?'steps':'/ 100'}</span></div>
          <p>{data.previous ? <>{comparison} <span>({data.previous.recorded_days} earlier days recorded)</span></> : 'All recorded days'}</p>
        </article>
      })}</section>
      <div className="sm2-section-header"><div><h2>Daily trends</h2><p>Gaps mean no record was saved for that date.</p></div></div>
      <div className="sm2-chart-grid">{METRICS.map(metric=><TrendChart key={metric.key} metric={metric} observations={data.observations} period={data.current}/>)}</div>
      <details className="sm2-card sm2-data-details"><summary>Recorded measurements ({data.observations.length})</summary><div className="sm2-table-scroll"><table><thead><tr><th>Date</th>{METRICS.map(m=><th key={m.key}>{m.label}</th>)}</tr></thead><tbody>{[...data.observations].reverse().map(row=><tr key={row.date}><td>{dateLabel(row.date,true)}</td>{METRICS.map(m=><td key={m.key}>{metricNumber(row[m.key],m.digits)}</td>)}</tr>)}</tbody></table></div></details>
    </>}
    <div className="sm2-feature-grid sm2-overview-links">{features.map(feature => <a className="sm2-card sm2-feature" key={feature.id} href={pageHref(feature.id)}><h2>{feature.title}</h2><p>{feature.text}</p><span aria-hidden="true">Explore →</span></a>)}</div>
  </div>
}
