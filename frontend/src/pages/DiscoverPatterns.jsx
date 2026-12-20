import { useEffect, useState } from 'react'
import { getPatterns } from '../services/api.js'
import { CLUSTER_COLORS, PATTERN_METRICS, patternScale, patternValue } from '../patterns.js'
import { METRICS, metricNumber } from '../overview.js'
import { pageHref } from '../navigation.js'
import './DiscoverPatterns.css'

function ProfileCard({profile}) {
  const color=CLUSTER_COLORS[profile.cluster]
  return <article className="sm2-card sm2-pattern-profile" style={{'--cluster-color':color}}>
    <div className="sm2-pattern-profile-top"><span className="sm2-cluster-tag"><span/>Cluster {profile.cluster}</span><strong>{metricNumber(profile.share*100,1)}%</strong></div>
    <h2>{profile.label}</h2>
    <p>{profile.observations} days · {profile.participants} participants represented</p>
    <dl>{METRICS.map(m=><div key={m.key}><dt>{m.label}</dt><dd>{metricNumber(profile[m.key],m.digits)} <small>{m.key==='daily_steps'?'steps':'/ 100'}</small></dd></div>)}</dl>
  </article>
}

function Comparison({profiles}) {
  const [metric,setMetric]=useState('share')
  const selected=PATTERN_METRICS.find(m=>m.key===metric)
  const scale=patternScale(profiles,metric)
  return <section className="sm2-card sm2-pattern-comparison">
    <div className="sm2-pattern-section-head"><div><h2>Compare patterns</h2><p>{metric==='share'?'Share of the 782 development days in each cluster.':'Mean measurement for days assigned to each cluster.'}</p></div>
      <label className="sm2-pattern-select">Compare by<select value={metric} onChange={e=>setMetric(e.target.value)}>{PATTERN_METRICS.map(m=><option key={m.key} value={m.key}>{m.label}</option>)}</select></label>
    </div>
    <div className="sm2-pattern-bars" aria-label={selected.label}>
      {profiles.map(p=>{
        const value=patternValue(p,metric)
        return <div key={p.cluster} className="sm2-pattern-bar-row">
          <span className="sm2-pattern-bar-label"><span style={{background:CLUSTER_COLORS[p.cluster]}}/>Cluster {p.cluster}</span>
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
    <header className="sm2-pattern-header"><h1>Discover Patterns</h1><p>Explore recurring combinations of activity, sleep and self-reported stress in the development dataset.</p></header>
    {!active&&<section className="sm2-card" role="status">Loading development patterns…</section>}
    {active?.error&&<section className="sm2-card" role="alert"><h2>Patterns unavailable</h2><p>The frozen development profiles could not be retrieved. No substitute data are shown.</p><button className="sm2-retry" onClick={()=>setAttempt(a=>a+1)}>Retry patterns</button></section>}
    {data&&<>
      <section className="sm2-pattern-overview">
        <div><span>Method</span><strong>K-Means</strong></div><div><span>Patterns</span><strong>{data.n_clusters}</strong></div><div><span>Development days</span><strong>{data.observations}</strong></div><div><span>Participants</span><strong>{data.participants}</strong></div>
      </section>
      <p className="sm2-pattern-notice"><strong>Research reference</strong> · Frozen development-set aggregates, not personal measurements or held-out results.</p>
      <section className="sm2-pattern-grid" aria-label="Four development pattern profiles">{data.profiles.map(p=><ProfileCard key={p.cluster} profile={p}/>)}</section>
      <Comparison profiles={data.profiles}/>
      <section className="sm2-card sm2-pattern-explanation"><h2>How to interpret these patterns</h2><p>Each cluster summarizes similar daily observations using three standardized features. The displayed values are means in the original measurement units, and the percentages refer to recorded days, not people. A participant can contribute days to several clusters. Labels describe relative patterns within this dataset; they are not health ratings, diagnoses or fixed personality types.</p><p>Personal history and unusual-day detection are separate analyses.</p><a className="sm2-button" href={pageHref('unusual-day')}>Unusual Day Check</a></section>
      <details className="sm2-card sm2-pattern-provenance"><summary>Reference data and provenance</summary><p>Model A · 3 features · 4 clusters. Cluster IDs and labels are preserved from the frozen training metadata. This page reads an aggregate snapshot only; no model is loaded, fitted or used to assign a new day.</p><p>Source metadata SHA-256: <code>{data.metadata_sha256}</code></p></details>
    </>}
  </div>
}
