import { useEffect, useState } from 'react'
import { getPatterns } from '../services/api.js'
import { CLUSTER_COLORS, PATTERN_METRICS, patternScale, patternValue } from '../patterns.js'
import { METRICS, metricNumber } from '../overview.js'
import { patternCopy } from '../wellnessCopy.js'
import { pageHref } from '../navigation.js'
import './DiscoverPatterns.css'

function ProfileCard({profile}) {
  const color=CLUSTER_COLORS[profile.cluster], copy=patternCopy(profile.cluster,profile.label)
  return <article className="sm2-card sm2-pattern-profile" style={{'--cluster-color':color}}>
    <div className="sm2-pattern-profile-top"><span className="sm2-cluster-tag"><span/>Share of study days</span><strong>{metricNumber(profile.share*100,1)}%</strong></div>
    <h2>{copy.title}</h2><p>{copy.description}</p>
    <dl>{METRICS.map(m=><div key={m.key}><dt>Avg. {m.label.toLowerCase()}</dt><dd>{metricNumber(profile[m.key],m.digits)} <small>{m.key==='daily_steps'?'steps':'/ 100'}</small></dd></div>)}</dl>
  </article>
}

function Comparison({profiles}) {
  const [metric,setMetric]=useState('share')
  const selected=PATTERN_METRICS.find(m=>m.key===metric)
  const scale=patternScale(profiles,metric)
  return <section className="sm2-card sm2-pattern-comparison">
    <div className="sm2-pattern-section-head"><div><h2>Compare patterns</h2><p>{metric==='share'?'How often each pattern appeared in the study records.':'Average measurement for the days in each pattern.'}</p></div>
      <label className="sm2-pattern-select">Compare by<select value={metric} onChange={e=>setMetric(e.target.value)}>{PATTERN_METRICS.map(m=><option key={m.key} value={m.key}>{m.key==='share'?'Share of days':m.label}</option>)}</select></label>
    </div>
    <div className="sm2-pattern-bars" aria-label={selected.label}>
      {profiles.map(p=>{
        const value=patternValue(p,metric)
        return <div key={p.cluster} className="sm2-pattern-bar-row">
          <span className="sm2-pattern-bar-label"><span style={{background:CLUSTER_COLORS[p.cluster]}}/>{patternCopy(p.cluster,p.label).short}</span>
          <div className="sm2-pattern-track" aria-hidden="true"><div style={{width:`${value/scale*100}%`,background:CLUSTER_COLORS[p.cluster]}}/></div>
          <strong>{metricNumber(value,selected.digits)}{metric==='share'?'%':metric==='daily_steps'?'':' / 100'}</strong>
        </div>
      })}
    </div>
    <div className="sm2-pattern-axis"><span>0</span><span>{metricNumber(scale)}{metric==='share'?'%':metric==='daily_steps'?' steps':' points'}</span></div>
  </section>
}

export default function DiscoverPatterns() {
  const [attempt,setAttempt]=useState(0)
  const [result,setResult]=useState(null)
  const active=result?.attempt===attempt?result:null
  useEffect(()=>{
    const controller=new AbortController()
    getPatterns({signal:controller.signal}).then(data=>{if(!controller.signal.aborted)setResult({attempt,data})})
      .catch(()=>{if(!controller.signal.aborted)setResult({attempt,error:true})})
    return ()=>controller.abort()
  },[attempt])
  const data=active?.data
  return <div className="sm2-patterns">
    <header className="sm2-pattern-header"><h1>Wellness Patterns</h1><p>Explore common combinations of steps, sleep and stress in a wellness study.</p></header>
    {!active&&<section className="sm2-card" role="status">Loading wellness patterns…</section>}
    {active?.error&&<section className="sm2-card" role="alert"><h2>Patterns unavailable</h2><p>We couldn't load the study patterns. Please try again.</p><button className="sm2-retry" onClick={()=>setAttempt(a=>a+1)}>Try again</button></section>}
    {data&&<>
      <p className="sm2-pattern-notice"><strong>About these patterns:</strong> Based on {data.observations} recorded days from {data.participants} people in the study. These are not your personal records, health ratings or goals.</p>
      <section className="sm2-pattern-grid" aria-label="Four wellness patterns">{data.profiles.map(p=><ProfileCard key={p.cluster} profile={p}/>)}</section>
      <Comparison profiles={data.profiles}/>
      <section className="sm2-card sm2-pattern-explanation"><h2>What pattern does your day resemble?</h2><p>A person's daily routine can change from day to day. The patterns describe the study records rather than fixed types of people.</p><a className="sm2-button" href={pageHref('unusual-day')}>Check a day</a></section>
      <details className="sm2-card sm2-pattern-provenance sm2-technical"><summary>View technical details</summary><p>K-Means · Model A · 3 standardized features · 4 clusters. Original frozen development-set aggregates (782 days, 25 participants). Percentages refer to days, not people. Means in original measurement units. No model is fitted or used to assign a new day on this page.</p>
        <div className="sm2-table-scroll"><table><thead><tr><th scope="col">Cluster ID</th><th scope="col">Original label</th><th scope="col">Days</th><th scope="col">Participants</th></tr></thead><tbody>{data.profiles.map(p=><tr key={p.cluster}><td>{p.cluster}</td><td>{p.label}</td><td>{p.observations}</td><td>{p.participants}</td></tr>)}</tbody></table></div>
        <p>Source metadata SHA-256: <code>{data.metadata_sha256}</code></p></details>
    </>}
  </div>
}
