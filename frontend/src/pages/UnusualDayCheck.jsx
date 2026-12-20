import {useEffect,useRef,useState} from 'react'
import {analyzeDay,getModelReadiness,getOverview,getDailyLog} from '../services/api.js'
import {blankEntry,entryToForm,parseEntry,MIN_LOG_DATE,MAX_LOG_STEPS,localToday} from '../dailyLog.js'
import {STATUS_LABELS,FEATURE_LABELS,FEATURE_STATUS,analysisError} from '../analysis.js'
import {dateLabel,metricNumber} from '../overview.js'
import {pageHref} from '../navigation.js'
import './UnusualDayCheck.css'

function Result({data}){
 const p=data.population,h=data.personal
 return <div className="sm2-analysis-results">
  <div className="sm2-analysis-result-header"><h2>Analysis for {dateLabel(data.observation.date,true)}</h2><span>{data.history_source==='sample'?'Fictional sample history':'My daily log'}</span></div>
  <div className="sm2-analysis-pop-grid">
   <section className="sm2-card sm2-analysis-panel">
    <h3>Population pattern</h3><span className="sm2-analysis-cluster">Cluster {p.cluster}</span><h2>{p.cluster_label}</h2><p>Closest frozen K-Means pattern. This is a relative description of a day, not a health rating.</p><a href={pageHref('patterns')}>Explore cluster profiles</a>
   </section>
   <section className="sm2-card sm2-analysis-panel">
    <h3>Population unusualness</h3><span className={'sm2-analysis-status '+(p.flagged?'sm2-analysis-flag':'')}>{p.flagged?'Unusual day flagged':'No unusual day flagged'}</span>
    <dl className="sm2-analysis-numbers"><div><dt>Isolation Forest score</dt><dd>{metricNumber(p.anomaly_score,4)}</dd></div><div><dt>Frozen cutoff</dt><dd>{metricNumber(p.threshold,4)}</dd></div></dl>
    <p>Higher scores are more unusual. The score is not a probability; the flag uses the original decision function strictly below zero.</p>
   </section>
  </div>
  <section className="sm2-card sm2-analysis-personal">
   <div className="sm2-analysis-personal-head"><div><h2>Personal baseline</h2><span className={'sm2-analysis-status '+(h.status==='flagged'?'sm2-analysis-flag':h.flagged===null?'sm2-analysis-unavailable':'')}>{STATUS_LABELS[h.status]}</span></div><div className="sm2-analysis-history"><strong>{h.history_count}</strong><span>prior recorded days</span></div></div>
   <p>{h.status==='insufficient_history'?`At least 14 earlier recorded days are required; ${14-h.history_count} more needed within the 60-day window.`:h.status==='indeterminate'?'At least one changed measurement has a zero-MAD baseline; a numerical deviation is unavailable.':h.status==='flagged'?'At least one measurement differs from its historical median by more than the frozen robust-score threshold.':'All three features were assessable and none crossed the frozen threshold.'}</p>
   <p>Uses up to 30 earlier records within 60 calendar days, excluding the analyzed date and later records. Absolute robust score greater than 3.5 is flagged.</p>
   <div className="sm2-analysis-features">{h.features.map(f=><article key={f.feature} className="sm2-analysis-feature">
    <h3>{FEATURE_LABELS[f.feature]}</h3><dl><div><dt>Day value</dt><dd>{metricNumber(f.value,f.feature==='daily_steps'?0:1)}</dd></div><div><dt>Historical median</dt><dd>{metricNumber(f.median,f.feature==='daily_steps'?1:1)}</dd></div><div><dt>Robust score</dt><dd>{metricNumber(f.robust_z,2)}</dd></div></dl>
    <span className={'sm2-analysis-status '+(f.flagged===true?'sm2-analysis-flag':f.flagged===null?'sm2-analysis-unavailable':'')}>{f.flagged===true?'Flagged':f.flagged===false?'Not flagged':FEATURE_STATUS[f.status]}</span>
    <p>{FEATURE_STATUS[f.status]}{f.direction==='above'?' · Above median':f.direction==='below'?' · Below median':f.direction==='equal'?' · Matches median':''}</p>
   </article>)}</div>
  </section>
  <p className="sm2-analysis-note">Population and personal flags answer different questions. Neither establishes illness, cause, or a recommendation to change your routine.</p>
 </div>
}

