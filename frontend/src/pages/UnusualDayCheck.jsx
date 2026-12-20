import {useEffect,useRef,useState} from 'react'
import {analyzeDay,getModelReadiness,getOverview,getDailyLog} from '../services/api.js'
import {blankEntry,entryToForm,parseEntry,MIN_LOG_DATE,MAX_LOG_STEPS,localToday} from '../dailyLog.js'
import {FEATURE_LABELS,FEATURE_STATUS,analysisError} from '../analysis.js'
import {patternCopy,personalCopy,featureCopy,readinessCopy} from '../wellnessCopy.js'
import {dateLabel,metricNumber} from '../overview.js'
import {pageHref} from '../navigation.js'
import './UnusualDayCheck.css'

function Result({data}){
 const p=data.population,h=data.personal
 const copy=personalCopy(h.status,data.history_source)
 const pattern=patternCopy(p.cluster,p.cluster_label)
 const sample=data.history_source==='sample'
 return <div className="sm2-analysis-results">
  <div className="sm2-analysis-result-header"><h2>Insights for {dateLabel(data.observation.date,true)}</h2><span>{sample?'Fictional sample history':'My daily log'}</span></div>
  <section className="sm2-card sm2-analysis-personal" aria-label="Comparison with earlier records">
   <div className="sm2-analysis-personal-head"><div><h2>{sample?'Compared with the sample routine':'Compared with your usual routine'}</h2><span className={'sm2-analysis-status '+(h.status==='flagged'?'sm2-analysis-flag':h.flagged===null?'sm2-analysis-unavailable':'')}>{copy.title}</span></div><div className="sm2-analysis-history"><strong>{h.history_count}</strong><span>earlier days compared</span></div></div>
   <p>{h.status==='insufficient_history'?`At least 14 earlier recorded days are needed. ${14-h.history_count} more recorded days within the 60 days before this date are needed.`:copy.description}</p>
   <div className="sm2-analysis-features">{h.features.map(f=><article key={f.feature} className="sm2-analysis-feature">
    <h3>{FEATURE_LABELS[f.feature]}</h3><dl><div><dt>Day value</dt><dd>{metricNumber(f.value,f.feature==='daily_steps'?0:1)}<small>{f.feature==='daily_steps'?' steps':' / 100'}</small></dd></div><div><dt>Typical value</dt><dd>{metricNumber(f.median,1)}{f.median!==null&&<small>{f.feature==='daily_steps'?' steps':' / 100'}</small>}</dd></div></dl>
    <span className={'sm2-analysis-status '+(f.flagged===true?'sm2-analysis-flag':f.flagged===null?'sm2-analysis-unavailable':'')}>{featureCopy(f)}</span>
   </article>)}</div>
   {h.status==='insufficient_history'&&!sample&&<a className="sm2-text-link" href={pageHref('daily-log')}>Add earlier records in Daily Log</a>}
  </section>
  <div className="sm2-analysis-pop-grid">
   <section className="sm2-card sm2-analysis-panel">
    <h3>Similar wellness pattern</h3><h2>{pattern.title}</h2><p>{pattern.description} This is the closest pattern to the measurements entered.</p><a href={pageHref('patterns')}>Explore wellness patterns</a>
   </section>
   <section className="sm2-card sm2-analysis-panel">
    <h3>Compared with study records</h3><span className={'sm2-analysis-status '+(p.flagged?'sm2-analysis-flag':'')}>{p.flagged?'Unusual combination of measurements':'Not flagged as unusual'}</span>
    <p>{p.flagged?'This combination stood out compared with the study records.':'This combination did not cross the study’s unusual-day cutoff.'} This is separate from the comparison with earlier personal records.</p>
   </section>
  </div>
  <details className="sm2-card sm2-technical"><summary>View technical details</summary>
   <h3>Population models</h3><p>K-Means cluster {p.cluster}: {p.cluster_label}. Isolation Forest: higher anomaly scores are more unusual, not probabilities. Flag when decision function is strictly below zero.</p>
   <dl className="sm2-analysis-numbers"><div><dt>Isolation Forest score</dt><dd>{metricNumber(p.anomaly_score,6)}</dd></div><div><dt>Frozen cutoff</dt><dd>{metricNumber(p.threshold,6)}</dd></div><div><dt>Decision function</dt><dd>{metricNumber(p.decision_function,6)}</dd></div><div><dt>Population flag</dt><dd>{String(p.flagged)}</dd></div></dl>
   <h3>Personal baseline</h3><p>Status: {h.status}. Flag: {String(h.flagged)}. Median/MAD; minimum {h.min_history}, maximum {h.max_history} earlier records in {h.lookback_days} calendar days. Absolute robust score greater than {h.threshold} is flagged. Current and later dates are excluded. Undefined values are left blank.</p>
   <div className="sm2-table-scroll"><table><thead><tr>{['Measurement','Median','MAD','Difference','Robust Z-score','Status','Flag'].map(x=><th key={x} scope="col">{x}</th>)}</tr></thead><tbody>{h.features.map(f=><tr key={f.feature}><th scope="row">{FEATURE_LABELS[f.feature]}</th><td>{metricNumber(f.median,2)}</td><td>{metricNumber(f.mad,2)}</td><td>{metricNumber(f.difference,2)}</td><td>{metricNumber(f.robust_z,4)}</td><td>{FEATURE_STATUS[f.status]}</td><td>{f.flagged===null?'—':String(f.flagged)}</td></tr>)}</tbody></table></div>
  </details>
  <p className="sm2-analysis-note">These comparisons describe recorded measurements, not illness, risk, or what you should do next.</p>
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
  <header className="sm2-analysis-header"><h1>Daily Insights</h1><p>Find out how a day compares with earlier records and common wellness patterns.</p></header>
  <div className="sm2-analysis-layout">
   <section className="sm2-card sm2-analysis-input">
    <h2>Check a day</h2><p>Choose a history and enter three measurements. Checking a day does not save it to your log.</p>
    <form onSubmit={submit}><fieldset disabled={busy}>
     <label className="sm2-analysis-field">History source<select value={source} onChange={e=>changeSource(e.target.value)}><option value="local">My daily log</option><option value="sample">Fictional sample history</option></select></label>
     {source==='local'&&saved.length>0&&<label className="sm2-analysis-field">Use a saved date<select value="" onChange={e=>{const row=saved.find(r=>r.date===e.target.value);if(row){setForm(entryToForm(row));setError('');setResult(null)}}}><option value="">Choose a recorded date</option>{[...saved].reverse().map(r=><option key={r.date} value={r.date}>{dateLabel(r.date,true)}</option>)}</select></label>}
     {source==='local'&&savedError&&<p className="sm2-analysis-note">Saved history could not be listed. Local analysis requires an available database.</p>}
     <button type="button" className="sm2-analysis-secondary" onClick={sample}>Try a sample day</button>
     {source==='sample'&&<p className="sm2-analysis-sample">Fictional sample: these are example records, not your own history.</p>}
     {field('date','Date',{type:'date',min:MIN_LOG_DATE,max:localToday()})}
     {field('daily_steps','Daily steps',{type:'number',min:0,max:MAX_LOG_STEPS,step:1,placeholder:'e.g. 6500'})}
     {field('sleep_score','Sleep score (0–100)',{type:'number',min:0,max:100,step:'any',placeholder:'e.g. 75'})}
     {field('stress_score','Stress score (0–100)',{type:'number',min:0,max:100,step:'any',placeholder:'e.g. 30'})}
     <button type="submit" className="sm2-analysis-primary">{busy?'Checking…':'See my insights'}</button>
    </fieldset></form>
    {busy&&<p role="status">Checking your day. The first check may take a little longer.</p>}
    {error&&<p className="sm2-analysis-error" role="alert">{error}</p>}
   </section>
   <aside className="sm2-card sm2-analysis-explain"><h2>What will I learn?</h2><div><h3>Your usual routine</h3><p>See which measurements differ from earlier days. At least 14 earlier records are needed.</p></div><div><h3>Common wellness patterns</h3><p>See which study pattern your day most resembles and whether the measurements stand out compared with the study records.</p></div><div className="sm2-analysis-readiness"><strong>{readinessCopy(readiness?.status)}</strong>{readiness?.status==='unavailable'&&<p>The day check is not available right now. Your daily log is still separate.</p>}<details className="sm2-technical"><summary>Technical availability details</summary><p>{readiness?.message||'Original artifacts are verified before inference.'}</p></details></div><a href={pageHref('daily-log')}>Manage daily records</a></aside>
  </div>
  {result&&<Result data={result}/>}
 </div>
}