export default function UnusualDayCheck(){
 const [source,setSource]=useState('local')
 const [form,setForm]=useState(()=>blankEntry())
 const [readiness,setReadiness]=useState(null)
 const [saved,setSaved]=useState([])
 const [savedError,setSavedError]=useState(false)
 const [busy,setBusy]=useState(false)
 const [error,setError]=useState('')
 const [result,setResult]=useState(null)
 const controller=useRef(null)
 useEffect(()=>{
  const c=new AbortController()
  getModelReadiness({signal:c.signal}).then(setReadiness).catch(()=>{})
  getDailyLog({signal:c.signal}).then(data=>{if(!c.signal.aborted)setSaved(data.observations)}).catch(()=>{if(!c.signal.aborted)setSavedError(true)})
  return ()=>{c.abort();controller.current?.abort()}
 },[])
 function changeSource(value){setSource(value);setResult(null);setError('');setForm(blankEntry())}
 function changeField(key,value){setForm(f=>({...f,[key]:value}));setResult(null);setError('')}
 async function sample(){
  setBusy(true);setError('');setResult(null)
  const c=new AbortController();controller.current=c
  try{const data=await getOverview('sample','all',{signal:c.signal});if(!c.signal.aborted){setSource('sample');setForm(entryToForm(data.observations.at(-1)))}}
  catch{if(!c.signal.aborted)setError('Could not load fictional sample.')}
  finally{if(!c.signal.aborted)setBusy(false)}
 }
 async function submit(e){
  e.preventDefault();if(busy)return
  setError('');setResult(null)
  let observation
  try{observation=parseEntry(form)}catch(err){setError(err.message);return}
  const c=new AbortController();controller.current=c;setBusy(true)
  try{
   const data=await analyzeDay({history_source:source,observation},{signal:c.signal})
   if(!c.signal.aborted){setResult(data);setReadiness(await getModelReadiness({signal:c.signal}).catch(()=>null))}
  }catch(err){
   if(!c.signal.aborted){setError(analysisError(err));setReadiness(await getModelReadiness({signal:c.signal}).catch(()=>null))}
  }finally{if(!c.signal.aborted)setBusy(false)}
 }
 const field=(key,label,settings)=><label className="sm2-analysis-field">{label}<input required value={form[key]} onChange={e=>changeField(key,e.target.value)} {...settings}/></label>
 return <div className="sm2-analysis">
  <header className="sm2-analysis-header"><h1>Unusual Day Check</h1><p>Compare a daily observation with population patterns and earlier personal measurements.</p></header>
  <div className="sm2-analysis-layout">
   <section className="sm2-card sm2-analysis-input">
    <h2>Analyze a day</h2><p>Choose the history source and enter all three measurements. Analysis does not save to your log.</p>
    <form onSubmit={submit}><fieldset disabled={busy}>
     <label className="sm2-analysis-field">History source<select value={source} onChange={e=>changeSource(e.target.value)}><option value="local">My daily log</option><option value="sample">Fictional sample history</option></select></label>
     {source==='local'&&saved.length>0&&<label className="sm2-analysis-field">Use a saved date<select value="" onChange={e=>{const row=saved.find(r=>r.date===e.target.value);if(row){setForm(entryToForm(row));setError('');setResult(null)}}}><option value="">Choose a recorded date</option>{[...saved].reverse().map(r=><option key={r.date} value={r.date}>{dateLabel(r.date,true)}</option>)}</select></label>}
     {source==='local'&&savedError&&<p className="sm2-analysis-note">Saved history could not be listed. Local analysis requires an available database.</p>}
     <button type="button" className="sm2-analysis-secondary" onClick={sample}>Load fictional sample day</button>
     {source==='sample'&&<p className="sm2-analysis-sample">Demonstration only: comparison history is fictional, not your personal baseline.</p>}
     {field('date','Date',{type:'date',min:MIN_LOG_DATE,max:localToday()})}
     {field('daily_steps','Daily steps',{type:'number',min:0,max:MAX_LOG_STEPS,step:1,placeholder:'e.g. 6500'})}
     {field('sleep_score','Sleep score (0–100)',{type:'number',min:0,max:100,step:'any',placeholder:'e.g. 75'})}
     {field('stress_score','Stress score (0–100)',{type:'number',min:0,max:100,step:'any',placeholder:'e.g. 30'})}
     <button type="submit" className="sm2-analysis-primary">{busy?'Working…':'Analyze day'}</button>
    </fieldset></form>
    {busy&&<p role="status">First analysis may take longer while the original model and runtime are verified.</p>}
    {error&&<p className="sm2-analysis-error" role="alert">{error}</p>}
   </section>
   <aside className="sm2-card sm2-analysis-explain"><h2>Two complementary comparisons</h2><div><h3>Population comparison</h3><p>K-Means identifies the closest development pattern. Isolation Forest compares unusualness with a frozen population cutoff.</p></div><div><h3>Personal comparison</h3><p>Median and median absolute deviation compare the day against earlier measurements from your selected history.</p></div><div className="sm2-analysis-readiness"><strong>{readiness?.status==='ready'?'Models verified':readiness?.status==='unavailable'?'Models unavailable':'Models not checked yet'}</strong><p>{readiness?.message||'The backend verifies the original artifacts before analysis.'}</p></div><a href={pageHref('daily-log')}>Manage daily measurements</a></aside>
  </div>
  {result&&<Result data={result}/>}
 </div>
}
